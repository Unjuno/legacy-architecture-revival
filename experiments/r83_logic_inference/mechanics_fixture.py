"""Hand-authored data-free semantic consistency fixtures."""

from .controlled_language import parse_fact, parse_query, parse_rule, render_fact, render_query, render_rule
from .executor import answer, derive
from .oracle import least_model, oracle_answer
from .semantics import Query, Rule, Theory


def run() -> None:
    fixtures = [
        (Theory(frozenset({"a"}), (Rule(("a",), "b"), Rule(("b",), "c"))), "c", True),
        (Theory(frozenset({"a"}), (Rule(("a",), "b"), Rule(("c",), "d"))), "d", False),
        (Theory(frozenset({"a", "b"}), (Rule(("a", "b"), "c"),)), "c", True),
        (Theory(frozenset({"a"}), (Rule(("a", "b"), "c"),)), "c", False),
        (Theory(frozenset({"a"}), (Rule(("a",), "a"), Rule(("a",), "b"))), "b", True),
        (Theory(frozenset(), (Rule(("a",), "b"), Rule(("b",), "a"))), "a", False),
    ]
    for index, (theory, target, expected) in enumerate(fixtures, start=1):
        assert oracle_answer(theory, target) is expected, (index, "oracle", least_model(theory))
        assert answer(theory, target) is expected, (index, "executor", derive(theory))

    rules = (
        Rule(("a",), "b"),
        Rule(("b", "c"), "d"),
        Rule(("d",), "e"),
    )
    for rule in rules:
        for style in (("canonical", "alternate") if len(rule.antecedents) == 1 else ("canonical",)):
            assert parse_rule(render_rule(rule, style)) == rule
    assert parse_fact(render_fact("a")) == "a"
    assert parse_query(render_query(Query("e"))) == Query("e")

    rejected = 0
    for invalid in (
        "If a holds then b follows.",
        "The combination of a and a entails b.",
        "Whenever a is true, b might be true.",
    ):
        try:
            parse_rule(invalid)
        except ValueError:
            rejected += 1
    assert rejected == 3
    print(f"PASS: {len(fixtures)} hand-authored logic fixtures; {len(rules)} rule roundtrips; 3 malformed inputs rejected")


if __name__ == "__main__":
    run()
