#!/usr/bin/env python3
"""CPU-only pilot. Fixed binary HDC classifier with different representations. No downloads."""
import os
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[k]='1'
import time,json,platform,csv,argparse
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split
import sklearn
from threadpoolctl import threadpool_limits
threadpool_limits(1); torch.set_num_threads(1); torch.set_num_interop_threads(1)
D=512; SEEDS=[11,22,33]; EPOCHS=40; STUDENT_EPOCHS=70
class Teacher(nn.Module):
    def __init__(self):
        super().__init__(); self.embed=nn.Linear(4,48); self.pos=nn.Parameter(torch.randn(1,16,48)*.02)
        self.layers=nn.Sequential(*[nn.TransformerEncoderLayer(48,4,96,dropout=0.,batch_first=True,norm_first=True) for _ in range(2)])
        self.norm=nn.LayerNorm(48); self.head=nn.Linear(48,10)
    def features(self,x):
        patches=x.reshape(-1,4,2,4,2).permute(0,1,3,2,4).reshape(-1,16,4)
        return self.norm(self.layers(self.embed(patches)+self.pos).mean(1))
    def forward(self,x): return self.head(self.features(x))
class Student(nn.Module):
    def __init__(self):
        super().__init__(); self.net=nn.Sequential(nn.Linear(64,48),nn.ReLU(),nn.Linear(48,48)); self.head=nn.Linear(48,10)
    def features(self,x):return self.net(x)
    def forward(self,x):return self.head(self.features(x))
def train(m,x,y,seed,epochs,target=None):
    opt=torch.optim.AdamW(m.parameters(),lr=.002,weight_decay=.0001); g=torch.Generator().manual_seed(seed); m.train()
    for epoch in range(epochs):
        for ids in torch.randperm(len(y),generator=g).split(64):
            z=m.features(x[ids]); logits=m.head(z); ce=F.cross_entropy(logits,y[ids]); loss=ce
            if target is not None:
                tz,tl=target; kl=F.kl_div(F.log_softmax(logits/2,dim=1),F.softmax(tl[ids]/2,dim=1),reduction='batchmean')*4
                loss=.3*ce+.4*kl+.3*F.mse_loss(F.normalize(z,dim=1),F.normalize(tz[ids],dim=1))*48
            opt.zero_grad();loss.backward();opt.step()
    return m.eval()
class BinaryHDC:
    """Random sign projection; majority-vote class prototypes; Hamming nearest prototype."""
    def __init__(self,z,y,seed):
        self.mean=z.mean(0).astype(np.float32);self.std=np.maximum(z.std(0),.01).astype(np.float32)
        self.proj=np.random.default_rng(seed).choice(np.array([-1,1],dtype=np.float32),size=(z.shape[1],D))
        b=self.encode(z); self.proto=np.packbits(np.stack([b[y==k].sum(0)*2>=len(b[y==k]) for k in range(10)]),axis=1)
        self.lut=np.unpackbits(np.arange(256,dtype=np.uint8)[:,None],axis=1).sum(1).astype(np.uint8)
    def encode(self,z):return ((z-self.mean)/self.std)@self.proj>=0
    def predict(self,z):
        b=np.packbits(self.encode(z),axis=1);return self.lut[np.bitwise_xor(b[:,None,:],self.proto[None,:,:])].sum(2,dtype=np.int32).argmin(1)
    def nbytes(self):return sum(a.nbytes for a in [self.mean,self.std,self.proj,self.proto,self.lut])
def nbytes(m):return sum(t.numel()*t.element_size() for t in m.state_dict().values())
def batch_features(m,x):
    with torch.inference_mode():return torch.cat([m.features(z) for z in x.split(128)]).numpy()
def mlp_numpy(m):
    w1,b1,w2,b2=[p.detach().numpy().copy() for p in m.net.parameters()];wh,bh=[p.detach().numpy().copy() for p in m.head.parameters()]
    def feat(x):return np.maximum(x@w1.T+b1,0)@w2.T+b2
    def pred(x):return (feat(x)@wh.T+bh).argmax(1)
    return feat,pred
def bench(fn,x,batch):
    bs=[x[i:i+batch] for i in range(0,min(len(x),batch*32),batch) if len(x[i:i+batch])==batch]
    for i in range(20):fn(bs[i%len(bs)])
    n=300 if batch==1 else 30;samples=[]
    for j in range(7):
        start=time.perf_counter_ns()
        for i in range(n):fn(bs[i%len(bs)])
        samples.append((time.perf_counter_ns()-start)/n/1000)
    return [float(np.median(samples)),float(min(samples)),float(max(samples))]
