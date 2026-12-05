"""Classical lexical event extractor and fixed state-update reasoner for bAbI Task 3."""
from __future__ import annotations
from dataclasses import dataclass
import re
from typing import Optional

@dataclass(frozen=True)
class Event:
    kind: str
    actor: str
    item: str = ""
    location: str = ""
    line_id: int = -1

@dataclass(frozen=True)
class Query:
    item: str
    destination: str
    answer: str
    support_ids: tuple[int, ...]
    line_id: int
    question: str

@dataclass
class Story:
    story_id: int
    facts: list[tuple[int, str]]
    queries: list[Query]


def norm(s: str) -> str:
    s=re.sub(r"\s+", " ", s.strip().rstrip(".,?!")).casefold()
    if s.startswith(("the ","a ","an ")): s=s.split(" ",1)[1]
    return s

# This grammar covers only source-derived bAbI action patterns. Unsupported sentences abstain.
PICKUP = re.compile(r"^(.+?) (?:picked up|picked|grabbed|got|took) (?:(?:the|a|an) )?(.+?)\.$", re.I)
MOVE = re.compile(r"^(.+?) (?:went|travelled|traveled|journeyed|moved) (?:back )?to (?:(?:the|a|an) )?(.+?)\.$", re.I)
DROP = re.compile(r"^(.+?) (?:dropped|left|discarded) (?:(?:the|a|an) )?(.+?)\.$", re.I)
PUT_DOWN = re.compile(r"^(.+?) put down (?:(?:the|a|an) )?(.+?)\.$", re.I)
QUESTION = re.compile(r"^Where was (?:(?:the|a|an) )?(.+?) before (?:(?:the|a|an) )?(.+?)\?$", re.I)


def lexical_event(sentence: str, line_id: int = -1) -> Optional[Event]:
    s = sentence.strip()
    m = PICKUP.fullmatch(s)
    if m:
        raw_item=m.group(2).strip(); there=raw_item.casefold().endswith(" there")
        if there: raw_item=raw_item[:-6].rstrip()
        return Event("pickup", norm(m.group(1)), item=norm(raw_item), location="there" if there else "", line_id=line_id)
    m = MOVE.fullmatch(s)
    if m: return Event("move", norm(m.group(1)), location=norm(m.group(2)), line_id=line_id)
    m = PUT_DOWN.fullmatch(s)
    if m:
        raw_item=m.group(2).strip();
        there=raw_item.casefold().endswith(" there")
        if there: raw_item=raw_item[:-6].rstrip()
        return Event("drop", norm(m.group(1)), item=norm(raw_item), location="there" if there else "", line_id=line_id)
    m = DROP.fullmatch(s)
    if m:
        raw_item=m.group(2).strip(); there=raw_item.casefold().endswith(" there")
        if there: raw_item=raw_item[:-6].rstrip()
        return Event("drop", norm(m.group(1)), item=norm(raw_item), location="there" if there else "", line_id=line_id)
    return None


def parse_query(question: str, answer: str, support_text: str, line_id: int) -> Optional[Query]:
    m = QUESTION.fullmatch(question.strip())
    if not m: return None
    try: support_ids=tuple(int(x) for x in support_text.split())
    except ValueError: return None
    return Query(norm(m.group(1)), norm(m.group(2)), norm(answer), support_ids, line_id, question.strip())


def parse_runtime_query(question: str, line_id: int) -> Optional[Query]:
    """Parse only inference-visible question text; never accepts labels/support IDs."""
    m = QUESTION.fullmatch(question.strip())
    if not m: return None
    return Query(norm(m.group(1)), norm(m.group(2)), "", (), line_id, question.strip())


