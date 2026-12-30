"""R111: R110 systems on a random within-family structure split."""
from __future__ import annotations
import argparse, hashlib, importlib.util, json, random
from pathlib import Path

HERE = Path(__file__).resolve()
ROOT = HERE.parents[3]
R110_PATH = HERE.with_name("r110_family_generalization.py")
PROTOCOL = ROOT / "research/R111_DFA_IN_FAMILY_GENERALIZATION_PREREGISTRATION_20261226.md"
SEED = 991203
FIT_SEEDS = (17, 23, 41)
TRAIN_N, DEV_N, TEST_N = 4096, 512, 512
spec = importlib.util.spec_from_file_location("r110_frozen", R110_PATH)
r110 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r110)
r110.PROTOCOL = PROTOCOL
r110.DATASET_SEED = SEED

def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for b in iter(lambda:f.read(1<<20),b''): h.update(b)
    return h.hexdigest()

def groups(catalog):
    if len(catalog) != 56014: raise SystemExit('unexpected frozen grammar size')
    # Sampling order, rather than sorted catalog order, assigns split membership.
    sampled=random.Random(SEED).sample(range(len(catalog)), TRAIN_N+DEV_N+TEST_N)
    return {'train':sorted(sampled[:TRAIN_N]), 'dev':sorted(sampled[TRAIN_N:TRAIN_N+DEV_N]),
            'test':sorted(sampled[TRAIN_N+DEV_N:])}

def build(stage, out, gate=None):
    out=Path(out)
    if out.exists(): raise SystemExit(f'refusing overwrite: {out}')
    catalog=r110.build_catalog(); g=groups(catalog)
    if stage=='test':
        gate_obj=json.loads(Path(gate).read_text())
        if gate_obj.get('authorized_test') is not True or gate_obj.get('wrapper_sha256') != sha(HERE) or gate_obj.get('protocol_sha256') != sha(PROTOCOL):
            raise SystemExit('refusing test generation: missing, false, or stale R111 gate')
        rows=[r110.make_row(i,'test',catalog) for i in g['test']]
        payload={'status':'R110_TEST_GENERATED_AFTER_DEV_GATE','stage':'test','alphabet':list(r110.ALPHABET),'words':list(r110.WORDS),
                 'catalog_size':len(catalog),'dataset_seed':SEED,'split_policy':'random full-catalog without replacement',
                 'rows':rows,'dev_gate_sha256':sha(gate),'r111_wrapper_sha256':sha(HERE),'r111_protocol_sha256':sha(PROTOCOL)}
    else:
        payload={'status':'R110_TRAIN_DEV_ONLY','stage':'development','alphabet':list(r110.ALPHABET),'words':list(r110.WORDS),
                 'catalog_size':len(catalog),'dataset_seed':SEED,'split_policy':'random full-catalog without replacement',
                 'train':[r110.make_row(i,'train',catalog) for i in g['train']],
                 'dev':[r110.make_row(i,'dev',catalog) for i in g['dev']],
                 'r111_wrapper_sha256':sha(HERE),'r111_protocol_sha256':sha(PROTOCOL)}
    out.parent.mkdir(parents=True,exist_ok=True); out.write_text(json.dumps(payload,separators=(',',':'))+'\n')
    return {'catalog_size':len(catalog),'train':len(g['train']),'dev':len(g['dev']),'test':len(g['test']) if stage=='test' else 'not written'}

def run_dev(data,out):
    d=json.loads(Path(data).read_text())
    if d.get('r111_wrapper_sha256')!=sha(HERE) or d.get('r111_protocol_sha256')!=sha(PROTOCOL): raise SystemExit('stale or foreign R111 data')
    result=r110.execute_dev(data,out)
    result['run']['r111_wrapper_sha256']=sha(HERE); result['run']['r111_protocol_sha256']=sha(PROTOCOL)
    p=Path(out)/'dev_results.json'; p.write_text(json.dumps(result['run'],indent=2)+'\n')
    gate=result['gate']; gate['r111_wrapper_sha256']=sha(HERE); gate['wrapper_sha256']=sha(HERE); gate['protocol_sha256']=sha(PROTOCOL)
    gate['dev_results_sha256']=sha(p)
    (Path(out)/'dev_gate.json').write_text(json.dumps(gate,indent=2)+'\n')
    return result

def main():
    p=argparse.ArgumentParser(); s=p.add_subparsers(dest='cmd',required=True)
    q=s.add_parser('build-dev'); q.add_argument('--out',required=True)
    q=s.add_parser('build-test'); q.add_argument('--out',required=True); q.add_argument('--gate',required=True)
    q=s.add_parser('run-dev'); q.add_argument('--data',required=True); q.add_argument('--out-dir',required=True)
    q=s.add_parser('run-test'); q.add_argument('--data',required=True); q.add_argument('--gate',required=True); q.add_argument('--dev-results',required=True); q.add_argument('--out-dir',required=True)
    a=p.parse_args()
    if a.cmd.startswith('build'): print(json.dumps(build('test' if a.cmd=='build-test' else 'dev',a.out,getattr(a,'gate',None)),indent=2))
    elif a.cmd=='run-dev': print(json.dumps(run_dev(a.data,a.out_dir)['gate'],indent=2))
    else:
        gate=json.loads(Path(a.gate).read_text())
        if gate.get('authorized_test') is not True or gate.get('wrapper_sha256')!=sha(HERE): raise SystemExit('R111 test gate invalid')
        result=r110.execute_test(a.data,a.gate,a.dev_results,a.out_dir)
        print(json.dumps({'status':result['status'],'n':result['n']},indent=2))

if __name__=='__main__': main()
