#!/usr/bin/env python3
"""Train-only, aggregate-only source-alignment audit for bAbI Task 15.

The only corpus member permitted by the registered protocol is the English
1k train member. The script never prints or writes source sentences, answers,
entity names, story IDs, or support line IDs.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import tarfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXPECTED_ARCHIVE_SHA256 = "0364ebde659f14d11bc21744516c5ec49d3d06cb692733f66680771244998898"
EXPECTED_ARCHIVE_BYTES = 15719851
MEMBER = "tasks_1-20_v1-2/en/qa15_basic-deduction_train.txt"
ANIMALS = {"mouse": "mice", "sheep": "sheep", "wolf": "wolves", "cat": "cats"}
PLURAL_TO_SINGULAR = {v: k for k, v in ANIMALS.items()}
MEMBERSHIP_RE = re.compile(r"^([A-Za-z]+) is a ([A-Za-z]+)\.$")
FEAR_RE = re.compile(r"^([A-Za-z]+) are afraid of ([A-Za-z]+)\.$")
QUERY_RE = re.compile(r"^What is ([A-Za-z]+) afraid of\?$")
LINE_RE = re.compile(r"^(\d+)\s+(.+)$")


def parse_stories(payload: bytes) -> dict:
    """Return aggregate report and non-content error categories only."""
    errors: Counter[str] = Counter()
    stories: list[list[tuple[int, str, str, str]]] = []
    current: list[tuple[int, str, str, str]] | None = None
    for raw in payload.decode("utf-8").splitlines():
        if not raw:
            continue
        fields = raw.split("\t")
        match = LINE_RE.fullmatch(fields[0])
        if not match:
            errors["malformed_line_prefix"] += 1
            continue
        line_id = int(match.group(1))
        if line_id == 1:
            if current is not None:
                stories.append(current)
            current = []
        if current is None:
            errors["content_before_first_story"] += 1
            continue
        if len(fields) == 1:
            current.append((line_id, "fact", match.group(2), ""))
        elif len(fields) == 3:
            current.append((line_id, "query", match.group(2), fields[1] + "\t" + fields[2]))
        else:
            errors["invalid_field_count"] += 1
            current.append((line_id, "invalid", "", ""))
    if current is not None:
        stories.append(current)

    type_counts: Counter[str] = Counter()
    parsed_queries = 0
    supported_queries = 0
    composed_answers = 0
    complete_stories = 0
    for story in stories:
        ids = [r[0] for r in story]
        if ids != list(range(1, len(story) + 1)):
            errors["nonsequential_or_duplicate_line_ids"] += 1
        if len(story) != 12:
            errors["story_row_count_not_12"] += 1
        facts = [r for r in story if r[1] == "fact"]
        queries = [r for r in story if r[1] == "query"]
        if len(facts) != 8 or len(queries) != 4 or len(story) != 12:
            errors["story_fact_query_counts"] += 1

        membership: dict[str, tuple[str, int]] = {}
        fear: dict[str, tuple[str, int]] = {}
        fact_type_by_id: dict[int, tuple[str, str, str]] = {}
        for line_id, _, sentence, _ in facts:
            m = MEMBERSHIP_RE.fullmatch(sentence)
            f = FEAR_RE.fullmatch(sentence)
            if m:
                actor, animal = m.group(1).lower(), m.group(2).lower()
                if animal not in ANIMALS:
                    errors["unsupported_membership_animal"] += 1
                    type_counts["unparsed_membership"] += 1
                    continue
                if actor in membership:
                    errors["duplicate_actor_membership"] += 1
                membership[actor] = (animal, line_id)
                fact_type_by_id[line_id] = ("membership", actor, animal)
                type_counts["membership"] += 1
            elif f:
                source, target = f.group(1).lower(), f.group(2).lower()
                if source not in PLURAL_TO_SINGULAR or target not in PLURAL_TO_SINGULAR:
                    errors["unsupported_fear_animal"] += 1
                    type_counts["unparsed_fear"] += 1
                    continue
                source_s = PLURAL_TO_SINGULAR[source]
                target_s = PLURAL_TO_SINGULAR[target]
                if source_s in fear:
                    errors["duplicate_class_fear_fact"] += 1
                fear[source_s] = (target_s, line_id)
                fact_type_by_id[line_id] = ("fear", source_s, target_s)
                type_counts["fear"] += 1
            else:
                errors["unknown_fact_shape"] += 1
                type_counts["unparsed_fact"] += 1

        if len(membership) != 4 or len(set(x[0] for x in membership.values())) != 4:
            errors["membership_map_not_four_unique_actors_and_animals"] += 1
        if len(fear) != 4:
            errors["fear_map_not_four_classes"] += 1
        expected_classes = set(ANIMALS)
        if set(x[0] for x in membership.values()) != expected_classes:
            errors["membership_class_coverage_mismatch"] += 1
        if set(fear) != expected_classes:
            errors["fear_class_coverage_mismatch"] += 1

        actors_queried: set[str] = set()
        for line_id, _, question, answer_support in queries:
            parsed_queries += 1
            q = QUERY_RE.fullmatch(question)
            if not q:
                errors["unknown_query_shape"] += 1
                type_counts["unparsed_query"] += 1
                continue
            actor = q.group(1).lower()
            answer, support_text = answer_support.split("\t", 1)
            support_fields = support_text.split()
            if len(support_fields) != 2 or not all(x.isdigit() for x in support_fields):
                errors["support_ids_not_exactly_two_integers"] += 1
                continue
            support_ids = {int(x) for x in support_fields}
            if actor in actors_queried:
                errors["duplicate_actor_query"] += 1
            actors_queried.add(actor)
            if actor not in membership:
                errors["query_actor_missing_membership"] += 1
                continue
            class_name, membership_id = membership[actor]
            if class_name not in fear:
                errors["query_class_missing_fear_fact"] += 1
                continue
            answer_s, fear_id = fear[class_name]
            expected_supports = {membership_id, fear_id}
            if support_ids != expected_supports:
                errors["support_ids_do_not_match_two_edge_path"] += 1
            elif max(support_ids) >= line_id:
                errors["support_contains_future_or_query_line"] += 1
            else:
                supported_queries += 1
            expected_answer = ANIMALS[answer_s]
            if answer.strip().lower().rstrip(".") == expected_answer:
                composed_answers += 1
            else:
                errors["answer_not_two_edge_composition"] += 1

        if len(actors_queried) != 4:
            errors["query_actor_coverage_not_four"] += 1
        if len(story) == 12 and len(facts) == 8 and len(queries) == 4:
            complete_stories += 1

    status = "PASS_SOURCE_ALIGNMENT" if not errors and stories else "FAIL_SOURCE_ALIGNMENT"
    report = {
        "status": status,
        "source_member": MEMBER,
        "member_sha256": hashlib.sha256(payload).hexdigest(),
        "member_bytes": len(payload),
        "story_count": len(stories),
        "complete_story_count": complete_stories,
        "total_rows": sum(map(len, stories)),
        "parsed_fact_type_counts": dict(sorted(type_counts.items())),
        "query_count": parsed_queries,
        "query_count_with_exact_support_path": supported_queries,
        "query_count_matching_two_edge_answer": composed_answers,
        "error_categories": dict(sorted(errors.items())),
        "error_total": sum(errors.values()),
        "test_or_nontrain_members_read": False,
        "model_or_checkpoint_loaded": False,
        "raw_example_content_written": False,
        "limitations": [
            "Train-only source-alignment audit; no H1, H2, H3, generalization, or efficiency result.",
            "A pass does not establish the official test member's content or a historical generator/data identity.",
            "The parser grammar is fixed from the source paper's examples and the inspected task semantics; no post-data grammar repair is permitted.",
        ],
    }
    return report


def load_only_registered_train(archive: Path) -> tuple[bytes, str]:
    if archive.stat().st_size != EXPECTED_ARCHIVE_BYTES:
        raise ValueError("archive size does not match the previously verified preregistered source")
    with tarfile.open(archive, "r:gz") as tf:
        target = None
        for m in tf:
            if m.name == MEMBER:
                target = m
                break
        if target is None or not target.isfile():
            raise ValueError("registered train member missing or not a regular file")
        f = tf.extractfile(target)
        if f is None:
            raise ValueError("cannot read registered train member")
        return f.read(), EXPECTED_ARCHIVE_SHA256


def smoke() -> dict:
    fixture = (
        b"1 Sheep are afraid of wolves.\n"
        b"2 Cats are afraid of mice.\n"
        b"3 Mice are afraid of cats.\n"
        b"4 Wolves are afraid of sheep.\n"
        b"5 Gertrude is a sheep.\n"
        b"6 Winona is a cat.\n"
        b"7 Jessica is a mouse.\n"
        b"8 Emily is a wolf.\n"
        b"9 What is Gertrude afraid of?\twolves\t1 5\n"
        b"10 What is Winona afraid of?\tmice\t2 6\n"
        b"11 What is Jessica afraid of?\tcats\t3 7\n"
        b"12 What is Emily afraid of?\tsheep\t4 8\n"
    )
    report = parse_stories(fixture)
    if report["status"] != "PASS_SOURCE_ALIGNMENT":
        raise SystemExit("synthetic mechanics fixture failed")
    return {"status": "MECHANICS_SMOKE_PASS", "scope": "paper-style synthetic fixture only", "parsed_stories": report["story_count"], "queries": report["query_count"], "raw_fixture_written": False}


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--archive", type=Path, default=ROOT / "data/third_party/babi_v1.2/tasks_1-20_v1-2.tar.gz")
    p.add_argument("--report", type=Path)
    p.add_argument("--smoke", action="store_true")
    a = p.parse_args()
    if a.smoke:
        print(json.dumps(smoke(), indent=2, sort_keys=True))
        return
    if a.report is None:
        p.error("--report is required for the registered data audit")
    if a.report.exists():
        raise FileExistsError(f"refusing to overwrite {a.report}")
    archive = a.archive if a.archive.is_absolute() else ROOT / a.archive
    payload, archive_sha = load_only_registered_train(archive)
    report = parse_stories(payload)
    report["archive_sha256_preverified_before_train_access"] = archive_sha
    report["parser_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    a.report.parent.mkdir(parents=True, exist_ok=True)
    a.report.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items() if k not in {"member_sha256", "archive_sha256"}}, indent=2, sort_keys=True))
    if report["status"] != "PASS_SOURCE_ALIGNMENT":
        raise SystemExit(2)


if __name__ == "__main__":
    main()
