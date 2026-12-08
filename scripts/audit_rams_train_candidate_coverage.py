"""Train-only audit that every gold argument span fits the frozen width-1–5 set.

This command intentionally reads annotation fields from the registered train
split only. It never prints or retains text, labels, source URLs, or row IDs.
"""

import argparse
import json
import tarfile
from collections import Counter


MAX_WIDTH = 5


def record_coverage(sentences, gold_evt_links, max_width=MAX_WIDTH):
    candidate_spans = set()
    token_sentence = []
    total_tokens = 0
    candidates = 0
    for sentence_index, sentence in enumerate(sentences):
        size = len(sentence)
        token_sentence.extend([sentence_index] * size)
        for start in range(size):
            for end in range(start, min(size, start + max_width)):
                candidate_spans.add((total_tokens + start, total_tokens + end))
                candidates += 1
        total_tokens += size

    stats = Counter(links=len(gold_evt_links), candidates=candidates)
    for link in gold_evt_links:
        span = tuple(link[1])
        if len(span) != 2 or not all(isinstance(x, int) for x in span):
            stats["malformed"] += 1
            continue
        start, end = span
        if start < 0 or end < start or end >= total_tokens:
            stats["out_of_range"] += 1
        elif token_sentence[start] != token_sentence[end]:
            stats["cross_sentence"] += 1
        elif end - start + 1 > max_width:
            stats["too_wide"] += 1
        elif span in candidate_spans:
            stats["covered"] += 1
        else:
            stats["unexplained_uncovered"] += 1
    return stats


def audit(archive_path, max_width=MAX_WIDTH):
    totals = Counter()
    rows = 0
    max_candidates = 0
    with tarfile.open(archive_path, "r:gz") as archive:
        member = archive.extractfile("RAMS_1.0c/data/train.jsonlines")
        if member is None:
            raise ValueError("missing train JSONL member")
        for line_number, raw in enumerate(member, start=1):
            try:
                row = json.loads(raw)
                stats = record_coverage(row["sentences"], row["gold_evt_links"], max_width=max_width)
                if row["split"] != "train":
                    raise ValueError("embedded split mismatch")
            except Exception as exc:
                raise ValueError(f"train-only candidate audit failed at row {line_number}: {type(exc).__name__}") from None
            totals.update(stats)
            max_candidates = max(max_candidates, stats["candidates"])
            rows += 1
    return {
        "split_read": "train_only",
        "rows": rows,
        "width_cap_tokens": max_width,
        "total_candidate_spans": totals["candidates"],
        "max_candidate_spans_per_event": max_candidates,
        "gold_argument_links": totals["links"],
        "covered_gold_links": totals["covered"],
        "uncovered_too_wide": totals["too_wide"],
        "uncovered_cross_sentence": totals["cross_sentence"],
        "uncovered_out_of_range": totals["out_of_range"],
        "malformed_links": totals["malformed"],
        "unexplained_uncovered": totals["unexplained_uncovered"],
        "coverage_fraction": totals["covered"] / totals["links"] if totals["links"] else None,
    }


def self_test():
    stats = record_coverage(
        [["a", "b", "c", "d"], ["e", "f", "g"]],
        [
            [[1, 1], [0, 0], "evt000arg01Role"],
            [[1, 1], [0, 3], "evt000arg02Role"],
            [[1, 1], [4, 6], "evt000arg03Role"],
            [[1, 1], [3, 4], "evt000arg04Role"],
        ],
    )
    assert stats["candidates"] == 16
    assert stats["links"] == 4
    assert stats["covered"] == 3
    assert stats["cross_sentence"] == 1
    wider = record_coverage([["a", "b", "c", "d", "e", "f"]],
                            [[[1, 1], [0, 5], "role"]], max_width=6)
    assert wider["covered"] == 1 and wider["too_wide"] == 0
    print("PASS: width-1–5 span generator and boundary coverage fixture")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("archive", nargs="?")
    parser.add_argument("--max-width", type=int, default=MAX_WIDTH)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    if not args.archive:
        parser.error("archive path required unless --self-test is set")
    if args.max_width < 1:
        parser.error("--max-width must be at least 1")
    print(json.dumps(audit(args.archive, max_width=args.max_width), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
