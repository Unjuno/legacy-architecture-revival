#!/usr/bin/env python3
"""Independent correctness, analysis, and checksum audit for Task 19 H3."""
from __future__ import annotations
import argparse,hashlib,json,random,sys,tarfile
from collections import deque
from pathlib import Path
import torch
from torch import nn
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from experiments.babi_task19.feasibility import ARCHIVE,EXPECTED_ARCHIVE_SHA256,parse_split,read_member

TEST_MEMBER='tasks_1-20_v1-2/en-valid-10k/qa19_test.txt'; CHECKPOINT_SHA='ca0e7cca6172c612b86fd6c0b2df0f7750391c8bd8dd85875cb84522d709d9aa'; LABELS_SHA='a42a754dbb0fd3dc23ab8b3bf5fcd7beebcdf62ff9d805d64228c2fa7d1c593d'; D=('north','south','east','west'); OPP={'north':'south','south':'north','east':'west','west':'east'}
def digest(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def local_graph(facts):
    g={}
    for s,d,o in facts:
        g.setdefault(o,[]).append((d,s)); g.setdefault(s,[]).append((OPP[d],o))
    for k in g: g[k].sort()
    return g

def local_bfs(g,s,t):
    q=deque([s]); prev={s:None}
    while q:
        n=q.popleft()
        if n==t:
            p=[]
            while prev[n] is not None:
                before,d=prev[n]; p.append(d); n=before
            return list(reversed(p))
        for d,v in g.get(n,[]):
            if v not in prev: prev[v]=(n,d); q.append(v)
    return []

def local_marker(g,s,t,cap=10000):
    todo=[(s,(),frozenset((s,)))]; answers=[]; n=0
    while todo and n<cap:
        node,path,seen=todo.pop(0); n+=1
        if node==t: answers.append(path); continue
        for d,v in g.get(node,[]):
            if v not in seen: todo.append((v,path+(d,),seen|{v}))
    if not answers: return []
    return list(min(answers,key=lambda p:(len(p),p)))

class AuditRGCN(nn.Module):
    def __init__(self,nc,width=128):
        super().__init__(); self.root1=nn.Linear(2,width); self.rel1=nn.ModuleList(nn.Linear(2,width,bias=False) for _ in D); self.root2=nn.Linear(width,width); self.rel2=nn.ModuleList(nn.Linear(width,width,bias=False) for _ in D); self.classifier=nn.Linear(width,nc)
    def layer(self,x,a,root,rels):
        z=root(x)
        for j,f in enumerate(rels): z=z+f(torch.bmm(a[:,j],x))
        return torch.relu(z)
    def forward(self,x,a,t):
        h=self.layer(x,a,self.root1,self.rel1); h=self.layer(h,a,self.root2,self.rel2); return self.classifier(h[torch.arange(len(h)),t])

def tensor_input(ex):
    names=sorted({v for s,_,o in ex['facts'] for v in (s,o)}|{ex['source'],ex['target']}); ix={v:i for i,v in enumerate(names)}
    x=torch.zeros((1,6,2)); x[0,ix[ex['source']],0]=1; x[0,ix[ex['target']],1]=1; a=torch.zeros((1,4,6,6)); g=local_graph(ex['facts'])
    for s,edges in g.items():
        for d,t in edges: a[0,D.index(d),ix[t],ix[s]]=1
    return x,a,ix[ex['target']]

def ci(exs,vals,seed,reps=10000):
    grp={}
    for e,v in zip(exs,vals): grp.setdefault(int(e['story_id']),[]).append(v)
    ids=sorted(grp); rng=random.Random(seed); draws=[]
    for _ in range(reps):
        chosen=[rng.choice(ids) for _ in ids]; xs=[v for k in chosen for v in grp[k]]; draws.append(sum(xs)/len(xs))
    draws.sort(); return [draws[249],draws[9749]]

def expected_analysis(exs,workers):
    rows={m:workers[m]['rows'] for m in ('marker','bfs','rgcn')}
    acc={m:sum(r['prediction']==r['gold'] for r in rows[m])/len(exs) for m in ('marker','bfs','rgcn')}; acc['O']=1.0
    delta=[int(a['prediction']==a['gold'])-int(b['prediction']==b['gold']) for a,b in zip(rows['marker'],rows['rgcn'])]
    acc_ci=ci(exs,delta,20261209)
    times={m:[sum(r['seconds_per_pass'])/7 for r in rows[m]] for m in ('marker','bfs','rgcn')}
    group={}
    for i,e in enumerate(exs): group.setdefault(int(e['story_id']),[]).append(i)
    ids=sorted(group); rng=random.Random(20261210); draws=[]
    for _ in range(10000):
        chosen=[rng.choice(ids) for _ in ids]; ix=[i for k in chosen for i in group[k]]; draws.append(sum(times['rgcn'][i] for i in ix)/sum(times['marker'][i] for i in ix))
    draws.sort(); speed_ci=[draws[249],draws[9749]]; speed=sum(times['rgcn'])/sum(times['marker'])
    m_env=workers['marker']['env']; q_env=workers['rgcn']['env']
    quality=acc['marker']>=.95 and acc['rgcn']>=.95 and acc_ci[0]>-.01
    size=m_env['serialized_learned_parameter_bytes']<=q_env['serialized_learned_parameter_bytes']; memory=m_env['peak_rss_kib']<=q_env['peak_rss_kib']
    passed=quality and speed_ci[0]>=2.0 and size and memory
    if passed: status='H3_PASS_NARROW_SYNTHETIC_TASK'
    elif acc_ci[1]<-.01 or acc['marker']<.95 or acc['rgcn']<.95 or speed_ci[1]<2.0 or not size or not memory: status='H3_FAIL_NARROW_SCREEN'
    else: status='H3_UNCERTAIN'
    return {'status':status,'primary_method':'marker','accuracy':acc,'marker_minus_rgcn_accuracy_95ci':acc_ci,'rgcn_over_marker_complete_path_speedup':speed,'speedup_story_cluster_95ci':speed_ci,'marker_model_bytes':m_env['serialized_learned_parameter_bytes'],'rgcn_checkpoint_bytes':q_env['serialized_learned_parameter_bytes'],'marker_peak_rss_kib':m_env['peak_rss_kib'],'rgcn_peak_rss_kib':q_env['peak_rss_kib'],'quality_gate':quality,'speed_gate':speed_ci[0]>=2.,'storage_gate':size,'memory_gate':memory,'criteria':{'minimum_each_accuracy':.95,'accuracy_noninferiority_margin':-.01,'minimum_speedup_lower_ci':2.0,'bootstrap_reps':10000,'quality_seed':20261209,'speed_seed':20261210},'method_throughput_qps':{m:len(exs)/sum(times[m]) for m in times},'method_mean_complete_path_ms_per_question':{m:1000*sum(times[m])/len(exs) for m in times},'test_questions':len(exs),'test_stories':len(ids),'h1_h2_historical_causation':'NOT_TESTED'}

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--archive',type=Path,required=True); ap.add_argument('--run',type=Path,required=True); a=ap.parse_args(); root=a.run; errors=[]
    if digest(a.archive)!=EXPECTED_ARCHIVE_SHA256: errors.append('source archive checksum mismatch')
    checkpoint=root.parent/'babi_task19_rgcn_adequacy_20261204_r3/rgcn_seed11.pt'
    labels_path=root.parent/'babi_task19_rgcn_adequacy_20261204_r3/labels.json'
    if digest(checkpoint)!=CHECKPOINT_SHA: errors.append('selected checkpoint digest mismatch')
    if digest(labels_path)!=LABELS_SHA: errors.append('selected label map digest mismatch')
    with tarfile.open(a.archive,'r:gz') as tf: raw=read_member(tf,TEST_MEMBER)
    exs,meta=parse_split(raw,'test'); test_sha=hashlib.sha256(raw).hexdigest()
    worker={}; model_env=None
    for method in ('marker','bfs','rgcn'):
        d=root/'workers'/method; env=json.loads((d/'environment.json').read_text()); rows=[json.loads(z) for z in (d/'predictions_and_times.jsonl').read_text().splitlines()]
        if len(rows)!=len(exs) or env['test_member_sha256']!=test_sha: errors.append(f'{method}: test input identity/coverage mismatch')
        if env.get('test_member')!=TEST_MEMBER: errors.append(f'{method}: test member path mismatch')
        if len(rows)!=len(exs): continue
        if method=='rgcn':
            labels=json.loads(labels_path.read_text()); model=AuditRGCN(len(labels)); model.load_state_dict(torch.load(checkpoint,map_location='cpu',weights_only=True)); model.eval()
        for i,(e,r) in enumerate(zip(exs,rows)):
            if int(r['index'])!=i or int(r['story_id'])!=int(e['story_id']) or r['gold']!=e['gold']: errors.append(f'{method}: example/gold mismatch {i}')
            if len(r['seconds_per_pass'])!=7 or any(not isinstance(v,(int,float)) or v<=0 for v in r['seconds_per_pass']): errors.append(f'{method}: invalid repeated timing {i}')
            if len(r.get('components_per_pass',[]))!=7: errors.append(f'{method}: missing component timings {i}')
            else:
                for j,parts in enumerate(r['components_per_pass']):
                    needed={'graph_or_adjacency_seconds','execution_seconds','output_decode_serialize_seconds'}
                    if set(parts)!=needed or any(not isinstance(v,(int,float)) or v<0 for v in parts.values()): errors.append(f'{method}: invalid component timing {i}/{j}')
                    elif abs(sum(parts.values()) + float(env['input_parser_amortized_seconds_per_question']) + float(env['graph_build_amortized_seconds_per_question']) - float(r['seconds_per_pass'][j])) > 1e-9: errors.append(f'{method}: complete-path decomposition mismatch {i}/{j}')
            if method=='bfs': pred=local_bfs(local_graph(e['facts']),e['source'],e['target'])
            elif method=='marker': pred=local_marker(local_graph(e['facts']),e['source'],e['target'])
            else:
                x,adj,target=tensor_input(e)
                with torch.no_grad(): idx=int(model(x,adj,torch.tensor([target])).argmax(-1))
                pred=labels[idx].split(',')
            if pred!=r['prediction'] or bool(pred==e['gold'])!=r['correct']: errors.append(f'{method}: independent prediction mismatch {i}')
        accuracy=sum(r['correct'] for r in rows)/len(rows)
        if accuracy!=env['accuracy']: errors.append(f'{method}: worker accuracy mismatch')
        # Parser timings are wall-clock observations from a different process
        # than this verifier and must not be compared for exact equality.
        # Audit the deterministic cost accounting; prediction reparse below
        # independently checks the parser's semantic output against each row.
        parse_s=float(env['input_parse_seconds_excluding_gold'])
        amortized=float(env['input_parser_amortized_seconds_per_question'])
        if parse_s<0 or abs(amortized-parse_s/len(exs))>1e-12: errors.append(f'{method}: parser-time accounting mismatch')
        calculated_hash=hashlib.sha256(('\n'.join(json.dumps(r['prediction'],separators=(',',':')) for r in rows)).encode()).hexdigest()
        if calculated_hash!=env['test_predictions_sha256']: errors.append(f'{method}: prediction digest mismatch')
        worker[method]={'env':env,'rows':rows}
    saved=json.loads((root/'analysis.json').read_text()); computed=expected_analysis(exs,worker)
    for k,v in computed.items():
        if saved.get(k)!=v and not (isinstance(v,float) and abs(saved.get(k,0)-v)<1e-12): errors.append(f'analysis mismatch: {k}')
    # Independently rederive all route timing component means from the saved raw rows.
    for method in ('marker','bfs','rgcn'):
        env=worker[method]['env']; rows=worker[method]['rows']
        for key in ('graph_or_adjacency_seconds','execution_seconds','output_decode_serialize_seconds'):
            observed=sum(parts[key] for row in rows for parts in row['components_per_pass'])/(7*len(rows))
            if abs(observed-float(env['mean_route_component_seconds_per_question'][key]))>1e-12: errors.append(f'{method}: component aggregate mismatch {key}')
    manifest=json.loads((root/'run_manifest.json').read_text())
    if manifest.get('test_member_previously_unopened') is not True or manifest.get('checkpoint_sha256')!=CHECKPOINT_SHA: errors.append('manifest preregistration guard mismatch')
    sums={line.split('  ',1)[1]:line.split('  ',1)[0] for line in (root/'SHA256SUMS').read_text().splitlines()}
    for name,h in sums.items():
        p=root/name
        if not p.is_file() or digest(p)!=h: errors.append(f'archive digest mismatch {name}')
    out={'audit':'PASS' if not errors else 'FAIL','errors':errors,'test_member':TEST_MEMBER,'test_member_sha256':test_sha,'questions':len(exs),'stories':len({e['story_id'] for e in exs}),'test_member_opened_by_verifier':True,'independent_analysis':computed}
    print(json.dumps(out,indent=2)); raise SystemExit(bool(errors))

if __name__=='__main__': main()