def evaluate(seed,xtr,ytr,xte,yte):
    torch.manual_seed(seed);t0=time.perf_counter();teacher=train(Teacher(),xtr,ytr,seed,EPOCHS)
    with torch.inference_mode():tz=torch.from_numpy(batch_features(teacher,xtr));tl=teacher.head(tz)
    torch.manual_seed(seed+1000);plain=train(Student(),xtr,ytr,seed,STUDENT_EPOCHS)
    torch.manual_seed(seed+1000);distilled=train(Student(),xtr,ytr,seed,STUDENT_EPOCHS,(tz,tl))
    pf,pp=mlp_numpy(plain);df,dp=mlp_numpy(distilled);tr=xtr.numpy();y=ytr.numpy();te=xte.numpy();truth=yte.numpy()
    with torch.inference_mode():assert np.allclose(df(te),distilled.features(xte).numpy(),rtol=1e-4,atol=1e-5)
    def teacher_pred(x):
        with torch.inference_mode():return teacher(torch.from_numpy(x)).argmax(1).numpy()
    def teacher_feat(x):
        with torch.inference_mode():return teacher.features(torch.from_numpy(x)).numpy()
    heads={name:BinaryHDC(z,y,seed+2) for name,z in [('raw',tr),('teacher',tz.numpy()),('plain',pf(tr)),('distilled',df(tr))]}
    models={'A_raw_HDC':(heads['raw'].predict,heads['raw'].nbytes()),'B_teacher_HDC':(lambda x:heads['teacher'].predict(teacher_feat(x)),nbytes(teacher)-nbytes(teacher.head)+heads['teacher'].nbytes()),'C_distilled_HDC':(lambda x:heads['distilled'].predict(df(x)),nbytes(distilled.net)+heads['distilled'].nbytes()),'D_attention_teacher':(teacher_pred,nbytes(teacher)),'E_plain_MLP_HDC':(lambda x:heads['plain'].predict(pf(x)),nbytes(plain.net)+heads['plain'].nbytes()),'F_plain_MLP':(pp,nbytes(plain)),'G_distilled_MLP':(dp,nbytes(distilled))}
    noisy=np.clip(te+np.random.default_rng(123).normal(0,.15,te.shape).astype(np.float32),0,1)
    shifted=np.zeros_like(te.reshape(-1,8,8));shifted[:,:,1:]=te.reshape(-1,8,8)[:,:,:-1];shifted=shifted.reshape(-1,64)
    results=[];predictions={};teacher_labels=np.concatenate([teacher_pred(b) for b in np.array_split(te,8)])
    for name,(fn,nb) in models.items():
        pred,npred,spred=[np.concatenate([fn(b) for b in np.array_split(v,8)]) for v in [te,noisy,shifted]]
        one,lo,hi=bench(fn,te,1);many,ml,mh=bench(fn,te,128)
        results.append(dict(seed=seed,model=name,correct=int((pred==truth).sum()),n=len(truth),acc=float((pred==truth).mean()),noisy_acc=float((npred==truth).mean()),shift_acc=float((spred==truth).mean()),teacher_agreement=float((pred==teacher_labels).mean()),bytes=nb,b1_us=one,b1_min_us=lo,b1_max_us=hi,b128_us=many,b128_min_us=ml,b128_max_us=mh));predictions[name]=pred.tolist()
    print('seed',seed,'elapsed',round(time.perf_counter()-t0,1),[(r['model'],round(r['acc']*100,2),round(r['b1_us'],1)) for r in results],flush=True)
    return results,predictions
def main():
    p=argparse.ArgumentParser();p.add_argument('--out',default='/mnt/data');p.add_argument('--seeds',nargs='+',type=int,default=SEEDS);args=p.parse_args()
    X,Y=load_digits(return_X_y=True);X=X.astype(np.float32)/16;Y=Y.astype(np.int64)
    tr,te=train_test_split(np.arange(len(Y)),test_size=.25,random_state=2026,stratify=Y)
    xtr,ytr,xte,yte=map(torch.from_numpy,(X[tr],Y[tr],X[te],Y[te]))
    output={'environment':dict(python=platform.python_version(),torch=torch.__version__,numpy=np.__version__,sklearn=sklearn.__version__,threads=1,device='CPU',D=D,teacher_epochs=EPOCHS,student_epochs=STUDENT_EPOCHS,split_seed=2026,n_train=len(tr),n_test=len(te)), 'rows':[],'test_labels':Y[te].tolist(),'test_indices':te.tolist(),'predictions':{}}
    for seed in args.seeds:
        rows,pred=evaluate(seed,xtr,ytr,xte,yte);output['rows']+=rows;output['predictions'][str(seed)]=pred
        with open(os.path.join(args.out,'hdc_revival_results.json'),'w') as f:json.dump(output,f,indent=2)
        with open(os.path.join(args.out,'hdc_revival_results.csv'),'w') as f:
            w=csv.DictWriter(f,fieldnames=list(output['rows'][0]));w.writeheader();w.writerows(output['rows'])
    print('DONE',flush=True)
if __name__=='__main__':main()
