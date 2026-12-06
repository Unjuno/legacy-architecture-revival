#!/usr/bin/env python3
"""Independent positive-Horn fixture check; does not import either generator."""
from __future__ import annotations
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def oracle(known, body, head):
    # Nested join implementation, independently stated from generator code.
    out=[]
    left_pred=body[0][0]; right_pred=body[1][0]; out_pred=head[0]
    for left in known:
        if left[0]!=left_pred: continue
        for right in known:
            if right[0]==right_pred and left[2]==right[1]:
                out.append((out_pred,left[1],right[2]))
    return set(out)

def main():
    f=json.loads((ROOT/'experiments/r63_text_to_graph/semantic_fixture_v1.json').read_text())
    derived=oracle([tuple(x) for x in f['facts']],f['rule']['body'],f['rule']['head'])
    expected={tuple(json.loads(k)):v for k,v in f['expected_answers'].items()}
    errors=[]
    if derived!={tuple(x) for x in f['expected_derived']}: errors.append('derived_set')
    for q,label in expected.items():
        actual='TRUE' if q in derived else 'UNKNOWN'
        if actual!=label:errors.append(f'query:{q}:{actual}!={label}')
    wrong_unknown=tuple(f['deliberately_wrong_unknown'])
    wrong_true=tuple(f['deliberately_wrong_true'])
    negative_controls={'wrong_unknown_is_caught':wrong_unknown in derived,'wrong_true_is_caught':wrong_true not in derived}
    if not all(negative_controls.values()):errors.append('negative_control')
    report={'status':'PASS_ADVERSARIAL_FIXTURE' if not errors else 'FAIL_ADVERSARIAL_FIXTURE',
      'derived_count':len(derived),'derived':sorted([list(x) for x in derived]),'query_count':len(expected),
      'negative_controls':negative_controls,'errors':errors,
      'scope':'one application of a two-premise positive Horn rule; synthetic mechanics only'}
    print(json.dumps(report,indent=2,sort_keys=True))
    if errors: raise SystemExit(1)
if __name__=='__main__':main()
