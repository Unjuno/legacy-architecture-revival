"""R109 one-shot DFA reconstruction from membership observations (CPU pilot)."""
from __future__ import annotations
import argparse, itertools, json, random, time
from pathlib import Path
import torch
from torch import nn

N=3; ALPHABET=('a','b'); WORDS=tuple(''.join(x) for k in range(6) for x in itertools.product(ALPHABET, repeat=k))

def canonical(trans):
    seen=[0]; q=[0]
    for s in q:
        for c in range(2):
            d=trans[2*s+c]
            if d not in seen: seen.append(d); q.append(d)
    if len(seen)!=N:return None
    remap={s:i for i,s in enumerate(seen)}
    return tuple(remap[trans[2*s+c]] for s in seen for c in range(2))

def is_minimal(t,accept):
    marked={(i,j) for i in range(N) for j in range(i+1,N) if ((accept>>i)&1)!=((accept>>j)&1)}
    while True:
        add=set()
        for i in range(N):
            for j in range(i+1,N):
                if (i,j) not in marked and any(tuple(sorted((t[2*i+c],t[2*j+c]))) in marked for c in range(2)): add.add((i,j))
        if not add: break
        marked |= add
    return len(marked)==3

def catalog():
    out=[]
    for raw in itertools.product(range(N),repeat=N*2):
        t=canonical(raw)
        if t is None:continue
        for accept in range(1<<N):
            if is_minimal(t,accept): out.append((t,accept))
    return sorted(set(out))

def run_dfa(t,acc,w):
    s=0
    for ch in w:s=t[2*s+(ch=='b')]
    return (acc>>s)&1

def equivalent(x,y):
    # Independent product-automaton BFS over the complete binary alphabet.
    tx,ax=x; ty,ay=y; todo=[(0,0)]; seen={(0,0)}
    while todo:
        u,v=todo.pop(0)
        if ((ax>>u)&1)!=((ay>>v)&1):return False
        for c in range(2):
            p,q=tx[2*u+c],ty[2*v+c]
            if (p,q) not in seen:seen.add((p,q));todo.append((p,q))
    return True

def enc(obs):
    x=[0.0]*(2*len(WORDS))
    for i,y in obs.items(): x[i]=1.0; x[len(WORDS)+i]=float(y)
    return x

def target(d):
    t,a=d; z=[]
    for dst in t:
        z.extend([float(i==dst) for i in range(N)])
    z.extend([float(a>>i&1) for i in range(N)])
    return z

def decode(z):
    t=[]
    for i in range(0,18,3):t.append(max(range(3),key=lambda j:z[i+j]))
    a=sum((1<<i) for i in range(3) if z[18+i]>=.5)
    return tuple(t),a

def save_data(path, seed=20261226):
    cats=catalog(); rng=random.Random(seed); rng.shuffle(cats)
    splits={'train':cats[:720],'dev':cats[720:874],'test':cats[874:]}
    # deterministic one-task-per-structure; split is by canonical full target structure.
    payload={'seed':seed,'alphabet':ALPHABET,'words':WORDS,'observation_count':12,'splits':{}}
    for name,items in splits.items():
        rows=[]
        for k,d in enumerate(items):
            ids=sorted(rng.sample(range(len(WORDS)),12)); obs={i:run_dfa(*d,WORDS[i]) for i in ids}
            rows.append({'structure_id':f'{name}-{k:04d}','target':{'transitions':d[0],'accept_mask':d[1]},'observations':[[i,obs[i]] for i in ids]})
        payload['splits'][name]=rows
    Path(path).write_text(json.dumps(payload,separators=(',',':'))+'\n')

def candidate(rows, cats):
    obs={i:y for i,y in rows['observations']}
    valid=[d for d in cats if all(run_dfa(*d,WORDS[i])==y for i,y in obs.items())]
    if not valid:return None,0
    return valid[0],len(valid)

class Net(nn.Module):
    def __init__(self):
        super().__init__();self.net=nn.Sequential(nn.Linear(2*len(WORDS),256),nn.ReLU(),nn.Linear(256,256),nn.ReLU(),nn.Linear(256,21))
    def forward(self,x):return self.net(x)

