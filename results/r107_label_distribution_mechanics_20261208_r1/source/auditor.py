"""Independent input and candidate-collision auditor for R107.

This module imports neither the generator, marker DFA, nor generator constants.
Its path evaluator applies one relation token at a time and computes D* as a
standalone graph closure. The source-derived Table-2/Table-3 specification is
necessarily shared; this is algorithmically independent, not semantic gold.
"""
from __future__ import annotations

from collections import defaultdict, deque
import hashlib
import json
import re
from collections import Counter
from typing import Iterable, Mapping, Sequence


FIELDS = frozenset({
    "schema", "node_count", "primitive_facts", "marker_origins",
    "candidate_targets", "density", "split", "cluster_root_seed",
    "graph_index", "graph_uid",
})
SCHEMA = "r107-graph-v1"
RELATIONS = ("I", "D", "S", "C", "F", "V")
RELATION_RANK = {name: i for i, name in enumerate(RELATIONS)}
PATHS = {
    "Elaboration": (("I", 0), ("D*", 0), ("S", 0), ("C", 0), ("D*", 0)),
    "Ref": (("I", 0), ("D*", 0)),
    "Filler": (("F", 1), ("S", 1), ("I", 0), ("D*", 0)),
    "View": (("I", 0), ("D*", 0), ("V", 0), ("D*", 0), ("C", 1)),
    "Constraint": (("I", 0), ("D*", 0), ("S", 0)),
}
CLASS_ORDER = (
    "Double Elaboration", "Elaboration", "Reference Resolution",
    "View Application", "Concretion", "Relation Concretion",
)
COLLISIONS = {
    frozenset(("Elaboration", "Elaboration")): ("Double Elaboration",),
    frozenset(("Elaboration", "Ref")): ("Elaboration",),
    frozenset(("Ref", "Ref")): ("Reference Resolution",),
    frozenset(("Constraint", "View")): ("View Application",),
    frozenset(("Elaboration", "Filler")): ("Concretion", "Relation Concretion"),
}
MARKER_RE = re.compile(r"m\d{2}\Z")
SPLITS = {"fit", "dev", "confirm"}
PROTOTYPE_SPLIT_SEEDS = {
    "fit": set(range(307011, 307031)),
    "dev": set(range(307101, 307121)),
    "confirm": set(range(307201, 307221)),
}


def _int(value: object, field: str, minimum: int = 0) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
        raise ValueError(f"{field} must be an integer >= {minimum}")
    return value


