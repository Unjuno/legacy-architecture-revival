"""R61 teacher extraction on a recurring grammar and matched unseen phrases."""
from pathlib import Path
import hashlib
import json
import os
import random
import resource
import subprocess
import sys
from time import perf_counter_ns as now

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
os.environ['RAYON_NUM_THREADS'] = '1'
from experiments.r61_faustus_transfer import generate_data as gen, frame_program as frame

old = ROOT/'results/r61_faustus_transfer_20261205_r1'
archive = old/'h2_dev_attempt_002'
heads = archive/'seed_17'
arms = ['teacher','table','nearest','gold_bank','direct','soft']
novel = dict(parent_of=['{head} raised {tail} as their own child.','{tail} is the offspring of {head}.'],
             part_of=['{head} is a constituent piece of {tail}.','{tail} includes the component {head}.'],
             located_in=['{head} can be found inside {tail}.','{tail} is the place where {head} is based.'],
             works_for=['{head} earns a salary from {tail}.','{tail} employs {head} as a worker.'])
bank = {r:ts[6:8] for r,ts in json.loads(gen.TMPL.read_text())['templates'].items()}


def data():
    used = set()
    rng = random.Random(62100)
    names = gen.Names(rng,used)
    support = []
    for _ in range(16):
        for i,rel in enumerate(gen.REL):
            for form in bank[rel]:
                h,t = names.make(),names.make()
                support.append((dict(head=h,tail=t,text=form.format(head=h,tail=t)),i))
    rng.shuffle(support)
    cases = []
    for seed in range(62101,62113):
        rng = random.Random(seed)
        names = gen.Names(rng,used)
        for j in range(20):
            sid = f'{seed}-{j}'
            s = gen.story(rng,names,bank,sid,[0,1])
            pos,neg = s['queries']
            seq = list(pos['relations'])
            a = rng.randrange(len(seq))
            seq[a] = rng.choice([r for r in gen.REL if r!=seq[a]])
            queries = [dict(start=pos['start'],target=pos['target'],relations=x)
                       for x in (pos['relations'],seq)]
            gold = [gen.REL.index(f['relation']) for f in s['facts']]
            for mode,forms in [('known',bank),('novel',novel)]:
                facts = [dict(head=f['head'],tail=f['tail'],fact_id=f['fact_id'],
                              text=forms[f['relation']][f['template_id']].format(**f)) for f in s['facts']]
                cases.append((seed,sid,mode,dict(facts=facts,queries=queries),gold))
    random.Random(621).shuffle(cases)
    return support,cases


def teacher(model_dir, *, probabilities=False, embeddings=False):
    from experiments.r61_faustus_transfer import h2_dev as h
    import joblib
    import numpy as np
    head = None if embeddings else joblib.load(heads/'teacher.joblib')
    _,_,_,session,tok = h.embed(['warmup'],model_dir)
    inputs = {x.name:x.type for x in session.get_inputs()}

    def predict(facts):
        batch = tok.encode_batch([f['text'] for f in facts])
        n = max(len(e.ids) for e in batch)
        ids = np.zeros((len(batch),n),np.int64)
        mask = np.zeros_like(ids)
        types = np.zeros_like(ids)
        for i,e in enumerate(batch):
            ids[i,:len(e.ids)] = e.ids
            mask[i,:len(e.ids)] = e.attention_mask
            types[i,:len(e.ids)] = e.type_ids
        feed = {k:v if 'int64' in inputs[k] else v.astype(np.int32)
                for k,v in [('input_ids',ids),('attention_mask',mask),('token_type_ids',types)] if k in inputs}
        z = session.run(None,feed)[0]
        if z.ndim==3:
            m = mask[:,:,None].astype(z.dtype)
            z = (z*m).sum(1)/np.maximum(m.sum(1),1e-9)
        z = z/np.maximum(np.linalg.norm(z,axis=1,keepdims=True),1e-12)
        if embeddings:
            return z.astype(np.float32)
        if probabilities:
            assert head.classes_.tolist()==list(range(4))
            return head.predict_proba(z.astype(np.float32)).tolist()
        return head.predict(z.astype(np.float32)).tolist()
    return predict


def prepare(root,model_dir):
    support,_ = data()
    facts,gold = zip(*support)
    start = now()
    predict = teacher(model_dir)
    loaded = now()
    labels = [y for j in range(0,len(facts),32) for y in predict(facts[j:j+32])]
    scored = now()
    table = frame.compile_bank(facts,labels)
    (root/'frames.json').write_text(json.dumps(table,sort_keys=True)+'\n')
    compiled = now()
    (root/'author_frames.json').write_text(json.dumps(frame.compile_bank(facts,gold),sort_keys=True)+'\n')
    (root/'support.json').write_text(json.dumps(dict(labels=labels,load_ns=loaded-start,
                score_ns=scored-loaded,compile_write_ns=compiled-scored),indent=2)+'\n')


def worker(root,model_dir,arm):
    from experiments.r61_faustus_transfer import h2_dev as h
    import joblib
    import numpy as np
    support,cases = data()
    start = now()
    if arm=='teacher':
        predict = teacher(model_dir)
        files = [heads/'teacher.joblib',model_dir/'tokenizer.json',model_dir/'onnx/model_quint8_avx2.onnx']
    elif arm in ('direct','soft'):
        if arm=='direct':
            files = [heads/'direct_sparse.joblib']
            clf = joblib.load(files[0])
            score = clf.predict
        else:
            files = [heads/'student_softmax.npz']
            with np.load(files[0]) as f:
                w,b = f['W'],f['b']
            score = lambda x:h.sm_predict(x,w,b)
        predict = lambda facts:score(h.sparse([f['text'] for f in facts])).tolist()
    else:
        files = [root/('author_frames.json' if arm=='gold_bank' else 'frames.json')]
        predict = frame.bind(json.loads(files[0].read_text()),nearest=arm=='nearest')
    load = now()-start
    predict([f for f,_ in support[:6]])
    rows = []
    for seed,sid,mode,story,gold in cases:
        start = now()
        labels = predict(story['facts'])
        encoded = now()
        pred = {f['fact_id']:gen.REL[y] for f,y in zip(story['facts'],labels,strict=True) if y>=0}
        answers = [h.path_answer(story,q,pred) for q in story['queries']]
        end = now()
        rows.append(dict(seed=seed,sid=sid,mode=mode,labels=labels,answers=answers,
                         encode_ns=encoded-start,total_ns=end-start))
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    rec = dict(load_ns=load,peak_kib=peak,bytes=sum(p.stat().st_size for p in files),
               files={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files},rows=rows)
    (root/(arm+'.json')).write_text(json.dumps(rec)+'\n')


def run(root,model_dir):
    root.mkdir()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    from importlib.metadata import version
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,
                packages={k:version(k) for k in ['numpy','scikit-learn','onnxruntime','tokenizers','scipy','joblib']},
                hardware=subprocess.getoutput("grep -m2 -E 'model name|MHz' /proc/cpuinfo"),
                cpu=list(os.sched_getaffinity(0)),order=random.Random(621).sample(arms,len(arms)))
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    for arm in ['prepare']+meta['order']:
        subprocess.run([sys.executable,__file__,str(root),str(model_dir),arm],check=True)
        print(arm,flush=True)


if __name__=='__main__':
    root,model_dir = map(Path,sys.argv[1:3])
    if len(sys.argv)==3:
        run(root,model_dir)
    elif sys.argv[3]=='prepare':
        prepare(root,model_dir)
    else:
        worker(root,model_dir,sys.argv[3])
