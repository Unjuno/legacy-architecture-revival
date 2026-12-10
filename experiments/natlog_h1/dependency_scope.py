"""Narrow dependency-tree scope adapter prototype for NatLog H1.

The fixtures are manually authored dependency trees, not output from spaCy or
the FraCaS benchmark. This module deliberately rejects operator structures it
does not recognize instead of guessing a polarity.
"""

from dataclasses import dataclass
from enum import Enum


class Polarity(str, Enum):
    UP = "up"
    DOWN = "down"
    NONMONOTONE = "nonmonotone"
    UNSUPPORTED = "unsupported"


@dataclass(frozen=True)
class DepToken:
    i: int
    text: str
    lemma: str
    pos: str
    dep: str
    head: int | None
    tag: str | None = None


@dataclass(frozen=True)
class ScopeResult:
    polarity: Polarity
    operators: tuple[str, ...]
    reason: str


def _children(tokens):
    result = {t.i: [] for t in tokens}
    for t in tokens:
        if t.head is not None:
            result[t.head].append(t.i)
    return result


def _descendants(root, children):
    seen, stack = set(), [root]
    while stack:
        cur = stack.pop()
        if cur in seen:
            continue
        seen.add(cur)
        stack.extend(children.get(cur, ()))
    return seen


def _well_formed_single_root(tokens, by_id, children):
    roots = [t for t in tokens if t.dep == "ROOT"]
    if len(roots) != 1 or roots[0].head is not None:
        return None
    root = roots[0]
    reached = _descendants(root.i, children)
    if len(reached) != len(tokens):
        return None
    if any(t.i != root.i and t.head is None for t in tokens):
        return None
    return root


def compose_polarities(signs):
    """Compose ↑/↓ operators; nonmonotonicity and unknowns fail closed."""
    signs = tuple(Polarity(x) for x in signs)
    if Polarity.UNSUPPORTED in signs:
        return Polarity.UNSUPPORTED
    if Polarity.NONMONOTONE in signs:
        return Polarity.NONMONOTONE
    return Polarity.UP if signs.count(Polarity.DOWN) % 2 == 0 else Polarity.DOWN


QUANTIFIER_RULES = {
    "every": (Polarity.DOWN, Polarity.UP),
    "each": (Polarity.DOWN, Polarity.UP),
    "all": (Polarity.DOWN, Polarity.UP),
    "some": (Polarity.UP, Polarity.UP),
    "a": (Polarity.UP, Polarity.UP),
    "an": (Polarity.UP, Polarity.UP),
    "no": (Polarity.DOWN, Polarity.DOWN),
    "few": (Polarity.DOWN, Polarity.DOWN),
    "most": (Polarity.NONMONOTONE, Polarity.UP),
}