def canonical_input_bytes(record: Mapping) -> bytes:
    """Validate and serialize the declared input schema without generator code."""
    if set(record) != FIELDS:
        raise ValueError("input field set mismatch")
    if record["schema"] != SCHEMA:
        raise ValueError("schema mismatch")
    n = _int(record["node_count"], "node_count", 1)
    if record["density"] not in ("sparse", "dense"):
        raise ValueError("invalid density")
    if record["split"] not in SPLITS:
        raise ValueError("invalid split")
    seed = _int(record["cluster_root_seed"], "cluster_root_seed")
    index = _int(record["graph_index"], "graph_index")
    if record["graph_uid"] != f"{record['split']}/{seed}/{index}":
        raise ValueError("graph_uid mismatch")

    facts = []
    fact_set = set()
    for row in record["primitive_facts"]:
        if not isinstance(row, (tuple, list)) or len(row) != 3:
            raise ValueError("primitive fact must contain source,label,target")
        source, label, target = row
        source = _int(source, "fact source")
        target = _int(target, "fact target")
        if source >= n or target >= n or source == target or label not in RELATION_RANK:
            raise ValueError("invalid primitive fact")
        fact = (source, label, target)
        if fact in fact_set:
            raise ValueError("duplicate primitive fact")
        fact_set.add(fact)
        facts.append(fact)
    facts.sort(key=lambda fact: (fact[0], RELATION_RANK[fact[1]], fact[2]))

    origins, marker_ids, origin_nodes = [], set(), set()
    for row in record["marker_origins"]:
        if not isinstance(row, (tuple, list)) or len(row) != 2:
            raise ValueError("marker origin must contain marker ID and node ID")
        marker, node = row
        node = _int(node, "origin node")
        if not isinstance(marker, str) or not MARKER_RE.fullmatch(marker):
            raise ValueError("invalid marker ID")
        if marker in marker_ids or node in origin_nodes or node >= n:
            raise ValueError("duplicate or out-of-range origin")
        marker_ids.add(marker)
        origin_nodes.add(node)
        origins.append((marker, node))
    if not origins:
        raise ValueError("no marker origins")
    origins.sort()

    targets = []
    for value in record["candidate_targets"]:
        node = _int(value, "candidate target")
        if node >= n or node in origin_nodes:
            raise ValueError("invalid candidate target")
        targets.append(node)
    if len(targets) != len(set(targets)):
        raise ValueError("duplicate candidate target")
    targets.sort()

    normalized = {
        "schema": SCHEMA,
        "node_count": n,
        "primitive_facts": [list(row) for row in facts],
        "marker_origins": [list(row) for row in origins],
        "candidate_targets": targets,
        "density": record["density"],
        "split": record["split"],
        "cluster_root_seed": seed,
        "graph_index": index,
        "graph_uid": record["graph_uid"],
    }
    return json.dumps(normalized, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("utf-8")


def audit_protocol_shape(
    record: Mapping, *, allow_nonregistered_fixture: bool = False,
    allow_prototype_identity: bool = False,
) -> dict:
    """Validate shape; production identity ranges remain unset pending review."""
    raw = canonical_input_bytes(record)
    if record["node_count"] != 80:
        raise ValueError("R107 node_count must equal 80")
    expected_markers = {f"m{i:02d}" for i in range(12)}
    if {marker for marker, _node in record["marker_origins"]} != expected_markers:
        raise ValueError("R107 requires exactly marker IDs m00..m11")
    if len(record["candidate_targets"]) != 16:
        raise ValueError("R107 requires 16 candidate targets")
    fixture_identity = (record["split"], record["cluster_root_seed"], record["graph_index"], record["graph_uid"])
    if allow_nonregistered_fixture:
        if fixture_identity != ("fit", 0, 0, "fit/0/0") or record["density"] != "sparse":
            raise ValueError("nonregistered fixture must use the isolated fit/0/0 sparse identity")
    elif allow_prototype_identity:
        if record["cluster_root_seed"] not in PROTOTYPE_SPLIT_SEEDS[record["split"]] or record["graph_index"] not in range(25):
            raise ValueError("seed/index outside the quarantined prototype ranges")
        cluster_ordinal = record["cluster_root_seed"] - min(PROTOTYPE_SPLIT_SEEDS[record["split"]])
        expected_density = "sparse" if (record["graph_index"] + cluster_ordinal) % 2 == 0 else "dense"
        if record["density"] != expected_density:
            raise ValueError("density does not match the unique graph-ID allocation rule")
    else:
        raise ValueError("no registered R107 seed namespace is active; use explicit prototype or fixture mode")
    wanted_facts = {"sparse": 160, "dense": 640}[record["density"]]
    if len(record["primitive_facts"]) != wanted_facts:
        raise ValueError("primitive-fact count does not match density")
    return {"canonical_sha256": hashlib.sha256(raw).hexdigest(), "facts": wanted_facts, "protocol_shape": "PASS"}


def _colored_graph(record: Mapping):
    import networkx as nx

    graph = nx.MultiDiGraph()
    origins = {node for _marker, node in record["marker_origins"]}
    targets = set(record["candidate_targets"])
    if origins & targets:
        raise ValueError("origin and target roles overlap")
    for node in range(record["node_count"]):
        role = "origin" if node in origins else "candidate" if node in targets else "other"
        graph.add_node(node, role=role)
    for source, label, target in record["primitive_facts"]:
        graph.add_edge(source, target, label=label)
    return nx, graph


def _role_wl_hash(record: Mapping) -> str:
    nx, multi = _colored_graph(record)
    simple = nx.DiGraph()
    simple.add_nodes_from((node, dict(attrs)) for node, attrs in multi.nodes(data=True))
    pair_labels = defaultdict(list)
    for source, target, attrs in multi.edges(data=True):
        pair_labels[(source, target)].append(attrs["label"])
    for (source, target), labels in pair_labels.items():
        simple.add_edge(source, target, labels=",".join(sorted(labels, key=RELATION_RANK.__getitem__)))
    digest = nx.weisfeiler_lehman_graph_hash(
        simple, node_attr="role", edge_attr="labels", iterations=4, digest_size=32,
    )
    return f"{len(simple)}:{simple.number_of_edges()}:{digest}"


def role_preserving_isomorphism(record_a: Mapping, record_b: Mapping) -> dict[int, int] | None:
    """Exact directed, relation-labeled VF2 map with origin/target role colors."""
    nx, graph_a = _colored_graph(record_a)
    _, graph_b = _colored_graph(record_b)
    if graph_a.number_of_nodes() != graph_b.number_of_nodes() or graph_a.number_of_edges() != graph_b.number_of_edges():
        return None
    if _role_wl_hash(record_a) != _role_wl_hash(record_b):
        return None

    def node_match(left, right):
        return left.get("role") == right.get("role")

    def edge_match(left, right):
        return Counter(edge["label"] for edge in left.values()) == Counter(edge["label"] for edge in right.values())

    matcher = nx.algorithms.isomorphism.MultiDiGraphMatcher(
        graph_a, graph_b, node_match=node_match, edge_match=edge_match,
    )
    return next(matcher.isomorphisms_iter(), None)


def duplicate_pairs(records: Sequence[Mapping]) -> list[tuple[int, int, str]]:
    """Find exact-byte or role-isomorphic duplicates within/across supplied splits."""
    buckets: dict[str, list[tuple[int, Mapping]]] = defaultdict(list)
    exact: dict[str, int] = {}
    seen_uids: dict[str, int] = {}
    duplicates = []
    for index, record in enumerate(records):
        canonical = canonical_input_bytes(record)
        graph_hash = hashlib.sha256(canonical).hexdigest()
        uid = record["graph_uid"]
        if uid in seen_uids:
            duplicates.append((seen_uids[uid], index, "duplicate_graph_uid"))
        else:
            seen_uids[uid] = index
        if graph_hash in exact:
            duplicates.append((exact[graph_hash], index, "identical_canonical_bytes"))
            continue
        exact[graph_hash] = index
        role_hash = _role_wl_hash(record)
        for prior_index, prior_record in buckets[role_hash]:
            if role_preserving_isomorphism(prior_record, record) is not None:
                duplicates.append((prior_index, index, "role_preserving_isomorphism"))
        buckets[role_hash].append((index, record))
    return duplicates


def _adjacency(facts: Iterable[Sequence]) -> dict[int, list[tuple[str, int, int]]]:
    graph: dict[int, list[tuple[str, int, int]]] = defaultdict(list)
    for source, label, target in facts:
        graph[source].append((label, 0, target))
        graph[target].append((label, 1, source))
    return graph


def _ends_after_pattern(graph: Mapping[int, Sequence[tuple[str, int, int]]], start: int, pattern) -> set[int]:
    frontier = {start}
    for label, inverse in pattern:
        if label == "D*":
            closure = set(frontier)
            queue = deque(frontier)
            while queue:
                node = queue.popleft()
                for edge_label, edge_inverse, neighbour in graph.get(node, ()):
                    if edge_label == "D" and edge_inverse == inverse and neighbour not in closure:
                        closure.add(neighbour)
                        queue.append(neighbour)
            frontier = closure
        else:
            frontier = {
                neighbour
                for node in frontier
                for edge_label, edge_inverse, neighbour in graph.get(node, ())
                if edge_label == label and edge_inverse == inverse
            }
        if not frontier:
            break
    return frontier


def enumerate_halves(record: Mapping) -> set[tuple[str, int, str]]:
    """Independent per-pattern relation closure; emits (marker,node,property)."""
    graph = _adjacency(record["primitive_facts"])
    accepted = set()
    for marker, origin in record["marker_origins"]:
        for property_name, pattern in PATHS.items():
            accepted.update((marker, node, property_name) for node in _ends_after_pattern(graph, origin, pattern))
    return accepted


def query_classes(halves: Iterable[tuple[str, int, str]], query: tuple[str, str, int]) -> tuple[str, ...]:
    left_marker, right_marker, target = query
    left_properties = {prop for marker, node, prop in halves if marker == left_marker and node == target}
    right_properties = {prop for marker, node, prop in halves if marker == right_marker and node == target}
    proposals = set()
    for left in left_properties:
        for right in right_properties:
            proposals.update(COLLISIONS.get(frozenset((left, right)), ()))
    return tuple(label for label in CLASS_ORDER if label in proposals)


def candidate_vector(record: Mapping, query: tuple[str, str, int], halves=None) -> tuple[bool, ...]:
    if len(query) != 3:
        raise ValueError("query must have three fields")
    left, right, target = query
    origin_map = dict(record["marker_origins"])
    if left not in origin_map or right not in origin_map or left >= right:
        raise ValueError("query markers must be known, distinct and sorted")
    if target not in set(record["candidate_targets"]):
        raise ValueError("query target is not designated")
    accepted = enumerate_halves(record) if halves is None else halves
    classes = set(query_classes(accepted, query))
    return tuple(name in classes for name in CLASS_ORDER)


class _ReferenceCounterStream:
    """Independent literal implementation of the R107 SHA-256 draw contract."""

    def __init__(self, split: str, seed: int, graph_index: int, component: str):
        key_text = f"r107-rng-v1 | {split} | {seed} | {graph_index} | {component}"
        self.key = hashlib.sha256(key_text.encode("utf-8")).digest()
        self.counter = 0
        self.calls = 0
        self.rejected = 0

    def randbelow(self, n: int) -> int:
        if isinstance(n, bool) or not isinstance(n, int) or n < 1:
            raise ValueError("n must be a positive integer")
        self.calls += 1
        limit = ((1 << 256) // n) * n
        while True:
            digest = hashlib.sha256(self.key + self.counter.to_bytes(8, "big")).digest()
            self.counter += 1
            value = int.from_bytes(digest, "big")
            if value < limit:
                return value % n
            self.rejected += 1

    def summary(self) -> dict:
        return {
            "stream_key_sha256": self.key.hex(),
            "counter_blocks_consumed": self.counter,
            "randbelow_calls": self.calls,
            "rejected_blocks": self.rejected,
        }


WITNESS_PAIRINGS = (
    ("Elaboration", "Elaboration", "m00", "m01", 12, ("Double Elaboration",)),
    ("Elaboration", "Ref", "m02", "m03", 13, ("Elaboration",)),
    ("Ref", "Ref", "m04", "m05", 14, ("Reference Resolution",)),
    ("Constraint", "View", "m06", "m07", 15, ("View Application",)),
    ("Elaboration", "Filler", "m08", "m09", 16, ("Concretion", "Relation Concretion")),
)
WITNESS_PROPERTY_ORDER = {name: i for i, name in enumerate(("Elaboration", "Ref", "Filler", "View", "Constraint"))}


def _expected_witness_path_rows() -> list[tuple[int, int, str, str, int, int]]:
    origins = {f"m{i:02d}": i for i in range(12)}
    rows = []
    for pairing_index, (left_property, right_property, left_marker, right_marker, target, _outputs) in enumerate(WITNESS_PAIRINGS):
        rows.append((pairing_index, 0, left_property, left_marker, origins[left_marker], target))
        rows.append((pairing_index, 1, right_property, right_marker, origins[right_marker], target))
    return sorted(rows, key=lambda row: (WITNESS_PROPERTY_ORDER[row[2]], row[0], row[1]))


def _pattern_lengths(tokens: Sequence, pattern) -> list[int]:
    cursor = 0
    lengths = []
    for label, inverse in pattern:
        if label == "D*":
            count = 0
            while cursor < len(tokens) and tuple(tokens[cursor]) == ("D", bool(inverse)):
                count += 1
                cursor += 1
            if count > 2:
                raise ValueError("D* witness length exceeds frozen {0,1,2} support")
            lengths.append(count)
        else:
            if cursor >= len(tokens) or tuple(tokens[cursor]) != (label, bool(inverse)):
                raise ValueError("witness path tokens do not match Table-2 pattern")
            cursor += 1
    if cursor != len(tokens):
        raise ValueError("extra tokens in witness path")
    return lengths


def _fact_from_noise_index(index: int) -> tuple[int, str, int]:
    universe = 80 * 6 * 79
    if isinstance(index, bool) or not isinstance(index, int) or not 0 <= index < universe:
        raise ValueError("noise index outside frozen primitive-fact universe")
    source, remainder = divmod(index, 6 * 79)
    label_rank, target_offset = divmod(remainder, 79)
    target = target_offset + int(target_offset >= source)
    return source, RELATIONS[label_rank], target


def _reference_permutation(stream: _ReferenceCounterStream, size: int = 80) -> list[int]:
    values = list(range(size))
    for i in range(size - 1, 0, -1):
        j = stream.randbelow(i + 1)
        values[i], values[j] = values[j], values[i]
    return values


def audit_generated_record(
    record: Mapping, manifest: Mapping, *, allow_nonregistered_fixture: bool = False,
    allow_prototype_identity: bool = False,
) -> dict:
    """Replay a generator record from its non-label manifest without generator imports.

    This verifies deterministic provenance and planted candidate witnesses. It
    does not validate whether those candidates are accepted semantic inferences.
    """
    audit_protocol_shape(
        record, allow_nonregistered_fixture=allow_nonregistered_fixture,
        allow_prototype_identity=allow_prototype_identity,
    )
    if manifest.get("graph_uid") != record["graph_uid"] or manifest.get("density") != record["density"]:
        raise ValueError("manifest graph identity/density mismatch")
    wanted_fact_count = {"sparse": 160, "dense": 640}[record["density"]]
    if manifest.get("target_fact_count") != wanted_fact_count:
        raise ValueError("manifest target fact count mismatch")

    expected_pairs = [
        {"pairing_index": i, "markers": [row[2], row[3]], "target_pre_permutation": row[4], "outputs": list(row[5])}
        for i, row in enumerate(WITNESS_PAIRINGS)
    ]
    if manifest.get("witness_pairings") != expected_pairs:
        raise ValueError("witness pairing manifest differs from frozen assignments")

    path_rows = _expected_witness_path_rows()
    manifest_paths = manifest.get("witness_paths")
    if not isinstance(manifest_paths, list) or len(manifest_paths) != len(path_rows):
        raise ValueError("witness path manifest must contain ten ordered paths")
    streams = {
        name: _ReferenceCounterStream(record["split"], record["cluster_root_seed"], record["graph_index"], name)
        for name in ("witness_lengths", "noise_facts", "node_permutation")
    }

    pre_facts: set[tuple[int, str, int]] = set()
    all_interiors: set[int] = set()
    next_expected_interior = 28
    for path, expected in zip(manifest_paths, path_rows):
        pairing_index, side_index, property_name, marker, origin, target = expected
        identity = (
            path.get("pairing_index"), path.get("side_index"), path.get("property"), path.get("marker_id"),
            path.get("origin_node_pre_permutation"), path.get("target_node_pre_permutation"),
        )
        if identity != expected:
            raise ValueError("witness path identity/order mismatch")
        tokens = path.get("tokens")
        interiors = path.get("interior_nodes_pre_permutation")
        if not isinstance(tokens, list) or not isinstance(interiors, list):
            raise ValueError("witness tokens/interiors must be lists")
        lengths = _pattern_lengths(tokens, PATHS[property_name])
        for length in lengths:
            if streams["witness_lengths"].randbelow(3) != length:
                raise ValueError("witness D* lengths do not match the registered RNG stream")
        if len(interiors) != len(tokens) - 1:
            raise ValueError("interior node count does not match path length")
        if any(isinstance(node, bool) or not isinstance(node, int) or not 28 <= node < 80 for node in interiors):
            raise ValueError("witness interior node outside reserved range")
        expected_interiors = list(range(next_expected_interior, next_expected_interior + len(interiors)))
        if interiors != expected_interiors:
            raise ValueError("witness interior allocation order mismatch")
        next_expected_interior += len(interiors)
        if all_interiors.intersection(interiors):
            raise ValueError("witness interiors are shared across paths")
        all_interiors.update(interiors)
        path_nodes = [origin, *interiors, target]
        if len(path_nodes) != len(tokens) + 1:
            raise ValueError("witness path node sequence length mismatch")
        for index, token in enumerate(tokens):
            if not isinstance(token, (list, tuple)) or len(token) != 2:
                raise ValueError("malformed witness path token")
            label, inverse = token
            if label not in RELATION_RANK or not isinstance(inverse, bool):
                raise ValueError("invalid witness path token")
            source, dest = path_nodes[index], path_nodes[index + 1]
            fact = (dest, label, source) if inverse else (source, label, dest)
            if fact in pre_facts:
                raise ValueError("witness manifest contains duplicate primitive facts")
            pre_facts.add(fact)

    witness_fact_count = len(pre_facts)
    noise_indices = manifest.get("noise_draw_indices")
    if not isinstance(noise_indices, list):
        raise ValueError("noise draw indices must be a list")
    rejected_noise = 0
    universe_size = 80 * 6 * 79
    for recorded_index in noise_indices:
        if len(pre_facts) >= wanted_fact_count:
            raise ValueError("noise manifest contains draws after target fact count was reached")
        expected_index = streams["noise_facts"].randbelow(universe_size)
        if expected_index != recorded_index:
            raise ValueError("noise draw sequence does not match SHA-256 stream")
        fact = _fact_from_noise_index(recorded_index)
        if fact in pre_facts:
            rejected_noise += 1
        else:
            pre_facts.add(fact)
    if len(pre_facts) != wanted_fact_count:
        raise ValueError("witness plus accepted noise facts do not reach target fact count")
    if manifest.get("noise_rejected_existing_fact_count") != rejected_noise:
        raise ValueError("noise rejection count mismatch")

    pre_record = dict(record)
    pre_record["primitive_facts"] = [list(fact) for fact in pre_facts]
    pre_record["marker_origins"] = [[f"m{i:02d}", i] for i in range(12)]
    pre_record["candidate_targets"] = list(range(12, 28))
    pre_hash = hashlib.sha256(canonical_input_bytes(pre_record)).hexdigest()
    if manifest.get("pre_permutation_graph_sha256") != pre_hash:
        raise ValueError("pre-permutation canonical hash mismatch")

    new_to_old = _reference_permutation(streams["node_permutation"])
    old_to_new = [0] * len(new_to_old)
    for new_node, old_node in enumerate(new_to_old):
        old_to_new[old_node] = new_node
    if manifest.get("node_permutation_new_to_old") != new_to_old:
        raise ValueError("new-to-old node permutation mismatch")
    if manifest.get("node_permutation_old_to_new") != old_to_new:
        raise ValueError("old-to-new node permutation mismatch")
    post_facts = {(old_to_new[s], label, old_to_new[t]) for s, label, t in pre_facts}
    got_facts = {tuple(row) for row in record["primitive_facts"]}
    got_origins = {tuple(row) for row in record["marker_origins"]}
    got_targets = set(record["candidate_targets"])
    if got_facts != post_facts:
        raise ValueError("permuted primitive facts do not replay")
    if got_origins != {(f"m{i:02d}", old_to_new[i]) for i in range(12)}:
        raise ValueError("permuted marker origins do not replay")
    if got_targets != {old_to_new[i] for i in range(12, 28)}:
        raise ValueError("permuted candidate targets do not replay")
    post_hash = hashlib.sha256(canonical_input_bytes(record)).hexdigest()
    if manifest.get("post_permutation_graph_sha256") != post_hash:
        raise ValueError("post-permutation canonical hash mismatch")
    expected_summaries = {name: stream.summary() for name, stream in streams.items()}
    if manifest.get("stream_summaries") != expected_summaries:
        raise ValueError("stream counter summaries do not replay")

    halves = enumerate_halves(record)
    for pairing in WITNESS_PAIRINGS:
        left_property, right_property, left_marker, right_marker, pre_target, outputs = pairing
        query = (left_marker, right_marker, old_to_new[pre_target])
        candidates = set(query_classes(halves, query))
        if not set(outputs).issubset(candidates):
            raise ValueError("a planted candidate collision is absent in the final graph")
    return {
        "status": "PASS_GENERATOR_PROVENANCE_AND_PLANTED_CANDIDATES",
        "graph_uid": record["graph_uid"],
        "primitive_facts": len(got_facts),
        "witness_paths": len(manifest_paths),
        "witness_facts": witness_fact_count,
        "noise_draws": len(noise_indices),
        "noise_rejections": rejected_noise,
        "role_isomorphism_checked": False,
        "semantic_acceptance_checked": False,
    }
