#!/usr/bin/env python3
"""Check the FAUSTUS implementation/evidence crosswalk is still grounded."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
MATRIX = ROOT / "research/FAUSTUS_IMPLEMENTATION_EVIDENCE_MATRIX.md"


def main():
    text = MATRIX.read_text(encoding="utf-8")
    required = {
        "primary DOI": "10.1207/s15516709cog1304_4",
        "candidate collision caveat": "Candidate proposals only.",
        "historical cause boundary": "**NOT ESTABLISHED**",
        "independent review gate": "140 frozen template reviews",
        "R61 timing scope": "steady-state supplied-graph comparison",
        "R21c effect size": "~12% path-free marker edge",
    }
    missing = [name for name, phrase in required.items() if phrase not in text]
    links = re.findall(r"`((?:experiments|scripts)/[^`]+)`", text)
    missing_paths = [link for link in links if not (ROOT / link).is_file()]
    if missing or missing_paths:
        raise SystemExit(f"FAIL missing_claims={missing} missing_paths={missing_paths}")
    print(f"PASS matrix={MATRIX.relative_to(ROOT)} code_refs={len(links)}")
    print("LIMIT: consistency audit only; source fidelity and semantic correctness remain unproven")


if __name__ == "__main__":
    main()
