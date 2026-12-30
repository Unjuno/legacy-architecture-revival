"""Learn a bounded lookup policy for returning to a retired bank."""
from r875 import (Path,sys,json,clock,subprocess,random,panel,stream,
                  compile_bank,posterior,toggle,evaluate,adjacency)
from r872 import schedule

arms = ('retire','wait','empirical','learned')
rates = (.2,.6,.9)


def tail(rng,p,n):
    low = False
    seq = []
    for _ in range(n):
        low = rng.random() < (p if low else .5)
        seq.append(4 if low else 64)
    return seq


def train(s):
    start = clock()
    rng = random.Random(str(s)+'train')
    hist = {}
    for _ in range(512):
        seq = tail(rng,rng.choice((.1,.5,.95)),64)
        ll = lh = 0
        for i,y in enumerate(seq[:-5]):
            if i and seq[i-1]==4:
                ll += y==4
                lh += y==64
            if y==4:
                v = hist.setdefault((ll,lh),[0,0])
                v[int(sum(seq[i+1:i+6])==20)] += 1
    made = clock()
    table = bytes(int(hist[a,b][1]>=hist[a,b][0]) if (a,b) in hist else 0
                  for a in range(33) for b in range(33))
    return table,[made-start,clock()-made]


def session(a,p,data,banks,table):
    start = clock()
    ks = posterior(data[0][0][1],p)
    bank = compile_bank(banks[0])
    masks = [evaluate(data[0][1],banks[0],ks,bank)]
    trace = 1
    ll = lh = streak = 0
    for j in range(1,len(banks)):
        q,old = banks[j],banks[j-1]
        if bank is not None:
            num = 0
            for i,(x,y) in enumerate(zip(old,q)):
                if x!=y:
                    num += 1
                    if num>16:
                        bank = None
                        break
                    toggle(bank,i,x,y)
            low = num<=16
        else:
            low = a!='retire' and sum(old[i]!=q[i] for i in schedule['spaced'][0])<=2
        if a in ('empirical','learned') and j>16 and prev:
            ll += low
            lh += not low
        prev = low
        streak = streak+1 if low else 0
        if bank is None and low:
            if ((a=='wait' and streak>=3) or
                (a=='empirical' and ((ll+1)/(ll+lh+2))**5>=.5) or
                (a=='learned' and table[33*ll+lh])):
                bank = compile_bank(q)
        if bank is None:
            masks.append(adjacency(data[j][1],q,ks,None))
        else:
            trace |= 1<<j
            masks.append(evaluate(data[j][1],q,ks,bank))
    return clock()-start,trace,masks


def run(root):
    rng = random.Random(876)
    (root/'meta.json').write_text(json.dumps(dict(revision=subprocess.getoutput('git rev-parse HEAD'))))
    with (root/'runs.jsonl').open('x') as dest:
        for s in range(876001,876065):
            p,offline,first,data = panel(s,48)
            table,training = train(s)
            for rate in rng.sample(rates,3):
                counts = [4]*7+[64]*8+tail(random.Random(f'{s}/{rate}'),rate,32)
                banks = stream(s,first,counts)
                order = rng.sample(arms,len(arms))
                row = dict(seed=s,rate=rate,table=table.hex(),training=training,
                           offline=offline,p=p,trials=[])
                for j in range(4):
                    row['trials'].append({a:session(a,p,data,banks,table) for a in order[j:]+order[:j]})
                print(json.dumps(row),file=dest)


if __name__=='__main__':
    run(Path(sys.argv[1]))
