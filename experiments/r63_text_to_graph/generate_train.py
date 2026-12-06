#!/usr/bin/env python3
"""Generate the R63 train-only synthetic text-to-graph screen."""
from __future__ import annotations
import argparse, hashlib, itertools, json, random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "experiments/r63_text_to_graph/template_manifest_v1.json"
RELATIONS = ("contains", "precedes", "assigned_to", "derived_from")
RULES = (
    ("contains", "precedes", "derived_from"),
    ("assigned_to", "contains", "derived_from"),
    ("precedes", "assigned_to", "contains"),
)

def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

def render(template: str, a: str, b: str) -> str:
    return template.format(a=a, b=b)

def make_row(index: int, seed: int, fact_family: int, rule_family: int,
             query_family: int, manifest: dict) -> dict:
    rng = random.Random(f"r63-v1:{seed}:{index}")
    prefix = f"tr{seed % 10000:04d}_{index:06d}_"
    ents = [prefix + f"e{i}" for i in range(8)]
    r1, r2, rh = RULES[index % len(RULES)]
    distractors = [("contains", ents[3], ents[4]), ("precedes", ents[5], ents[6]),
                   ("assigned_to", ents[6], ents[7]), ("derived_from", ents[4], ents[5])]
    rng.shuffle(distractors)
    # Alternate relation direction without changing the named rule schema.
    if (index // len(RELATIONS)) % 2:
        facts = [(r1, ents[1], ents[0]), (r2, ents[2], ents[1])]
        path_head, path_tail = ents[2], ents[0]
    else:
        facts = [(r1, ents[0], ents[1]), (r2, ents[1], ents[2])]
        path_head, path_tail = ents[0], ents[2]
    facts.extend(distractors)
    positive = index % 2 == 0
    derived = (rh, path_head, path_tail)
    candidates = [(rh, a, b) for a, b in itertools.permutations(ents, 2)]
    query = rng.choice([derived] if positive else [q for q in candidates if q != derived])
    texts = []
    for rel, left, right in facts:
        tid = fact_family
        text = manifest["fact_templates"][rel][tid].format(a=left, b=right)
        texts.append({"text": text, "gold_edge": [rel, left, right], "template_id": tid})
    rule_text = manifest["rule_templates"][rule_family].format(p1=r1, p2=r2, p3=rh)
    query_text = manifest["query_templates"][query_family].format(p=query[0], a=query[1], b=query[2])
    return {"id": hashlib.sha256(f"{seed}:{index}".encode()).hexdigest()[:20],
            "split": "train", "seed": seed,
            "families": {"fact": fact_family, "rule": rule_family, "query": query_family},
            "entities": ents, "facts": texts,
            "rule": {"text": rule_text, "template_id": rule_family,
                     "body": [[r1, "X", "Y"], [r2, "Y", "Z"]], "head": [rh, "X", "Z"]},
            "query": {"text": query_text, "template_id": query_family, "atom": list(query)},
            "answer": "TRUE" if positive else "UNKNOWN", "proof_depth": 1 if positive else 0}

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--output', required=True); ap.add_argument('--count', type=int, default=12000); ap.add_argument('--seed',type=int,default=6301)
    a=ap.parse_args(); m=json.loads(MANIFEST.read_text())
    out=Path(a.output); out.parent.mkdir(parents=True,exist_ok=True)
    # Train-only screen intentionally uses lineage IDs 0..7. Later splits must
    # use a separately frozen generator namespace and IDs 8..15.
    rows=[make_row(i,a.seed,i%8,(i//8)%8,(i//64)%8,m) for i in range(a.count)]
    with out.open('w') as f:
        for row in rows: f.write(json.dumps(row,sort_keys=True)+'\n')
    print(json.dumps({"rows":len(rows),"output":str(out),"sha256":digest(out),
                      "manifest_sha256":digest(MANIFEST),"seeds":[a.seed],
                      "family_coverage":{key:sorted({r['families'][key] for r in rows}) for key in ('fact','rule','query')},
                      "labels":{label:sum(r['answer']==label for r in rows) for label in ('TRUE','UNKNOWN')}},sort_keys=True))
if __name__=='__main__': main()
