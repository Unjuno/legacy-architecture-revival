"""Check the preserved schedule failure and projection on adversarial fixtures."""
from r811 import Path,json,stream
from r812 import projection,reverse,incoming,filtered_incoming,acquire
from r798 import truth,label_map


def check_schedule():
    root = Path(__file__).resolve().parents[1]/'results/r811'
    def rows(path):
        return list(map(json.loads,(path/'runs.jsonl').read_text().splitlines()))
    rejected = rows(root/'excluded')
    accepted = rows(root)
    old = {}
    for r,s,(key,g,o,q) in zip(rejected,accepted,stream(False),strict=True):
        assert list(key)==r['key']==s['key']
        assert r['queries']==list(map(list,q))
        assert r['origins']==s['origins']
        assert sorted(r['queries'])==sorted(s['queries'])
        seed,d,n,b,t,v = key
        assert len(g)==v and sum(map(len,g.values()))==d*v
        assert sum(len(x)>16 for x in g.values())==v//4
        assert sum(len(g[x])>16 for x in o.values())==b
        assert all((len(g[x])>16)==t for x,_ in q)
        old.setdefault(key[:-1],[]).append([l for _,l in q])
    assert len(old)==256
    assert all(a!=b for a,b in old.values())


def check_projection():
    table = acquire()
    base = {0:[('I',False,1)]*2,1:[('D',False,1)],2:[('I',False,1)]}
    origins = {2:0,7:2}
    q = [(x,l) for l in label_map(table) for x in base]
    expected = truth(base,origins,q)
    for extra in ([],[('X',False,1),('=',True,0)]*20):
        g = {x:edges+extra for x,edges in base.items()}
        assert projection(g)==[4+len(extra)*3,4]
        for build in (incoming,filtered_incoming):
            assert reverse(build(g),origins,q,table)==expected


if __name__=='__main__':
    check_schedule()
    check_projection()
