#!/usr/bin/env python3
"""Independent audit of R65 protocol v3 train/development data."""
import argparse
import collections
import hashlib
import json
from pathlib import Path


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(path):
    return [json.loads(line) for line in Path(path).read_text().splitlines() if line.strip()]


def direct_closure(edges, rules):
    """Reference nested-loop join, separate from the experiment runtime."""
    result = set()
    for source, first_relation, middle in edges:
        for second_source, second_relation, target in edges:
            if middle == second_source:
                result.add((source, rules[(int(first_relation), int(second_relation))], target))
    return result


def derivation_count(edges, rules, query):
    source, relation, target = query
    return sum(1 for s, r1, middle in edges for m, r2, t in edges if s == source and middle == m and t == target and rules[(int(r1), int(r2))] == relation)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--data-dir", required=True)
    p.add_argument("--config", default="experiments/r65_neural_to_rule/configuration_v3.json")
    p.add_argument("--generator", default="experiments/r65_neural_to_rule/generate_data_v3.py")
    p.add_argument("--report", required=True)
    a = p.parse_args()
    data_dir = Path(a.data_dir)
    config = json.loads(Path(a.config).read_text())
    manifest = json.loads((data_dir / "data_manifest.json").read_text())
    oracle = json.loads((data_dir / "oracle_rule_table.json").read_text())
    rules = {(int(x["body1"]), int(x["body2"])): int(x["head"]) for x in oracle["rules"]}
    errors, splits, all_entities, all_clusters, all_queries = [], {}, set(), set(), set()
    cross_split_entity_overlaps = 0
    if config.get("version") != 3 or manifest.get("protocol_version") != 3:
        errors.append("protocol_version")
    if manifest.get("config_sha256") != sha(a.config):
        errors.append("manifest_config_hash")
    if manifest.get("generator_sha256") != sha(a.generator):
        errors.append("manifest_generator_hash")
    if manifest.get("oracle_rule_table_sha256") != sha(data_dir / "oracle_rule_table.json"):
        errors.append("manifest_oracle_hash")
    for split in ("train", "development"):
        filename = "train.jsonl" if split == "train" else "development.jsonl"
        path = data_dir / filename
        rows = read(path)
        spec = config["splits"][split]
        if len(rows) != spec["clusters"]:
            errors.append(f"{split}:cluster_count")
        if manifest["splits"][split]["sha256"] != sha(path):
            errors.append(f"{split}:manifest_hash")
        low, high = spec["entities_half_open"]
        entity_count, fact_count, per_relation, multiplicities = [], [], collections.Counter(), []
        labels = collections.Counter()
        split_entities = set()
        prefix = "r65v3tr_" if split == "train" else "r65v3dv_"
        for index, row in enumerate(rows):
            cid = row["cluster_id"]
            if cid in all_clusters:
                errors.append(f"{split}:cluster_duplicate:{index}")
            all_clusters.add(cid)
            if row.get("split") != split:
                errors.append(f"{split}:split_field:{index}")
            entities = row["entities"]
            if not low <= len(entities) < high or len(entities) % 2 or len(set(entities)) != len(entities):
                errors.append(f"{split}:entity_count:{index}")
            if any(not str(entity).startswith(prefix) for entity in entities):
                errors.append(f"{split}:entity_namespace:{index}")
            overlap = all_entities.intersection(entities)
            cross_split_entity_overlaps += len(overlap)
            if overlap:
                errors.append(f"{split}:cross_split_entity_reuse:{index}")
            if split_entities.intersection(entities):
                errors.append(f"{split}:entity_reuse:{index}")
            split_entities.update(entities)
            edge_set = set()
            for edge in row["edges"]:
                if len(edge) != 3:
                    errors.append(f"{split}:edge_shape:{index}")
                    continue
                source, relation, target = edge
                relation = int(relation)
                if source not in entities or target not in entities or source == target or relation not in range(4):
                    errors.append(f"{split}:edge_value:{index}")
                edge_set.add((source, relation, target))
                per_relation[relation] += 1
            n = len(entities)
            if len(edge_set) != len(row["edges"]) or len(edge_set) != 2 * n + 8:
                errors.append(f"{split}:edge_count_or_duplicate:{index}")
            if any(sum(1 for _, rel, _ in edge_set if rel == relation) < n // 2 for relation in range(4)):
                errors.append(f"{split}:distractor_relation_minimum:{index}")
            closure = direct_closure(edge_set, rules)
            qids = set()
            qlabels = collections.Counter()
            qrelation = collections.Counter()
            for query in row["queries"]:
                qid = query["query_id"]
                if qid in qids or qid in all_queries:
                    errors.append(f"{split}:query_id_duplicate:{index}")
                qids.add(qid);all_queries.add(qid)
                source, relation, target = query["source"], int(query["relation"]), query["target"]
                answer = query["answer"]
                if source not in entities or target not in entities or source == target or relation not in range(4, 8) or answer not in ("TRUE", "FALSE"):
                    errors.append(f"{split}:query_value:{index}")
                expected = (source, relation, target) in closure
                if expected != (answer == "TRUE"):
                    errors.append(f"{split}:query_label:{index}")
                if answer == "TRUE":
                    multiplicities.append(derivation_count(edge_set, rules, (source, relation, target)))
                labels[answer] += 1
                qlabels[answer] += 1
                qrelation[relation, answer] += 1
                qrelation[relation, "TOTAL"] += 1
            if len(row["queries"]) != 8 or len(qids) != 8 or qlabels != {"TRUE": 4, "FALSE": 4}:
                errors.append(f"{split}:query_balance:{index}")
            if any(qrelation[(r, "TRUE")] != 1 or qrelation[(r, "FALSE")] != 1 for r in range(4, 8)):
                errors.append(f"{split}:per_head_query_balance:{index}")
            entity_count.append(n);fact_count.append(len(edge_set))
        all_entities.update(split_entities)
        splits[split] = {
            "clusters": len(rows),
            "entities": {"min": min(entity_count), "max": max(entity_count)},
            "facts_per_cluster": {"min": min(fact_count), "max": max(fact_count)},
            "relation_fact_counts": dict(per_relation),
            "query_labels": dict(labels),
            "entity_count_total": len(split_entities),
            "positive_query_path_multiplicity": {"min": min(multiplicities), "max": max(multiplicities), "mean": sum(multiplicities) / len(multiplicities)},
        }
    if not (set(range(16)) and len(rules) == 16 and set(rules) == {(a, b) for a in range(4) for b in range(4)}):
        errors.append("oracle:pair_coverage")
    head_counts = collections.Counter(rules.values())
    if head_counts != {4: 4, 5: 4, 6: 4, 7: 4}:
        errors.append("oracle:head_balance")
    if manifest.get("confirmation_generated") is not False or (data_dir / "confirmation.jsonl").exists():
        errors.append("confirmation_must_remain_sealed")
    out = {
        "study_id": "R65",
        "stage": "development_data_audit_v2",
        "status": "PASS" if not errors else "FAIL",
        "errors": len(errors),
        "first_errors": errors[:50],
        "splits": splits,
        "oracle_head_counts": dict(head_counts),
        "oracle_pairs": len(rules),
        "train_development_entity_overlap": cross_split_entity_overlaps,
        "config_sha256": sha(a.config),
        "generator_sha256": sha(a.generator),
        "auditor_sha256": sha(Path(__file__)),
        "data_manifest_sha256": sha(data_dir / "data_manifest.json"),
        "data_files_sha256": {name: sha(data_dir / name) for name in ("train.jsonl", "development.jsonl", "oracle_rule_table.json")},
        "confirmation_generated": False,
    }
    report = Path(a.report)
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text(json.dumps(out, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: out[k] for k in ("status", "errors", "splits", "confirmation_generated")}, sort_keys=True))
    if errors:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
