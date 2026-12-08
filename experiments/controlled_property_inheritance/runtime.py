"""Strict parsers and lightweight two-edge marker executor for the study."""
from __future__ import annotations

import re

TOKEN_RE = re.compile(r"entity_\d{2}|category_\d{2}|value_\d{2}|[A-Za-z]+|\d+|[^\w\s]")
QUERY_RE = re.compile(r"Which trait does (entity_\d{2}) inherit\?")
ENTITY_RE = re.compile(r"entity_(\d{2})")
CATEGORY_RE = re.compile(r"category_(\d{2})")
VALUE_RE = re.compile(r"value_(\d{2})")
TRIPLE_RELATIONS = {"instance_of", "has_property"}
BIO_TO_KIND = {
    "ENTITY": ENTITY_RE,
    "CATEGORY": CATEGORY_RE,
    "VALUE": VALUE_RE,
}


def parse_query(text: str, entity_count: int) -> str:
    match = QUERY_RE.fullmatch(text)
    if match is None:
        raise ValueError("malformed query")
    entity = match.group(1)
    if int(entity[-2:]) >= entity_count:
        raise ValueError("query entity out of range")
    return entity


def parse_direct_answers(text: str, query_count: int, value_count: int) -> list[str]:
    lines = text.splitlines()
    if len(lines) != query_count:
        raise ValueError("wrong number of answer lines")
    answers = []
    for line in lines:
        match = VALUE_RE.fullmatch(line)
        if match is None or int(match.group(1)) >= value_count:
            raise ValueError("malformed or out-of-range answer")
        answers.append(line)
    return answers


def parse_triple_line(line: str) -> tuple[str, str, str]:
    fields = line.split("|")
    if len(fields) != 3:
        raise ValueError("triple line must have three fields")
    relation, subject, object_ = fields
    if relation not in TRIPLE_RELATIONS:
        raise ValueError("unknown relation")
    if relation == "instance_of":
        valid = ENTITY_RE.fullmatch(subject) and CATEGORY_RE.fullmatch(object_)
    else:
        valid = CATEGORY_RE.fullmatch(subject) and VALUE_RE.fullmatch(object_)
    if not valid:
        raise ValueError("relation argument type mismatch")
    return relation, subject, object_


def parse_triples(text: str, entity_count: int, category_count: int, value_count: int) -> list[tuple[str, str, str]]:
    lines = text.splitlines()
    if len(lines) != entity_count + category_count:
        raise ValueError("wrong number of triple lines")
    triples = [parse_triple_line(line) for line in lines]
    entity_edges = {}
    category_edges = {}
    values = set()
    for relation, subject, object_ in triples:
        if relation == "instance_of":
            if int(subject[-2:]) >= entity_count or int(object_[-2:]) >= category_count:
                raise ValueError("instance edge out of range")
            if subject in entity_edges:
                raise ValueError("duplicate entity edge")
            entity_edges[subject] = object_
        else:
            if int(subject[-2:]) >= category_count or int(object_[-2:]) >= value_count:
                raise ValueError("property edge out of range")
            if subject in category_edges or object_ in values:
                raise ValueError("duplicate property edge or non-bijective values")
            category_edges[subject] = object_
            values.add(object_)
    if len(entity_edges) != entity_count or len(category_edges) != category_count or len(values) != value_count:
        raise ValueError("incomplete graph")
    if {int(x[-2:]) for x in entity_edges} != set(range(entity_count)):
        raise ValueError("entity coverage failure")
    if {int(x[-2:]) for x in category_edges} != set(range(category_count)):
        raise ValueError("category coverage failure")
    if {int(x[-2:]) for x in values} != set(range(value_count)):
        raise ValueError("value coverage failure")
    return triples


def build_graph(triples: list[tuple[str, str, str]]) -> tuple[dict[str, str], dict[str, str]]:
    entity_to_category: dict[str, str] = {}
    category_to_value: dict[str, str] = {}
    for relation, subject, object_ in triples:
        if relation == "instance_of":
            if subject in entity_to_category:
                raise ValueError("duplicate entity node")
            entity_to_category[subject] = object_
        elif relation == "has_property":
            if subject in category_to_value:
                raise ValueError("duplicate category node")
            category_to_value[subject] = object_
        else:
            raise ValueError("unknown relation")
    return entity_to_category, category_to_value


def marker_answer(graph: tuple[dict[str, str], dict[str, str]], entity: str) -> str:
    entity_to_category, category_to_value = graph
    category = entity_to_category.get(entity)
    if category is None:
        raise KeyError(entity)
    value = category_to_value.get(category)
    if value is None:
        raise KeyError(category)
    return value


