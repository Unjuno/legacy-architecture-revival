"""No lookahead. The runner hands one immutable query list to step()."""
from r874 import (Path,sys,json,random,clock,subprocess,panel,compile_bank,
                  evaluate,posterior,adjacency,toggle)
from r869 import stream

arms = ('direct','retire','now','wait')
modes = ('stable','alternate')
points = (16,17,18,20,24,32,48)


def counts(mode):
    return [4]*7+[64]*8+([4]*32 if mode=='stable' else [4,64]*16)


class Online:
    def __init__(self,arm,ks):
        self.arm = arm
        self.ks = ks
        self.bank = self.previous = None
        self.low = 0

    def step(self,x,q):
        if self.arm=='direct':
            return adjacency(x,q,self.ks,None)
        if self.previous is None:
            self.bank = compile_bank(q)
        elif self.bank is not None or self.arm!='retire':
            count = 0
            for j,(a,b) in enumerate(zip(self.previous,q)):
                if a!=b:
                    count += 1
                    if count>16:
                        self.bank = None
                        self.low = 0
                        break
                    if self.bank is not None:
                        toggle(self.bank,j,a,b)
            else:
                if self.bank is None:
                    self.low += 1
                    if self.arm=='now' or self.low>=3:
                        self.bank = compile_bank(q)
        self.previous = q
        if self.bank is None:
            return adjacency(x,q,self.ks,None)
        return evaluate(x,q,self.ks,self.bank)


def session(a,p,z,jobs):
    answers,times = [],[]
    start = clock()
    engine = Online(a,posterior(z,p))
    for x,q in jobs:
        answers.append(engine.step(x,q))
        if len(answers) in points:
            times.append(clock()-start)
    return times,answers


def run(root):
    rng = random.Random(875)
    (root/'meta.json').write_text(json.dumps(dict(revision=subprocess.getoutput('git rev-parse HEAD'),
                                                python=sys.version)))
    with (root/'runs.jsonl').open('x') as dest:
        for s in range(875001,875065):
            p,offline,first,data = panel(s,48)
            for mode in rng.sample(modes,2):
                banks = stream(s,first,counts(mode))
                jobs = [(x,q) for (_,x),q in zip(data,banks,strict=True)]
                order = rng.sample(arms,4)
                row = dict(seed=s,p=p,offline=offline,mode=mode,trials=[])
                for j in range(4):
                    row['trials'].append({a:session(a,p,data[0][0][1],jobs)
                                          for a in order[j:]+order[:j]})
                print(json.dumps(row),file=dest)


if __name__=='__main__':
    run(Path(sys.argv[1]))
