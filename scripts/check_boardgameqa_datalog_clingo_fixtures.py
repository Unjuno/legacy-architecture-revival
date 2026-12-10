#!/usr/bin/env python3
"""Execute Maher's ground c1-c8 metaprogram with clingo on authored fixtures.

The runner also checks each generated ground program for stratification at the
ground-atom dependency level. For stratified normal programs, stable and
well-founded semantics coincide. This is an independent execution route, not
a benchmark evaluator.
"""
from __future__ import annotations

import argparse
import importlib
import json
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments" / "boardgameqa_dl_parallel"))
from oracle import Literal as L, Rule as R, Theory, classify, compute_closures  # noqa: E402


@dataclass(frozen=True)
class Case:
    name: str
    theory: Theory
    queries: tuple[tuple[L, str], ...]


def lit(pred: str, *args: str, neg: bool = False) -> L:
    return L(pred, tuple(args), neg)


def cases() -> list[Case]:
    bird, not_bird = lit("bird", "t"), lit("bird", "t", neg=True)
    penguin, flies, no_flies = lit("penguin", "t"), lit("flies", "t"), lit("flies", "t", neg=True)
    a, b, q, nq = lit("a", "x"), lit("b", "x"), lit("q", "x"), lit("q", "x", neg=True)
    quaker, republican = lit("quaker", "nixon"), lit("republican", "nixon")
    pacifist = lit("pacifist", "nixon")
    war, no_war = lit("continues_war", "nixon"), lit("continues_war", "nixon", neg=True)
    return [
        Case("F1_fact", Theory(frozenset({bird}), ()), ((bird, "PROVED"), (not_bird, "DISPROVED"))),
        Case("F2_default", Theory(frozenset({bird}), (R("r1", (bird,), flies),)), ((flies, "PROVED"),)),
        Case("F3_priority", Theory(frozenset({penguin}), (
            R("r1", (bird,), flies), R("r2", (penguin,), no_flies),
            R("r3", (penguin,), bird, "strict"),
        ), frozenset({("r2", "r1")})), ((flies, "DISPROVED"),)),
        Case("F4_tied_conflict", Theory(frozenset({a, b}), (
            R("r1", (a,), q), R("r2", (b,), nq),
        )), ((q, "UNKNOWN"), (nq, "UNKNOWN"))),
        Case("F5_team_defeat", Theory(frozenset({lit(p, "x") for p in ("a", "b", "c", "d")}), (
            R("r1", (a,), q), R("r2", (b,), q), R("s1", (lit("c", "x"),), nq), R("s2", (lit("d", "x"),), nq),
        ), frozenset({("r1", "s1"), ("r2", "s2")})), ((q, "PROVED"),)),
        Case("F6_ambiguity_propagation", Theory(frozenset({quaker, republican}), (
            R("r1", (quaker,), pacifist), R("r2", (republican,), pacifist.complement()),
            R("r3", (pacifist,), no_war), R("r4", (republican,), war),
        )), ((war, "UNKNOWN"),)),
        Case("F7_existential_witness_finite_expansion", Theory(frozenset({lit("p", "x2", "a")}), (
            R("r_x1", (lit("p", "x1", "a"),), lit("q", "c")),
            R("r_x2", (lit("p", "x2", "a"),), lit("q", "c")),
        )), ((lit("q", "c"), "PROVED"),)),
        Case("F7_existential_no_witness", Theory(frozenset(), (
            R("r_x1", (lit("p", "x1", "a"),), lit("q", "c")),
            R("r_x2", (lit("p", "x2", "a"),), lit("q", "c")),
        )), ((lit("q", "c"), "UNKNOWN"),)),
        Case("F8_defeater_blocks_only", Theory(frozenset({a, b}), (
            R("r1", (a,), q), R("d1", (b,), nq, "defeater"),
        )), ((q, "UNKNOWN"), (nq, "UNKNOWN"))),
    ]


def is_hierarchical(theory: Theory) -> bool:
    graph: dict[str, set[str]] = {}
    for rule in theory.rules:
        head = rule.head.predicate
        graph.setdefault(head, set())
        for body in rule.body:
            graph.setdefault(body.predicate, set()).add(head)
    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(node: str) -> bool:
        if node in visiting:
            return False
        if node in visited:
            return True
        visiting.add(node)
        for child in graph[node]:
            if not visit(child):
                return False
        visiting.remove(node)
        visited.add(node)
        return True

    return all(visit(node) for node in graph)


