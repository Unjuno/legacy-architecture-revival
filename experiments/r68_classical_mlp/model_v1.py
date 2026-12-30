"""R67 frozen copy of the R65 v3 query-marked R-GCN teacher architecture."""
from __future__ import annotations
import numpy as np
import torch
from torch import nn
BASE_RELATIONS=4
DERIVED_RELATIONS=4
NODE_FEATURES=1+2*BASE_RELATIONS+2
class RelationalConv(nn.Module):
    def __init__(self, in_features, out_features):
        super().__init__(); self.root=nn.Linear(in_features,out_features,bias=False)
        self.rel=nn.ModuleList(nn.Linear(in_features,out_features,bias=False) for _ in range(BASE_RELATIONS)); self.bias=nn.Parameter(torch.zeros(out_features))
    def forward(self,x,edge_src,edge_rel,edge_dst):
        result=self.root(x)+self.bias
        for relation in range(BASE_RELATIONS):
            mask=edge_rel==relation
            if not torch.any(mask): continue
            src=edge_src[mask]; dst=edge_dst[mask]
            msg=self.rel[relation](x[src]); summed=x.new_zeros((x.shape[0],result.shape[1])); summed.index_add_(0,dst,msg)
            degree=x.new_zeros((x.shape[0],1)); degree.index_add_(0,dst,x.new_ones((dst.shape[0],1)))
            result=result+summed/degree.clamp_min(1.0)
        return torch.relu(result)
class QueryMarkedRGCN(nn.Module):
    def __init__(self,hidden=64,query_embedding=32):
        super().__init__(); self.conv1=RelationalConv(NODE_FEATURES,hidden); self.conv2=RelationalConv(hidden,hidden)
        self.query_relation=nn.Embedding(DERIVED_RELATIONS,query_embedding)
        self.scorer=nn.Sequential(nn.Linear(4*hidden+query_embedding,hidden),nn.ReLU(),nn.Linear(hidden,1))
    def forward(self,x,es,er,ed,qs,qt,qr):
        h=self.conv1(x,es,er,ed); h=self.conv2(h,es,er,ed); hs=h[qs]; ht=h[qt]
        z=torch.cat((hs,ht,torch.abs(hs-ht),hs*ht,self.query_relation(qr-BASE_RELATIONS)),dim=-1)
        return self.scorer(z).squeeze(-1)
def collate_queries(rows):
    feats=[]; es=[]; er=[]; ed=[]; qs=[]; qt=[]; qr=[]; labels=[]; offset=0
    for row in rows:
        entities=list(row['entities']); index={e:i for i,e in enumerate(entities)}; n=len(entities)
        edges=[(index[s],int(r),index[t]) for s,r,t in row['edges']]
        counts=np.zeros((n,8),dtype=np.float32)
        for s,r,t in edges:
            counts[t,r]+=1; counts[s,4+r]+=1
        base=np.concatenate((np.ones((n,1),dtype=np.float32),np.log1p(counts)),axis=1)
        for q in row['queries']:
            x=np.concatenate((base,np.zeros((n,2),dtype=np.float32)),axis=1)
            si=index[q['source']]; ti=index[q['target']]; x[si,-2]=1.; x[ti,-1]=1.
            feats.append(x); es.extend(offset+s for s,_,_ in edges); er.extend(r for _,r,_ in edges); ed.extend(offset+t for _,_,t in edges)
            qs.append(offset+si); qt.append(offset+ti); qr.append(int(q['relation'])); labels.append(float(q['answer']=='TRUE')); offset+=n
    conv=lambda x,dtype:torch.as_tensor(x,dtype=dtype)
    return conv(np.concatenate(feats),torch.float32),conv(es,torch.long),conv(er,torch.long),conv(ed,torch.long),conv(qs,torch.long),conv(qt,torch.long),conv(qr,torch.long),conv(labels,torch.float32)
