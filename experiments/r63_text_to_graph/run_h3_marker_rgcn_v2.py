#!/usr/bin/env python3
"""Fresh R63 H3 confirmation: typed marker passing versus the adequate R-GCN."""
import argparse,hashlib,json,os,platform,random,resource,subprocess,sys,time
from collections import defaultdict
from pathlib import Path
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import numpy as np

REL=('contains','precedes','assigned_to','derived_from');RIX={r:i for i,r in enumerate(REL)}
SEEDS=(11,23,37);TRAIN_SHA='056f0981de9c74792155abf47020761015b8acf2e9109a97c41c697adfcbd777'
CONF_SHA='7d9916ac375aabc4683b8cdf529ed7c3442cec8450c43b6087d7075b4d0ae44f'

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read_jsonl(p):return [json.loads(x) for x in Path(p).read_text().splitlines() if x.strip()]
def make_model(torch,nn):
    class Tiny(nn.Module):
        def __init__(self):
            super().__init__();self.self1=nn.Parameter(torch.empty(2,16));self.rel1=nn.Parameter(torch.empty(4,2,16))
            self.self2=nn.Parameter(torch.empty(16,16));self.rel2=nn.Parameter(torch.empty(4,16,16))
            self.readout=nn.Linear(32,32);self.output=nn.Linear(32,1)
            for p in self.parameters():
                if p.ndim>1:nn.init.xavier_uniform_(p)
                else:nn.init.zeros_(p)
        def layer(self,adj,h,selfw,relw):
            z=h@selfw
            for r in range(4):z=z+torch.bmm(adj[:,r].transpose(1,2),h)@relw[r]
            return torch.relu(z)
        def forward(self,adj,markers,target,rule_query):
            h=self.layer(adj,markers,self.self1,self.rel1);h=self.layer(adj,h,self.self2,self.rel2)
            ix=torch.arange(h.shape[0],device=h.device)
            return self.output(torch.relu(self.readout(torch.cat((h[ix,target],rule_query),dim=1)))).squeeze(1)
    return Tiny()
def encode_queries(row):
    ix={e:i for i,e in enumerate(sorted(row['entities']))}
    a=np.zeros((4,14,14),np.float32)
    for f in row['facts']:a[RIX[f['relation']],ix[f['source']],ix[f['target']]]=1.
    out=[]
    for q in row['queries']:
        h=np.zeros((14,2),np.float32);h[ix[q['source']],0]=1.;h[ix[q['target']],1]=1.
        rq=np.zeros(16,np.float32);off=0
        for r in (row['rule']['body1'],row['rule']['body2'],row['rule']['head']):rq[off+RIX[r]]=1.;off+=4
        rq[off+RIX[q['predicate']]]=1.
        out.append((h,ix[q['target']],rq))
    return a,out
def training_data(rows):
    adj=[];mark=[];target=[];rq=[];labels=[];group=[]
    for i,row in enumerate(rows):
        a,qs=encode_queries(row)
        for j,q in enumerate(row['queries']):
            adj.append(a);mark.append(qs[j][0]);target.append(qs[j][1]);rq.append(qs[j][2])
            labels.append(q['answer']=='TRUE');group.append(i)
    import torch
    return (torch.from_numpy(np.asarray(adj,np.float32)),torch.from_numpy(np.asarray(mark,np.float32)),
        torch.tensor(target,dtype=torch.long),torch.from_numpy(np.asarray(rq,np.float32)),
        torch.tensor(labels,dtype=torch.float32),np.asarray(group,np.int64))
def heldout_rows(rows,seed=631022):
    cells=defaultdict(list)
    for i,r in enumerate(rows):cells[(r['schema_id'],r['path_orientation'])].append(i)
    rng=random.Random(seed);held=set()
    for key in sorted(cells):
        ids=sorted(cells[key]);rng.shuffle(ids);held.update(ids[:50])
    return held
