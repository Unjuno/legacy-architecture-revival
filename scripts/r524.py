"""Mode zero uses R520 tables, mode one uses variable length survivor masks."""
from pathlib import Path
import subprocess
import sys
from r519 import run

folder = Path(sys.argv[2])
keys = [int(line.split()[0]) for line in Path('results/r513/levels.txt').read_text().splitlines()]
text = ''.join(' '.join(str(key>>i&15) for i in range(28,-1,-4))+'\n' for key in keys)
for fit in range(50901,50904):
    output = subprocess.check_output([folder/'scores','0',f'results/r516/{fit}.bin','0'],
                                     input=text,text=True)
    assert output.split()==Path(f'results/r516/{fit}.txt').read_text().split()
run(Path(sys.argv[1]),[folder/'table',folder/'mask'],52401)
