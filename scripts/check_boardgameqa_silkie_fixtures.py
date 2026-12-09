#!/usr/bin/env python3
"""Outcome-only cross-check of authored ground fixtures against pinned Silkie.

This is not a DL(∂_{||}) implementation and does not read benchmark data.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
import subprocess
import sys
import tempfile
from pathlib import Path

PINNED_COMMIT = "d74187b5807e9f7a284e7540cff393e7c12e81f9"

CASES = {
    "F1_fact": {
        "rules": "",
        "facts": "-> bird(t)\n",
        "queries": ["bird(t)", "-bird(t)"],
        "expected": ["PROVED", "DISPROVED"],
        "settings": {"teamDefeat": True, "ambiguityPropagation": True},
    },
    "F2_default": {
        "rules": "r1: bird(t) => flies(t)\n",
        "facts": "-> bird(t)\n",
        "queries": ["flies(t)"],
        "expected": ["PROVED"],
        "settings": {"teamDefeat": True, "ambiguityPropagation": True},
    },
    "F3_priority": {
        "rules": (
            "r1: bird(t) => flies(t)\n"
            "r2: penguin(t) => -flies(t)\n"
            "r3: penguin(t) -> bird(t)\n"
            "r2 > r1\n"
        ),
        "facts": "-> penguin(t)\n",
        "queries": ["flies(t)"],
        "expected": ["DISPROVED"],
        "settings": {"teamDefeat": True, "ambiguityPropagation": True},
    },
    "F4_tied_conflict": {
        "rules": "r1: a(x) => q(x)\nr2: b(x) => -q(x)\n",
        "facts": "-> a(x)\n-> b(x)\n",
        "queries": ["q(x)", "-q(x)"],
        "expected": ["UNKNOWN", "UNKNOWN"],
        "settings": {"teamDefeat": True, "ambiguityPropagation": True},
    },
    "F5_team_defeat": {
        "rules": (
            "r1: a(x) => q(x)\nr2: b(x) => q(x)\n"
            "s1: c(x) => -q(x)\ns2: d(x) => -q(x)\n"
            "r1 > s1\nr2 > s2\n"
        ),
        "facts": "-> a(x)\n-> b(x)\n-> c(x)\n-> d(x)\n",
        "queries": ["q(x)"],
        "expected": ["PROVED"],
        "settings": {"teamDefeat": True, "ambiguityPropagation": True},
    },
    "F6_ambiguity_propagation": {
        "rules": (
            "r1: quaker(nixon) => pacifist(nixon)\n"
            "r2: republican(nixon) => -pacifist(nixon)\n"
            "r3: pacifist(nixon) => -continues_war(nixon)\n"
            "r4: republican(nixon) => continues_war(nixon)\n"
        ),
        "facts": "-> quaker(nixon)\n-> republican(nixon)\n",
        "queries": ["continues_war(nixon)"],
        "expected": ["UNKNOWN"],
        "settings": {"teamDefeat": True, "ambiguityPropagation": True},
    },
    "F7_existential_witness": {
        "rules": "r1: p(?x,a) => q(c)\n",
        "facts": "-> p(x2,a)\n",
        "queries": ["q(c)"],
        "expected": ["PROVED"],
        "settings": {"teamDefeat": True, "ambiguityPropagation": True},
    },
    "F7_existential_no_witness": {
        "rules": "r1: p(?x,a) => q(c)\n",
        "facts": "",
        "queries": ["q(c)"],
        "expected": ["UNKNOWN"],
        "settings": {"teamDefeat": True, "ambiguityPropagation": True},
    },
    "F8_defeater_blocks_only": {
        "rules": "r1: a(x) => q(x)\nd1: b(x) ~> -q(x)\n",
        "facts": "-> a(x)\n-> b(x)\n",
        "queries": ["q(x)", "-q(x)"],
        "expected": ["UNKNOWN", "UNKNOWN"],
        "settings": {"teamDefeat": True, "ambiguityPropagation": True},
    },
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def classify(literal: tuple[str, str, str], proved: set[tuple[str, str, str]]) -> str:
    pred, arg1, arg2 = literal
    if literal in proved:
        return "PROVED"
    complement = (pred[1:] if pred.startswith("-") else "-" + pred, arg1, arg2)
    if complement in proved:
        return "DISPROVED"
    return "UNKNOWN"


def run_case(
    engine,
    name: str,
    case: dict,
    settings: dict | None = None,
    expected_override: list[str] | None = None,
) -> dict:
    with tempfile.TemporaryDirectory(prefix="boardgameqa-silkie-") as td:
        rule_path = Path(td) / "rules.dfl"
        fact_path = Path(td) / "facts.dfl"
        rule_path.write_text(case["rules"], encoding="utf-8")
        fact_path.write_text(case["facts"], encoding="utf-8")
        rules = engine.loadDFLRules(str(rule_path))
        facts = engine.loadDFLFacts(str(fact_path))
        theory, _, i2s, _ = engine.buildTheory(rules, facts, {}, debugTheory=True)
        flags = settings or case["settings"]
        raw = engine.idx2strConclusions(
            engine.dflInference(theory, **flags), i2s
        )
        proved = set(raw.defeasiblyProvable)
        queries = {}
        expected_labels = expected_override or case["expected"]
        for query_text, expected in zip(case["queries"], expected_labels, strict=True):
            query = engine.readTerm(query_text)
            observed = classify(query, proved)
            queries[query_text] = {
                "expected": expected,
                "observed": observed,
                "match": observed == expected,
            }
        return {
            "case": name,
            "settings": flags,
            "query_results": queries,
            "defeasibly_provable": sorted(proved),
            "supportable": sorted(raw.supportable),
            "unsupportable": sorted(raw.unsupportable),
        }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--silkie-path", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root = args.silkie_path.resolve()
    commit = subprocess.check_output(
        ["git", "-C", str(root), "rev-parse", "HEAD"], text=True
    ).strip()
    if commit != PINNED_COMMIT:
        raise SystemExit(f"Silkie commit mismatch: expected {PINNED_COMMIT}, got {commit}")
    sys.path.insert(0, str(root / "src"))
    import silkie.silkie as engine

    source = root / "src/silkie/silkie.py"
    license_file = root / "LICENSE"
    rows = [run_case(engine, name, case) for name, case in CASES.items()]
    team_case = CASES["F5_team_defeat"]
    rows.append(run_case(
        engine,
        "F5_individual_defeat_sensitivity",
        team_case,
        {"teamDefeat": False, "ambiguityPropagation": True},
        ["UNKNOWN"],
    ))
    block_case = CASES["F6_ambiguity_propagation"]
    rows.append(run_case(
        engine,
        "F6_ambiguity_blocking_sensitivity",
        block_case,
        {"teamDefeat": True, "ambiguityPropagation": False},
        ["PROVED"],
    ))
    output = {
        "status": "PASS_FIXTURE_OUTCOME_CROSSCHECK" if all(
            all(q["match"] for q in row["query_results"].values())
            for row in rows
        ) else "FAIL_FIXTURE_OUTCOME_CROSSCHECK",
        "scope": "authored ground fixtures only; no BoardgameQA data",
        "implementation": "mpomarlan/silkie; Billington defeasible-logic variants",
        "exact_DL_partial_parallel_equivalence": "NOT_ESTABLISHED",
        "commit": commit,
        "python": platform.python_version(),
        "license_file_sha256": sha256(license_file),
        "source_file_sha256": sha256(source),
        "default_mode": {"teamDefeat": True, "ambiguityPropagation": True},
        "rows": rows,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(output, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"status": output["status"], "cases": len(rows), "output": str(args.output)}, sort_keys=True))
    if output["status"] != "PASS_FIXTURE_OUTCOME_CROSSCHECK":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
