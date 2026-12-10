#!/usr/bin/env python3
"""Independent R12 project-generated path worlds with explicit cue character spans."""
from __future__ import annotations
import argparse, json, random
from pathlib import Path

NAMES = ("apartment", "atrium", "balcony", "cellar", "den", "foyer", "gallery", "lounge", "pantry", "studio", "terrace", "vault")
DIRS = {"north": (0,-1), "south": (0,1), "east": (1,0), "west": (-1,0)}
OPP = {"north":"south", "south":"north", "east":"west", "west":"east"}
# Eight training templates, with all direction slots rendered in N/S/E/W order.
TRAIN = (
 "The {x} is exactly one grid step {d} from the {y}.",
 "On this grid, the {x} occupies the cell immediately {d} of the {y}.",
 "The {x} has a map coordinate one tile {d} from the {y}.",
 "The location of the {x} is directly {d} of the {y}.",
 "The {x} is the neighboring location {d} of the {y}.",
 "The {x} lies at a point one unit {d} from the {y}.",
 "The map places the {x} on the {d} side of the {y}.",
 "The {x} is situated one square {d} relative to the {y}.",
)
VALIDATION = (
 "Coordinates place the {x} one unit {d} from the {y}.",
 "The {x} is on the {d}-adjacent cell from the {y}.",
 "The {x} is found one step toward the {d} from the {y}.",
 "The {x} lies to the {d} side of the {y} on the map.",
)
TEST = (
 "The {x} is located one cell {d} from the {y}.",
 "The {x} is positioned one grid unit to the {d} of the {y}.",
 "The {x}'s grid position is immediately {d} relative to the {y}.",
 "The {x} occupies the {d} neighboring cell adjacent to the {y}.",
)

def cue(x,d,y, tpl):
    if tpl is None: return f"The {x} is {d} of the {y}."
    a,b=tpl.split("{d}")
    return a.format(x=x,y=y)+d+b.format(x=x,y=y)

def route(coords, source, target):
    from collections import deque
    start=tuple(coords[source]); goal=tuple(coords[target]); names={tuple(v):k for k,v in coords.items()}
    prev={start:None}; q=deque([start])
    while q:
        pos=q.popleft()
        if pos==goal:
            out=[]
            while prev[pos] is not None:
                old,d=prev[pos];out.append(d);pos=old
            return list(reversed(out))
        for d,(dx,dy) in DIRS.items():
            nxt=(pos[0]+dx,pos[1]+dy)
            if nxt in names and nxt not in prev:prev[nxt]=(pos,d);q.append(nxt)
    raise ValueError("disconnected")

def make(seed, sid, split):
    rng=random.Random((seed<<32)^sid)
    plen=rng.choice((2,3,4)); coords={0:(0,0)}; cur=(0,0)
    for i in range(1,plen+1):
        opts=list(DIRS.values()); rng.shuffle(opts)
        for dx,dy in opts:
            p=(cur[0]+dx,cur[1]+dy)
            adj=sum(abs(p[0]-x)+abs(p[1]-y)==1 for x,y in coords.values())
            if p not in coords.values() and adj==1:
                coords[i]=p;cur=p;break
        else: raise RuntimeError("path generation failed")
    n=plen+1
    for j in range(2):
        opts=[]
        for node,p0 in coords.items():
            for d,(dx,dy) in DIRS.items():
                p=(p0[0]+dx,p0[1]+dy)
                if p not in coords.values() and sum(abs(p[0]-x)+abs(p[1]-y)==1 for x,y in coords.values())==1:
                    opts.append((p,d,node))
        p,_,_=rng.choice(opts);coords[n]=p;n+=1
    names=rng.sample(NAMES,len(coords)); label=dict(zip(coords,names)); nodes=list(coords)
    tplset={"train":TRAIN,"validation":VALIDATION,"test":TEST}[split]
    template_id=sid%len(tplset)
    facts=[]
    for i in nodes:
        for j in nodes:
            if i==j: continue
            delta=(coords[i][0]-coords[j][0],coords[i][1]-coords[j][1])
            d=next((k for k,v in DIRS.items() if v==delta),None)
            if d:
                variants=[(-1,None)]+list(enumerate(TRAIN)) if split=="train" else [(template_id,tplset[template_id])]
                for tid,template in variants:
                    text=cue(label[i],d,label[j],template)
                    xs=text.index(label[i]); ys=text.index(label[j])
                    facts.append({"subject":label[i],"direction":d,"object":label[j],
                      "text":text,"template_id":tid,
                      "subject_span":[xs,xs+len(label[i])],"object_span":[ys,ys+len(label[j])],
                      "cue_span":[xs+len(label[i]),ys],
                      "training_group":"B_and_C" if tid==-1 else "C_only"})
    # Grid-tree edges include both orientations, each with explicit directional labels.
    qs=[]
    for a in names:
        for b in names:
            if a!=b: qs.append({"source":a,"target":b,"gold":route({label[k]:v for k,v in coords.items()},a,b)})
    return {"split":split,"seed":seed,"story_id":sid,"template_id":template_id,
            "coordinates":{label[k]:list(v) for k,v in coords.items()},"facts":facts,"queries":qs}

def build(split,count,seed): return [make(seed,i,split) for i in range(count)]

def main():
    p=argparse.ArgumentParser();p.add_argument('--split',choices=('train','validation','test'),required=True);p.add_argument('--count',type=int,required=True);p.add_argument('--seed',type=int,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    rows=build(a.split,a.count,a.seed);a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(''.join(json.dumps(r,sort_keys=True,separators=(',',':'))+'\n' for r in rows))
    print(json.dumps({'split':a.split,'seed':a.seed,'stories':len(rows),'facts':sum(len(x['facts']) for x in rows),'queries':sum(len(x['queries']) for x in rows),'sha256_file':str(a.output)}))
if __name__=='__main__': main()
