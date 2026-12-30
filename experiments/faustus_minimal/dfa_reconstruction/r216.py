"""Fresh replication with the unchanged R215 selector."""
from pathlib import Path
import sys

from acquisition import acquire
from r215 import choose

if __name__=='__main__':
    acquire(Path(sys.argv[1]),sys.argv[2],21601,41,
            [i for i in range(189,216) if i!=199],None,pair_policy=choose)
