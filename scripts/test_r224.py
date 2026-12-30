"""Audit both formats and reject damaged copies without changing the cache."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

root,so,cache = Path(sys.argv[1]),sys.argv[2],Path(sys.argv[3])
cmd = [sys.executable,'experiments/faustus_minimal/dfa_reconstruction/r224.py',str(root),so]
logs = []
for arm in ('C','F'):
    result = subprocess.check_output([*cmd,str(cache),'audit',arm],text=True)
    assert result.strip()=='verified '+arm
    logs.append(result.strip())
with TemporaryDirectory() as folder:
    data = bytearray((cache/'C').read_bytes())
    for label,offset in [('size',None),('version',0),('payload',10)]:
        copy = data.copy()
        if offset is None:
            copy.pop()
        else:
            copy[offset] ^= 1
        (Path(folder)/'C').write_bytes(copy)
        proc = subprocess.run([*cmd,folder,'audit','C'],capture_output=True,text=True)
        expected = 'payload mismatch' if label=='payload' else 'size or version'
        assert proc.returncode!=0 and ('ValueError: '+expected) in proc.stderr
        logs.append('rejected '+label)
with (root/'audit.json').open('x') as fh:
    json.dump(logs,fh)
print(logs)
