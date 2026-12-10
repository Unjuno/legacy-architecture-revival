"""Task 2 query/state path for frozen R40 event extractors."""
from __future__ import annotations
import re
from dataclasses import dataclass

from experiments.babi_task03_h1_h2_h3.core import Event, lexical_event


def norm(text: str) -> str:
    s = re.sub(r"\s+", " ", text.strip().rstrip(".,?!")).casefold()
    if s.startswith(("the ", "a ", "an ")):
        s = s.split(" ", 1)[1]
    return s


@dataclass(frozen=True)
class Fact:
    line_id: int
    text: str


@dataclass(frozen=True)
class Query:
    line_id: int
    text: str
    answer: str
    support_ids: tuple[int, ...]


@dataclass
class Story:
    story_id: int
    facts: list[Fact]
    queries: list[Query]


def parse_validation_stories(text: str) -> tuple[list[Story], list[dict]]:
    stories, errors = [], []
    current = None
    sid = -1
    for lineno, raw in enumerate(text.splitlines(), 1):
        if not raw.strip():
            continue
        m = re.match(r"^(\d+) (.*)$", raw)
        if not m:
            errors.append({"line": lineno, "error": "missing_story_line_number"})
            continue
        line_id, body = int(m.group(1)), m.group(2)
        if line_id == 1:
            if current is not None:
                stories.append(current)
            sid += 1
            current = Story(sid, [], [])
        if current is None:
            errors.append({"line": lineno, "error": "record_before_story"})
            continue
        fields = body.split("\t")
        if len(fields) == 1:
            current.facts.append(Fact(line_id, fields[0].strip()))
        elif len(fields) == 3:
            try:
                support = tuple(int(x) for x in fields[2].split())
            except ValueError:
                support = ()
                errors.append({"line": lineno, "error": "support_id_parse"})
            current.queries.append(Query(line_id, fields[0].strip(), norm(fields[1]), support))
        else:
            errors.append({"line": lineno, "error": "unexpected_field_count"})
    if current is not None:
        stories.append(current)
    return stories, errors


QUERY_RE = re.compile(r"^Where is (.+?)\?$", re.I)


def parse_location_query(question: str):
    m = QUERY_RE.fullmatch(question.strip())
    return norm(m.group(1)) if m else None


def predict_story_query(story: Story, query: Query, extractor):
    """Reparse only preceding facts for each query; labels/support are not inputs."""
    actor = parse_location_query(query.text)
    if actor is None:
        return None, {"query_parse_failed": True, "facts_seen": 0, "facts_unparsed": 0}
    locations = {}
    seen = unparsed = 0
    for fact in story.facts:
        if fact.line_id >= query.line_id:
            continue
        seen += 1
        event = extractor(fact.text, fact.line_id)
        if event is None:
            unparsed += 1
            continue
        if event.kind == "move":
            dest = event.location
            if dest == "there":
                dest = locations.get(event.actor)
            if dest:
                locations[event.actor] = norm(dest)
    return locations.get(actor), {"query_parse_failed": False, "facts_seen": seen, "facts_unparsed": unparsed}


def lexical_extractor(sentence: str, line_id: int = -1):
    return lexical_event(sentence, line_id)
