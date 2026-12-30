"""Train-only aggregate span-width and candidate-count sensitivity audit."""

import argparse
import json
import tarfile
from collections import Counter


CAPS = (5, 6, 8, 10, 12, 16, 24, 32)


def row_summary(sentences, links):
    sentence_lengths = [len(sentence) for sentence in sentences]
    token_sentence = []
    for index, length in enumerate(sentence_lengths):
        token_sentence.extend([index] * length)
    widths = Counter()
    max_width = 0
    cross_sentence = 0
    invalid = 0
    for link in links:
        span = link[1]
        if len(span) != 2:
            invalid += 1
            continue
        start, end = span
        if start < 0 or end < start or end >= len(token_sentence):
            invalid += 1
            continue
        if token_sentence[start] != token_sentence[end]:
            cross_sentence += 1
            continue
        width = end - start + 1
        widths[width] += 1
        max_width = max(max_width, width)
    candidate_counts = {
        cap: sum(max(0, length - width + 1)
                for length in sentence_lengths
                for width in range(1, cap + 1))
        for cap in CAPS
    }
    return widths, max_width, cross_sentence, invalid, candidate_counts


def audit(archive_path):
    widths = Counter()
    candidates = Counter()
    rows = links = 0
    max_width = cross_sentence = invalid = 0
    with tarfile.open(archive_path, "r:gz") as archive:
        member = archive.extractfile("RAMS_1.0c/data/train.jsonlines")
        if member is None:
            raise ValueError("missing train JSONL member")
        for line_number, raw in enumerate(member, 1):
            try:
                row = json.loads(raw)
                if row["split"] != "train":
                    raise ValueError("split mismatch")
                row_widths, row_max, row_cross, row_invalid, row_candidates = row_summary(
                    row["sentences"], row["gold_evt_links"])
            except Exception as exc:
                raise ValueError(f"train span-width audit failed at row {line_number}: {type(exc).__name__}") from None
            rows += 1
            links += len(row["gold_evt_links"])
            widths.update(row_widths)
            max_width = max(max_width, row_max)
            cross_sentence += row_cross
            invalid += row_invalid
            candidates.update(row_candidates)
    represented = {
        str(cap): sum(count for width, count in widths.items() if width <= cap)
        for cap in CAPS
    }
    histogram = {str(width): widths[width] for width in sorted(widths) if width <= 20}
    histogram["21+"] = sum(count for width, count in widths.items() if width > 20)
    return {
        "split_read": "train_only",
        "rows": rows,
        "gold_argument_links": links,
        "invalid_links": invalid,
        "cross_sentence_links": cross_sentence,
        "max_gold_span_width_tokens": max_width,
        "gold_span_width_histogram": histogram,
        "covered_links_by_cap": represented,
        "candidate_span_counts_by_cap": {str(cap): candidates[cap] for cap in CAPS},
    }


def self_test():
    widths, maximum, cross, invalid, candidates = row_summary(
        [["a", "b", "c"], ["d", "e"]],
        [[[1, 1], [0, 0], "role"],
         [[1, 1], [0, 2], "role"],
         [[1, 1], [1, 4], "role"],
         [[1, 1], [2, 8], "role"]],
    )
    assert widths[1] == 1 and widths[3] == 1
    assert maximum == 3 and cross == 1 and invalid == 1
    assert candidates[5] == 9 and candidates[8] == 9
    print("PASS: train span-width aggregation and candidate-count formulas")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("archive", nargs="?")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    if not args.archive:
        parser.error("archive path required unless --self-test is set")
    print(json.dumps(audit(args.archive), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
