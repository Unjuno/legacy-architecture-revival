"""Read concurrent Linux counters without allocating in the stopped worker."""
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import numpy as np

root, worker = Path(sys.argv[1]), sys.argv[2]
root.mkdir()
cpu = min(os.sched_getaffinity(0))
os.sched_setaffinity(0,{cpu})
rng = np.random.default_rng(44501)
src = Path('results/r444')
meta = dict(cpu=cpu, python=sys.version, numpy=np.__version__, kernel=os.uname().release,
            revision=subprocess.getoutput('git rev-parse HEAD'),
            hardware=subprocess.getoutput("grep -m1 'model name' /proc/cpuinfo"),
            clock=subprocess.getoutput("grep -m1 MHz /proc/cpuinfo"),
            gcc=subprocess.getoutput('g++ -dumpfullversion'))
(root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')


def monitor(cmd, inp, out, key, log):
    inp.seek(0)
    with subprocess.Popen(cmd, stdin=inp, stdout=out, stderr=subprocess.PIPE) as proc:
        base = Path('/proc')/str(proc.pid)
        try:
            for step in range(323):
                _, status = os.waitpid(proc.pid,os.WUNTRACED)
                assert os.WIFSTOPPED(status) and os.WSTOPSIG(status)==signal.SIGSTOP
                lines = [(base/name).read_text() for name in ('status','smaps_rollup')]
                fields = dict(line.split(':',1) for text in lines
                              for line in text.splitlines() if ':' in line)
                vals = [int(fields[k].split()[0]) for k in
                        ('VmHWM','VmRSS','Rss','Private_Dirty','Anonymous')]
                print(json.dumps([*key,step,*vals]),file=log)
                proc.send_signal(signal.SIGCONT)
            _, err = proc.communicate(timeout=10)
            assert proc.returncode==0,err
            return int(err.split()[2])
        finally:
            if proc.returncode is None:
                proc.kill()


with (root/'samples.jsonl').open('x') as log:
    for seed in range(44401,44404):
        nodes = (Path('results/r419')/f'80-{seed-2490}.txt').read_text().splitlines()[0]
        with np.load(src/f'{seed}.npz') as f, tempfile.TemporaryFile() as inp:
            x,tape = f['grid'],np.unpackbits(f['tape'],axis=1)
            for i in range(0,len(x),250):
                inp.write(x[i:i+250].tobytes()+tape[i:i+250].tobytes())
            for rep in range(3):
                for a in rng.permutation(['P','T']):
                    with tempfile.TemporaryFile() as out:
                        cmd = [worker,a,src/f'{seed}{a}.bin',nodes]
                        count = monitor(cmd,inp,out,(seed,rep,a),log)
                        assert count==(int((x[:,0]<=3).sum()) if a=='P' else 0)
                        out.seek(0)
                        v = np.frombuffer(out.read(),'u1').reshape(320,40250)
                        assert np.array_equal(v[:,:39500].reshape(-1,158),f[a])
                        assert np.array_equal(v[:,39500:].reshape(-1,3),f[a+'trace'])
