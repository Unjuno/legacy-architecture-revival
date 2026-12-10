"""Hand-authored pre-data check of the R83 seen/held-out cue design."""

import json
from pathlib import Path

from .baseline_a import UNPARSED, classify_pair, parse
from .executor import answer
from .semantics import Rule, Theory


def run():
    manifest = json.loads(Path(__file__).with_name("cue_families.json").read_text(encoding="utf-8"))
    for family in manifest["training"]:
        text = family["template"].format(x="alpha", y="beta")
        assert parse(text) == ("DIRECTED", "alpha", "beta"), (family["id"], parse(text))
        assert classify_pair(text, "alpha", "beta") == "A_TO_B"
        assert classify_pair(text, "beta", "alpha") == "B_TO_A"
    for family in manifest["development_heldout"] + manifest["confirmation_heldout"]:
        text = family["template"].format(x="alpha", y="beta")
        assert parse(text) == (UNPARSED, None, None), (family["id"], parse(text))
    no_edge = manifest["shared_controls"][0]["template"].format(x="alpha", y="beta")
    assert parse(no_edge) == ("NO_EDGE", "alpha", "beta")
    assert classify_pair(no_edge, "alpha", "beta") == "NO_EDGE"

    # A hand-authored pair of disconnected chains: six seen-form edges and
    # six held-out-form edges. This is a design fixture, not generated data.
    gold_edges = [Rule((f"s{i}",), f"s{i+1}") for i in range(6)]
    gold_edges += [Rule((f"h{i}",), f"h{i+1}") for i in range(6)]
    parsed_edges = []
    for index, edge in enumerate(gold_edges):
        family = manifest["training"][index % 8] if index < 6 else manifest["development_heldout"][(index - 6) % 4]
        text = family["template"].format(x=edge.antecedents[0], y=edge.consequent)
        label, x, y = parse(text)
        if label == "DIRECTED":
            parsed_edges.append(Rule((x,), y))
    query_cases = [
        ("s0", "s2", True),
        ("s1", "s4", True),
        ("s0", "s6", True),
        ("h0", "h2", True),
        ("h1", "h6", True),
        ("s0", "h1", False),
        ("h0", "s1", False),
        ("s3", "h5", False),
        ("h4", "s6", False),
        ("h5", "s0", False),
    ]
    gold_ok = 0
    a_ok = 0
    for source, target, expected in query_cases:
        gold_theory = Theory(frozenset({source}), tuple(gold_edges))
        a_theory = Theory(frozenset({source}), tuple(parsed_edges))
        gold_ok += answer(gold_theory, target) is expected
        a_ok += answer(a_theory, target) is expected
    assert gold_ok == 10
    assert a_ok == 8, a_ok
    print("PASS: 8/8 fit cue forms; 8/8 held-out cues stay UNPARSED; no-edge control parsed; fixture A=8/10, O=10/10")


if __name__ == "__main__":
    run()
