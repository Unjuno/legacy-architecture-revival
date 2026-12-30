#!/usr/bin/env python3
"""Run frozen lexical A and offline FLAN triple extraction for R7 H1."""
from __future__ import annotations
import argparse, hashlib, json, os, platform, re, resource, time, sys
from pathlib import Path
from generate import LABELS, RELATIONS
MODEL_ID="google/flan-t5-small"
MODEL_REVISION="0fc9ddf78a1e988dac52e2dac162b0ede4fd74ab"

def triples_from_a(facts):
    triples=[]
    supported={"parent_of":(0,1,3,5),"capital_of":(0,1,4,5),"works_for":(0,1,3,5),"located_in":(0,1,3,4)}
    for fact in facts:
        matched=None
        for rel, templates in RELATIONS.items():
            for ti in supported[rel]:
                pattern=re.escape(templates[ti][0]).replace(re.escape("{s}"),"(?P<s>.+?)").replace(re.escape("{o}"),"(?P<o>.+?)")
                m=re.fullmatch(pattern,fact["text"])
                if m: matched=(m.group("s"),rel,m.group("o")); break
            if matched: break
        if matched: triples.append(matched)
    return triples

def answer(graph, query):
    active={query["start"]}
    for rel in query["relations"]: active={o for s,r,o in graph if s in active and r==rel}
    return sorted(active)

def prompt_for(sentence):
    schema="\n".join(f"- {k}: {v}" for k,v in LABELS.items())
    demos=[]; names={"parent_of":("Wemaro","Dulavi"),"capital_of":("Sotani","Velumo"),"works_for":("Kepanu","Ralimo"),"located_in":("Jelavo","Mupeni")}
    for rel,pair in names.items():
        for ti in (0,1):
            s,o=pair[0]+str(ti),pair[1]+str(ti); text=RELATIONS[rel][ti][0].format(s=s,o=o)
            demos.append(f'Sentence: {text}\nJSON: {{"triples":[{{"subject":"{s}","relation":"{rel}","object":"{o}"}}]}}')
    return ("Extract zero or one explicit fact from the sentence. Preserve entity strings exactly. Return only one JSON object with key triples, whose value is a list of objects with subject, relation, object keys. Use only these canonical relations and directions:\n"+schema+"\n\nExamples:\n"+"\n".join(demos)+"\n\nSentence: "+sentence+"\nJSON:")

def parse_triples(raw):
    try: obj=json.loads(raw)
    except Exception: return [],False
    if not isinstance(obj,dict) or set(obj)!={"triples"} or not isinstance(obj["triples"],list): return [],False
    out=[]
    for t in obj["triples"]:
        if not isinstance(t,dict) or set(t)!={"subject","relation","object"} or not all(isinstance(t[k],str) for k in ("subject","relation","object")) or t["relation"] not in LABELS: return [],False
        out.append((t["subject"],t["relation"],t["object"]))
    return (out,True) if len(out)<=1 else ([],False)

def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--examples",required=True); ap.add_argument("--out",required=True); ap.add_argument("--model-cache",default=None); args=ap.parse_args()
    out=Path(args.out); out.mkdir(parents=True,exist_ok=False)
    if args.model_cache: os.environ["HF_HOME"]=str(Path(args.model_cache).resolve())
    import torch
    from transformers import AutoModelForSeq2SeqLM,AutoTokenizer
    torch.set_num_threads(1); tok=AutoTokenizer.from_pretrained(MODEL_ID,revision=MODEL_REVISION); model=AutoModelForSeq2SeqLM.from_pretrained(MODEL_ID,revision=MODEL_REVISION); model.eval()
    inp=Path(args.examples); examples=[json.loads(x) for x in inp.read_text().splitlines() if x.strip()]
    rows=[]; start=time.perf_counter(); n_tokens=valid=total=0
    with torch.inference_mode():
        for ex in examples:
            a=triples_from_a(ex["facts"]); b=[]; raw=[]
            for fact in ex["facts"]:
                enc=tok(prompt_for(fact["text"]),return_tensors="pt",truncation=True,max_length=512)
                generated=model.generate(**enc,max_new_tokens=96,do_sample=False,num_beams=1)
                txt=tok.decode(generated[0],skip_special_tokens=True).strip(); n_tokens+=int(generated.shape[-1])
                parsed,ok=parse_triples(txt); valid+=int(ok); total+=1; b.extend(parsed); raw.append({"text":txt,"valid":ok})
            aa=answer(a,ex["query"]); ba=answer(b,ex["query"])
            rows.append({"example_id":ex["example_id"],"seed":ex["seed"],"template_ids":sorted(set(f["template_id"] for f in ex["facts"])),"a_triples":sorted(a),"b_triples":sorted(b),"raw_model_outputs":raw,"answer_a":aa,"answer_b":ba,"gold_answer":ex["gold_answer"],"gold_triples":ex["gold_triples"],"a_exact":aa==[ex["gold_answer"]],"b_exact":ba==[ex["gold_answer"]]})
    elapsed=time.perf_counter()-start; (out/"predictions.jsonl").write_text("".join(json.dumps(x,sort_keys=True)+"\n" for x in rows))
    try:
        import psutil; peak=psutil.Process().memory_info().rss
    except Exception: peak=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024
    env={"python":sys.version,"platform":platform.platform(),"processor":platform.processor(),"cpu_count":os.cpu_count(),"torch":torch.__version__,"transformers":__import__("transformers").__version__,"threads":torch.get_num_threads(),"dtype":"model default","backend":"PyTorch CPU","batch_size":1,"model_id":MODEL_ID,"model_revision":MODEL_REVISION,"input_sha256":sha(inp),"prompt_sha256":hashlib.sha256(prompt_for("EXAMPLE SENTENCE").encode()).hexdigest(),"runner_sha256":sha(__file__),"wall_seconds":elapsed,"facts_per_second":total/elapsed,"generated_tokens":n_tokens,"valid_fact_outputs":valid,"total_fact_outputs":total,"peak_rss_bytes":peak}
    (out/"environment.json").write_text(json.dumps(env,indent=2,sort_keys=True)+"\n"); print(json.dumps(env,indent=2))
if __name__=="__main__": main()
