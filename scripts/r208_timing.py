"""Check separate sequential timing runs against the audited replay."""
import json
from pathlib import Path
import sys

import numpy as np

root, repeat = map(Path,sys.argv[1:])


def clean(value):
    if isinstance(value,dict):
        return {k:clean(v) for k,v in value.items() if not k.endswith('_ns')}
    return value


with (root/'sequential.jsonl').open('x') as out:
    for arm in ('fresh','frozen'):
        original, rerun = root/arm, repeat/arm
        assert (original/'tasks.jsonl').read_bytes()==(rerun/'tasks.jsonl').read_bytes()
        times = []
        for a,b in zip((original/'runs.jsonl').open(),(rerun/'runs.jsonl').open(),strict=True):
            run = json.loads(b)
            assert clean(json.loads(a))==clean(run)
            stages = dict(scan=run['scan_ns'],first=run['48']['extend_ns'],
                          last=run['56']['extend_ns'],refresh=run['48'].get('refresh_ns',0))
            times.append(sum(stages.values()))
            print(json.dumps(dict(arm=arm,key=run['key'],stages_ns=stages,
                                  diagnostic_ns=run['48'].get('tie_ns',0))),file=out)
        assert len(times)==384
        summary = dict(total=sum(times),median=float(np.median(times)),span=[min(times),max(times)])
        print(arm,summary)
        with (root/arm/'sequential.json').open('x') as fh:
            json.dump(dict(ns=summary,meta=json.loads((rerun/'meta.json').read_text())),fh,indent=2)
