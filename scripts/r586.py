"""Reindex by link once per source including the full update path."""
import sys
from pathlib import Path
from r585 import run,policy
from experiments.faustus_minimal.transition_cache import bind_by_link

methods = ['stock','local','eager','delayed','immediate']


def factory(graph,m):
    if m in ('delayed','immediate'):
        return bind_by_link(graph,m=='immediate')
    return policy(graph,m)


if __name__=='__main__':
    if sys.argv[2:]==['check']:
        from check_r585 import audit
        audit(Path(sys.argv[1]),586,methods,('stock','local'),'delayed',factory)
    else:
        run(Path(sys.argv[1]),586,methods,('stock','local'),'delayed',factory)
