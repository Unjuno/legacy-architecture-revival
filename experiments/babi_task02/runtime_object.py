"""Object-location state executor for the bAbI Task 2 development protocol."""
from __future__ import annotations
import re
from experiments.babi_task02.runtime import Story, Query, norm

ITEM_QUERY_RE = re.compile(r"^Where is (.+?)\?$", re.I)

def parse_item_query(question: str):
    m=ITEM_QUERY_RE.fullmatch(question.strip())
    return norm(m.group(1)) if m else None

def predict_story_item_query(story: Story, query: Query, extractor):
    """Replay preceding events into actor/item/carrier maps and return current item location."""
    item=parse_item_query(query.text)
    if item is None:
        return None,{"query_parse_failed":True,"facts_seen":0,"facts_unparsed":0,"item_state_missing":True}
    actor_location={};item_location={};carrier={};seen=unparsed=0
    for fact in story.facts:
        if fact.line_id>=query.line_id:continue
        seen+=1
        event=extractor(fact.text,fact.line_id)
        if event is None:
            unparsed+=1;continue
        if event.kind=="pickup":
            carrier[event.item]=event.actor
            if event.location and event.location!="there":
                item_location[event.item]=norm(event.location)
            elif event.actor in actor_location:
                item_location[event.item]=actor_location[event.actor]
        elif event.kind=="move":
            old=actor_location.get(event.actor)
            target=event.location
            if target=="there":target=old
            if target is None:continue
            for carried,owner in tuple(carrier.items()):
                if owner==event.actor:item_location[carried]=target
            actor_location[event.actor]=target
        elif event.kind=="drop":
            location=actor_location.get(event.actor)
            if event.location and event.location!="there":location=event.location
            if location is not None:item_location[event.item]=norm(location)
            carrier.pop(event.item,None)
    answer=item_location.get(item)
    return answer,{"query_parse_failed":False,"facts_seen":seen,"facts_unparsed":unparsed,"item_state_missing":answer is None}