def _atom(literal: L, ids: dict[L, str]) -> str:
    return ids[literal]


def _clause(head: str, body: list[str]) -> str:
    return head + (" :- " + ", ".join(body) if body else "") + "."


def build_program(theory: Theory) -> tuple[str, dict[L, str]]:
    literals = set(theory.facts)
    for rule in theory.rules:
        literals.add(rule.head)
        literals.add(rule.head.complement())
        literals.update(rule.body)
        literals.update(x.complement() for x in rule.body)
    ordered_literals = sorted(literals, key=str)
    ids = {literal: f"l{i}" for i, literal in enumerate(ordered_literals)}
    rids = {rule.rule_id: f"r{i}" for i, rule in enumerate(theory.rules)}
    lines: list[str] = []
    for fact in sorted(theory.facts, key=str):
        lines.append(f"fact({_atom(fact, ids)}).")
    for superior, inferior in sorted(theory.superiority):
        lines.append(f"sup({rids[superior]},{rids[inferior]}).")
    # c1-c2: definite closure Δ.
    for fact in sorted(theory.facts, key=str):
        lines.append(_clause(f"definitely({_atom(fact, ids)})", [f"fact({_atom(fact, ids)})"]))
    for i, rule in enumerate(theory.rules):
        if rule.kind == "strict":
            lines.append(_clause(
                f"definitely({_atom(rule.head, ids)})",
                [f"definitely({_atom(body, ids)})" for body in rule.body],
            ))
    # c3-c4: support closure λ, excluding defeaters as rule heads.
    for literal in ordered_literals:
        lines.append(_clause(f"lambda({_atom(literal, ids)})", [f"definitely({_atom(literal, ids)})"]))
    sd_rules = [r for r in theory.rules if r.kind in ("strict", "defeasible")]
    for rule in sd_rules:
        body = [f"lambda({_atom(lit, ids)})" for lit in rule.body]
        body += [f"not definitely({_atom(rule.head.complement(), ids)})"]
        lines.append(_clause(f"lambda({_atom(rule.head, ids)})", body))
    # c5-c6: defeasible closure ∂||.
    for literal in ordered_literals:
        lines.append(_clause(f"defeasibly({_atom(literal, ids)})", [f"definitely({_atom(literal, ids)})"]))
    for rule in sd_rules:
        body = [f"defeasibly({_atom(lit, ids)})" for lit in rule.body]
        body += [
            f"not definitely({_atom(rule.head.complement(), ids)})",
            f"not overruled({_atom(rule.head, ids)})",
        ]
        lines.append(_clause(f"defeasibly({_atom(rule.head, ids)})", body))
    # c7: every rule type, including a defeater, may overrule an opposing head.
    for opponent in theory.rules:
        head_to_overrule = opponent.head.complement()
        body = [f"lambda({_atom(lit, ids)})" for lit in opponent.body]
        body.append(f"not defeated({rids[opponent.rule_id]})")
        lines.append(_clause(f"overruled({_atom(head_to_overrule, ids)})", body))
    # c8: only strict/defeasible rules can defeat an opponent, by superiority.
    by_id = {r.rule_id: r for r in theory.rules}
    for superior_id, inferior_id in sorted(theory.superiority):
        superior, inferior = by_id[superior_id], by_id[inferior_id]
        if superior.kind not in ("strict", "defeasible"):
            continue
        if superior.head != inferior.head.complement():
            continue
        body = [f"defeasibly({_atom(lit, ids)})" for lit in superior.body]
        lines.append(_clause(f"defeated({rids[inferior_id]})", body))
    lines += ["#show definitely/1.", "#show lambda/1.", "#show defeasibly/1."]
    return "\n".join(lines) + "\n", ids


