#!/usr/bin/env python3
"""Generate fresh project-authored path-finding worlds for R10.

No bAbI example files are read. `--split test` is reserved for the frozen
confirmatory coordinator; use `--split train` or `--split validation` while
developing the candidate and verifier.
"""
from __future__ import annotations

import argparse
import json
import random
from collections import deque
from pathlib import Path

NAMES = ("bedroom", "bathroom", "kitchen", "office", "garden", "hallway")
DIRS = {"north": (0, -1), "south": (0, 1), "east": (1, 0), "west": (-1, 0)}
OPP = {"north": "south", "south": "north", "east": "west", "west": "east"}
CANONICAL = {d: d + " of" for d in DIRS}
PARAPHRASES = {
    "P1": {"north": "above", "south": "below", "east": "to the right of", "west": "to the left of"},
    "P2": {"north": "located north of", "south": "located south of", "east": "located east of", "west": "located west of"},
    "P3": {"north": "situated to the north of", "south": "situated to the south of", "east": "situated to the east of", "west": "situated to the west of"},
    "P4": {"north": "lies north of", "south": "lies south of", "east": "lies east of", "west": "lies west of"},
    "P5": {"north": "positioned above", "south": "positioned below", "east": "positioned right of", "west": "positioned left of"},
}


def render_fact(subj: str, direction: str, obj: str, template_id: str) -> str:
    cue = CANONICAL[direction] if template_id == "CANONICAL" else PARAPHRASES[template_id][direction]
    return f"The {subj} is {cue} the {obj}."


def route(coords: dict[str, tuple[int, int]], start: str, goal: str) -> list[str]:
    # Independent simple BFS on grid coordinates; generated graph is a tree.
    pred: dict[tuple[int, int], tuple[tuple[int, int], str] | None] = {coords[start]: None}
    pos_to_name = {pos: name for name, pos in coords.items()}
    queue = deque([coords[start]])
    while queue:
        p = queue.popleft()
        if p == coords[goal]:
            out = []
            while pred[p] is not None:
                prev, d = pred[p]
                out.append(d)
                p = prev
            return list(reversed(out))
        for d, (dx, dy) in DIRS.items():
            q = p[0] + dx, p[1] + dy
            if q in pos_to_name and q not in pred:
                pred[q] = (p, d)
                queue.append(q)
    raise ValueError("generated graph is disconnected")


def generate_story(seed: int, story_id: int, split: str, template_id: str) -> dict:
    rng = random.Random((seed << 32) ^ story_id)
    path_length = rng.choice((2, 3))
    coords: dict[str, tuple[int, int]] = {"n0": (0, 0)}
    path_ids = ["n0"]
    current = (0, 0)
    for i in range(1, path_length + 1):
        choices = list(DIRS.items())
        rng.shuffle(choices)
        for _, (dx, dy) in choices:
            p = current[0] + dx, current[1] + dy
            touching = [k for k, old in coords.items()
                        if abs(old[0] - p[0]) + abs(old[1] - p[1]) == 1]
            if p not in coords.values() and touching == [f"n{i - 1}"]:
                node = f"n{i}"
                coords[node] = p
                path_ids.append(node)
                current = p
                break
        else:
            raise RuntimeError("self-avoiding chain construction failed")

    # Attach exactly two leaves. This mirrors the source task's decoys while
    # keeping the generated graph a tree, making every route unique.
    next_id = path_length + 1
    for _ in range(2):
        candidates = []
        for node, p in coords.items():
            for d, (dx, dy) in DIRS.items():
                q = p[0] + dx, p[1] + dy
                touching = sum(abs(old[0] - q[0]) + abs(old[1] - q[1]) == 1
                               for old in coords.values())
                if q not in coords.values() and touching == 1:
                    candidates.append((node, d, q))
        if not candidates:
            raise RuntimeError("no leaf placement available")
        parent, _, q = rng.choice(candidates)
        coords[f"n{next_id}"] = q
        next_id += 1
    if len(coords) not in (5, 6) or len(set(coords.values())) != len(coords):
        raise AssertionError("invalid generated graph size/coordinates")

    selected = rng.sample(NAMES, len(coords))
    name_of = dict(zip(coords, selected))
    facts = []
    direction_for_delta = {vector: direction for direction, vector in DIRS.items()}
    nodes = list(coords)
    for i, a in enumerate(nodes):
        for b in nodes[i + 1:]:
            ax, ay = coords[a]
            bx, by = coords[b]
            delta = (ax - bx, ay - by)
            if delta in direction_for_delta:
                d = direction_for_delta[delta]
                facts.append({"subject": name_of[a], "direction": d, "object": name_of[b],
                              "text": render_fact(name_of[a], d, name_of[b], template_id)})
            elif (-delta[0], -delta[1]) in direction_for_delta:
                d = direction_for_delta[(-delta[0], -delta[1])]
                facts.append({"subject": name_of[b], "direction": d, "object": name_of[a],
                              "text": render_fact(name_of[b], d, name_of[a], template_id)})
    if len(facts) != len(coords) - 1:
        raise AssertionError("edge count does not describe a tree")
    queries = []
    named_coords = {name_of[n]: p for n, p in coords.items()}
    for source in selected:
        for target in selected:
            if source == target:
                continue
            text = f"How do you go from the {source} to the {target}?"
            queries.append({"source": source, "target": target, "text": text,
                            "gold": route(named_coords, source, target)})
    return {"split": split, "seed": seed, "story_id": story_id, "template_id": template_id,
            "facts": facts, "queries": queries,
            "audit_only": {"coordinates": {name_of[n]: list(p) for n, p in coords.items()},
                           "planted_path": [name_of[n] for n in path_ids], "planted_path_length": path_length}}


def template_for(split: str, story_id: int) -> str:
    if split == "train":
        return "CANONICAL"
    if split == "validation":
        return ("P1", "P2", "P3", "P4")[story_id % 4]
    if split == "test":
        return "P5"
    raise ValueError(split)


def generate_split(split: str, count: int, seed: int) -> list[dict]:
    return [generate_story(seed, i, split, template_for(split, i)) for i in range(count)]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", required=True, choices=("train", "validation", "test"))
    ap.add_argument("--count", required=True, type=int)
    ap.add_argument("--seed", required=True, type=int)
    ap.add_argument("--output", required=True, type=Path)
    args = ap.parse_args()
    records = generate_split(args.split, args.count, args.seed)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text("".join(json.dumps(r, sort_keys=True, separators=(",", ":")) + "\n" for r in records))
    print(json.dumps({"split": args.split, "seed": args.seed, "stories": len(records),
                      "facts": sum(len(r["facts"]) for r in records),
                      "queries": sum(len(r["queries"]) for r in records), "output": str(args.output)}))


if __name__ == "__main__":
    main()
