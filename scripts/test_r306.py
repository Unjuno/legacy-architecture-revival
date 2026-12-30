"""Check trace closure and count how many cached nodes are actually used."""
import json
from pathlib import Path
import sys
from statistics import mean

tasks = {r['key']:r['trace'] for r in map(json.loads,Path('results/r300/tasks.jsonl').read_text().splitlines())}
runs = list(map(json.loads,(Path(sys.argv[1])/'runs.jsonl').read_text().splitlines()))
keys = [k for r in runs for k in r['keys']]
assert len(set(keys)) == len(keys) == 288
closures = []
for key in keys:
    trace = tasks[key]
    assert len(trace)==40
    nodes = set()
    for q,y in trace:
        assert 0 <= q <= 510 and y in (0,1)
        # Heap ID plus one is a leading one followed by the word.
        word = bin(q+1)[3:]
        nodes.update(int('1'+word[:i],2)-1 for i in range(1,len(word)+1))
    closures.append(nodes)
for depth in (0,4,6):
    size = (2**(depth+1)-1) if depth else 0
    remaining = [sum(q>=size for q in nodes) for nodes in closures]
    print(depth, size, min(remaining), mean(remaining), max(remaining))
