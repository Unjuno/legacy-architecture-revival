"""Run the RAMS 1.0c scorer on a CC0 hand-authored, non-dataset fixture.

Usage: python scripts/verify_rams_official_scorer_fixture.py /path/to/RAMS_1.0c/scorer
The scorer directory is supplied by the user after obtaining the official
archive. This script never reads the archive's data files.
"""

import importlib
import json
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    scorer_dir = Path(sys.argv[1]).resolve()
    if not (scorer_dir / "scorer.py").is_file():
        raise SystemExit("scorer.py not found under the supplied scorer directory")
    sys.path.insert(0, str(scorer_dir))
    scorer = importlib.import_module("scorer")

    # This is synthetic prose and annotation authored for this mechanics check.
    example = {
        "doc_key": "project_fixture_001",
        "sentences": [["A", "guard", "stopped", "a", "vehicle"]] +
                     [["Synthetic", "context", "sentence", str(i)] for i in range(4)],
        "evt_triggers": [[2, 2, [["Conflict.Attack", 1.0]]]],
        "gold_evt_links": [
            [[2, 2], [0, 0], "evt000arg01Attacker"],
            [[2, 2], [4, 4], "evt000arg02Target"],
        ],
    }
    prediction = {
        "doc_key": example["doc_key"],
        "predictions": [[
            [2, 2],
            [0, 0, "Attacker", 0.9],
            [0, 0, "Attacker", 0.8],  # duplicate
            [3, 3, "Target", 0.7],  # wrong filler
        ]],
    }

    with tempfile.TemporaryDirectory(prefix="rams_scorer_fixture_") as directory:
        root = Path(directory)
        gold_path = root / "gold.jsonl"
        pred_path = root / "pred.jsonl"
        ontology_path = root / "ontology.tsv"
        gold_path.write_text(json.dumps(example) + "\n", encoding="utf-8")
        pred_path.write_text(json.dumps(prediction) + "\n", encoding="utf-8")
        ontology_path.write_text("Conflict.Attack Attacker 1 Target 1\n", encoding="utf-8")

        def score(constrained):
            args = SimpleNamespace(
                gold_file=str(gold_path), pred_file=str(pred_path),
                ontology_file=str(ontology_path), reuse_gold_format=False,
                cd=constrained, confusion=False, do_all=False,
                role_table=False, distance=False, metrics=False,
            )
            return scorer.run_evaluation(args)["metrics"]

        unconstrained = score(False)
        constrained = score(True)

    expected_unconstrained = {"precision": 100.0 / 3.0,
                              "recall": 50.0, "f1": 40.0}
    expected_constrained = {"precision": 50.0,
                            "recall": 50.0, "f1": 50.0}
    for actual, expected in ((unconstrained, expected_unconstrained),
                             (constrained, expected_constrained)):
        for key, value in expected.items():
            assert abs(actual[key] - value) < 1e-9, (actual, expected)
    print("PASS: RAMS 1.0c exact-triple, duplicate, and constrained-decoding fixture")
    print(json.dumps({"unconstrained": unconstrained,
                      "type_constrained": constrained}, sort_keys=True))


if __name__ == "__main__":
    main()