def decode_bio_fact(tokens: list[str], labels: list[str]) -> tuple[str, str, str]:
    if len(tokens) != len(labels):
        raise ValueError("token/label length mismatch")
    spans: dict[str, list[tuple[int, str]]] = {kind: [] for kind in BIO_TO_KIND}
    index = 0
    while index < len(labels):
        label = labels[index]
        if label == "O":
            index += 1
            continue
        if not label.startswith("B-"):
            raise ValueError("BIO sequence starts with invalid continuation")
        kind = label[2:]
        if kind not in BIO_TO_KIND:
            raise ValueError("unknown BIO type")
        start = index
        parts = [tokens[index]]
        index += 1
        while index < len(labels) and labels[index] == f"I-{kind}":
            parts.append(tokens[index])
            index += 1
        if index < len(labels) and labels[index].startswith("I-"):
            raise ValueError("BIO continuation type mismatch")
        surface = "".join(parts)
        if BIO_TO_KIND[kind].fullmatch(surface) is None:
            raise ValueError("typed span has invalid surface form")
        spans[kind].append((start, surface))
    if any(len(spans[k]) != 1 for k in spans):
        # Each fact has two typed mentions and exactly one shared category/entity/value.
        if sum(map(len, spans.values())) != 2 or any(len(spans[k]) > 1 for k in spans):
            raise ValueError("fact must contain exactly two distinct typed spans")
    kinds = {kind for kind, values in spans.items() if values}
    if kinds == {"ENTITY", "CATEGORY"}:
        return "instance_of", spans["ENTITY"][0][1], spans["CATEGORY"][0][1]
    if kinds == {"CATEGORY", "VALUE"}:
        return "has_property", spans["CATEGORY"][0][1], spans["VALUE"][0][1]
    raise ValueError("typed spans do not define a supported relation")


def decode_bio_fact_offsets(
    text: str,
    offsets: list[tuple[int, int]],
    labels: list[str],
) -> tuple[str, str, str]:
    """Decode typed spans from tokenizer character offsets, not token spellings.

    This is the H1 serving decoder: BPE/SentencePiece fragments are never
    concatenated. The original fact substring is sliced from the immutable input
    text, and malformed BIO transitions, special/padding-token labels, invalid
    offsets, repeated types, or unsupported relation types fail closed.
    """
    if len(offsets) != len(labels):
        raise ValueError("offset/label length mismatch")
    spans: list[tuple[str, int, int, str]] = []
    active_kind: str | None = None
    active_start = active_end = -1

    def close_span() -> None:
        nonlocal active_kind, active_start, active_end
        if active_kind is None:
            return
        surface = text[active_start:active_end]
        pattern = BIO_TO_KIND[active_kind]
        if pattern.fullmatch(surface) is None:
            raise ValueError("typed offset span has invalid symbol surface")
        spans.append((active_kind, active_start, active_end, surface))
        active_kind = None
        active_start = active_end = -1

    previous_start = previous_end = 0
    for (start, end), label in zip(offsets, labels, strict=True):
        if not isinstance(start, int) or not isinstance(end, int) or start < 0 or end < start or end > len(text):
            raise ValueError("tokenizer offset out of range")
        if start == end:
            close_span()
            if label != "O":
                raise ValueError("special/padding token cannot carry a BIO type")
            continue
        if start < previous_start or (start < previous_end and end > start):
            raise ValueError("tokenizer offsets overlap or are not monotonic")
        previous_start, previous_end = start, end

        if label == "O":
            close_span()
            continue
        if label.startswith("B-"):
            close_span()
            kind = label[2:]
            if kind not in BIO_TO_KIND:
                raise ValueError("unknown BIO type")
            active_kind, active_start, active_end = kind, start, end
        elif label.startswith("I-"):
            kind = label[2:]
            if kind not in BIO_TO_KIND or active_kind != kind:
                raise ValueError("BIO continuation without matching active span")
            if start > active_end and text[active_end:start].strip():
                raise ValueError("typed span crosses non-whitespace text gap")
            active_end = end
        else:
            raise ValueError("unknown BIO label")
    close_span()

    if len(spans) != 2 or len({span[0] for span in spans}) != 2:
        raise ValueError("fact must contain exactly two differently typed spans")
    spans.sort(key=lambda span: span[1])
    kinds = {span[0]: span[3] for span in spans}
    if set(kinds) == {"ENTITY", "CATEGORY"}:
        return "instance_of", kinds["ENTITY"], kinds["CATEGORY"]
    if set(kinds) == {"CATEGORY", "VALUE"}:
        return "has_property", kinds["CATEGORY"], kinds["VALUE"]
    raise ValueError("typed spans do not define a supported relation")


def make_bio_tags(text: str, subject: str, object_: str, relation: str) -> tuple[list[str], list[str]]:
    tokens = TOKEN_RE.findall(text)
    labels = ["O"] * len(tokens)
    typed = (
        [(subject, "ENTITY"), (object_, "CATEGORY")]
        if relation == "instance_of"
        else [(subject, "CATEGORY"), (object_, "VALUE")]
    )
    for symbol, kind in typed:
        hits = [i for i, token in enumerate(tokens) if token == symbol]
        if len(hits) != 1:
            raise ValueError("expected one atomic symbol token")
        labels[hits[0]] = f"B-{kind}"
    return tokens, labels


def make_graph_feature_base(
    graph: tuple[dict[str, str], dict[str, str]],
    entity_count: int,
    category_count: int,
    value_count: int,
):
    import numpy as np

    entity_to_category, category_to_value = graph
    e2c = np.zeros((entity_count, category_count), dtype=np.float32)
    c2v = np.zeros((category_count, value_count), dtype=np.float32)
    for source, target in entity_to_category.items():
        e2c[int(source[-2:]), int(target[-2:])] = 1.0
    for source, target in category_to_value.items():
        c2v[int(source[-2:]), int(target[-2:])] = 1.0
    return np.concatenate((e2c.ravel(), c2v.ravel()))


def make_mlp_feature(
    graph_base,
    entity: str,
    entity_count: int,
):
    import numpy as np

    e = int(entity[-2:])
    q = np.zeros(entity_count, dtype=np.float32)
    q[e] = 1.0
    return np.concatenate((graph_base, q))
