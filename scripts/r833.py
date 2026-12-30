"""Fresh process per layout, concentration and seed. No numeric stack in child."""
from r829 import Path,sys,os,json,random,subprocess,LABELS,child
from functools import partial

arms = ('list','tuple','hybrid')
levels = (0,25,75)
checkpoints = (1,16,64)


def fixture(seed,i,labels,*,level):
    rng = random.Random(f'{seed}/{i}/skew')
    hub = rng.randrange(384)
    g = {}
    for u in range(384):
        edges = []
        for _ in range(14+4*(i%2)):
            link,inv,v = rng.choice(LABELS),bool(rng.getrandbits(1)),rng.randrange(384)
            edges.append((link,inv,hub if rng.randrange(100)<level else v))
        g[u] = edges
    o = dict(enumerate(rng.sample(range(384),6)))
    q = [(hub if name=='Reference Resolution' else rng.randrange(384),name) for name in labels]
    return g,o,q


def measure(root):
    with (root/'runs.jsonl').open('x') as f:
        for i in range(16):
            j = i%3
            for level in levels[j:]+levels[:j]:
                k = (i+levels.index(level))%3
                for m in arms[k:]+arms[:k]:
                    output = subprocess.check_output(
                        [sys.executable,__file__,'child',str(83301+i),m,str(level)],
                        env=dict(os.environ,PYTHONHASHSEED='0'),text=True)
                    print(output.strip(),file=f,flush=True)


if __name__=='__main__':
    if sys.argv[1]=='child':
        level = int(sys.argv[4])
        row = child(int(sys.argv[2]),sys.argv[3],arms=arms,
                    fixture=partial(fixture,level=level),checkpoints=checkpoints)
        print(json.dumps(dict(level=level,**row)))
    else:
        measure(Path(sys.argv[1]))
