#!/usr/bin/env python3
"""Supplementary summary of archived R30 predictions; does not refit models."""
from __future__ import annotations
import argparse, hashlib, json
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np

def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main() -> None:
    ap=argparse.ArgumentParser()
    ap.add_argument('--archive',type=Path,required=True)
    ap.add_argument('--out',type=Path,required=True)
    args=ap.parse_args(); r=json.loads(args.archive.read_text())
    methods=list(r['predictions']); stats={m:defaultdict(lambda:[0,0]) for m in methods}
    seed_stats={m:defaultdict(lambda:[0,0]) for m in methods}
    confusion={m:defaultdict(Counter) for m in methods}; errors={m:[] for m in methods}
    episode_acc={m:[] for m in methods}
    for ep in r['episodes']:
        q=ep['queries']; label_to_rel={i:x for i,x in enumerate(ep['classes'])}
        for m in methods:
            pred=next(x for x in r['predictions'][m] if x['episode_id']==ep['episode_id'])
            correct=0
            for i,item in enumerate(q):
                true=item['relation']; guessed=label_to_rel[int(pred['pred'][i])]
                ok=guessed==true;correct+=int(ok)
                stats[m][true][0]+=int(ok);stats[m][true][1]+=1
                seed_stats[m][ep['seed']][0]+=int(ok);seed_stats[m][ep['seed']][1]+=1
                confusion[m][true][guessed]+=1
                if not ok: errors[m].append({'episode_id':ep['episode_id'],'seed':ep['seed'],'source_id':f"{true}:{item['source_index']}",'gold_relation':true,'predicted_relation':guessed})
            episode_acc[m].append(correct/len(q))
    out={'status':'SUPPLEMENTARY_DESCRIPTIVE_ONLY_NO_DECISION_EFFECT','archive_sha256':sha(args.archive),'episodes':len(r['episodes']),'queries':sum(x['n'] for x in r['predictions'][methods[0]]),'per_relation':{},'per_seed':{},'per_method_episode_accuracy':{},'confusion_counts':{},'error_source_ids':{},'tie_diagnostics':{'status':'NOT_AVAILABLE','reason':'Frozen runner records class predictions but not class-score vectors; exact tie counts cannot be recovered from archived outputs.'}}
    for m in methods:
        out['per_relation'][m]={k:{'correct':v[0],'queries':v[1],'accuracy':v[0]/v[1]} for k,v in sorted(stats[m].items())}
        out['per_seed'][m]={str(k):{'correct':v[0],'queries':v[1],'accuracy':v[0]/v[1]} for k,v in sorted(seed_stats[m].items())}
        out['per_method_episode_accuracy'][m]={'mean':float(np.mean(episode_acc[m])),'sd':float(np.std(episode_acc[m],ddof=1)),'min':float(np.min(episode_acc[m])),'max':float(np.max(episode_acc[m]))}
        out['confusion_counts'][m]={k:dict(sorted(v.items())) for k,v in sorted(confusion[m].items())}
        out['error_source_ids'][m]=errors[m]
    args.out.parent.mkdir(parents=True,exist_ok=True);args.out.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
    print(json.dumps({'status':out['status'],'episodes':out['episodes'],'queries':out['queries'],'error_counts':{m:len(errors[m]) for m in methods},'tie_diagnostics':out['tie_diagnostics']['status']}))
if __name__=='__main__':main()
