#!/usr/bin/env python3
"""Run the preregistered four-node DeReLab paper/code semantic fixture.

The upstream source is fetched separately from its pinned commit and supplied by
--source. A tiny in-memory NetworkX-compatible interface is enough for this
fixture, so the runner has no third-party dependency.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import sys
import types
from pathlib import Path


PINNED_SOURCE_SHA256 = "43aa759695cea36d477b1e1199796c2da4c82f98ba00a2001a14ef74b2a7755c"


class TinyGraph:
    def __init__(self, nodes=()):
        self.nodes = list(nodes)
        self.edges = {node: {} for node in self.nodes}

    def add_edge(self, source, target, **attributes):
        for node in (source, target):
            if node not in self.edges:
                self.nodes.append(node)
                self.edges[node] = {}
        self.edges[source][target] = attributes

    def successors(self, node):
        return list(self.edges[node])

    def predecessors(self, node):
        return [source for source in self.nodes if node in self.edges[source]]

    def has_edge(self, source, target):
        return target in self.edges[source]

    def __getitem__(self, source):
        return self.edges[source]

    def subgraph(self, selected):
        selected = set(selected)
        result = TinyGraph(node for node in self.nodes if node in selected)
        for source in result.nodes:
            for target, attrs in self.edges[source].items():
                if target in selected:
                    result.add_edge(source, target, **attrs)
        return result


def topological_sort(graph):
    remaining = {node: set(graph.predecessors(node)) for node in graph.nodes}
    ready = [node for node in graph.nodes if not remaining[node]]
    emitted = []
    while ready:
        node = ready.pop(0)
        emitted.append(node)
        for successor in graph.successors(node):
            remaining[successor].discard(node)
            if not remaining[successor] and successor not in emitted and successor not in ready:
                ready.append(successor)
    if len(emitted) != len(graph.nodes):
        raise ValueError("fixture graph must be acyclic")
    return emitted


def build_fixture():
    graph = TinyGraph(("x", "b", "p", "y"))
    graph.add_edge("x", "b", sign="+")
    graph.add_edge("b", "p", sign="+")
    graph.add_edge("x", "p", sign="-")
    graph.add_edge("p", "y", sign="+")
    return graph


def paper_algorithm_1(graph, source, target):
    # Algorithm 1: trim to nodes on a path to target from a source-positive
    # reachable node, then propagate through true parents only. The fixture
    # has no conflict-resolution branch; its outcome turns solely on the
    # stated no-valid-parent case (lines 36–38 of printed p. 30).
    forward = {source}
    queue = [source]
    while queue:
        node = queue.pop(0)
        for successor in graph.successors(node):
            if graph[node][successor].get("sign") == "+" and successor not in forward:
                forward.add(successor)
                queue.append(successor)

    backward = {target}
    queue = [target]
    while queue:
        node = queue.pop(0)
        for predecessor in graph.predecessors(node):
            if predecessor not in backward:
                backward.add(predecessor)
                queue.append(predecessor)
    relevant = forward & backward

    state = {source: True}
    for node in topological_sort(graph.subgraph(relevant)):
        if node == source:
            continue
        if graph.has_edge(source, node):
            state[node] = graph[source][node].get("sign") == "+"
            continue
        positive_parents = {
            parent for parent in graph.predecessors(node)
            if state.get(parent) is True and graph[parent][node].get("sign") == "+"
        }
        negative_parents = {
            parent for parent in graph.predecessors(node)
            if state.get(parent) is True and graph[parent][node].get("sign") == "-"
        }
        if positive_parents and not negative_parents:
            state[node] = True
        elif negative_parents and not positive_parents:
            state[node] = False
        elif positive_parents and negative_parents:
            state[node] = "Skeptical/Unknown"  # conflict case is not reached
        else:
            state[node] = "Skeptical/Unknown"
    return state.get(target, "Skeptical/Unknown"), state


def load_pinned_resolver(source_path):
    payload = source_path.read_bytes()
    digest = hashlib.sha256(payload).hexdigest()
    if digest != PINNED_SOURCE_SHA256:
        raise ValueError(f"upstream source SHA-256 mismatch: {digest}")

    fake_networkx = types.ModuleType("networkx")
    fake_networkx.topological_sort = topological_sort
    previous = sys.modules.get("networkx")
    sys.modules["networkx"] = fake_networkx
    try:
        module_name = "derelab_pinned_pmpm_fixture"
        spec = importlib.util.spec_from_file_location(module_name, source_path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    finally:
        if previous is None:
            sys.modules.pop("networkx", None)
        else:
            sys.modules["networkx"] = previous
    return module.query_defeasible_graph, digest


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    graph = build_fixture()
    upstream, digest = load_pinned_resolver(args.source)
    upstream_result = upstream(graph, "x", "y")
    paper_result, paper_states = paper_algorithm_1(graph, "x", "y")
    outcome = {
        "fixture": {
            "nodes": ["x", "b", "p", "y"],
            "edges": [["x", "b", "+"], ["b", "p", "+"], ["x", "p", "-"], ["p", "y", "+"]],
            "query": ["x", "y"],
        },
        "pinned_source_sha256": digest,
        "upstream_result": upstream_result,
        "paper_algorithm_1_result": paper_result,
        "paper_states_by_node": paper_states,
        "decision": "PASS_DISCRIMINATING_FIXTURE"
        if upstream_result == "False" and paper_result == "Skeptical/Unknown"
        else "FAIL_FIXTURE",
        "scope": "single data-free source/specification fixture; not a formal-semantic or performance result",
    }
    rendered = json.dumps(outcome, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    print(rendered, end="")
    if outcome["decision"] != "PASS_DISCRIMINATING_FIXTURE":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