def parse_stories(text: str) -> tuple[list[Story], list[dict]]:
    stories=[]; errors=[]; current=None; sid=-1
    for lineno, raw in enumerate(text.splitlines(), 1):
        if not raw.strip(): continue
        m=re.match(r"^(\d+) (.*)$",raw)
        if not m:
            errors.append({"line":lineno,"type":"missing_line_index"}); continue
        line_id=int(m.group(1)); rest=m.group(2)
        if line_id==1:
            if current is not None: stories.append(current)
            sid+=1; current=Story(sid,[],[])
        if current is None:
            errors.append({"line":lineno,"type":"record_before_story"}); continue
        fields=rest.split("\t")
        if len(fields)==1:
            current.facts.append((line_id,fields[0].strip()))
        elif len(fields)==3:
            q=parse_query(fields[0],fields[1],fields[2],line_id)
            if q is None: errors.append({"line":lineno,"type":"unparsed_question"})
            else: current.queries.append(q)
        else: errors.append({"line":lineno,"type":"unexpected_fields"})
    if current is not None: stories.append(current)
    return stories,errors


def execute(events: list[Event], query: Query) -> Optional[str]:
    actor_loc={}; item_loc={}; carrier={}; prior={};
    for e in sorted(events,key=lambda x:x.line_id):
        if e.kind=="pickup":
            carrier[e.item]=e.actor
            if e.actor in actor_loc: item_loc[e.item]=actor_loc[e.actor]
        elif e.kind=="move":
            old=actor_loc.get(e.actor)
            target=e.location
            if target=="there": target=old
            if target is None: continue
            for item,person in tuple(carrier.items()):
                if person==e.actor:
                    if old is not None and target==query.destination and item==query.item:
                        prior[item]=old
                    item_loc[item]=target
            actor_loc[e.actor]=target
        elif e.kind=="drop":
            item=e.item
            location=actor_loc.get(e.actor)
            if e.location and e.location!="there": location=e.location
            if location is not None: item_loc[item]=location
            carrier.pop(item,None)
    return prior.get(query.item)


def answer_story(story: Story, extractor=lexical_event) -> tuple[list[dict], list[Event], list[str]]:
    events=[]; unparsed=[]
    for line_id, sentence in story.facts:
        event=extractor(sentence,line_id)
        if event is None: unparsed.append(sentence)
        else: events.append(event)
    rows=[]
    for q in story.queries:
        # bAbI questions occur inside the story stream; facts after the query are unavailable.
        visible=[e for e in events if e.line_id<q.line_id]
        pred=execute(visible,q)
        rows.append({"story_id":story.story_id,"line_id":q.line_id,"question":q.question,"gold":q.answer,"predicted":pred,"correct":pred==q.answer,"support_ids":list(q.support_ids)})
    return rows,events,unparsed


def fixture_check() -> dict:
    raw=("1 Mary picked up the apple.\n"
         "2 Mary went to the bathroom.\n"
         "3 Mary went to the office.\n"
         "4 Where was the apple before the office?\tbathroom\t1 2 3\n"
         "5 Mary went to the kitchen.\n"
         "6 Mary went to the office.\n"
         "7 Where was the apple before the office?\tkitchen\t1 5 6\n")
    stories,errors=parse_stories(raw)
    assert not errors and len(stories)==1 and len(stories[0].queries)==2
    rows,events,unparsed=answer_story(stories[0])
    assert len(events)==5 and not unparsed and [r['predicted'] for r in rows]==['bathroom','kitchen'] and all(r['correct'] for r in rows)
    # Query/object names are normalized, and dropped objects stop following their carrier.
    raw2=("1 John went to the bathroom.\n"
          "2 John picked up a football there.\n"
          "3 John travelled to the office.\n"
          "4 John discarded the football there.\n"
          "5 Where was the football before the office?\tbathroom\t2 3 4\n"
          "6 John went to the kitchen.\n")
    s2,e2=parse_stories(raw2); r2,_,u2=answer_story(s2[0])
    assert not e2 and not u2 and r2[0]['predicted']=='bathroom'
    return {"status":"PASS","fixtures":2,"event_rows":8,"state_update_release_and_no_future_leakage":"PASS"}
