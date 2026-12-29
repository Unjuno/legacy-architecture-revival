"""Verify recorded flags via reverse reachability from each target."""
from collections import defaultdict
from pathlib import Path
import json
import random
import sys
from r602 import resource, terms, blocks


def check(root,archive):
    lemmas,graph,_ = resource(archive)
    children = defaultdict(list)
    for child,parents in graph.items():
        for p in parents:
            children[p].append(child)
    labels = defaultdict(int)
    for i,word in enumerate(terms):
        queue = [lemmas[word][0]]
        bit = 16>>i
        while queue:
            u = queue.pop()
            if not labels[u]&bit:
                labels[u] |= bit
                queue.extend(children[u])
    reserved = {k for _,a,b in blocks(lemmas) for k in a+b}
    keys = sorted(lemmas)
    random.Random(602).shuffle(keys)
    available = [k for k in keys if k not in reserved]
    def flag(k):
        result = 0
        for u in lemmas[k]:
            result |= labels[u]
        return result
    with (root/'runs.jsonl').open() as f:
        for seed,line in zip(range(60301,60309),f,strict=True):
            row = json.loads(line)
            assert seed==row['seed']
            expected = bytes(map(flag,random.Random(seed).sample(available,65536)))
            assert expected.hex()==row['shared']['output']==row['compiled']['output']
    print('524288 paired outputs match reverse traversal')


if __name__=='__main__':
    check(Path(sys.argv[1]),Path(sys.argv[2]))
