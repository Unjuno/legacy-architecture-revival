"""Evaluate in-place replacement and directed-state eviction."""
from pathlib import Path
import sys
from r586 import run,factory as rebuild
from experiments.faustus_minimal.transition_cache import bind_replacements


def factory(graph,m):
    if m in ('patch','evict'):
        return bind_replacements(graph,m=='patch')
    return rebuild(graph,m)


args = (587,['stock','delayed','immediate','evict','patch'],('delayed','immediate'),'patch',factory,8)

if __name__=='__main__':
    if sys.argv[2:]==['check']:
        from check_r585 import audit
        audit(Path(sys.argv[1]),*args)
    else:
        run(Path(sys.argv[1]),*args)
