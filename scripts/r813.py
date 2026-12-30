"""Swap only the reverse index builder under a frozen policy."""
from r811 import Path,sys,json,frozen,measure,choose as route,tasks
from r810 import stream as mixed
from r812 import indexes,reverse,acquire,answer,sizes,np,replay
from experiments.faustus_minimal.indexed_forward import forward,outgoing

arms = ('selected','cold_f','full','filtered','linear_full','linear_filtered')


def stream():
    return mixed(81301,96)


def choose(m,g,o,q,table):
    if m=="filtered":
        return m
    choice = route('linear',g,o,q,table)
    return m.removeprefix('linear_') if choice=='cold_r' else choice


def execute(m,g,o,q,table):
    if m.startswith('linear_'):
        m = choose(m,g,o,q,table)
    rules = acquire()
    if m=='selected':
        return answer(g,o,q,rules,m)
    if m=='cold_f':
        return forward(outgoing(g),o,q,rules)
    return reverse(indexes[m](g),o,q,rules)


def check(root):
    records = replay(root,frozen,stream,execute,choose,arms)
    keys = np.array([r[0] for r in records])
    x = np.asarray([r[1] for r in records])
    assert x.shape==(1024,6)
    assert np.array_equal(keys[:,0],np.repeat(np.arange(81301,81317),64))
    ix = np.random.default_rng(813).integers(16,size=(10000,16))
    draws = x.reshape(16,64,6).mean(1)[ix].mean(1)
    controls = [0,1,3]
    lo,hi = np.quantile(draws[:,5]/draws[:,controls].min(1),[.025,.975])
    interaction = (draws[:,2]-draws[:,4])-(draws[:,3]-draws[:,5])
    a = x.mean(0)
    regret = {}
    for i,mode in enumerate(('full','filtered')):
        losses = []
        for d,n,b in tasks:
            for k in sizes:
                mask = (keys[:,[1,2,3,5]]==[d,n,b,k]).all(1)
                assert mask.sum()==32
                choices = {r[2][i+1] for r,keep in zip(records,mask) if keep}
                assert len(choices)==1
                t = x[mask].mean(0)
                losses.append(t[arms.index(choices.pop())]-min(t[0],t[1],t[2+i]))
        regret[mode] = np.mean(losses)
    return dict(status='PASS' if hi<=.95 else 'FAIL' if lo>.95 else 'UNCERTAIN',
                ratio=a[5]/min(a[controls]),ci=[lo,hi],mean_us=dict(zip(arms,a)),
                median_us=dict(zip(arms,np.median(x,0))),
                range_us=dict(zip(arms,[[min(t),max(t)] for t in x.T])),
                routing_savings_us=[a[2]-a[4],a[3]-a[5]],
                lost_savings_us=(a[2]-a[4])-(a[3]-a[5]),
                interaction_ci=np.quantile(interaction,[.025,.975]).tolist(),
                regret_us=regret)


if __name__=='__main__':
    root = Path(sys.argv[1])
    if '--check' in sys.argv:
        result = check(root)
        with (root/'summary.json').open('x') as f:
            print(json.dumps(result,indent=2),file=f)
    else:
        measure(root,frozen,stream,execute,arms,813)
