"""Profile menus, freeze candidate counts and replay on independent streams."""
from r739 import run, ARMS, Path, sys, np, save, json

MENU = (1,8,16,32,48,64,96,128,160,192,236,320)
CAP = 7650746


def select(raw,reuse):
    picks = []
    for arm in ARMS:
        charge = raw['training_ns']/reuse if arm.startswith('learned') else 0
        feasible = []
        for n in MENU:
            t = np.array(raw['arms'][f'{arm}_{n}']['times'])
            if np.median(t.sum(1))+charge<=CAP:
                feasible.append(n)
        picks.append(max(feasible,default=0))
    return picks


def profile(root):
    selections = {}
    for seed in range(74101,74106):
        raw = run(seed,seed-400,[(a,n) for a in ARMS for n in MENU])
        save(root/f'{seed}.json',raw)
        selections[str(seed)] = {str(r):select(raw,r) for r in (1,100,1000)}
    save(root/'selection.json',selections)


def replay(root):
    picks = json.loads((root/'selection.json').read_text())
    for seed in range(74201,74226):
        i = (seed-74201)%5
        jobs = [(a,n) for a,n in zip(ARMS,picks[str(74101+i)]['1000']) if n]
        save(root/f'{seed}.json',run(seed,73701+i,jobs))


if __name__=='__main__':
    root = Path(sys.argv[1])
    profile(root)
    replay(root)
