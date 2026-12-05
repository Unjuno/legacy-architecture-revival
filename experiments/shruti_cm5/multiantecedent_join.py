#!/usr/bin/env python3
"""Synthetic bank-combination vs indexed-join mechanism diagnostic."""
from __future__ import annotations
import argparse,hashlib,itertools,json,os,platform,random,resource,subprocess,time
from collections import defaultdict
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
SEEDS=(101,211,307,401,503)
MS=(2,3,4); KS=(1,2,3,4,5); STRATA=('sparse','dense')

def make(seed,m,k,stratum):
    rng=random.Random(seed*100003+m*101+k*7+(0 if stratum=='sparse' else 1)); tables=[]
    for i in range(m):
        rows=[]
        for j in range(k):
            if stratum=='sparse':
                if j==0:
                    left='root0' if i==0 else f'join{i}'
                    right='leaf0' if i==m-1 else f'join{i+1}'
                else:
                    left=f'decoyL:{i}:{j}';right=f'decoyR:{i}:{j}'
            else:
                left=f'root:{j}' if i==0 else f'join{i}'
                right=f'leaf:{j}' if i==m-1 else f'join{i+1}'
            rows.append({'bank_id':f'p{i}.b{j}','values':[left,right,f'tag:{i}:{j}']})
        rng.shuffle(rows);tables.append(rows)
    return {'seed':seed,'m':m,'k':k,'stratum':stratum,'tables':tables,'rule':{'antecedents':[f'P{i}' for i in range(m)],'join_variables':[f'x{i}' for i in range(m+1)],'private_variables':[f'z{i}' for i in range(m)],'consequent':['R','x0',f'x{m}']}}

def cartesian_match(t):
    tables=t['tables'];m=t['m'];matches=[];eq_checks=0
    for combo in itertools.product(*tables):
        ok=True
        for i in range(m-1):
            eq_checks+=1
            if combo[i]['values'][1]!=combo[i+1]['values'][0]:ok=False;break
        if ok:
            matches.append({'banks':[x['bank_id'] for x in combo],'conclusion':[combo[0]['values'][0],combo[-1]['values'][1]]})
    return matches,{'cartesian_tuples_visited':t['k']**m,'boundary_equality_checks':eq_checks}

def indexed_match(t):
    partials=[{'first':r['values'][0],'last':r['values'][1],'banks':[r['bank_id']]} for r in t['tables'][0]]
    probes=0;bucket_rows_visited=0;extensions=0
    for table in t['tables'][1:]:
        idx=defaultdict(list)
        for row in table:idx[row['values'][0]].append(row)
        next_partials=[]
        for partial in partials:
            probes+=1;matches=idx.get(partial['last'],[]);bucket_rows_visited+=len(matches)
            for row in matches:
                extensions+=1;next_partials.append({'first':partial['first'],'last':row['values'][1],'banks':partial['banks']+[row['bank_id']]})
        partials=next_partials
    matches=[{'banks':p['banks'],'conclusion':[p['first'],p['last']]} for p in partials]
    return matches,{'index_probes':probes,'matching_bucket_rows_visited':bucket_rows_visited,'partial_extensions':extensions,'antecedent_index_build_rows':sum(len(x) for x in t['tables'][1:])}

def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1<<20),b''):h.update(b)
    return h.hexdigest()

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--run',type=Path,required=True);ap.add_argument('commit');a=ap.parse_args()
    head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip();dirty=subprocess.check_output(['git','status','--porcelain'],cwd=ROOT,text=True).strip()
    if head!=a.commit or dirty:raise RuntimeError(f'clean frozen commit required: head={head} dirty={bool(dirty)}')
    if a.run.exists() and any(a.run.iterdir()):raise FileExistsError(a.run)
    a.run.mkdir(parents=True,exist_ok=True);start=time.perf_counter()
    theories=[make(s,m,k,z) for s in SEEDS for m in MS for k in KS for z in STRATA]
    (a.run/'theories.json').write_text(json.dumps(theories,separators=(',',':'))+'\n')
    rows=[]
    for t in theories:
        a_matches,a_counts=cartesian_match(t);i_matches,i_counts=indexed_match(t)
        rows.append({'seed':t['seed'],'m':t['m'],'k':t['k'],'stratum':t['stratum'],'cartesian_matches':a_matches,'indexed_matches':i_matches,'cartesian_counts':a_counts,'indexed_counts':i_counts,'match_count':len(a_matches),'unique_conclusions':len({tuple(x['conclusion']) for x in a_matches})})
    (a.run/'cell_results.jsonl').write_text(''.join(json.dumps(x,separators=(',',':'))+'\n' for x in rows))
    summary={'status':'EXECUTED_PENDING_INDEPENDENT_VERIFICATION','scope':'one synthetic forward multi-antecedent rule; bank matching operations only','h1_h2_h3':False,'seeds':list(SEEDS),'m_values':list(MS),'k_values':list(KS),'strata':list(STRATA),'cells':len(rows),'wall_seconds_descriptive':time.perf_counter()-start,'peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'environment':{'python':platform.python_version(),'platform':platform.platform(),'cpu_model':platform.processor(),'logical_cpus':os.cpu_count(),'backend':'single-process Python; no accelerator'}}
    (a.run/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    (a.run/'environment.json').write_text(json.dumps({'commit':head,'runner':'experiments/shruti_cm5/multiantecedent_join.py','primary_source':'Mani & Shastri 1992, UPenn MS-CIS-92 report record, Section 6'},indent=2)+'\n')
    manifest=[f'{sha(f)}  {f.name}' for f in sorted(a.run.iterdir()) if f.is_file() and f.name!='SHA256SUMS']
    (a.run/'SHA256SUMS').write_text('\n'.join(manifest)+'\n')
    print(json.dumps({'status':summary['status'],'cells':len(rows),'wall_s':summary['wall_seconds_descriptive'],'peak_rss_kib':summary['peak_rss_kib']},indent=2))
if __name__=='__main__':main()