def train_predict(data,seed,epochs=30):
    torch.manual_seed(seed);torch.set_num_threads(1); random.seed(seed)
    tr=data['splits']['train']; X=torch.tensor([enc({i:y for i,y in r['observations']}) for r in tr]); Y=torch.tensor([target((tuple(r['target']['transitions']),r['target']['accept_mask'])) for r in tr])
    model=Net();opt=torch.optim.AdamW(model.parameters(),lr=.001);loss=nn.BCEWithLogitsLoss()
    start=time.perf_counter()
    for _ in range(epochs):
        perm=torch.randperm(len(X))
        for ix in perm.split(64):
            opt.zero_grad();l=loss(model(X[ix]),Y[ix]);l.backward();opt.step()
    fit_s=time.perf_counter()-start
    test=data['splits']['test']; xx=torch.tensor([enc({i:y for i,y in r['observations']}) for r in test])
    start=time.perf_counter()
    with torch.no_grad(): pred=[decode(v.tolist()) for v in model(xx)]
    infer_s=time.perf_counter()-start
    return pred,fit_s,infer_s

def evaluate(data,epochs=30):
    cats=catalog(); out={'catalog_size':len(cats),'epochs':epochs,'seeds':{},'test_n':len(data['splits']['test'])}
    test=data['splits']['test']
    base=[]; enum_s=0.0
    for r in test:
        enum_start=time.perf_counter(); d,n=candidate(r,cats); enum_s += time.perf_counter()-enum_start
        gold=(tuple(r['target']['transitions']),r['target']['accept_mask'])
        base.append({'id':r['structure_id'],'candidate_count':n,'valid':d is not None,'equiv':d is not None and equivalent(d,gold),'exact':d==gold,'predicted':None if d is None else {'transitions':d[0],'accept_mask':d[1]}})
    out['enumeration']={'equivalent':sum(x['equiv'] for x in base),'exact':sum(x['exact'] for x in base),'valid':sum(x['valid'] for x in base),'candidate_count_median':sorted(x['candidate_count'] for x in base)[len(base)//2],'scan_wall_s':enum_s,'rows':base}
    for seed in (11,22,33):
        pred,fit_s,infer_s=train_predict(data,seed,epochs)
        v=e=eq=obsfit=0; rows=[]
        for r,p in zip(test,pred):
            gold=(tuple(r['target']['transitions']),r['target']['accept_mask']); ok=is_minimal(p[0],p[1]) and canonical(p[0])==p[0]
            v+=ok;e+=p==gold;eq+=equivalent(p,gold);obsfit+=all(run_dfa(*p,WORDS[i])==y for i,y in r['observations'])
            rows.append({'id':r['structure_id'],'valid':ok,'exact':p==gold,'equivalent':equivalent(p,gold),'obs_fit':all(run_dfa(*p,WORDS[i])==y for i,y in r['observations']),'predicted':{'transitions':p[0],'accept_mask':p[1]}})
        out['seeds'][str(seed)]={'valid':v,'exact':e,'equivalent':eq,'observed_fit':obsfit,'fit_wall_s':fit_s,'infer_wall_s':infer_s,'rows':rows}
    return out

def main():
    ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['build','run','verify']);ap.add_argument('--data',required=True);ap.add_argument('--out');ap.add_argument('--epochs',type=int,default=30);a=ap.parse_args()
    if a.mode=='build': save_data(a.data);return
    data=json.loads(Path(a.data).read_text())
    if a.mode=='verify':
        cats=catalog(); all_ids=[]
        for split,rows in data['splits'].items():
            for r in rows:
                g=(tuple(r['target']['transitions']),r['target']['accept_mask']); assert g in cats and is_minimal(*g)
                assert all(run_dfa(*g,WORDS[i])==y for i,y in r['observations'])
                all_ids.append((g,split))
        assert len({g for g,_ in all_ids})==len(all_ids)
        for x in cats[:30]:assert equivalent(x,x)
        print(json.dumps({'catalog':len(cats),'split_sizes':{k:len(v) for k,v in data['splits'].items()},'unique_targets':len(all_ids),'observation_checks':'PASS'},indent=2));return
    result=evaluate(data,a.epochs);Path(a.out).write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='seeds'},indent=2));print({s:{k:v for k,v in z.items() if k!='rows'} for s,z in result['seeds'].items()})
if __name__=='__main__':main()
