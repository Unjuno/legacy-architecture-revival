"""Data-free exact parser for the declared R90 relation-sentence grammar.

This is a finite-grammar ceiling probe, not a trained parser or language model.
It intentionally accepts only the explicitly listed canonical surface forms.
"""
from __future__ import annotations

import re

PATTERNS = [
    ("parent", re.compile(r"^(?P<s>\w+) is the parent of (?P<o>\w+)$", re.I), False),
    ("parent", re.compile(r"^(?P<s>\w+) is a parent to (?P<o>\w+)$", re.I), False),
    ("parent", re.compile(r"^(?P<o>\w+) is the child of (?P<s>\w+)$", re.I), False),
    ("parent", re.compile(r"^(?P<o>\w+) is (?P<s>\w+)'s child$", re.I), False),
    ("parent", re.compile(r"^(?P<o>\w+) is the offspring of (?P<s>\w+)$", re.I), False),
    ("parent", re.compile(r"^(?P<s>\w+) is the progenitor of (?P<o>\w+)$", re.I), False),
    ("sibling", re.compile(r"^(?P<s>\w+) and (?P<o>\w+) are siblings$", re.I), True),
    ("sibling", re.compile(r"^(?P<s>\w+) is a sibling of (?P<o>\w+)$", re.I), True),
    ("sibling", re.compile(r"^(?P<o>\w+) is (?P<s>\w+)'s sibling$", re.I), True),
    ("sibling", re.compile(r"^(?P<s>\w+) and (?P<o>\w+) are brothers$", re.I), True),
    ("sibling", re.compile(r"^(?P<s>\w+) and (?P<o>\w+) are sisters$", re.I), True),
    ("spouse", re.compile(r"^(?P<s>\w+) and (?P<o>\w+) are married$", re.I), True),
    ("spouse", re.compile(r"^(?P<s>\w+) is married to (?P<o>\w+)$", re.I), True),
    ("spouse", re.compile(r"^(?P<s>\w+) and (?P<o>\w+) are spouses$", re.I), True),
    ("spouse", re.compile(r"^(?P<s>\w+) wed (?P<o>\w+)$", re.I), True),
    ("spouse", re.compile(r"^(?P<s>\w+) is the spouse of (?P<o>\w+)$", re.I), True),
]


def parse(text: str) -> tuple[str, str, str] | None:
    text = " ".join(text.strip().split())
    for relation, pattern, symmetric in PATTERNS:
        match = pattern.fullmatch(text)
        if match:
            subject, obj = match.group("s"), match.group("o")
            if symmetric and subject.casefold() > obj.casefold():
                subject, obj = obj, subject
            return relation, subject, obj
    return None
