"""All-lemma parity including repeated queries and a diamond fixture."""
from pathlib import Path
import sys
from r602 import resource, routes, terms
from r604 import compact
from r605 import consume


def check(archive):
    lemmas = {w:(str(i*32),) for i,w in enumerate(terms)}
    graph = {'0':(), '32':('0',), '64':('0',), '96':('32','64'), '128':()}
    lemmas['mixed'] = ('96','128')
    fn = consume(lemmas,graph,'consume')
    assert fn('mixed')==31 and fn('mixed')==31 and fn(terms[3])==30
    assert graph=={'0':16,'32':24,'64':20,'96':30,'128':1}
    lemmas,graph,_ = resource(archive)
    shared = routes(lemmas,graph,False)[0]['shared']
    expected = bytes(map(shared,lemmas))
    for arm in ('eager','lazy'):
        query = compact(lemmas,graph,arm)
        assert expected==bytes(map(query,lemmas))
    query = consume(lemmas,graph,'consume')
    assert expected==bytes(map(query,lemmas))
    assert expected[::-1]==bytes(map(query,reversed(lemmas)))
    print(len(expected),'noun keys verified,',query.statistics()['filled'],'specialized synsets')


if __name__=='__main__':
    check(Path(sys.argv[1]))
