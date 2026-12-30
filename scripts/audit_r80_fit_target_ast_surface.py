#!/usr/bin/env python3
"""Fit-only QUITE target AST inventory using pinned ProbLog parser."""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import re
from decimal import Decimal
from pathlib import Path
from importlib.metadata import version

from problog.program import PrologString

FIT_GROUPS = {"ALARM", "ASIA", "CHILD", "INSURANCE", "MUNIN"}
WRAPPERS = {"evidence", "query"}
PROBABILITY_RE = re.compile(r"(?<![A-Za-z0-9_])([0-9]+(?:\.[0-9]+)?)::")


def file_sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def walk(node):
    yield node
    if isinstance(node, (list, tuple)):
        for child in node:
            yield from walk(child)
        return
    for child in getattr(node, "args", ()):
        yield from walk(child)


def flatten(node, cls_name):
    if type(node).__name__ == cls_name:
        for child in node.args:
            yield from flatten(child, cls_name)
    else:
        yield node


def body_leaves(node):
    if type(node).__name__ == "And":
        for child in node.args:
            yield from body_leaves(child)
    else:
        yield node


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--train-jsonl", type=Path, default=Path("results/r80_quite_h1_schema_archive_20261206_r2/train.jsonl"))
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    source = args.train_jsonl.resolve(strict=True)
    per_kind = collections.defaultdict(collections.Counter)
    signatures = collections.defaultdict(collections.Counter)
    argument_constants = collections.defaultdict(collections.Counter)
    argument_values = collections.defaultdict(lambda: collections.defaultdict(lambda: collections.defaultdict(collections.Counter)))
    root_types = collections.defaultdict(collections.Counter)
    conditional_body_lengths = collections.defaultdict(collections.Counter)
    ad_sizes = collections.defaultdict(collections.Counter)
    probability_precision = collections.Counter()
    ad_residuals = collections.Counter()
    ad_mass_violations = 0
    ad_mass_over_one_rows = []
    total_rows = 0
    parse_errors = []

    for line_no, line in enumerate(source.read_text(encoding="utf-8").splitlines(), 1):
        if not line:
            continue
        row = json.loads(line)
        if row.get("split") != "train" or row.get("group") not in FIT_GROUPS:
            raise ValueError(f"non-fit record at line {line_no}")
        if row.get("kind") not in {"premise", "qe"}:
            raise ValueError(f"unexpected target kind at line {line_no}")
        total_rows += 1
        kind = row["kind"]
        c = per_kind[kind]
        c["rows"] += 1
        try:
            terms = list(PrologString(row["target"]))
            if not terms:
                raise ValueError("empty target")
        except Exception as exc:
            parse_errors.append({"line": line_no, "error": type(exc).__name__})
            continue
        c["top_level_terms"] += len(terms)
        c["max_top_level_terms_per_row"] = max(c["max_top_level_terms_per_row"], len(terms))
        c["target_rows_with_not_token"] += int("not " in row["target"])
        for prob_text in PROBABILITY_RE.findall(row["target"]):
            digits = len(prob_text.split(".", 1)[1]) if "." in prob_text else 0
            probability_precision[str(digits)] += 1
        for term in terms:
            root_types[kind][type(term).__name__] += 1
            for node in walk(term):
                if (type(node).__name__ == "Term" and getattr(node, "functor", None) not in WRAPPERS
                        and (getattr(node, "arity", 0) > 0 or getattr(node, "probability", None) is not None)):
                    sig = f"{node.functor}/{node.arity}"
                    signatures[kind][sig] += 1
                    if node.arity:
                        for position, arg in enumerate(node.args):
                            value = str(arg)
                            argument_values[kind][sig][f"arg{position}"][value] += 1
                            if type(arg).__name__ in {"Constant", "Term"} and getattr(arg, "arity", 0) == 0:
                                argument_constants[kind][value] += 1
            if kind == "premise":
                conditional_root = type(term).__name__ in {"Clause", "AnnotatedDisjunction"}
                if conditional_root:
                    c["conditional_clauses"] += 1
                    leaves = list(body_leaves(term.body))
                    conditional_body_lengths[kind][str(len(leaves))] += 1
                    c["conditional_body_literals"] += len(leaves)
                    c["negated_body_literals"] += sum(type(x).__name__ == "Not" for x in leaves)
                if type(term).__name__ == "AnnotatedDisjunction":
                    outcomes = list(term.heads)
                elif type(term).__name__ == "Or":
                    possible = list(flatten(term, "Or"))
                    outcomes = possible if all(type(x).__name__ == "Term" and getattr(x, "probability", None) is not None for x in possible) else []
                else:
                    outcomes = []
                if outcomes:
                    ad_sizes[kind][str(len(outcomes))] += 1
                    c["annotated_disjunction_groups"] += 1
                    c["annotated_disjunction_outcomes"] += len(outcomes)
                    mass = sum((Decimal(str(x.probability)) for x in outcomes), Decimal("0"))
                    residual = Decimal("1") - mass
                    residual_label = "0" if residual == 0 else format(residual.normalize(), "f")
                    ad_residuals[residual_label] += 1
                    if mass > Decimal("1"):
                        ad_mass_violations += 1
                        ad_mass_over_one_rows.append({
                            "group": row["group"], "subnetwork": row.get("subnetwork"),
                            "record_index": row.get("record_index"),
                            "source_row": line_no, "outcome_probabilities": [str(x.probability) for x in outcomes],
                            "sum": format(mass.normalize(), "f"), "residual": residual_label})
                c["probabilistic_atoms"] += sum(getattr(x, "probability", None) is not None for x in walk(term))
            else:
                if type(term).__name__ == "Term" and getattr(term, "functor", None) == "evidence":
                    c["evidence_facts"] += 1
                    c["negated_evidence_facts"] += int(type(term.args[0]).__name__ == "Not")
                if type(term).__name__ == "Term" and getattr(term, "functor", None) == "query":
                    c["query_terms"] += 1
                    c["negated_query_terms"] += int(type(term.args[0]).__name__ == "Not")
    if parse_errors:
        raise ValueError(f"ProbLog parser errors on fit input: {parse_errors[:5]}")
    output = {"status": "FIT_ONLY_AST_DESCRIPTIVE", "fit_rows": total_rows,
              "problog_version": version("problog"), "source_path": str(source),
              "source_sha256": file_sha(source),
              "scope": "existing train rows only; no development/confirmation/test/model/prediction files",
              "parse_errors": parse_errors,
              "counts_by_kind": {k: dict(v) for k, v in sorted(per_kind.items())},
              "top_level_ast_types_by_kind": {k: dict(v) for k, v in sorted(root_types.items())},
              "predicate_signatures_by_kind": {k: dict(v) for k, v in sorted(signatures.items())},
              "constant_arguments_by_kind": {k: dict(v) for k, v in sorted(argument_constants.items())},
              "argument_values_by_signature_and_position": {
                  kind: {sig: {pos: dict(values) for pos, values in sorted(positions.items())}
                         for sig, positions in sorted(by_sig.items())}
                  for kind, by_sig in sorted(argument_values.items())},
              "conditional_body_length_histogram": {k: dict(v) for k, v in sorted(conditional_body_lengths.items())},
              "ad_outcome_count_histogram": {k: dict(v) for k, v in sorted(ad_sizes.items())},
              "probability_decimal_precision_histogram": dict(sorted(probability_precision.items())),
              "ad_implicit_residual_histogram": dict(sorted(ad_residuals.items())),
              "ad_mass_violations": ad_mass_violations,
              "ad_mass_over_one_fit_rows": ad_mass_over_one_rows,
              "limits": ["AST parser acceptance is not proof the proposed typed IR preserves semantics.",
                         "Counts are descriptive, fit-only, and do not estimate held-out alias resolution or task accuracy.",
                         "No model, prediction, development, confirmation, or test records were accessed."]}
    out = args.output.resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(output, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"status": output["status"], "fit_rows": total_rows,
                      "counts_by_kind": output["counts_by_kind"],
                      "top_level_ast_types_by_kind": output["top_level_ast_types_by_kind"]}, sort_keys=True))


if __name__ == "__main__":
    main()
