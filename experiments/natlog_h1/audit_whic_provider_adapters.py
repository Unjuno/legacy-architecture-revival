"""Data-free mechanics checks for strict WHiC row and provider adapters."""
from __future__ import annotations

import json
import time

from experiments.natlog_h1.whic_provider_adapters import (
    WHiCRow, exact_unique_token, parse_whic_tsv_line,
)


def expect_error(fn, message):
    try:
        fn()
    except ValueError:
        return {"expected_error": message, "pass": True}
    return {"expected_error": message, "pass": False}


def main():
    start = time.perf_counter()
    checks = []
    row = parse_whic_tsv_line("the dog ran\tdog\tthe animal moved\tanimal\t1")
    checks.append({"name": "five_field_physical_order", "pass": row == WHiCRow(
        "the dog ran", "dog", "the animal moved", "animal", 1)})
    checks.append(expect_error(lambda: parse_whic_tsv_line("ctx\tword\tctx\tword"), "four fields rejected"))
    checks.append(expect_error(lambda: parse_whic_tsv_line("ctx\tword\tctx\tword\tlabel"), "header not inferred"))
    checks.append(expect_error(lambda: parse_whic_tsv_line("ctx\tword\tctx\tword\t2"), "invalid label rejected"))
    checks.append(expect_error(lambda: parse_whic_tsv_line("ctx\t\tctx\tword\t1"), "empty target rejected"))
    checks.append({"name": "unique_exact_whitespace_token_offsets",
                   "observed": exact_unique_token("a dog, the dog", "dog,") == (2, 6),
                   "pass": exact_unique_token("a dog, the dog", "dog,") == (2, 6)})
    checks.append(expect_error(lambda: exact_unique_token("the dog runs", "dog,"), "punctuation mismatch"))
    checks.append(expect_error(lambda: exact_unique_token("dog and dog", "dog"), "repeated token rejected"))
    checks.append(expect_error(lambda: exact_unique_token("a puppy runs", "dog"), "missing token rejected"))
    result = {"status": "PASS_DATA_FREE_SCHEMA_MECHANICS" if all(c.get("pass") for c in checks) else "FAIL",
              "checks": checks, "count": len(checks), "benchmark_data_accessed": False,
              "model_loaded_or_fit": False, "wordnet_loaded_or_queried": False,
              "seconds": time.perf_counter() - start}
    print(json.dumps(result, indent=2, sort_keys=True))
    if result["status"] != "PASS_DATA_FREE_SCHEMA_MECHANICS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