def fit(model,data,indices,seed,torch):
    adj,mark,target,rq,y,_=data;ix=np.asarray(indices,np.int64);opt=torch.optim.Adam(model.parameters(),lr=.005,weight_decay=0.);lossfn=torch.nn.BCEWithLogitsLoss();rng=np.random.default_rng(seed)
    start=time.perf_counter();model.train()
    for _ in range(100):
        for begin in range(0,len(ix),256):
            batch=rng.permutation(ix)[begin:begin+256]
            bi=torch.as_tensor(batch,dtype=torch.long);opt.zero_grad(set_to_none=True)
            loss=lossfn(model(adj[bi],mark[bi],target[bi],rq[bi]),y[bi]);loss.backward();opt.step()
    return time.perf_counter()-start
def model_predict(model,data,indices,torch):
    adj,mark,target,rq,y,_=data;ix=torch.as_tensor(indices,dtype=torch.long);model.eval()
    with torch.no_grad():pred=(model(adj[ix],mark[ix],target[ix],rq[ix])>=0).cpu().numpy().astype(bool)
    return pred,y[ix].cpu().numpy().astype(bool)
def marker_answers(row):
    adj=defaultdict(set)
    for f in row['facts']:adj[(f['relation'],f['source'])].add(f['target'])
    b1,b2,head=row['rule']['body1'],row['rule']['body2'],row['rule']['head']
    reached={(head,s,t) for (r,s),mids in adj.items() if r==b1 for m in mids for t in adj.get((b2,m),())}
    return [(q['predicate'],q['source'],q['target']) in reached for q in row['queries']]
def cluster_accuracy(pred,gold,rows):
    out=[];offset=0
    for row in rows:
        n=len(row['queries']);out.append(float(np.mean(np.asarray(pred[offset:offset+n])==np.asarray(gold[offset:offset+n]))));offset+=n
    return out
def boot_diff(marker,neural):
    m=np.asarray(marker,float);n=np.asarray(neural,float);rng=np.random.default_rng(631025);v=[];k=m.shape[1]
    for _ in range(10000):
        ix=rng.integers(0,k,k);v.append(float(np.mean(m[:,ix])-np.mean(n[:,ix])))
    return {'mean_delta':float(np.mean(m)-np.mean(n)),'ci95_percentile':[float(np.quantile(v,.025)),float(np.quantile(v,.975))],'resamples':10000,'seed':631025}
def boot_speed(marker,neural):
    # Paired cluster bootstrap over row latencies after averaging repeated passes
    # within each worker; aggregate neural seeds equally at each cluster.
    m=np.asarray(marker,float);n=np.asarray(neural,float)
    if m.ndim!=2 or n.ndim!=3 or m.shape[1]!=n.shape[2]:raise ValueError('expected marker[passes,clusters], neural[seeds,passes,clusters]')
    ma=np.mean(m,axis=0);na=np.mean(np.mean(n,axis=1),axis=0);rng=np.random.default_rng(631024);v=[]
    for _ in range(10000):
        ix=rng.integers(0,len(ma),len(ma));v.append(float(np.median(na[ix])/np.median(ma[ix])))
    return {'ratio':float(np.median(na)/np.median(ma)),'ci95_percentile':[float(np.quantile(v,.025)),float(np.quantile(v,.975))],'resamples':10000,'seed':631024,'unit':'paired_cluster','aggregation':'mean_repeats_then_equal_weight_seed_mean'}

