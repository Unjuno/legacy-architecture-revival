#!/usr/bin/env python3
"""Data-free checks for bounded JSONL aggregation and process RSS accounting."""
from __future__ import annotations

import hashlib
import json
import platform
import sys
import tempfile
import time
import tracemalloc
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.run_controlled_property_inheritance import (  # noqa: E402
    _process_accounting,
    append_jsonl_file,
)
import resource  # noqa: E402


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def write_fixture(path: Path, rows: list[dict]) -> bytes:
    data = b"".join((json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n").encode()
                    for row in rows)
    path.write_bytes(data)
    return data


def run() -> dict:
    cases: dict[str, bool] = {}
    with tempfile.TemporaryDirectory(prefix="controlled_property_streaming_") as temp:
        tmp = Path(temp)
        first = tmp / "route_a.jsonl"; second = tmp / "route_b.jsonl"
        combined = tmp / "combined.jsonl"
        expected = write_fixture(first, [{"route": "A", "n": 0}, {"route": "A", "n": 1}])
        expected += write_fixture(second, [{"route": "B", "n": 2}])
        combined.touch()
        count = append_jsonl_file(first, combined) + append_jsonl_file(second, combined)
        cases["bytewise_stream_matches_legacy_serialization"] = combined.read_bytes() == expected
        cases["newline_delimited_row_count_exact"] = count == 3

        empty = tmp / "empty.jsonl"; empty.write_bytes(b"")
        cases["empty_child_file_preserved"] = append_jsonl_file(empty, combined) == 0

        malformed = tmp / "malformed.jsonl"; malformed.write_bytes(b'{"not":"terminated"}')
        try:
            append_jsonl_file(malformed, combined)
        except ValueError:
            cases["unterminated_child_line_rejected"] = True
        else:
            cases["unterminated_child_line_rejected"] = False

        large_source = tmp / "large.jsonl"; large_target = tmp / "large_combined.jsonl"
        row = b'{"fixture":"synthetic","payload":"' + (b"x" * 230) + b'"}\n'
        target_bytes = 12 * 1024 * 1024
        row_count_target = (target_bytes + len(row) - 1) // len(row)
        with large_source.open("wb") as stream:
            for _ in range(row_count_target):
                stream.write(row)
        large_target.touch()
        tracemalloc.start()
        large_count = append_jsonl_file(large_source, large_target)
        _, peak_python_bytes = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        large_hash = sha256(large_source)
        cases["large_file_streamed_with_bounded_python_memory"] = (
            large_count > 40_000 and peak_python_bytes < 4 * 1024 * 1024
            and large_hash == sha256(large_target)
        )

    children_start = resource.getrusage(resource.RUSAGE_CHILDREN)
    accounting = _process_accounting(time.perf_counter_ns(), time.process_time_ns(), children_start)
    rss_keys = ("parent_peak_rss_kib", "child_peak_rss_kib", "conservative_parent_plus_child_peak_rss_kib")
    cases["parent_child_rss_fields_are_consistent"] = (
        all(type(accounting.get(key)) is int and accounting[key] >= 0 for key in rss_keys)
        and accounting[rss_keys[2]] == accounting[rss_keys[0]] + accounting[rss_keys[1]]
    )
    return {
        "status": "PASS_MECHANICS_ONLY" if all(cases.values()) else "FAIL_MECHANICS",
        "cases": cases,
        "large_fixture_target_bytes": target_bytes,
        "large_fixture_actual_bytes": row_count_target * len(row),
        "large_fixture_rows": large_count,
        "large_fixture_peak_traced_python_bytes": peak_python_bytes,
        "large_fixture_sha256": large_hash,
        "rss_accounting": accounting,
        "environment": {"python": platform.python_version(), "platform": platform.platform(),
                        "cpu_model": next((line.split(":", 1)[1].strip() for line in Path("/proc/cpuinfo").read_text().splitlines()
                                           if line.startswith("model name")), platform.processor() or "unknown"),
                        "precision": "byte-preserving file I/O", "backend": "Python buffered I/O + tracemalloc"},
        "scope": "temporary synthetic JSONL fixtures only; no registered worlds, model assets or task scores",
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
