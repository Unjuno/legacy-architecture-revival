"""One-shot development and exact-table scoring for pilot 002."""
from __future__ import annotations
import argparse, json, hashlib
from pathlib import Path
import numpy as np
import torch
from experiments.r101_teacher_pilot002.mechanics import STRATA, make_program, probe_graph
from experiments.r101_teacher_pilot002.model import QueryRelationalTeacher, collate
from experiments.r101_teacher_pilot002.label_inputs import read_jsonl
from experiments.r101_teacher_pilot002.source_guard import verify_frozen_source
from scripts.audit_r101_teacher_pilot002_mechanics import audit_graph, audit_seeded_graph

MODEL_SEEDS=(52001,52003,52007); BOOT_DRAWS=20000

def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for b in iter(lambda:f.read(1<<20),b''):h.update(b)
    return h.hexdigest()

def predict(model, graphs, queries):
    batch=collate(graphs,queries)
    with torch.inference_mode():return model(*batch).cpu().numpy()

def main_score(data:Path,models:Path,audit_path:Path,out:Path):
    freeze,_=verify_frozen_source(data)
    if out.exists() and any(out.iterdir()):raise FileExistsError('score output must be new')
    audit_report=json.loads(audit_path.read_text())
    if audit_report.get('status')!='PASS' or audit_report.get('errors') or audit_report.get('label_manifest_sha256')!=sha(data/'label_manifest.json'):
        raise RuntimeError('current independent label audit required before scoring')
    if audit_report.get('input_manifest_sha256')!=sha(data/'input_manifest.json'):
        raise RuntimeError('score audit input hash mismatch')
    training_report=json.loads((models/'training_report.json').read_text())
    if training_report.get('source_commit')!=freeze.get('git_commit'):
        raise RuntimeError('training source commit differs from frozen data source')
    if training_report.get('status')!='FIT_COMPLETE' or training_report.get('input_manifest_sha256')!=sha(data/'input_manifest.json') or training_report.get('label_manifest_sha256')!=sha(data/'label_manifest.json'):
        raise RuntimeError('training artifact is not bound to current audited data')
    fitted={(int(x['program_seed']),int(x['model_seed'])):x for x in training_report.get('models',[])}
    if set(fitted)!={(p,s) for p in (404,505,606) for s in MODEL_SEEDS}:
        raise RuntimeError('training report model coverage mismatch')
    out.mkdir(parents=True,exist_ok=True);torch.set_num_threads(1);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True)
    boot_rng=np.random.Generator(np.random.PCG64(101902));all_summary=[]
    for ps in (404,505,606):
        pdir=data/f'program_{ps}'; graphs=list(read_jsonl(pdir/'development_requests.jsonl'))
        labels=list(read_jsonl(pdir/'development_targets.jsonl')); query_audit_rows=list(read_jsonl(pdir/'development_query_audit.jsonl'))
        targets={x['graph_id']:{q['query_id']:bool(q['answer']) for q in x['targets']} for x in labels}
        strata={x['graph_id']:{q['query_id']:tuple(q['stratum']) for q in x['strata']} for x in query_audit_rows}
        for seed in MODEL_SEEDS:
            ck=models/f'program_{ps}'/f'model_seed_{seed}.pt'
            record=fitted[(ps,seed)]
            if record.get('checkpoint_sha256')!=sha(ck):raise RuntimeError('checkpoint hash mismatch')
            model=QueryRelationalTeacher();model.load_state_dict(torch.load(ck,map_location='cpu',weights_only=True));model.eval()
            pred_rows=[]; cell_values={cell:[] for cell in STRATA}
            for start in range(0,len(graphs),8):
                chunk=graphs[start:start+8];qflat=[]
                for gi,g in enumerate(chunk):
                    for q in g['queries']:
                        qflat.append((gi,q['source'],q['relation'],q['target']))
                logits=predict(model,chunk,qflat);pos=0
                for gi,g in enumerate(chunk):
                    saved=[]
                    for q in g['queries']:
                        logit=float(logits[pos]);pos+=1;answer=targets[g['graph_id']][q['query_id']]
                        cell=strata[g['graph_id']][q['query_id']]
                        saved.append({'query_id':q['query_id'],'source':int(q['source']),
                                      'relation':int(q['relation']),'target':int(q['target']),
                                      'logit':logit,'prediction':bool(logit>=0),
                                      'answer':answer,'stratum':list(cell)})
                    for cell in STRATA:
                        # Each stratum has exactly one positive and one negative query.
                        members=[x for x in saved if tuple(x['stratum'])==cell]
                        if len(members)!=2:raise ValueError('development cell query count != 2')
                        cell_values[cell].append(sum(x['prediction']==x['answer'] for x in members)/2.0)
                    pred_rows.append({'graph_id':g['graph_id'],'predictions':saved})
            pred_path=out/f'p{ps}_seed{seed}_development_logits.jsonl'
            with pred_path.open('x') as f:
                for row in pred_rows:f.write(json.dumps(row,sort_keys=True,separators=(',',':'))+'\n')
            cells=[]
            for cell in STRATA:
                values=np.asarray(cell_values[cell],dtype=np.float64);rate=float(values.mean())
                # Exact cluster bootstrap for cluster values in {0, 0.5, 1}.
                probs=np.asarray([np.mean(values==0),np.mean(values==0.5),np.mean(values==1)],dtype=float)
                counts=boot_rng.multinomial(n=len(values),pvals=probs,size=BOOT_DRAWS)
                draws=(0.5*counts[:,1]+counts[:,2])/len(values)
                lower=float(np.quantile(draws,0.05/90,method='linear'))
                cells.append({'head':cell[0],'depth':cell[1],'clusters':len(values),
                              'exact_query_accuracy':rate,'simultaneous_lower_95':lower})
            table=[]
            program=make_program(ps)
            body_to_head={tuple(map(int,r['body'])):int(r['head']) for r in program['rules']}
            for a in range(8):
                for b in range(8):
                    g,(src,dst),probe_meta=probe_graph(program,(a,b),700000+1000*ps+8*a+b)
                    audit_graph(g,probe_meta,program,probe=True)
                    audit_seeded_graph(g,probe_meta,program,700000+1000*ps+8*a+b,probe_pair=(a,b))
                    queries=[(0,src,h,dst) for h in range(4,8)]
                    vals=predict(model,[g],queries).tolist()
                    bits=[int(v>=0) for v in vals]
                    expected_head=body_to_head.get((a,b))
                    expected=[int(h==expected_head) for h in range(4,8)]
                    table.append({'pair':[a,b],'logits':vals,'bits':bits,'expected':expected})
            table_exact=all(x['bits']==x['expected'] for x in table)
            rec={'program_seed':ps,'model_seed':seed,'development_cells':cells,
                 'table_exact':table_exact,'table_correct_pairs':sum(x['bits']==x['expected'] for x in table),
                 'table_pairs':64,'table_decisions':256,'probe_rows':table}
            rec['development_logits_path']=pred_path.name;rec['development_logits_sha256']=sha(pred_path)
            all_summary.append(rec)
    result={'study_id':'R101_TEACHER_DEPTH_PILOT_002','status':'SCORED_DEVELOPMENT_ONCE',
            'input_manifest_sha256':sha(data/'input_manifest.json'),'label_manifest_sha256':sha(data/'label_manifest.json'),
            'label_audit_sha256':sha(audit_path),
            'training_report_sha256':sha(models/'training_report.json'),'bootstrap_draws':BOOT_DRAWS,
            'bootstrap_seed':101902,'cells':all_summary}
    all_cells=[c for m in all_summary for c in m['development_cells']]
    adequate=(len(all_cells)==90 and all(c['simultaneous_lower_95']>=0.99 for c in all_cells)
              and len(all_summary)==9 and all(m['table_exact'] for m in all_summary))
    result['screen_status']='PASS_ADEQUACY' if adequate else 'FAIL_ADEQUACY'
    (out/'development_score.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--data',required=True);ap.add_argument('--models',required=True);ap.add_argument('--audit',required=True);ap.add_argument('--out',required=True);a=ap.parse_args()
    main_score(Path(a.data),Path(a.models),Path(a.audit),Path(a.out))
