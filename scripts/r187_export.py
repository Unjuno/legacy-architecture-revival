"""Export packed deployment banks and replay all predictions without training."""
import json,random,subprocess,sys
from pathlib import Path
import numpy as np

root = Path(sys.argv[1])
out = Path(sys.argv[3])
out.mkdir()
acquired = list(map(json.loads,(root/'acquired.jsonl').open()))
for block,seed in enumerate(range(18701,18704)):
    tests = list(map(json.loads,(root/f'{seed}.jsonl').open()))
    fit = np.load(root/f'{seed}.npz')
    w = fit['weights']
    banks = dict(A=w[0],S=w[fit['best'],np.arange(128)],
                 H=np.array([r['hard'] for r in tests],np.uint8),
                 D=np.array([r['model'] for r in acquired[128*block:128*(block+1)]],np.uint8))
    raw = b''.join(bytes(random.Random(r['key']+500000000).choices(b'ab',k=69*64)) for r in tests)
    for k,v in banks.items():
        payload = v.astype('<f4' if k in 'AS' else 'u1').tobytes()
        assert len(payload)==128*(220 if k in 'AS' else 11)
        path = out/f'{seed}-{k}.bin'
        path.write_bytes(payload)
        check = subprocess.run([sys.argv[2],k],input=path.read_bytes()+raw,capture_output=True,check=True)
        assert check.stdout==bytes(y for r in tests for y in r['outputs'][k])
print('12 exported banks matched 98304 labels')
