#!/usr/bin/env python3
"""Acquire pinned train/dev WebNLG XML and profile the registered sample only.
No model is trained and no official test path is reachable.
"""
from __future__ import annotations
import argparse, hashlib, json, os, platform
from collections import Counter
from pathlib import Path
import importlib.util

ROOT=Path(__file__).resolve().parents[1]
RUNNER=ROOT/'experiments/webnlg_relation_h1/run_feasibility.py'
spec=importlib.util.spec_from_file_location('webnlg_r8_runner',RUNNER)
r8=importlib.util.module_from_spec(spec)
import sys
sys.modules[spec.name]=r8
spec.loader.exec_module(r8)

def dump(path,obj): Path(path).write_text(json.dumps(obj,ensure_ascii=False,indent=2,sort_keys=True)+'\n')
def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def profile(out:Path):
    if out.exists() and any(out.iterdir()): raise FileExistsError(f"refusing nonempty profile archive: {out}")
    out.mkdir(parents=True,exist_ok=True); cache=out/'source_cache'
    files=r8.acquire_sources(cache)
    train_entries,train_inv=r8.select_entries(cache,'train',[x['path'] for x in files])
    dev_entries,dev_inv=r8.select_entries(cache,'dev',[x['path'] for x in files])
    train_rows,train_ex=r8.make_examples(train_entries);dev_rows,dev_ex=r8.make_examples(dev_entries)
    train_pairs=r8.flatten_pairs(train_rows);dev_pairs=r8.flatten_pairs(dev_rows)
    train_size=Counter(str(e['size']) for e in train_entries);dev_size=Counter(str(e['size']) for e in dev_entries)
    train_lex=Counter(str(r['size']) for r in train_rows);dev_lex=Counter(str(r['size']) for r in dev_rows)
    train_pair=Counter(str(r['size']) for r in train_rows for _ in r['pairs']);dev_pair=Counter(str(r['size']) for r in dev_rows for _ in r['pairs'])
    props=sorted({p for row in train_rows for _,p,_ in row['triples']})
    o_perrow={f"{row['entry_key']}:{row['lid']}":[tuple(t) for t in row['triples']] for row in dev_rows}
    oracle,_,_=r8.metric_from_records(dev_rows,{'O':o_perrow},set(props))
    summary={
      'status':'PREFLIGHT_ONLY_MODEL_NOT_RUN','registered_protocol':'R8 WebNLG+ semantic parsing feasibility screen',
      'source_revision':r8.REV,'license':'CC BY-NC-SA 4.0','source_files':len(files),'source_bytes':sum(x['bytes'] for x in files),
      'train_inventory':train_inv,'dev_inventory':dev_inv,
      'selected_entries_by_size':{'train':dict(sorted(train_size.items(),key=lambda x:int(x[0]))),'dev':dict(sorted(dev_size.items(),key=lambda x:int(x[0])))},
      'retained_lexicalizations_by_size':{'train':dict(sorted(train_lex.items(),key=lambda x:int(x[0]))),'dev':dict(sorted(dev_lex.items(),key=lambda x:int(x[0])))},
      'candidate_pairs_by_size':{'train':dict(sorted(train_pair.items(),key=lambda x:int(x[0]))),'dev':dict(sorted(dev_pair.items(),key=lambda x:int(x[0])))},
      'train_entries':len(train_entries),'dev_entries':len(dev_entries),'train_retained_lexicalizations':len(train_rows),'dev_retained_lexicalizations':len(dev_rows),
      'train_excluded_lexicalizations':len(train_ex),'dev_excluded_lexicalizations':len(dev_ex),'train_pairs':len(train_pairs),'dev_pairs':len(dev_pairs),
      'train_unique_properties':len(props),'dev_eligible_oracle_path_queries':oracle['O']['eligible_path_queries'],'dev_oracle_path_accuracy':oracle['O']['marker_query_accuracy'],
      'training_batches_per_seed_per_epoch':(len(train_pairs)+15)//16,'epochs':3,'seeds':[17,23,29],
      'test_access':'NOT_ACCESSED','model_training':'NOT_RUN','predictions':'NOT_RUN',
      'selection_rule':'unchanged registered SHA256 entry selector; whole entries and all lexicalizations retained together'
    }
    dump(out/'sample_profile.json',summary)
    dump(out/'selected_entries.json',{'train':[{'entry_key':e['entry_key'],'category':e['category'],'size':e['size'],'eid':e['eid']} for e in train_entries], 'dev':[{'entry_key':e['entry_key'],'category':e['category'],'size':e['size'],'eid':e['eid']} for e in dev_entries]})
    dump(out/'exclusions.json',{'train':train_ex,'dev':dev_ex})
    (out/'DATA_NOTICE.md').write_text(f"# Data notice\n\nThe pinned train/dev XML and derived profile are from `shimorina/webnlg-dataset` at `{r8.REV}` under CC BY-NC-SA 4.0. This profile contains split and size counts, selected entry identifiers, and exclusion reasons; it contains no official test material. Attribution: Gardent et al., DOI 10.18653/v1/P17-1017; Castro Ferreira et al. (2020), WebNLG+ 2020.\n")
    (out/'environment.json').write_text(json.dumps({'python':platform.python_version(),'platform':platform.platform(),'cpu':platform.processor(),'visible_cpu_count':os.cpu_count(),'model_training':'NOT_RUN'},indent=2)+'\n')
    files=[]
    for p in sorted(out.rglob('*')):
        if p.is_file() and p.name!='SHA256SUMS':files.append(f"{sha(p)}  {p.relative_to(out).as_posix()}")
    (out/'SHA256SUMS').write_text('\n'.join(files)+'\n')
    print(json.dumps(summary,ensure_ascii=False,indent=2))
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);a=ap.parse_args();profile(a.out.resolve())
if __name__=='__main__':main()
