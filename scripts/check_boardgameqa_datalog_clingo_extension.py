#!/usr/bin/env python3
"""Run preregistered F9/F10 defeater-boundary cases through c1-c8 and clingo."""
from __future__ import annotations

import argparse
import hashlib
import importlib
import json
import platform
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments" / "boardgameqa_dl_parallel"))
from oracle import Literal as L, Rule as R, Theory, classify, compute_closures  # noqa: E402
from check_boardgameqa_datalog_clingo_fixtures import (  # noqa: E402
    asp_strata, build_program, is_hierarchical,
)


@dataclass(frozen=True)
class Case:
    name: str
    theory: Theory
    queries: tuple[tuple[L, str], ...]
    expected_closures: dict[str, list[str]]


def cases() -> list[Case]:
    a, b = L("a", ("x",)), L("b", ("x",))
    q, nq = L("q", ("x",)), L("q", ("x",), True)
    return [
        Case(
            "F9_superior_rule_defeats_applicable_defeater",
            Theory(frozenset({a, b}), (
                R("r1", (a,), q), R("d1", (b,), nq, "defeater"),
            ), frozenset({("r1", "d1")})),
            ((q, "PROVED"), (nq, "DISPROVED")),
            {
                "definitely": ["a(x)", "b(x)"],
                "lambda": ["a(x)", "b(x)", "q(x)"],
                "defeasibly": ["a(x)", "b(x)", "q(x)"],
            },
        ),
        Case(
            "F10_unsupported_opponent_body",
            Theory(frozenset({a}), (
                R("r1", (a,), q), R("r2", (b,), nq),
            )),
            ((q, "PROVED"), (nq, "DISPROVED")),
            {
                "definitely": ["a(x)"],
                "lambda": ["a(x)", "q(x)"],
                "defeasibly": ["a(x)", "q(x)"],
            },
        ),
    ]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--clingo-path", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    sys.path.insert(0, str(args.clingo_path.resolve()))
    clingo = importlib.import_module("clingo")
    cases_out = []
    for case in cases():
        program, ids = build_program(case.theory)
        stratified = asp_strata(program) is not None
        hierarchy = is_hierarchical(case.theory)
        ctl = clingo.Control(["0", "--warn=none"])
        ctl.add("base", [], program)
        ctl.ground([("base", [])])
        shown_models = []
        with ctl.solve(yield_=True) as handle:
            for model in handle:
                shown_models.append({str(atom) for atom in model.symbols(shown=True)})
        decoded = []
        for shown in shown_models:
            closures = {}
            for tag in ("definitely", "lambda", "defeasibly"):
                prefix = f"{tag}("
                atom_ids = {item[len(prefix):-1] for item in shown if item.startswith(prefix)}
                closures[tag] = sorted(str(lit) for lit, lid in ids.items() if lid in atom_ids)
            decoded.append(closures)
        direct = compute_closures(case.theory)
        direct_closures = {
            "definitely": sorted(map(str, direct.delta)),
            "lambda": sorted(map(str, direct.lambda_support)),
            "defeasibly": sorted(map(str, direct.defeasible)),
        }
        unique = decoded[0] if len(decoded) == 1 else None
        query_rows = {}
        for query, expected in case.queries:
            direct_label = classify(query, direct.defeasible)
            clingo_label = (
                "PROVED" if unique and str(query) in unique["defeasibly"]
                else "DISPROVED" if unique and str(query.complement()) in unique["defeasibly"]
                else "UNKNOWN" if unique else "NOT_COMPUTED"
            )
            query_rows[str(query)] = {
                "expected": expected,
                "direct": direct_label,
                "clingo": clingo_label,
                "match": direct_label == expected and clingo_label == expected,
            }
        cases_out.append({
            "case": case.name,
            "input_hierarchical": hierarchy,
            "compiled_ground_program_stratified": stratified,
            "stable_model_count": len(decoded),
            "hand_expected_closures": case.expected_closures,
            "direct_closures": direct_closures,
            "clingo_closures": unique,
            "closure_match": direct_closures == case.expected_closures and unique == case.expected_closures,
            "queries": query_rows,
            "asp_program": program,
        })
    passed = all(
        row["input_hierarchical"] and row["compiled_ground_program_stratified"]
        and row["stable_model_count"] == 1 and row["closure_match"]
        and all(q["match"] for q in row["queries"].values())
        for row in cases_out
    )
    source = Path(importlib.import_module("clingo").__file__).resolve()
    output = {
        "status": "PASS_PREREGISTERED_BOUNDARY_EXTENSION" if passed else "FAIL_OR_INCONCLUSIVE_BOUNDARY_EXTENSION",
        "preregistration": "research/BOARDGAMEQA_DATALOG_EXTENSION_PREREG_20261209.md",
        "scope": "two preregistered finite-ground hierarchical theories; no BoardgameQA data",
        "h_t_d_c_u": {
            "H": "Direct closure and c1-c8/clingo agree on superior-defeater and unsupported-opponent boundaries.",
            "T": "Run F9 and F10 through direct closures and ground c1-c8; compare three closures, q/¬q labels, stratification and stable-model count.",
            "D": "Each case must be stratified, have exactly one model, and match hand expectations and direct closures.",
            "C": "Hand encodings and direct implementation may share an interpretation error; clingo independently executes the c1-c8 translation but is not a human review.",
            "U": "Two small theories only; no variables, cyclic theories, dataset mapping, performance or H1/H2/H3 evaluation.",
        },
        "python": platform.python_version(),
        "clingo": clingo.__version__,
        "clingo_package_path": str(source),
        "clingo_init_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        "git_head_at_run": subprocess.check_output(["git", "-C", str(ROOT), "rev-parse", "HEAD"], text=True).strip(),
        "runner_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "cases": cases_out,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(output, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"status": output["status"], "cases": len(cases_out), "output": str(args.output)}, sort_keys=True))
    if not passed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
