"""Shared RAMS width-16 candidate generation and classical pair features."""

from dataclasses import dataclass
import math

from .schema import Event, EventRoleGraph, RoleEdge, Span


WIDTH_CAP = 16


@dataclass(frozen=True)
class CandidatePair:
    event: Event
    role: str
    span: Span


@dataclass(frozen=True)
class ClassicalContext:
    words: tuple
    sentence_ids: tuple
    sentence_starts: tuple
    trigger: Span
    event_type: str
    trigger_words: tuple
    trigger_sentence: int
    trigger_midpoint: int


def flatten_sentences(sentences):
    words = []
    sentence_ids = []
    sentence_ranges = []
    start = 0
    for sentence_index, sentence in enumerate(sentences):
        words.extend(sentence)
        sentence_ids.extend([sentence_index] * len(sentence))
        sentence_ranges.append((start, start + len(sentence)))
        start += len(sentence)
    return words, sentence_ids, sentence_ranges


def enumerate_spans(sentences, width_cap=WIDTH_CAP):
    offset = 0
    for sentence in sentences:
        for local_start in range(len(sentence)):
            for local_end in range(local_start, min(len(sentence), local_start + width_cap)):
                yield Span(offset + local_start, offset + local_end)
        offset += len(sentence)


def candidate_pairs(sentences, event, roles, width_cap=WIDTH_CAP):
    roles = tuple(sorted(roles))
    for span in enumerate_spans(sentences, width_cap):
        for role in roles:
            yield CandidatePair(event, role, span)


def gold_graph(row, width_cap=WIDTH_CAP):
    triggers = row["evt_triggers"]
    if len(triggers) != 1 or len(triggers[0][2]) != 1:
        raise ValueError("expected one event trigger and one event type")
    trigger = Span(*triggers[0][:2])
    event = Event(trigger, triggers[0][2][0][0])
    edges = []
    for raw in row["gold_evt_links"]:
        role_string = raw[2]
        if not isinstance(role_string, str) or len(role_string) <= 11:
            raise ValueError("malformed official role encoding")
        filler = Span(*raw[1])
        if filler.end - filler.start + 1 <= width_cap:
            edges.append(RoleEdge(event, role_string[11:], filler))
    return EventRoleGraph.from_edges(edges)


def _bucket(value):
    if value == 0:
        return "0"
    sign = "p" if value > 0 else "n"
    magnitude = min(9, int(math.log2(abs(value))) + 1)
    return f"{sign}{magnitude}"


def classical_context(sentences, event):
    words, sentence_ids, _ = flatten_sentences(sentences)
    sentence_starts = []
    offset = 0
    for sentence in sentences:
        sentence_starts.append(offset)
        offset += len(sentence)
    trigger = event.trigger
    trigger_sentence = sentence_ids[trigger.start]
    return ClassicalContext(
        tuple(word.lower() for word in words), tuple(sentence_ids),
        tuple(sentence_starts), trigger, event.event_type,
        tuple(words[index].lower() for index in range(trigger.start, trigger.end + 1)),
        trigger_sentence, (trigger.start + trigger.end) // 2,
    )


def classical_features(context, pair):
    words = context.words
    sentence_ids = context.sentence_ids
    trigger = context.trigger
    span = pair.span
    trigger_sentence = context.trigger_sentence
    candidate_sentence = sentence_ids[span.start]
    trigger_words = context.trigger_words
    candidate_words = words[span.start:span.end + 1]
    candidate_sentence_start = context.sentence_starts[candidate_sentence]
    trigger_sentence_start = context.sentence_starts[trigger_sentence]
    features = {
        "bias": 1,
        f"event={context.event_type}": 1,
        f"role={pair.role}": 1,
        f"event_role={context.event_type}|{pair.role}": 1,
        f"width={span.end - span.start + 1}": 1,
        f"sentence_distance={_bucket(candidate_sentence - trigger_sentence)}": 1,
        f"candidate_start_offset={_bucket(span.start - candidate_sentence_start)}": 1,
        f"candidate_end_offset={_bucket(span.end - candidate_sentence_start)}": 1,
        f"trigger_start_offset={_bucket(trigger.start - trigger_sentence_start)}": 1,
        f"trigger_end_offset={_bucket(trigger.end - trigger_sentence_start)}": 1,
        f"candidate_first={candidate_words[0]}": 1,
        f"candidate_last={candidate_words[-1]}": 1,
    }
    for token in trigger_words:
        features[f"trigger_token={token}"] = 1
    for token in candidate_words:
        features[f"candidate_token={token}"] = 1
    for relative in (-2, -1, 1, 2):
        for boundary, ti in (("start", trigger.start + relative),
                             ("end", trigger.end + relative)):
            if 0 <= ti < len(words) and sentence_ids[ti] == trigger_sentence:
                features[f"trigger_{boundary}_context_{relative}={words[ti]}"] = 1
        for boundary, ci in (("start", span.start + relative),
                             ("end", span.end + relative)):
            if 0 <= ci < len(words) and sentence_ids[ci] == candidate_sentence:
                features[f"candidate_{boundary}_context_{relative}={words[ci]}"] = 1
    candidate_mid = (span.start + span.end) // 2
    distance = candidate_mid - context.trigger_midpoint
    features[f"signed_token_distance={_bucket(distance)}"] = 1
    return features
