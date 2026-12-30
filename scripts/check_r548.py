"""Check every rule and independently replay all votes on fresh groups."""
import json
from pathlib import Path
import struct
import sys
import numpy as np
from r548 import fixture,summarize
from r504 import signature,missing
from build_r548 import leaves

root = Path(sys.argv[1])
tasks = [json.loads(s)['task'] for s in Path('results/r509/runs.jsonl').read_text().splitlines()]
trees = [json.loads(s)['tree'] for s in Path('results/r537/trees.jsonl').read_text().splitlines()]
training_root = Path('results/r548') if (root/'dpmoment54801.tbl').exists() else root
train = json.loads((training_root/'train.json').read_text())
sigs = {signature(e) for e in train}
assert len(sigs)==len(train)==512
assert all(signature(e) not in sigs for t,node in zip(tasks,trees) for e in leaves(t,node))
run = 549 if (root/'dpmoment54801.tbl').exists() else 548
if run==549:
    from r549 import summarize
raw,gold = fixture(root,run)
assert gold==(root/'gold.bin').read_bytes()
records = np.frombuffer(raw,dtype=[('id','<u2'),('reply','<u2'),('groups','u1',(8,64))])
indices = {}
for i,tree in enumerate(trees):
    q,yes,no = tree
    ids = np.where(records['id']==i)[0]
    reply = records['reply'][ids].astype(int)
    first = reply>>q&1
    leaf = 2*first+((reply>>np.where(first,yes[0],no[0]))&1)
    indices[i] = [ids[leaf==j] for j in range(4)]
for path in sorted(root.glob('*.tbl')):
    out = np.fromfile(path.with_suffix('.bin'),dtype='u1').reshape(4096,8,2)
    log = None if path.stem=='pair7' else json.loads(path.with_suffix('.json').read_text())
    with path.open('rb') as f:
        for i,(task,node) in enumerate(zip(tasks,trees)):
            n,q,no,yes = struct.unpack('<HBBB',f.read(5))
            assert [q,no,yes]==[node[0],node[2][0],node[1][0]]
            qs = missing(list(map(tuple,task['edges'])))
            buckets = [[] for _ in range(4)]
            for _ in range(n):
                code = list(f.read(8))
                answer, = struct.unpack('<H',f.read(2))
                order = [x>>1 for x in code]
                assert sorted(order)==list(range(8))
                assert all((x&1)==int(task['d'][x>>1]>0) for x in code)
                assert all(order.index(a)<order.index(b) for a,b in task['edges'])
                assert answer==sum((order.index(a)<order.index(b))<<j for j,(a,b) in enumerate(qs))
                u = answer>>q&1
                buckets[2*u+(answer>>(yes if u else no)&1)].append((tuple(order),answer))
            for j,bucket in enumerate(buckets):
                if log is not None:
                    slots,valid,distinct = log[4*i+j][:3]
                    assert slots<=28 and valid<=7 and valid==len(bucket) and len(set(bucket))==distinct
                ids = indices[i][j]
                if not len(ids):
                    continue
                if not bucket:
                    assert np.all(out[ids]==[255,0])
                    continue
                orders,answers = zip(*bucket)
                groups = records['groups'][ids].reshape(-1,64)
                bits = ((groups[:,:,None]>>np.arange(8))&1)*task['d']
                win = (bits@(128>>np.argsort(orders,axis=1).T)).argmax(axis=1)
                votes = (win[:,:,None]==np.arange(64)).astype(np.int16)
                forward = votes.transpose(0,2,1)@((np.array(answers)[:,None]>>np.arange(14))&1)
                total = votes.sum(axis=1)
                reverse = total[:,:,None]-forward
                values = forward.max(axis=1)+reverse.max(axis=1)
                pick = np.column_stack([total.max(axis=1),values]).argmax(axis=1)
                bits = np.repeat(records['reply'][ids],8)[:,None]>>np.arange(14)&1
                hist = np.where(bits[:,None,:],forward,reverse)
                scores = np.concatenate([total[:,:,None],hist],axis=2)
                idx = np.arange(len(groups))
                winners = groups[idx,scores[idx,:,pick].argmax(axis=1)]
                assert np.array_equal(out[ids].reshape(-1,2),np.column_stack([pick,winners]))
        assert not f.read()
    print(path.stem,'verified',flush=True)
assert summarize(root)==json.loads((root/'report.json').read_text())
