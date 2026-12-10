"""Explicit cue parser A compiled from the pre-data R83 cue manifest."""

import json
import re
from pathlib import Path


ATOM = r"[a-z][a-z0-9_]*"
UNPARSED = "UNPARSED"


def _compile(template: str):
    escaped = re.escape(template)
    escaped = escaped.replace(re.escape("{x}"), f"(?P<x>{ATOM})")
    escaped = escaped.replace(re.escape("{y}"), f"(?P<y>{ATOM})")
    return re.compile("^" + escaped + "$")


def load_patterns():
    path = Path(__file__).with_name("cue_families.json")
    manifest = json.loads(path.read_text(encoding="utf-8"))
    patterns = []
    for row in manifest["training"] + manifest["shared_controls"]:
        patterns.append((_compile(row["template"]), row["label"]))
    return tuple(patterns)


PATTERNS = load_patterns()


def parse(text: str):
    """Return semantic roles (DIRECTED, source, target), or NO_EDGE/UNPARSED."""
    for pattern, label in PATTERNS:
        match = pattern.fullmatch(text)
        if match:
            if label == "NO_EDGE":
                return label, match.group("x"), match.group("y")
            return "DIRECTED", match.group("x"), match.group("y")
    return UNPARSED, None, None


def classify_pair(text: str, candidate_a: str, candidate_b: str):
    """Classify edge orientation relative to the supplied candidate-pair order."""
    label, source, target = parse(text)
    if label in (UNPARSED, "NO_EDGE"):
        return label
    if (source, target) == (candidate_a, candidate_b):
        return "A_TO_B"
    if (source, target) == (candidate_b, candidate_a):
        return "B_TO_A"
    return UNPARSED
