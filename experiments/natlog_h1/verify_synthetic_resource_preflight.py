"""Independent structural audit of archived synthetic resource measurements."""
import json
import statistics
import sys
from pathlib import Path


def main(path):
    d = json.loads(Path(path).read_text())
    assert [x["seed"] for x in d["dense_fits"]] == [7301, 7302, 7303, 7304, 7305]
    assert [x["seed"] for x in d["sparse_fits"]] == [7301, 7302, 7303, 7304, 7305]
    assert all(x["coef_finite"] and x["n_iter"] for x in d["dense_fits"] + d["sparse_fits"])
    assert all(x["rows"] == 12000 for x in d["dense_fits"] + d["sparse_fits"])
    assert all(x["dimensions"] == 384 and x["feature_bytes"] == 12000 * 384 * 4 for x in d["dense_fits"])
    assert len(d["parser_profile"]["warm_cases"]) == 40
    assert all(x["polarity"] in {"up", "down"} for x in d["parser_profile"]["warm_cases"])
    lookup = d.get("lexical_set_lookup")
    if lookup is None:
        lookup = d["lookup_profile"]["lookup"]
        assert d["status"] == "PASS_ISOLATED_SYNTHETIC_RESOURCE_PREFLIGHT_ONLY"
        assert all(x["process_peak_rss_kib"] > 0 for x in d["dense_fits"] + d["sparse_fits"])
        assert d["parser_profile"]["process_peak_rss_kib"] > 0
    assert [x["entries_left"] for x in lookup] == [10000, 100000, 1000000]
    assert all(x["queries"] == 2000 and x["hits"] <= 2000 for x in lookup)
    print(json.dumps({"status": "PASS_INDEPENDENT_RESOURCE_OUTPUT_AUDIT",
                      "dense_median_seconds": statistics.median(x["seconds"] for x in d["dense_fits"]),
                      "sparse_median_seconds": statistics.median(x["seconds"] for x in d["sparse_fits"]),
                      "parser_warm_median_seconds": statistics.median(x["seconds"] for x in d["parser_profile"]["warm_cases"])},
                     indent=2, sort_keys=True))


if __name__ == "__main__":
    main(sys.argv[1])
