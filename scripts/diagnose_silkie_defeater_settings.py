#!/usr/bin/env python3
"""Exploratory 2x2 settings diagnosis for the authored F8 defeater fixture."""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
import subprocess
import sys
from pathlib import Path

from check_boardgameqa_silkie_fixtures import CASES, PINNED_COMMIT, run_case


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
    case = CASES["F8_defeater_blocks_only"]
    rows = []
    for team_defeat in (True, False):
        for ambiguity_propagation in (True, False):
            settings = {
                "teamDefeat": team_defeat,
                "ambiguityPropagation": ambiguity_propagation,
            }
            rows.append(run_case(
                engine,
                f"F8_team={team_defeat}_ambiguity={ambiguity_propagation}",
                case,
                settings,
            ))
    output = {
        "status": "DIAGNOSTIC_COMPLETE",
        "scope": "one authored ground theory; no BoardgameQA data",
        "hypothesis": "The F8 Silkie discrepancy may depend on team-defeat or ambiguity mode.",
        "test": "Run the same F8 facts/rules and expected labels under the full 2x2 settings matrix.",
        "decision_rule": "Descriptive diagnosis only; no settings are selected post hoc for a pass.",
        "counterhypotheses": "The difference may be invariant to these settings, or may be caused by a variant/source interpretation issue rather than either flag.",
        "uncertainty": "Single minimal fixture and related Billington implementation; not exact Maher conformance.",
        "commit": commit,
        "python": platform.python_version(),
        "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        "rows": rows,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(output, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"status": output["status"], "settings": len(rows), "output": str(args.output)}, sort_keys=True))


if __name__ == "__main__":
    main()
