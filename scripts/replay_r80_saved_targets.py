#!/usr/bin/env python3
"""Re-solve the six archived R80 dev seeds from their saved gold/predicted targets.

This checks solver replay and ledger consistency without model weights or the missing
original data split. It must not be represented as re-running R80 training or as an
independent source-data recreation: the target strings come from saved prediction rows.
"""
from __future__ import annotations
import argparse, hashlib, json, math, sys
from collections import Counter, defaultdict
from pathlib import Path
from problog import get_evaluatable
from problog.errors import InconsistentEvidenceError
from problog.program import PrologString

METHODS=("A_random_t5","B_pretrained_flan_t5")
SEEDS=(17,23,41)

def read_jsonl(path):
    return [json.loads(line) for line in Path(path).read_text().splitlines() if line.strip()]

def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def solve(program):
    try: result=get_evaluatable().create_from(PrologString(program)).evaluate()
    except InconsistentEvidenceError: return {"status":"inconsistent_evidence","probability":None}
    except Exception as exc: return {"status":"solver_error:"+type(exc).__name__,"probability":None}
    if len(result)!=1: return {"status":"query_count_error","probability":None}
    try: value=float(next(iter(result.values())))
    except Exception: return {"status":"non_numeric_result","probability":None}
    if not math.isfinite(value) or not 0<=value<=1: return {"status":"invalid_probability","probability":None}
    return {"status":"numeric","probability":value}

