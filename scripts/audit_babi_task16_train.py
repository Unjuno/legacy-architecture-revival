#!/usr/bin/env python3
"""Train-only structural audit of bAbI v1.2 English Task 16.

This script opens exactly the `en` train member and never accesses any test member.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import statistics
import tarfile
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "data/third_party/babi_v1.2/tasks_1-20_v1-2.tar.gz"
MEMBER = "tasks_1-20_v1-2/en/qa16_basic-induction_train.txt"
CLASS_RE = re.compile(r"^(.+?) is a (.+?)\.$")
PROP_RE = re.compile(r"^(.+?) is (.+?)\.$")
QUESTION_RE = re.compile(r"^What color is (.+?)\?$", re.I)


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    raw_archive = ARCHIVE.read_bytes()
    rows = []
    with tarfile.open(ARCHIVE, "r:gz") as tar:
        stream = tar.extractfile(MEMBER)
        if stream is None:
            raise FileNotFoundError(MEMBER)
        member_bytes = stream.read()
        rows = member_bytes.decode("utf-8").splitlines()

    stories = []
    current = []
    for line in rows:
        try:
            line_id = int(line.split(" ", 1)[0])
        except (ValueError, IndexError):
            raise ValueError(f"malformed train record: {line!r}")
        if line_id == 1 and current:
            stories.append(current)
            current = []
        current.append(line)
    if current:
        stories.append(current)

    q_rows = []
    story_fact_counts = []
    class_vocab, property_vocab, answer_counts = set(), set(), Counter()
    entities = set()
    direct_answer_fact = 0
    question_subject_has_class = 0
    valid_support = 0
    support_role_signatures = Counter()
    conflicting_class_properties = 0
    surface_templates = Counter()
    candidate_property_count = Counter()
    distinct_candidate_property_count = Counter()
    answer_in_candidate_count = 0
    class_color_conflict_story_count = 0
    support_exact_source_witness_count = 0
    for si, story in enumerate(stories):
        facts = {}
        questions = []
        for line in story:
            left, *meta = line.split("\t")
            line_id_text, sentence = left.split(" ", 1)
            line_id = int(line_id_text)
            m = CLASS_RE.match(sentence)
            if m:
                subj, klass = m.groups()
                surface_templates["<ENTITY> is a <CLASS>."] += 1
                facts[line_id] = ("class", subj, klass)
                entities.add(subj); class_vocab.add(klass)
                continue
            qm = QUESTION_RE.match(sentence)
            if qm:
                if len(meta) < 2:
                    raise ValueError("question lacks answer/support annotation")
                subj = qm.group(1)
                surface_templates["What color is <ENTITY>?"] += 1
                answer = meta[0]
                support = [int(x) for x in meta[1].split()]
                questions.append({"story": si, "line_id": line_id, "subject": subj, "answer": answer, "support_ids": support, "question": sentence})
                answer_counts[answer] += 1
                continue
            m = PROP_RE.match(sentence)
            if m:
                subj, prop = m.groups()
                surface_templates["<ENTITY> is <PROPERTY>."] += 1
                facts[line_id] = ("property", subj, prop)
                entities.add(subj); property_vocab.add(prop)
                continue
            raise ValueError(f"unparsed train statement: {sentence!r}")
        story_fact_counts.append(len(facts))
        class_to_props = defaultdict(set)
        for kind, subj, val in facts.values():
            if kind == "class":
                for k2, s2, v2 in facts.values():
                    if k2 == "property" and s2 != subj:
                        # A class/property association is story-level; exact relation to a category
                        # is checked through the support facts below.
                        pass
        # The official generator assigns one color per animal class. Check
        # this released story-level invariant independently of support labels.
        for klass in {v for kind, _, v in facts.values() if kind == "class"}:
            members = {subj for kind, subj, val in facts.values() if kind == "class" and val == klass}
            colors = {val for kind, subj, val in facts.values() if kind == "property" and subj in members}
            if len(colors) > 1:
                class_color_conflict_story_count += 1
        for q in questions:
            subject_classes = [val for kind, subj, val in facts.values() if kind == "class" and subj == q["subject"]]
            candidate_props = []
            if subject_classes:
                qclass = subject_classes[0]
                class_members = {subj for kind, subj, val in facts.values() if kind == "class" and val == qclass and subj != q["subject"]}
                candidate_props = [val for kind, subj, val in facts.values() if kind == "property" and subj in class_members]
            candidate_property_count[str(len(candidate_props))] += 1
            distinct_candidate_property_count[str(len(set(candidate_props)))] += 1
            answer_in_candidate_count += int(q["answer"] in candidate_props)
            direct_answer = any(kind == "property" and subj == q["subject"] and val == q["answer"] for kind, subj, val in facts.values())
            direct_answer_fact += int(direct_answer)
            question_subject_has_class += int(bool(subject_classes))
            support = [facts.get(i) for i in q["support_ids"]]
            roles = tuple(x[0] if x else "missing" for x in support)
            support_role_signatures["/".join(roles)] += 1
            if len(support) == 3 and all(x is not None for x in support):
                classes = [(s, v) for kind, s, v in support if kind == "class"]
                props = [(s, v) for kind, s, v in support if kind == "property"]
                if len(classes) == 2 and len(props) == 1:
                    qclass = next((v for s, v in classes if s == q["subject"]), None)
                    other = next((s for s, v in classes if s != q["subject"] and v == qclass), None)
                    prop = props[0]
                    if qclass is not None and other == prop[0] and prop[1] == q["answer"]:
                        valid_support += 1
                    # All non-question actors in the queried animal class
                    # are generator witnesses; source support should include
                    # their class and color facts plus queried class fact.
                    witness_ids = {i for i, (kind, subj, val) in facts.items()
                                   if kind == "class" and subj == q["subject"]}
                    for i, (kind, subj, val) in facts.items():
                        if kind == "class" and subj != q["subject"] and val == qclass:
                            witness_ids.add(i)
                            witness_ids.update(j for j, (k2, s2, _) in facts.items()
                                               if k2 == "property" and s2 == subj)
                    support_exact_source_witness_count += int(set(q["support_ids"]) == witness_ids)
                q_rows.append(q)
            else:
                q_rows.append(q)
        # Detect within-story classes associated with more than one property.
        for kind, subj, klass in facts.values():
            if kind != "class":
                continue
            props = {p for kind2, s2, p in facts.values() if kind2 == "property" and s2 == subj}
            for prop in props:
                class_to_props[klass].add(prop)
        conflicting_class_properties += sum(len(v) > 1 for v in class_to_props.values())

    out = {
        "status": "TRAIN_ONLY_PROFILE_COMPLETE",
        "source": {"archive": "data/third_party/babi_v1.2/tasks_1-20_v1-2.tar.gz", "archive_sha256": sha(raw_archive), "member": MEMBER, "member_sha256": sha(member_bytes), "license": "CC BY 3.0; see adjacent source README and embedded LICENSE.txt"},
        "access_boundary": {"opened_member_count": 1, "opened_member": MEMBER, "test_member_opened": False, "validation_member_opened": False},
        "line_count": len(rows), "story_count": len(stories), "question_count": len(q_rows),
        "story_fact_count": {"min": min(story_fact_counts), "median": statistics.median(story_fact_counts), "max": max(story_fact_counts)},
        "unique_subject_names": len(entities), "class_vocabulary": sorted(class_vocab), "property_vocabulary": sorted(property_vocab),
        "answer_counts": dict(sorted(answer_counts.items())), "query_support_fact_count": dict(sorted(Counter(len(q["support_ids"]) for q in q_rows).items())),
        "support_relation_role_signatures": dict(sorted(support_role_signatures.items())),
        "surface_templates": dict(sorted(surface_templates.items())),
        "question_subject_has_class_fact_fraction": question_subject_has_class / len(q_rows) if q_rows else None,
        "question_subject_direct_answer_fact_count": direct_answer_fact,
        "support_annotation_three_fact_inheritance_matches": valid_support,
        "same_class_candidate_property_fact_count": dict(sorted(candidate_property_count.items(), key=lambda x: int(x[0]))),
        "same_class_distinct_candidate_property_count": dict(sorted(distinct_candidate_property_count.items(), key=lambda x: int(x[0]))),
        "answer_appears_on_a_same_class_candidate": answer_in_candidate_count,
        "story_class_property_conflict_count": conflicting_class_properties,
        "official_generator_invariant": {
            "class_color_conflict_story_count": class_color_conflict_story_count,
            "support_ids_equal_all_generator_witness_facts": support_exact_source_witness_count,
            "generator_source_commit": "ccd8fd6af76d35346109e7bb5f7de9138d055e01",
            "generator_source_sha256": "03059ab19135b365e2c41ddf315e011e9c65090021d3ad69b642e010f4fa7e1f"
        },
        "notes": ["Profile is descriptive and train-only; no model fit, validation, test, or architecture result.", "Task16 property transfer can be encoded as two category memberships plus a property fact, but direct tuple/rule extraction remains a strong comparator."],
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(out, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
