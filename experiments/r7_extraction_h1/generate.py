#!/usr/bin/env python3
"""Deterministic synthetic nonce-entity graph generator for R7 H1."""
from __future__ import annotations
import argparse, hashlib, json, random
from pathlib import Path

RELATIONS = {
    "parent_of": [
        ("{s} is the parent of {o}.", "parent of"),
        ("{s} is a parent to {o}.", "parent to"),
        ("The child of {s} is {o}.", "child of"),
        ("{s} raised {o}.", "raised"),
        ("{o} was born to {s}.", "born to"),
        ("{s} is {o}'s mother.", "mother"),
    ],
    "capital_of": [
        ("{s} is the capital of {o}.", "capital of"),
        ("{s} is the capital city of {o}.", "capital city of"),
        ("The seat of government for {o} is {s}.", "seat of government"),
        ("{o}'s government is based in {s}.", "government is based"),
        ("{s} serves as the national capital for {o}.", "national capital"),
        ("The country {o} has {s} as its chief city.", "chief city"),
    ],
    "works_for": [
        ("{s} works for {o}.", "works for"),
        ("{s} is employed by {o}.", "employed by"),
        ("{o} employs {s}.", "employs"),
        ("{s} is on the payroll of {o}.", "payroll of"),
        ("{s} joined the staff at {o}.", "staff at"),
        ("{o} hired {s}.", "hired"),
    ],
    "located_in": [
        ("{s} is located in {o}.", "located in"),
        ("{s} lies within {o}.", "lies within"),
        ("{o} contains {s}.", "contains"),
        ("{s} can be found inside {o}.", "found inside"),
        ("{s} is situated within the boundaries of {o}.", "situated within"),
        ("{o} includes the place called {s}.", "includes the place"),
    ],
}
LABELS = {
    "parent_of": "X is a parent of child Y (directed from parent to child)",
    "capital_of": "city X is the capital city of country Y",
    "works_for": "person X works for organization Y",
    "located_in": "place X is geographically inside place Y",
}
SEEDS = [11, 23, 37, 41, 59]


def digest_obj(x):
    return hashlib.sha256(json.dumps(x, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def name(rng):
    alphabet = "bcdfghjklmnpqrstvwxz"
    vowels = "aeiou"
    return "".join(rng.choice(alphabet) + rng.choice(vowels) for _ in range(3)).capitalize()


def make_example(rng, seed, idx, split):
    depth = rng.randint(2, 4)
    rels = list(RELATIONS)
    path = [rng.choice(rels) for _ in range(depth)]
    entities = []
    while len(entities) < depth + 4:
        x = name(rng)
        if x not in entities: entities.append(x)
    chain = entities[:depth + 1]
    facts = []
    for j, rel in enumerate(path):
        ti = rng.randrange(2, 6) if split == "test" else rng.randrange(0, 2)
        facts.append({"subject": chain[j], "relation": rel, "object": chain[j + 1], "template_id": ti,
                      "text": RELATIONS[rel][ti][0].format(s=chain[j], o=chain[j + 1])})
    used = {(f["subject"], f["relation"], f["object"]) for f in facts}
    # Reject any distractor that introduces a second answer to the registered path.
    attempts=0
    while len(facts) < depth + 4:
        attempts+=1
        if attempts>10000: raise RuntimeError("could not sample four answer-preserving distractors")
        rel = rng.choice(rels); s, o = rng.sample(entities, 2); triple = (s, rel, o)
        if triple in used: continue
        candidate=[*facts,{"subject":s,"relation":rel,"object":o}]
        if path_answers([(f["subject"],f["relation"],f["object"]) for f in candidate], chain[0], path) != {chain[-1]}: continue
        ti = rng.randrange(2, 6) if split == "test" else rng.randrange(0, 2)
        used.add(triple)
        facts.append({"subject": s, "relation": rel, "object": o, "template_id": ti,
                      "text": RELATIONS[rel][ti][0].format(s=s, o=o)})
    rng.shuffle(facts)
    return {"example_id": f"{split}-{seed}-{idx:04d}", "seed": seed,
            "entities": entities, "facts": facts, "query": {"start": chain[0], "relations": path},
            "gold_answer": chain[-1], "gold_triples": sorted([ (f["subject"], f["relation"], f["object"]) for f in facts ])}


def path_answers(graph, start, rels):
    states = {start}
    for rel in rels:
        states = {o for s, r, o in graph if r == rel and s in states}
    return states


def build_split(split, seeds, n):
    out=[]
    for seed in seeds:
        rng=random.Random(seed)
        for i in range(n):
            # Keep deterministic retries if distractors accidentally create a second answer.
            ex=make_example(rng, seed, i, split)
            out.append(ex)
    return out


def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--out",required=True); ap.add_argument("--test-per-seed",type=int,default=200); ap.add_argument("--validation",type=int,default=200); ap.add_argument("--validation-seed",type=int,default=20261207)
    a=ap.parse_args(); root=Path(a.out); root.mkdir(parents=True,exist_ok=False)
    test=build_split("test",SEEDS,a.test_per_seed)
    val=build_split("validation",[a.validation_seed],a.validation)
    for name_, data in (("test.jsonl",test),("validation.jsonl",val)):
        p=root/name_
        p.write_text("".join(json.dumps(x,sort_keys=True)+"\n" for x in data))
    meta={"generator":"experiments/r7_extraction_h1/generate.py","seeds":SEEDS,"test_per_seed":a.test_per_seed,
          "validation_seed":a.validation_seed,"validation_n":a.validation,"relation_labels":LABELS,
          "template_split":{"train_demo":[0,1],"heldout_evaluation":[2,3,4,5]},
          "files":{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in root.glob("*.jsonl")}}
    (root/"manifest.json").write_text(json.dumps(meta,indent=2,sort_keys=True)+"\n")
    print(json.dumps({"test":len(test),"validation":len(val),"manifest":meta},indent=2))

if __name__=="__main__": main()
