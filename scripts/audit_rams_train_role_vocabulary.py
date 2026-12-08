"""Train-only ontology-role compatibility and candidate-pair budget audit."""

import argparse
import hashlib
import json
import tarfile
from collections import Counter, defaultdict


WIDTH_CAP = 16
ONTOLOGY_PATH = "RAMS_1.0c/scorer/event_role_multiplicities.txt"
TRAIN_PATH = "RAMS_1.0c/data/train.jsonlines"


def parse_ontology(text):
    roles = {}
    for line in text.splitlines():
        fields = line.split()
        if not fields:
            continue
        if len(fields[1:]) % 2:
            raise ValueError("ontology role/count pairs are malformed")
        event_type = fields[0]
        roles[event_type] = set(fields[index] for index in range(1, len(fields), 2))
    return roles


def candidates_per_record(sentences, cap=WIDTH_CAP):
    return sum(max(0, len(sentence) - width + 1)
               for sentence in sentences
               for width in range(1, cap + 1))


def audit(archive_path):
    with tarfile.open(archive_path, "r:gz") as archive:
        ontology_member = archive.extractfile(ONTOLOGY_PATH)
        train_member = archive.extractfile(TRAIN_PATH)
        if ontology_member is None or train_member is None:
            raise ValueError("required ontology or train member is missing")
        ontology_bytes = ontology_member.read()
        ontology = parse_ontology(ontology_bytes.decode("utf-8"))
        records = 0
        links = 0
        compatible = 0
        unknown_event_types = 0
        malformed_roles = 0
        wrong_splits = 0
        role_count = Counter()
        pair_count = 0
        max_pairs = 0
        max_roles = 0
        for line_number, raw in enumerate(train_member, 1):
            try:
                row = json.loads(raw)
                if row["split"] != "train":
                    wrong_splits += 1
                triggers = row["evt_triggers"]
                if len(triggers) != 1 or not triggers[0][2]:
                    raise ValueError("expected one typed trigger")
                event_type = triggers[0][2][0][0]
                allowed = ontology.get(event_type)
                if allowed is None:
                    unknown_event_types += 1
                    allowed = set()
                candidate_count = candidates_per_record(row["sentences"])
                pair_count += candidate_count * len(allowed)
                max_pairs = max(max_pairs, candidate_count * len(allowed))
                max_roles = max(max_roles, len(allowed))
                records += 1
                for link in row["gold_evt_links"]:
                    links += 1
                    encoded_role = link[2]
                    if not isinstance(encoded_role, str) or len(encoded_role) <= 11:
                        malformed_roles += 1
                        continue
                    role = encoded_role[11:]
                    role_count[role] += 1
                    if role in allowed:
                        compatible += 1
            except Exception as exc:
                raise ValueError(f"train ontology audit failed at line {line_number}: {type(exc).__name__}") from None
    return {
        "split_read": "train_only",
        "records": records,
        "ontology_event_types": len(ontology),
        "ontology_distinct_role_names": len(set().union(*ontology.values())) if ontology else 0,
        "train_gold_links": links,
        "train_gold_roles_compatible": compatible,
        "train_gold_roles_incompatible": links - compatible - malformed_roles,
        "malformed_roles": malformed_roles,
        "records_with_unlisted_event_type": unknown_event_types,
        "embedded_split_mismatches": wrong_splits,
        "candidate_width_cap": WIDTH_CAP,
        "event_role_candidate_pairs": pair_count,
        "max_event_role_pairs_per_record": max_pairs,
        "max_roles_for_one_event_type": max_roles,
        "ontology_sha256": hashlib.sha256(ontology_bytes).hexdigest(),
    }


def self_test():
    ontology = parse_ontology("Event.A Role.One 2 Role.Two 1\nEvent.B Role.Three 1\n")
    assert ontology["Event.A"] == {"Role.One", "Role.Two"}
    assert candidates_per_record([["a"] * 3, ["b"] * 2], cap=2) == 8
    print("PASS: ontology parser and event-role pair count fixture")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("archive", nargs="?")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    if not args.archive:
        parser.error("archive path required unless --self-test is set")
    print(json.dumps(audit(args.archive), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
