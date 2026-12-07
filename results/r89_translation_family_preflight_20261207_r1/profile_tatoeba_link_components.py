#!/usr/bin/env python3
"""Build label-blind UP-row groups from the official Tatoeba link export."""
from __future__ import annotations

import argparse
import bz2
import hashlib
import json
import tarfile
import tempfile
import urllib.request
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path


EXPORT_URL = "https://downloads.tatoeba.org/exports/links.tar.bz2"
EXPECTED_BYTES = 151_097_029
EXPECTED_FILE = "links.csv"
EXPECTED_LAST_MODIFIED = "Sat, 05 Dec 2026 06:15:17 GMT"


class DisjointSet:
    def __init__(self) -> None:
        self.parent: dict[int, int] = {}
        self.size: dict[int, int] = {}

    def find(self, item: int) -> int:
        if item not in self.parent:
            self.parent[item] = item
            self.size[item] = 1
        root = item
        while self.parent[root] != root:
            root = self.parent[root]
        while self.parent[item] != item:
            parent = self.parent[item]
            self.parent[item] = root
            item = parent
        return root

    def union(self, left: int, right: int) -> None:
        a, b = self.find(left), self.find(right)
        if a == b:
            return
        if self.size[a] < self.size[b]:
            a, b = b, a
        self.parent[b] = a
        self.size[a] += self.size.pop(b)


def rows(path: Path):
    with path.open("rb") as stream:
        for line_number, raw in enumerate(stream, 1):
            fields = raw.rstrip(b"\r\n").split(b"\t")
            if len(fields) != 2:
                raise ValueError(f"line {line_number} does not have exactly two tab-separated fields")
            try:
                left, right = int(fields[0]), int(fields[1])
            except ValueError as exc:
                raise ValueError(f"line {line_number} contains a non-integer ID") from exc
            if left < 0 or right < 0 or left == right:
                raise ValueError(f"line {line_number} has a negative ID or self-link")
            yield left, right


def target_partition(ids: set[int], root_of) -> set[frozenset[int]]:
    groups: dict[int, set[int]] = {}
    for sentence_id in ids:
        groups.setdefault(root_of(sentence_id), set()).add(sentence_id)
    return {frozenset(group) for group in groups.values()}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--adjudication", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--expected-bytes", type=int, default=EXPECTED_BYTES)
    args = parser.parse_args()
    adjudication = json.loads(args.adjudication.read_text())
    if adjudication.get("full_corpus_rights_gate") != "UNCERTAIN_OR_FAIL":
        raise ValueError("unexpected R89 base provenance state")
    records = adjudication["records"]
    targets = {int(row["tatoeba_id"]): row["text_sha256"] for row in records}
    if len(targets) != 371 or len(targets) != len(records):
        raise ValueError("expected 371 unique, provenance-verified candidate IDs")

    with tempfile.TemporaryDirectory(prefix="r89_tatoeba_links_") as tmp:
        tmpdir = Path(tmp)
        archive = tmpdir / "links.tar.bz2"
        request = urllib.request.Request(EXPORT_URL, headers={"User-Agent": "legacy-architecture-revival-research/1.0"})
        digest = hashlib.sha256()
        byte_count = 0
        with urllib.request.urlopen(request, timeout=120) as response, archive.open("wb") as out:
            content_length = response.headers.get("Content-Length")
            last_modified = response.headers.get("Last-Modified")
            if content_length is None or int(content_length) != args.expected_bytes or last_modified != EXPECTED_LAST_MODIFIED:
                raise ValueError("live export size or modification timestamp differs from frozen official catalog; amendment required")
            while True:
                chunk = response.read(1024 * 1024)
                if not chunk:
                    break
                byte_count += len(chunk)
                digest.update(chunk)
                out.write(chunk)
        if byte_count != args.expected_bytes:
            raise ValueError("downloaded byte count differs from frozen official catalog size")

        expanded = tmpdir / EXPECTED_FILE
        with tarfile.open(archive, mode="r:bz2") as tar:
            members = [member for member in tar.getmembers() if Path(member.name).name == EXPECTED_FILE and member.isfile()]
            if len(members) != 1:
                raise ValueError("archive must contain exactly one links.csv member")
            member = members[0]
            source = tar.extractfile(member)
            if source is None:
                raise ValueError("could not read links.csv member")
            with source, expanded.open("wb") as out:
                while chunk := source.read(1024 * 1024):
                    out.write(chunk)
        links_digest = hashlib.sha256()
        expanded_bytes = 0
        with expanded.open("rb") as stream:
            while chunk := stream.read(1024 * 1024):
                expanded_bytes += len(chunk)
                links_digest.update(chunk)
        links_sha256 = links_digest.hexdigest()

        first = DisjointSet()
        line_count = 0
        for left, right in rows(expanded):
            first.union(left, right)
            line_count += 1
        first_partition = target_partition(set(targets), first.find)
        del first

        # Independent replay with NetworkX's separately implemented UnionFind.
        try:
            from networkx.utils import UnionFind
        except ImportError as exc:
            raise RuntimeError("NetworkX is required for the independent component replay") from exc
        replay = UnionFind()
        replay_line_count = 0
        for left, right in rows(expanded):
            replay.union(left, right)
            replay_line_count += 1
        second_partition = target_partition(set(targets), replay.__getitem__)
        if line_count != replay_line_count or first_partition != second_partition:
            raise ValueError("independent component reconstruction mismatch")
        component_for_id = {}
        component_members = Counter()
        for group in second_partition:
            component_key = min(group)
            component_members[component_key] = len(group)
            for sentence_id in group:
                component_for_id[sentence_id] = component_key
        out_records = []
        for sentence_id, text_hash in sorted(targets.items()):
            out_records.append({
                "text_sha256": text_hash,
                "tatoeba_id": sentence_id,
                "component_key": component_for_id[sentence_id],
                "component_size_in_verified_subset": component_members[component_for_id[sentence_id]],
            })
        sizes = Counter(row["component_size_in_verified_subset"] for row in out_records)
        output = {
            "protocol": "R89 amendment 004; current official translation-link IDs only; no text/labels",
            "observed_at_utc": datetime.now(timezone.utc).isoformat(),
            "export_url": EXPORT_URL,
            "export_catalog_expected_bytes": args.expected_bytes,
            "export_downloaded_bytes": byte_count,
            "export_last_modified": last_modified,
            "export_sha256": digest.hexdigest(),
            "expanded_links_csv_bytes": expanded_bytes,
            "expanded_links_csv_sha256": links_sha256,
            "archive_member": member.name,
            "link_row_count": line_count,
            "candidate_record_count": len(out_records),
            "independent_replay_row_count": replay_line_count,
            "independent_component_replay_matches": True,
            "component_count_in_verified_subset": len(second_partition),
            "component_size_distribution": dict(sorted((str(k), v) for k, v in sizes.items())),
            "records": out_records,
            "scope_limit": "current translation links among the global Tatoeba export; does not prove historical or semantic source independence",
        }
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(output, indent=2, sort_keys=True) + "\n")
        print(json.dumps({key: value for key, value in output.items() if key != "records"}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
