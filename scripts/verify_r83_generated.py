#!/usr/bin/env python3
"""Independent verifier for R83 records; never imports generator or executor."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import Counter
from pathlib import Path


ATOM = r"[a-z][a-z0-9_]*"
EXPECTED = {
    "fit": {"start": 101000, "count": 800},
    "development": {"start": 202000, "count": 200},
    "confirmation": {"start": 303000, "count": 400},
}


def read_jsonl(path: Path):
    with path.open(encoding="utf-8") as stream:
        return [json.loads(line) for line in stream if line.strip()]


def sha256(path: Path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def template_regex(template: str):
    escaped = re.escape(template)
    escaped = escaped.replace(re.escape("{x}"), f"(?P<x>{ATOM})")
    escaped = escaped.replace(re.escape("{y}"), f"(?P<y>{ATOM})")
    return re.compile("^" + escaped + "$")


def oracle_all_pairs(aliases, edges):
    """Floyd-Warshall implementation, separate from generator BFS and runtime."""
    infinity = 10**9
    distance = {source: {target: infinity for target in aliases} for source in aliases}
    for alias in aliases:
        distance[alias][alias] = 0
    for source, target in edges:
        if source not in distance or target not in distance:
            raise AssertionError("gold edge endpoint missing from alias inventory")
        distance[source][target] = min(distance[source][target], 1)
    for middle in aliases:
        for source in aliases:
            for target in aliases:
                via = distance[source][middle] + distance[middle][target]
                if via < distance[source][target]:
                    distance[source][target] = via
    return distance, infinity


def independently_parse(text: str, cue_manifest: dict, family_id: str):
    families = cue_manifest["training"] + cue_manifest["shared_controls"]
    families += cue_manifest["development_heldout"] + cue_manifest["confirmation_heldout"]
    matches = [row for row in families if row["id"] == family_id]
    if len(matches) != 1:
        raise AssertionError(f"cue family missing or duplicated: {family_id}")
    family = matches[0]
    match = template_regex(family["template"]).fullmatch(text)
    if not match:
        raise AssertionError(f"text does not match its declared cue family: {family_id}")
    if family["label"] == "NO_EDGE":
        return "NO_EDGE", match.group("x"), match.group("y")
    if family["label"] != "X_TO_Y":
        raise AssertionError(f"unexpected cue label in manifest: {family['label']}")
    return "DIRECTED", match.group("x"), match.group("y")


def verify_split(split: str, inputs_path: Path, gold_path: Path, cue_manifest: dict,
                 seen_aliases: set[str], seen_case_ids: set[str]):
    inputs = read_jsonl(inputs_path)
    gold = read_jsonl(gold_path)
    spec = EXPECTED[split]
    assert len(inputs) == spec["count"] == len(gold)
    expected_ids = set(range(spec["start"], spec["start"] + spec["count"]))
    actual_ids = [record["theory_id"] for record in gold]
    assert set(actual_ids) == expected_ids and len(set(actual_ids)) == len(actual_ids)

    class_counts = Counter()
    cue_counts = Counter()
    seen_families = {row["id"] for row in cue_manifest["training"]}
    heldout_family_ids = {row["id"] for row in cue_manifest.get(f"{split}_heldout", [])}

    for data, labels in zip(inputs, gold):
        assert data["case_id"] == labels["case_id"]
        assert set(data) == {"case_id", "aliases", "premises", "queries"}
        assert len(set(data["aliases"])) == 20 and data["aliases"] == sorted(data["aliases"])
        assert all(re.fullmatch(r"p[a-z]{8}", alias) for alias in data["aliases"])
        assert not seen_aliases.intersection(data["aliases"]), "alias overlaps split/case boundary"
        seen_aliases.update(data["aliases"])
        assert data["case_id"] not in seen_case_ids
        seen_case_ids.add(data["case_id"])

        premises = data["premises"]
        assert len(premises) == 18
        row_ids = [row["row_id"] for row in premises]
        assert len(set(row_ids)) == len(row_ids)
        assert set(labels["premise_labels"]) == set(row_ids)
        assert set(labels["premise_metadata"]) == set(row_ids)
        assert len(labels["gold_edges"]) == 12
        assert len(labels["query_labels"]) == (0 if split == "fit" else 10)
        assert set(labels["query_labels"]) == set(labels["query_shortest_depth"]) == set(labels["query_strata"])
        assert len(data["queries"]) == (0 if split == "fit" else 10)

        edge_set = {tuple(edge) for edge in labels["gold_edges"]}
        assert len(edge_set) == 12
        independently_extracted = set()
        cue_status_by_edge = {}
        for row in premises:
            assert set(row) == {"row_id", "text", "candidate_pair"}
            assert len(row["candidate_pair"]) == 2
            pair = row["candidate_pair"]
            assert pair == sorted(pair) and set(pair).issubset(data["aliases"])
            metadata = labels["premise_metadata"][row["row_id"]]
            family_id = metadata["cue_family"]
            cue_counts[family_id] += 1
            parsed, source, target = independently_parse(row["text"], cue_manifest, family_id)
            label = labels["premise_labels"][row["row_id"]]
            class_counts[label] += 1
            if parsed == "NO_EDGE":
                assert label == "NO_EDGE" and metadata["cue_status"] == "SHARED_CONTROL"
                assert source in pair and target in pair
                continue
            assert metadata["cue_status"] in ("SEEN", "HELDOUT")
            if split == "fit":
                assert family_id in seen_families and metadata["cue_status"] == "SEEN"
            elif metadata["cue_status"] == "SEEN":
                assert family_id in seen_families
            else:
                assert family_id in heldout_family_ids
            assert (source, target) in ((pair[0], pair[1]), (pair[1], pair[0]))
            expected_label = "A_TO_B" if (source, target) == tuple(pair) else "B_TO_A"
            assert label == expected_label
            independently_extracted.add((source, target))
            cue_status_by_edge[(source, target)] = metadata["cue_status"]
        assert independently_extracted == edge_set
        assert class_counts["NO_EDGE"] >= 0

        if split != "fit":
            assert len(data["queries"]) == 10
            strata = Counter(labels["query_strata"].values())
            assert strata == Counter({"SEEN_ONLY_POSITIVE": 3, "HELDOUT_DEPENDENT_POSITIVE": 2, "NEGATIVE": 5})
            seen_edges = [edge for edge, status in cue_status_by_edge.items() if status == "SEEN"]
            gold_distance, inf = oracle_all_pairs(data["aliases"], list(edge_set))
            seen_distance, _ = oracle_all_pairs(data["aliases"], seen_edges)
            for query in data["queries"]:
                qid = query["query_id"]
                source, target = query["start"], query["target"]
                depth = gold_distance[source][target]
                label = depth < inf
                assert label is labels["query_labels"][qid]
                assert (depth if label else 0) == labels["query_shortest_depth"][qid]
                stratum = labels["query_strata"][qid]
                if stratum == "SEEN_ONLY_POSITIVE":
                    assert label and 2 <= seen_distance[source][target] <= 5
                    assert depth == seen_distance[source][target]
                elif stratum == "HELDOUT_DEPENDENT_POSITIVE":
                    assert label and seen_distance[source][target] >= inf
                    assert 2 <= depth <= (6 if split == "development" else 8)
                else:
                    assert not label

            known_edges = sum(status == "SEEN" for status in cue_status_by_edge.values())
            heldout_edges = sum(status == "HELDOUT" for status in cue_status_by_edge.values())
            assert known_edges == heldout_edges == 6

    total = sum(class_counts.values())
    assert all(abs(count / total - 1 / 3) <= 0.05 for count in class_counts.values())
    if split == "fit":
        assert {row["id"] for row in cue_manifest["training"]}.issubset(cue_counts)
    else:
        assert heldout_family_ids.issubset(cue_counts)
    return {"split": split, "theories": len(inputs), "class_counts": dict(class_counts),
            "cue_counts": dict(cue_counts)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--cue-manifest", type=Path, default=Path("experiments/r83_logic_inference/cue_families.json"))
    parser.add_argument("--fit-inputs", type=Path, required=True)
    parser.add_argument("--fit-gold", type=Path, required=True)
    parser.add_argument("--development-inputs", type=Path, required=True)
    parser.add_argument("--development-gold", type=Path, required=True)
    parser.add_argument("--confirmation-inputs", type=Path)
    parser.add_argument("--confirmation-gold", type=Path)
    parser.add_argument("--output", type=Path, help="write independent audit report without overwriting")
    args = parser.parse_args()
    if (args.confirmation_inputs is None) != (args.confirmation_gold is None):
        raise SystemExit("confirmation input and gold files must be supplied together")
    cues = json.loads(args.cue_manifest.read_text(encoding="utf-8"))
    aliases, case_ids = set(), set()
    reports = [verify_split("fit", args.fit_inputs, args.fit_gold, cues, aliases, case_ids),
               verify_split("development", args.development_inputs, args.development_gold, cues, aliases, case_ids)]
    if args.confirmation_inputs:
        reports.append(verify_split("confirmation", args.confirmation_inputs, args.confirmation_gold,
                                    cues, aliases, case_ids))
    inputs = {"fit": args.fit_inputs, "development": args.development_inputs}
    gold = {"fit": args.fit_gold, "development": args.development_gold}
    if args.confirmation_inputs:
        inputs["confirmation"] = args.confirmation_inputs
        gold["confirmation"] = args.confirmation_gold
    report = {"status": "PASS_INDEPENDENT_RECORD_AND_ORACLE_AUDIT", "reports": reports,
              "records": [{"split": split, "inputs_sha256": sha256(inputs[split]),
                           "gold_sha256": sha256(gold[split])} for split in inputs]}
    serialized = json.dumps(report, indent=2) + "\n"
    if args.output:
        with args.output.open("x", encoding="utf-8") as stream:
            stream.write(serialized)
    print(serialized, end="")


if __name__ == "__main__":
    main()