def close(a,b,tol=1e-12):
    if a is None or b is None:return a is b
    return math.isclose(float(a),float(b),rel_tol=tol,abs_tol=tol)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--predictions',type=Path,required=True);ap.add_argument('--saved-verification',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);args=ap.parse_args()
    rows=read_jsonl(args.predictions); saved=json.loads(args.saved_verification.read_text())
    assert len(rows)==1122 and saved['prediction_rows']==1122 and saved['problog_replayed_qes']==372
    target_records={}; predictions={}; run_keys=set()
    for r in rows:
        method,seed=r['method'],r['seed']; assert method in METHODS and seed in SEEDS
        run_keys.add((method,seed)); k=(r['group'],r['subnetwork'],r['kind'],r['record_index'])
        target={'group':r['group'],'subnetwork':r['subnetwork'],'kind':r['kind'],'record_index':r['record_index'],'gold_target':r['gold_target']}
        if r['kind']=='qe': target.update(answer_status=r['answer_status'],gold_answer=r.get('gold_answer'))
        if k in target_records: assert target_records[k]==target,('gold target mismatch',k)
        else: target_records[k]=target
        pk=(method,seed,k); assert pk not in predictions; predictions[pk]=r
    assert run_keys=={(m,s) for m in METHODS for s in SEEDS}
    assert len(target_records)==187 and sum(r['kind']=='qe' for r in target_records.values())==62
    saved_seed={(r['method'],r['seed']):r for r in saved['per_seed']}
    replayed=[]; solver_call_count=0; oracle_all=[]
    by_sub=defaultdict(list)
    for r in target_records.values(): by_sub[(r['group'],r['subnetwork'])].append(r)
    for method,seed in sorted(run_keys):
        answer_rows=[]
        for (group,subnet),items in sorted(by_sub.items()):
            premises=sorted((x for x in items if x['kind']=='premise'),key=lambda x:x['record_index'])
            qes=sorted((x for x in items if x['kind']=='qe'),key=lambda x:x['record_index'])
            gold_p='\n'.join(x['gold_target'] for x in premises)
            pred_p='\n'.join(predictions[(method,seed,(group,subnet,'premise',x['record_index']))]['predicted_target'] for x in premises)
            for q in qes:
                key=(group,subnet,'qe',q['record_index'])
                qpred=predictions[(method,seed,key)]['predicted_target']
                got=solve(pred_p+'\n'+qpred); oracle=solve(gold_p+'\n'+q['gold_target']); solver_call_count+=2
                if q['answer_status']=='numeric':
                    expected=float(q['gold_answer']); correct=got['status']=='numeric' and abs(got['probability']-expected)<=1e-4
                    oracle_correct=oracle['status']=='numeric' and abs(oracle['probability']-expected)<=1e-4
                else:
                    expected=None; correct=got['status']=='inconsistent_evidence'; oracle_correct=oracle['status']=='inconsistent_evidence'
                oracle_all.append(oracle_correct)
                answer_rows.append({'group':group,'subnetwork':subnet,'record_index':q['record_index'],'answer_status':q['answer_status'],'predicted_solver':got,'gold_solver':oracle,'predicted_correct':correct,'gold_program_correct':oracle_correct,'gold_answer':expected})
        gold= saved_seed[(method,seed)]; registered={(x['group'],x['subnetwork'],x['record_index']):x for x in gold['query_results']}
        assert len(registered)==len(answer_rows)==62
        for x in answer_rows:
            k=(x['group'],x['subnetwork'],x['record_index']); y=registered[k]
            for field in ('answer_status','predicted_correct','gold_program_correct','gold_answer'):
                assert x[field]==y[field],(method,seed,k,field,x[field],y[field])
            for field in ('predicted_solver','gold_solver'):
                assert x[field]['status']==y[field]['status'],(method,seed,k,field,x[field],y[field])
                assert close(x[field]['probability'],y[field]['probability']),(method,seed,k,field,x[field],y[field])
        numeric=[x for x in answer_rows if x['answer_status']=='numeric']
        predicted_numeric=[x for x in numeric if x['predicted_solver']['status']=='numeric']
        errors=[x['predicted_solver']['probability']-x['gold_answer'] for x in predicted_numeric]
        preds=[r for r in rows if r['method']==method and r['seed']==seed]
        out={'method':method,'seed':seed,'answerable_qe':len(numeric),'numeric_accuracy':sum(x['predicted_correct'] for x in numeric)/len(numeric),'solver_valid_count':len(predicted_numeric),'solver_valid_rate':len(predicted_numeric)/len(numeric),'solver_status_counts':dict(Counter(x['predicted_solver']['status'] for x in answer_rows)),'undefined_qe':sum(x['answer_status']=='undefined_posterior' for x in answer_rows),'undefined_correct':sum(x['predicted_correct'] for x in answer_rows if x['answer_status']=='undefined_posterior'),'oracle_numeric_accuracy':sum(x['gold_program_correct'] for x in numeric)/len(numeric),'gold_undefined_exact':all(x['gold_program_correct'] for x in answer_rows if x['answer_status']=='undefined_posterior'),'premise_program_exact_match_rate':sum(x['program_exact_match'] for x in preds if x['kind']=='premise')/sum(x['kind']=='premise' for x in preds),'qe_program_exact_match_rate':sum(x['program_exact_match'] for x in preds if x['kind']=='qe')/sum(x['kind']=='qe' for x in preds),'all_program_exact_match_rate':sum(x['program_exact_match'] for x in preds)/len(preds),'rmse_numeric_valid':math.sqrt(sum(e*e for e in errors)/len(errors)) if errors else None}
        for field in ('answerable_qe','numeric_accuracy','solver_valid_count','solver_valid_rate','solver_status_counts','undefined_qe','undefined_correct','oracle_numeric_accuracy','gold_undefined_exact','premise_program_exact_match_rate','qe_program_exact_match_rate','all_program_exact_match_rate','rmse_numeric_valid'):
            assert out[field]==gold[field],(method,seed,field,out[field],gold[field])
        replayed.append(out)
    report={'status':'PASS_SAVED_TARGET_PROBLOG_REPLAY_MATCH','scope':'replay of archived development targets/predictions; not training, not original source-data regeneration, not confirmation','python':sys.version.split()[0],'prediction_sha256':sha(args.predictions),'saved_verification_sha256':sha(args.saved_verification),'target_records':len(target_records),'prediction_rows':len(rows),'qes_per_seed':62,'seed_method_pairs':len(run_keys),'problog_solver_calls':solver_call_count,'confirmation_scored':False,'all_gold_oracle_exact':all(oracle_all),'per_seed':replayed}
    args.out.parent.mkdir(parents=True,exist_ok=True);args.out.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='per_seed'},indent=2,sort_keys=True))
if __name__=='__main__':main()