def asp_strata(program: str) -> dict[str, int] | None:
    """Return a valid ground-atom stratification, or None if a negative cycle exists."""
    edges: list[tuple[str, str, int]] = []
    atoms: set[str] = set()
    for raw in program.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        head_text, sep, body_text = line[:-1].partition(" :- ")
        head = head_text
        atoms.add(head)
        if not sep:
            continue
        for item in body_text.split(", "):
            negative = item.startswith("not ")
            atom = item[4:] if negative else item
            body_atom = atom
            atoms.add(body_atom)
            # Head strata must be >= positive dependencies and > negative ones.
            edges.append((head, body_atom, int(negative)))
    strata = {atom: 0 for atom in atoms}
    for iteration in range(len(atoms)):
        changed = False
        for head, body, increment in edges:
            required = strata[body] + increment
            if strata[head] < required:
                strata[head] = required
                changed = True
        if not changed:
            return strata
        if iteration == len(atoms) - 1:
            return None
    return strata


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--clingo-path", type=Path, required=True,
                        help="directory containing the pinned clingo Python package")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    sys.path.insert(0, str(args.clingo_path.resolve()))
    clingo = importlib.import_module("clingo")
    cases_out = []
    for case in cases():
        hierarchical = is_hierarchical(case.theory)
        program, ids = build_program(case.theory)
        strata = asp_strata(program)
        ctl = clingo.Control(["0", "--warn=none"])
        ctl.add("base", [], program)
        ctl.ground([("base", [])])
        stable_models = []
        # clingo Model handles expire as soon as iteration advances; copy the
        # shown symbols while each model is still live to avoid stale FFI data.
        with ctl.solve(yield_=True) as handle:
            for model in handle:
                shown = {str(atom) for atom in model.symbols(shown=True)}
                stable_models.append(shown)
        decoded_models = []
        for shown in stable_models:
            closures = {}
            for tag in ("definitely", "lambda", "defeasibly"):
                prefix = f"{tag}("
                atom_ids = {item[len(prefix):-1] for item in shown if item.startswith(prefix)}
                closures[tag] = sorted(str(lit) for lit, lid in ids.items() if lid in atom_ids)
            decoded_models.append(closures)
        direct = compute_closures(case.theory)
        expected_direct = {
            "definitely": sorted(map(str, direct.delta)),
            "lambda": sorted(map(str, direct.lambda_support)),
            "defeasibly": sorted(map(str, direct.defeasible)),
        }
        unique_model = decoded_models[0] if len(decoded_models) == 1 else None
        comparisons = {}
        for query, expected_label in case.queries:
            observed_label = classify(query, direct.defeasible)
            comparisons[str(query)] = {
                "expected_label": expected_label,
                "direct_oracle_label": observed_label,
                "direct_label_match": observed_label == expected_label,
                "clingo_label": (
                    "PROVED" if unique_model and str(query) in unique_model["defeasibly"]
                    else "DISPROVED" if unique_model and str(query.complement()) in unique_model["defeasibly"]
                    else "UNKNOWN" if unique_model else "NOT_COMPUTED_MULTIPLE_OR_NO_MODEL"
                ),
            }
        cases_out.append({
            "case": case.name,
            "hierarchical_input_graph": hierarchical,
            "compiled_program_stratified": strata is not None,
            "ground_atom_strata": strata,
            "stable_model_count": len(stable_models),
            "stable_models": decoded_models,
            "direct_closures": expected_direct,
            "closures_match_if_unique": unique_model == expected_direct if unique_model else None,
            "queries": comparisons,
            "asp_program": program,
        })
    all_ok = all(
        row["hierarchical_input_graph"]
        and row["compiled_program_stratified"]
        and row["stable_model_count"] == 1
        and row["closures_match_if_unique"]
        and all(q["direct_label_match"] and q["clingo_label"] == q["expected_label"]
                for q in row["queries"].values())
        for row in cases_out
    )
    output = {
        "status": "PASS_HIERARCHICAL_C1_C8_CROSSCHECK" if all_ok else "FAIL_OR_INCONCLUSIVE_C1_C8_CROSSCHECK",
        "scope": "authored finite-ground hierarchical theories only; no BoardgameQA data",
        "semantics": "Maher 2021/2023 c1-c8 metaprogram, executed with clingo stable-model semantics",
        "stable_to_wfs_note": "A signed predicate-dependency checker verifies that each generated ground c1-c8 program has no negative cycle and assigns an explicit stratum to every predicate. For stratified normal logic programs, stable and well-founded semantics coincide; each observed stable model therefore supplies the generated program's exact well-founded result for this suite.",
        "clingo": clingo.__version__,
        "cases": cases_out,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(output, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"status": output["status"], "cases": len(cases_out),
                      "unique_models": sum(r["stable_model_count"] == 1 for r in cases_out),
                      "output": str(args.output)}, sort_keys=True))
    if not all_ok:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
