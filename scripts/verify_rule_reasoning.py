#!/usr/bin/env python3
"""Mechanics checks for the synthetic positive-Horn R3 scaffold."""

from __future__ import annotations

import hashlib
import json
import platform
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments" / "rule_reasoning"))

from core import Atom, Rule, closure, instantiate, make_theory, manifest, parse_surface_a, reference_closure


def main() -> int:
    fixtures = [
        ((), ()),
        ((Atom("p", ("a", "b")),), ()),
        ((Atom("p", ("a", "b")), Atom("q", ("b", "c"))),
         (Rule((Atom("p", ("a", "b")), Atom("q", ("b", "c"))), Atom("r", ("a", "c"))),)),
        ((Atom("p", ("a", "b")), Atom("q", ("b", "c"))), (
            Rule((Atom("p", ("a", "b")), Atom("q", ("b", "c"))), Atom("r", ("a", "c"))),
            Rule((Atom("r", ("a", "c")),), Atom("s", ("a", "c"))),
        )),
        ((Atom("p", ("a", "b")),), (
            Rule((Atom("p", ("a", "b")),), Atom("q", ("a", "b"))),
            Rule((Atom("q", ("a", "b")),), Atom("p", ("a", "b"))),
        )),
    ]
    checked = 0
    for facts, rules in fixtures:
        assert closure(facts, rules) == reference_closure(facts, rules)
        checked += 1

    generated = []
    parser_exact = 0
    for split, n in (("train", 40), ("validation", 12), ("test", 20)):
        generated.extend(make_theory(20261204, split, i, split) for i in range(n))
    for t in generated:
        assert t.answer == (t.query in closure(t.facts, t.rules))
        assert t.answer == (t.query in reference_closure(t.facts, t.rules))
        parsed_facts, parsed_schemas, parsed_query = parse_surface_a(t.surface)
        domain = sorted({arg for fact in parsed_facts for arg in fact.args})
        assert parsed_facts == t.facts
        assert parsed_query == t.query
        assert instantiate(parsed_schemas, domain) == t.rules
        parser_exact += 1
        assert len(t.surface) < 1600
        checked += 1
    ids = [t.theory_id for t in generated]
    assert len(ids) == len(set(ids))
    id_sets = [{t.theory_id for t in generated if t.split == s} for s in ("train", "validation", "test")]
    assert not (id_sets[0] & id_sets[1] or id_sets[0] & id_sets[2] or id_sets[1] & id_sets[2])
    # Held-out split-specific surface templates are disjoint by construction.
    first = [next(t.surface for t in generated if t.split == s) for s in ("train", "validation", "test")]
    assert "It is known" in first[0] and "record states" in first[1] and "observed the" in first[2]
    payload = manifest(generated)
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    digest = hashlib.sha256(canonical).hexdigest()
    outdir = ROOT / "results" / "rule_reasoning_scaffold_20261204"
    outdir.mkdir(parents=True, exist_ok=True)
    (outdir / "sample_manifest.json").write_bytes(canonical + b"\n")
    summary = {
        "status": "PASS_MECHANICS_ONLY",
        "reference_fixtures": len(fixtures),
        "generated_theories": len(generated),
        "parser_a_exact_structure": parser_exact,
        "split_counts": {s: sum(t.split == s for t in generated) for s in ("train", "validation", "test")},
        "assertions": checked,
        "manifest_sha256": digest,
        "python": platform.python_version(),
        "platform": platform.platform(),
        "seed": 20261204,
        "output": "results/rule_reasoning_scaffold_20261204/sample_manifest.json",
        "evidence_scope": "synthetic deterministic mechanics; no parser, teacher, student, H1, H2, H3, or historical claim",
    }
    (outdir / "mechanics_summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