def target_polarity(tokens, target_i):
    """Return effective polarity for a target in a narrow supported parse.

    Supported shapes: a single root clause, a subject-NP determiner from the
    table, at most one `neg` on each of the root predicate and recognized
    `if`-antecedent, and an `if`-marked `advcl` antecedent.
    Unknown subject determiners, malformed heads, multiple quantifier scopes,
    and `unless` return UNSUPPORTED.
    """
    tokens = tuple(tokens)
    by_id = {t.i: t for t in tokens}
    if len(by_id) != len(tokens) or target_i not in by_id:
        return ScopeResult(Polarity.UNSUPPORTED, (), "invalid_or_missing_token_id")
    if any(t.head is not None and t.head not in by_id for t in tokens):
        return ScopeResult(Polarity.UNSUPPORTED, (), "dangling_head")
    children = _children(tokens)
    target = by_id[target_i]
    if target.pos not in {"NOUN", "PROPN", "VERB", "ADJ", "ADV"}:
        return ScopeResult(Polarity.UNSUPPORTED, (), "target_not_content_word")
    # Only directly marked conditional antecedents are supported.
    if any(t.lemma == "unless" for t in tokens):
        return ScopeResult(Polarity.UNSUPPORTED, ("unless",), "unless_scope_not_implemented")
    unsupported_markers = [t.lemma for t in tokens if t.lemma in {
        "without", "except", "lack", "fail", "prohibit", "fewer", "less",
        "only", "never", "neither", "nor", "hardly", "scarcely", "barely",
    }]
    if unsupported_markers:
        return ScopeResult(Polarity.UNSUPPORTED, tuple(unsupported_markers), "operator_scope_not_implemented")
    malformed_neg = [t for t in tokens if t.lemma == "not" and t.dep != "neg"]
    if malformed_neg:
        return ScopeResult(Polarity.UNSUPPORTED, ("not",), "unrecognized_negation_dependency")
    conds = [t for t in tokens if t.lemma == "if" and t.dep == "mark"]
    malformed_if = [t for t in tokens if t.lemma == "if" and t.dep != "mark"]
    if malformed_if:
        return ScopeResult(Polarity.UNSUPPORTED, ("if",), "unrecognized_if_dependency_shape")
    if len(conds) > 1:
        return ScopeResult(Polarity.UNSUPPORTED, ("if",), "multiple_conditionals")
    other_markers = [t.lemma for t in tokens if t.dep in {"mark", "cc"} and t.lemma != "if"]
    if other_markers:
        return ScopeResult(Polarity.UNSUPPORTED, tuple(other_markers), "unimplemented_clause_marker_or_coordination")

    root = _well_formed_single_root(tokens, by_id, children)
    if root is None:
        return ScopeResult(Polarity.UNSUPPORTED, (), "expected_one_root")
    if target_i not in _descendants(root.i, children):
        return ScopeResult(Polarity.UNSUPPORTED, (), "target_outside_rooted_parse")
    clause_links = [t for t in tokens if t.dep in {"advcl", "ccomp", "xcomp", "relcl", "acl", "conj"}]
    allowed_advcl = by_id.get(conds[0].head) if conds and conds[0].head in by_id else None
    for link in clause_links:
        if link.dep == "advcl" and allowed_advcl is not None and link.i == allowed_advcl.i:
            continue
        return ScopeResult(Polarity.UNSUPPORTED, (link.dep,), "unimplemented_embedded_or_coordinated_clause")

    signs, operators = [], []

    # Superlative adjectives are explicitly nonmonotone in the primary paper.
    for adj in (t for t in tokens if t.tag == "JJS" or t.pos == "JJS"):
        nominal = by_id.get(adj.head)
        if nominal is not None and target_i in _descendants(nominal.i, children):
            signs.append(Polarity.NONMONOTONE)
            operators.append(f"superlative:{adj.lemma}")
    target_in_if_antecedent = False
    if conds:
        cond_head = by_id[conds[0].head] if conds[0].head in by_id else None
        if cond_head is None or cond_head.dep != "advcl":
            return ScopeResult(Polarity.UNSUPPORTED, ("if",), "unrecognized_if_dependency_shape")
        if target_i in _descendants(cond_head.i, children):
            target_in_if_antecedent = True
            signs.append(Polarity.DOWN)
            operators.append("if.antecedent")

    # Only subject-NP generalized quantifiers are implemented. Object
    # quantifiers and quantifier interactions require a separate scope model.
    qtokens = [t for t in tokens if t.dep == "det" and t.lemma in QUANTIFIER_RULES]
    unknown_dets = [t for t in tokens if t.dep == "det" and t.lemma not in QUANTIFIER_RULES]
    if unknown_dets:
        return ScopeResult(Polarity.UNSUPPORTED, tuple(t.lemma for t in unknown_dets), "unknown_determiner")
    relevant_q = []
    subject_regions = []
    for noun in (t for t in tokens if t.dep in {"nsubj", "nsubjpass"}):
        subject_regions.append(_descendants(noun.i, children))
    for q in qtokens:
        nominal = by_id.get(q.head)
        if nominal is None:
            return ScopeResult(Polarity.UNSUPPORTED, (q.lemma,), "quantifier_head_missing")
        clause = by_id.get(nominal.head)
        if clause is None:
            return ScopeResult(Polarity.UNSUPPORTED, (q.lemma,), "subject_clause_head_missing")
        clause_subtree = _descendants(clause.i, children)
        if target_i not in clause_subtree:
            continue
        subject_quantifier = nominal.dep in {"nsubj", "nsubjpass"}
        subject_subtree = _descendants(nominal.i, children) if subject_quantifier else set()
        # Quantifiers in a different NP do not scope into this subject
        # restrictor. They are ignored only when the target is inside the
        # subject NP; targets elsewhere in the clause remain unsupported.
        target_in_subject = any(target_i in region for region in subject_regions)
        if not subject_quantifier and target_in_subject:
            continue
        if not subject_quantifier:
            return ScopeResult(Polarity.UNSUPPORTED, (q.lemma,), "quantifier_dependency_shape_not_implemented")
        restrictor_sign, nuclear_sign = QUANTIFIER_RULES[q.lemma]
        sign = restrictor_sign if target_i in subject_subtree else nuclear_sign
        relevant_q.append((q, sign, "subject"))
    for q, sign, role in relevant_q:
        signs.append(sign)
        operators.append(f"quantifier:{q.lemma}:{role}")

    # Support at most one local negation per recognized clause predicate. A
    # negation in one clause must not leak into the other.
    negs = [t for t in tokens if t.dep == "neg"]
    neg_heads = [neg.head for neg in negs]
    max_negations = 2 if conds else 1
    if len(negs) > max_negations or len(set(neg_heads)) != len(neg_heads):
        return ScopeResult(Polarity.UNSUPPORTED, ("not",), "multiple_negation_tokens")
    if negs:
        for neg in negs:
            if neg.head == root.i:
                subject_ids = {t.i for t in tokens if t.dep in {"nsubj", "nsubjpass"} and t.head == root.i}
                subject_scope = set().union(*(_descendants(i, children) for i in subject_ids)) if subject_ids else set()
                in_negation_scope = (target_i in _descendants(root.i, children)
                                     and target_i not in subject_scope
                                     and not target_in_if_antecedent)
            elif conds and neg.head == conds[0].head:
                antecedent_root = by_id[conds[0].head]
                antecedent_subjects = {t.i for t in tokens
                                       if t.dep in {"nsubj", "nsubjpass"} and t.head == antecedent_root.i}
                antecedent_subject_scope = (set().union(*(_descendants(i, children) for i in antecedent_subjects))
                                            if antecedent_subjects else set())
                in_negation_scope = (target_in_if_antecedent
                                     and target_i not in antecedent_subject_scope)
            else:
                return ScopeResult(Polarity.UNSUPPORTED, ("not",), "unrecognized_negation_head")
            if in_negation_scope and target.i != neg.i:
                signs.append(Polarity.DOWN)
                operators.append("negation")

    if not signs:
        return ScopeResult(Polarity.UP, (), "default_positive_scope_in_supported_single_clause")
    return ScopeResult(compose_polarities(signs), tuple(operators), "composed_supported_operators")
