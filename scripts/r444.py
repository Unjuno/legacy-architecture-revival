"""Isolated native deployment, with reference work in separate processes."""
import json
import os
from pathlib import Path
import subprocess
import sys
import numpy as np
from r440 import inputs, predict, score, check_trace

root, worker = Path(sys.argv[1]), sys.argv[2]
root.mkdir()
cpu = min(os.sched_getaffinity(0))
os.sched_setaffinity(0, {cpu})
meta = dict(cpu=cpu, python=sys.version, numpy=np.__version__,
            revision=subprocess.getoutput('git rev-parse HEAD'),
            hardware=subprocess.getoutput("grep -m1 'model name' /proc/cpuinfo"),
            clock=subprocess.getoutput("grep -m1 MHz /proc/cpuinfo"),
            gcc=subprocess.getoutput('g++ -dumpfullversion'))
(root/'meta.json').write_text(json.dumps(meta, indent=2)+'\n')
log = (root/'runs.jsonl').open('x')


def invoke(a, arg, payload=b''):
    asset = 'P' if a=='H' else a.upper()
    cmd = [worker, a, root/f'{seed}{asset}.bin', str(arg)]
    if hybrid:
        cmd.append(root/f'{seed}T.bin')
    proc = subprocess.run(cmd,
                          input=payload, capture_output=True)
    if proc.returncode:
        raise RuntimeError(proc.stderr)
    print(json.dumps([seed, rep, a, *map(int, proc.stderr.split())]), file=log, flush=True)
    return proc.stdout


hybrid = sys.argv[3:]==["--hybrid"]
retained = hybrid or sys.argv[3:]==["--retain-four"]
streams = 4 if retained else 1
for offset in range(3):
    seed = (44801 if hybrid else 44601)+4*offset if retained else 44401+offset
    fit = 41911+offset
    model = Path(f'results/r419/80-{fit}.txt')
    nodes = int(model.read_text().splitlines()[0])
    x, tape = (np.concatenate(parts) for parts in zip(*(inputs(seed+i) for i in range(streams))))
    payload = b''.join(x[i:i+250].tobytes()+tape[i:i+250].tobytes()
                       for i in range(0,len(x),250))
    rng = np.random.default_rng(seed+1000)
    data = dict(grid=x, tape=np.packbits(tape, axis=1))
    for rep in range(5):
        for a in rng.permutation(['p','t']):
            invoke(a, model)
        assert (root/f'{seed}P.bin').read_bytes()==Path('results/r443/44001M.bin').read_bytes()
        for a in rng.permutation(list('PTH' if hybrid else 'PT')):
            raw = np.frombuffer(invoke(a, nodes, payload),'u1').reshape(320*streams,250*161)
            for name, arr in [(a,raw[:,:39500].reshape(-1,158)),
                              (a+'trace',raw[:,39500:].reshape(-1,3))]:
                assert np.array_equal(data.setdefault(name,arr),arr)
    if hybrid:
        mask = x[:,0]<=3
        for suffix in ('','trace'):
            assert np.array_equal(data.pop('H'+suffix), np.where(
                mask[:,None],data['T'+suffix],data['P'+suffix]))
    ref = np.frombuffer(invoke('A',0,payload),'u1').reshape(320*streams,250*169)
    assert np.array_equal(data['P'],ref[:,:39500].reshape(-1,158))
    assert np.array_equal(data['T'],predict(fit,x))
    data['opt'] = ref[:,40250:].copy().view('<f8').ravel()
    for a in 'PT':
        check_trace(data[a],np.arange(len(x)),tape,data[a+'trace'])
        data[a+'gap'] = score(x,data[a])-data['opt']
        assert data[a+'gap'].min()>-1e-9
    np.savez_compressed(root/f'{seed}.npz',**data)
log.close()