def worker(argv):
    p=argparse.ArgumentParser();p.add_argument('--serve-worker',action='store_true');p.add_argument('--method',choices=['M','N'],required=True);p.add_argument('--seed',required=True);p.add_argument('--pass-index',type=int,required=True);p.add_argument('--confirmation',required=True);p.add_argument('--model',default='');a=p.parse_args(argv)
    model=None;load_s=0.
    if a.method=='N':
        import torch
        torch.set_num_threads(1);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True)
        model=make_model(torch,torch.nn);t=time.perf_counter();model.load_state_dict(torch.load(a.model,map_location='cpu',weights_only=True));model.eval();load_s=time.perf_counter()-t
    lines=Path(a.confirmation).read_bytes().splitlines();lat=[]
    for line in lines[:200]:
        t=time.perf_counter();row=json.loads(line)
        if a.method=='M':answers=marker_answers(row)
        else:
            import torch
            a_np,qs=encode_queries(row);adj=torch.from_numpy(np.repeat(a_np[None,:,:,:],2,axis=0))
            mark=torch.from_numpy(np.stack([x[0] for x in qs]));target=torch.tensor([x[1] for x in qs],dtype=torch.long)
            rq=torch.from_numpy(np.stack([x[2] for x in qs]))
            with torch.no_grad():answers=(model(adj,mark,target,rq)>=0).numpy().astype(bool).tolist()
        _=len(answers);lat.append(time.perf_counter()-t)
    print(json.dumps({'method':a.method,'seed':a.seed,'pass_index':a.pass_index,'latencies_seconds':lat,'model_load_seconds':load_s,'peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss},sort_keys=True))

def main(argv=None):
    if argv is None:argv=sys.argv[1:]
    if '--serve-worker' in argv:return worker(argv)
    p=argparse.ArgumentParser();p.add_argument('--train',required=True);p.add_argument('--confirmation',required=True);p.add_argument('--output-dir',required=True);a=p.parse_args(argv)
    out=Path(a.output_dir);out.mkdir(parents=True,exist_ok=True)
    for name in ('predictions.jsonl','metrics.json','run_metadata.json','runtime_samples.json'):
        if (out/name).exists():raise FileExistsError(out/name)
    train_path=Path(a.train)
    if sha(train_path)!=TRAIN_SHA:raise RuntimeError('registered train hash mismatch')
    import torch
    torch.set_num_threads(1);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True)
    rows=read_jsonl(train_path)
    if len(rows)!=12000:raise RuntimeError('train row count mismatch')
    data=training_data(rows);held=heldout_rows(rows)
    fitix=np.asarray([i for i,g in enumerate(data[5]) if int(g) not in held],np.int64)
    gateix=np.asarray([i for i,g in enumerate(data[5]) if int(g) in held],np.int64)
    gate_rows=[r for i,r in enumerate(rows) if i in held]
    modeldir=out/'models';modeldir.mkdir(parents=True,exist_ok=True);gate_models={};gate={}
    gate_fit_times={};gate_artifacts=[]
    for seed in SEEDS:
        random.seed(seed);np.random.seed(seed);torch.manual_seed(seed)
        m=make_model(torch,torch.nn);gate_fit_times[str(seed)]=fit(m,data,fitix,seed,torch)
        pred,gold=model_predict(m,data,gateix,torch);acc=cluster_accuracy(pred,gold,gate_rows)
        gate[str(seed)]={'query_accuracy':float(np.mean(pred==gold)),'cluster_accuracy_mean':float(np.mean(acc)),'cluster_accuracy_min':float(np.min(acc))}
        path=modeldir/f'gate_seed{seed}.pt';torch.save(m.state_dict(),path);gate_models[seed]=m
        gate_artifacts.append({'path':str(path.relative_to(out)),'bytes':path.stat().st_size,'sha256':sha(path)})
    gmean=float(np.mean([gate[str(s)]['query_accuracy'] for s in SEEDS]));gmin=float(min(gate[str(s)]['query_accuracy'] for s in SEEDS))
    adequate=gmean>=.95 and gmin>=.90
    if not adequate:
        (out/'predictions.jsonl').write_text('');(out/'runtime_samples.json').write_text('[]\n')
        metrics={'status':'NOT_RUN_INADEQUATE_RGCN','adequacy_gate':{'pass':False,'mean':gmean,'min_seed':gmin,'per_seed':gate},'confirmation_accessed':False}
        (out/'metrics.json').write_text(json.dumps(metrics,indent=2,sort_keys=True)+'\n')
        meta={'train_sha256':TRAIN_SHA,'confirmation_accessed':False,'runner_sha256':sha(Path(__file__)),'torch':torch.__version__,'numpy':np.__version__,'gate_fit_seconds':gate_fit_times,'gate_artifacts':gate_artifacts,'peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
        (out/'run_metadata.json').write_text(json.dumps(meta,indent=2,sort_keys=True)+'\n')
        print(json.dumps({'status':metrics['status'],'gate':metrics['adequacy_gate']}));return
    # The confirmation file is first opened only after all three train-only gates pass.
    conf_path=Path(a.confirmation)
    if sha(conf_path)!=CONF_SHA:raise RuntimeError('registered confirmation hash mismatch')
    conf=read_jsonl(conf_path)
    if len(conf)!=4800:raise RuntimeError('confirmation row count mismatch')
    Xc=training_data(conf)
    final_models={};final_fit={};artifacts=list(gate_artifacts)
    for seed in SEEDS:
        random.seed(seed);np.random.seed(seed);torch.manual_seed(seed)
        m=make_model(torch,torch.nn);final_fit[str(seed)]=fit(m,data,np.arange(len(data[4])),seed,torch)
        path=modeldir/f'rgcn_seed{seed}.pt';torch.save(m.state_dict(),path);final_models[seed]=m
        artifacts.append({'path':str(path.relative_to(out)),'bytes':path.stat().st_size,'sha256':sha(path)})
    M=[];N={s:[] for s in SEEDS};records=[]
    for i,row in enumerate(conf):
        gold=[q['answer']=='TRUE' for q in row['queries']];mp=marker_answers(row);M.extend(mp)
        a_np,qs=encode_queries(row);adj=torch.from_numpy(np.repeat(a_np[None,:,:,:],2,axis=0))
        mark=torch.from_numpy(np.stack([x[0] for x in qs]));target=torch.tensor([x[1] for x in qs],dtype=torch.long);rq=torch.from_numpy(np.stack([x[2] for x in qs]))
        rec={'cluster_id':row['cluster_id'],'gold_answers':gold,'systems':{'M':{'answers':mp},'N':{}}}
        for seed,m in final_models.items():
            m.eval()
            with torch.no_grad():ans=(m(adj,mark,target,rq)>=0).numpy().astype(bool).tolist()
            N[seed].extend(ans);rec['systems']['N'][str(seed)]={'answers':ans}
        records.append(rec)
    with (out/'predictions.jsonl').open('x') as f:
        for r in records:f.write(json.dumps(r,sort_keys=True)+'\n')
    timing_order=[]
    for pass_ix in range(7):
        methods=[('M','gold')]+[('N',str(s)) for s in SEEDS];random.Random(631023+pass_ix).shuffle(methods)
        timing_order.extend((pass_ix,m,s) for m,s in methods)
    samples=[]
    try:
        for pass_ix,method,seed in timing_order:
            model=str(modeldir/f'rgcn_seed{seed}.pt') if method=='N' else ''
            cmd=[sys.executable,str(Path(__file__).resolve()),'--serve-worker','--method',method,'--seed',seed,'--pass-index',str(pass_ix),'--confirmation',str(conf_path),'--model',model]
            result=subprocess.run(cmd,check=True,capture_output=True,text=True);samples.append(json.loads(result.stdout))
    except Exception as e:
        (out/'runtime_samples.json').write_text(json.dumps(samples,indent=2,sort_keys=True)+'\n')
        timing_error=repr(e)
    else:timing_error=None
    (out/'runtime_samples.json').write_text(json.dumps(samples,indent=2,sort_keys=True)+'\n')
    correctness={};Mcluster=cluster_accuracy(M,[q['answer']=='TRUE' for r in conf for q in r['queries']],conf)
    correctness['M']={'accuracy':float(np.mean(np.asarray(M)==np.asarray([q['answer']=='TRUE' for r in conf for q in r['queries']]))),'cluster_accuracy':Mcluster}
    for seed in SEEDS:
        gold=[q['answer']=='TRUE' for r in conf for q in r['queries']]
        correctness[f'N:{seed}']={'accuracy':float(np.mean(np.asarray(N[seed])==np.asarray(gold))),'cluster_accuracy':cluster_accuracy(N[seed],gold,conf)}
    nmat=np.asarray([correctness[f'N:{s}']['cluster_accuracy'] for s in SEEDS])
    diff=boot_diff([Mcluster],nmat)
    runtime={};by=defaultdict(list)
    for x in samples:
        by[(x['method'],x['seed'])].append(np.asarray(x['latencies_seconds'],float))
        runtime.setdefault(f"{x['method']}:{x['seed']}",[]).append({'pass_index':x['pass_index'],'p50_ms':float(np.percentile(x['latencies_seconds'],50)*1000),'p95_ms':float(np.percentile(x['latencies_seconds'],95)*1000),'throughput_clusters_per_second':float(200/sum(x['latencies_seconds'])),'peak_rss_kib':x['peak_rss_kib'],'model_load_seconds':x['model_load_seconds']})
    speed=None;decision='UNCERTAIN';m_rss=max([x['peak_rss_kib'] for x in samples if x['method']=='M'],default=None);n_rss=max([x['peak_rss_kib'] for x in samples if x['method']=='N'],default=None)
    if not timing_error and len(samples)==28:
        mc=np.stack(by[('M','gold')]);nc=np.stack([np.stack(by[('N',str(s))]) for s in SEEDS]);speed=boot_speed(mc,nc)
        af=diff['ci95_percentile'][0]>-.01;ax=diff['ci95_percentile'][1]<=-.01;sf=speed['ci95_percentile'][0]>2.;sx=speed['ci95_percentile'][1]<2.
        if correctness['M']['accuracy']<1.:decision='FAIL'
        elif af and sf and m_rss<=n_rss:decision='PASS'
        elif ax or sx or m_rss>n_rss:decision='FAIL'
    metrics={'status':'SCORED_NEEDS_INDEPENDENT_REPLAY','confirmation_accessed':True,'adequacy_gate':{'pass':True,'mean':gmean,'min_seed':gmin,'per_seed':gate},
        'per_system':correctness,'paired_accuracy_delta_M_minus_N':diff,'speed_ratio_N_over_M':speed,'runtime':runtime,
        'timing_error':timing_error,'runtime_resources':{'marker_peak_rss_kib':m_rss,'rgcn_peak_rss_kib':n_rss,'marker_learned_model_bytes':0,'rgcn_model_bytes':sum(x['bytes'] for x in artifacts if '/rgcn_' in x['path']),'energy':'NOT_MEASURED'},
        'offline_seconds':{'gate_fit':gate_fit_times,'final_fit':final_fit},'artifacts':artifacts,
        'decisions':{'H3':decision},'evaluation':{'confirmation_clusters':len(conf),'queries':9600,'seeds':list(SEEDS),'timing_clusters':200,'timing_passes':7,'threads':1}}
    (out/'metrics.json').write_text(json.dumps(metrics,indent=2,sort_keys=True)+'\n')
    meta={'train_sha256':TRAIN_SHA,'confirmation_sha256':CONF_SHA,'confirmation_accessed':True,'runner_sha256':sha(Path(__file__)),'python':sys.version,'platform':platform.platform(),'torch':torch.__version__,'numpy':np.__version__,'cpu_count':os.cpu_count(),'cpu_model':platform.processor() or 'NOT_AVAILABLE','peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'clock_governor':'NOT_AVAILABLE','energy':'NOT_MEASURED'}
    (out/'run_metadata.json').write_text(json.dumps(meta,indent=2,sort_keys=True)+'\n')
    print(json.dumps({'status':metrics['status'],'H3':decision,'gate':metrics['adequacy_gate'],'accuracy':{k:v['accuracy'] for k,v in correctness.items()},'speed_ratio':speed,'timing_error':timing_error},sort_keys=True))
if __name__=='__main__':main()
