"""Tokenizer-only RAMS input coverage audit; never inspects annotation fields."""

import argparse
import json
import sys
import tarfile
from collections import Counter
from pathlib import Path

from transformers import AutoTokenizer

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_rams_archive_metadata import read_top_level_metadata


MODEL = "sentence-transformers/all-MiniLM-L6-v2"
REVISION = "1110a243fdf4706b3f48f1d95db1a4f5529b4d41"
CONTENT_CAPACITY = 510
OVERLAP_PIECES = 255


def wordpiece_windows(sentences, tokenizer):
    groups = []
    group_sources = []
    next_source_index = 0
    unknown_fallback_count = 0
    for sentence_index, sentence in enumerate(sentences):
        if sentence_index:
            groups.append([tokenizer.sep_token_id])
            group_sources.append(None)
        encoded = tokenizer(sentence, is_split_into_words=True,
                            add_special_tokens=False, truncation=False, verbose=False)
        pieces_by_token = [[] for _ in sentence]
        for piece_id, word_id in zip(encoded.input_ids, encoded.word_ids()):
            if word_id is None or word_id >= len(pieces_by_token):
                raise ValueError("tokenizer returned an unaligned special token")
            pieces_by_token[word_id].append(piece_id)
        for pieces in pieces_by_token:
            if not pieces:
                pieces.append(tokenizer.unk_token_id)
                unknown_fallback_count += 1
            groups.append(pieces)
            group_sources.append(next_source_index)
            next_source_index += 1
    piece_counts = [len(group) for group in groups]
    source_piece_counts = Counter()
    for token_index, source_token_index in enumerate(group_sources):
        if source_token_index is not None:
            source_piece_counts[source_token_index] += piece_counts[token_index]
    if len(source_piece_counts) != next_source_index:
        raise ValueError("a source token has no WordPiece alignment")
    if any(count > CONTENT_CAPACITY for count in piece_counts):
        raise ValueError("one pretokenized token exceeds the WordPiece window capacity")

    windows = []
    start = 0
    while start < len(groups):
        end = start
        used = 0
        while end < len(groups) and used + piece_counts[end] <= CONTENT_CAPACITY:
            used += piece_counts[end]
            end += 1
        if end == start:
            raise ValueError("window builder made no progress")
        windows.append((start, end))
        if end == len(groups):
            break
        next_start = start
        overlap = 0
        while next_start < end and overlap + piece_counts[next_start] <= OVERLAP_PIECES:
            overlap += piece_counts[next_start]
            next_start += 1
        if next_start <= start:
            raise ValueError("window overlap rule made no progress")
        start = next_start

    covered_source = set()
    for start, end in windows:
        for source_index in group_sources[start:end]:
            if source_index is not None:
                covered_source.add(source_index)
    expected_source = set(range(next_source_index))
    if covered_source != expected_source:
        raise ValueError("one or more source tokens have no window")
    return {
        "wordpieces": sum(piece_counts),
        "windows": len(windows),
        "max_source_token_wordpieces": max(source_piece_counts.values(), default=0),
        "unknown_fallback_source_tokens": unknown_fallback_count,
    }


def audit(archive_path):
    tokenizer = AutoTokenizer.from_pretrained(MODEL, revision=REVISION, use_fast=True)
    split_rows = Counter()
    split_wordpieces = Counter()
    split_windows = Counter()
    long_rows = Counter()
    maximum = 0
    maximum_windows = 0
    maximum_token = 0
    unknown_fallbacks = Counter()
    with tarfile.open(archive_path, "r:gz") as archive:
        for split in ("train", "dev", "test"):
            member = archive.extractfile(f"RAMS_1.0c/data/{split}.jsonlines")
            if member is None:
                raise ValueError("missing JSONL member")
            for line_number, raw in enumerate(member, start=1):
                try:
                    metadata = read_top_level_metadata(raw.decode("utf-8"), include_sentences=True)
                    result = wordpiece_windows(metadata["sentences"], tokenizer)
                except Exception as exc:
                    raise ValueError(f"tokenizer audit failed for {split}, row {line_number}: {type(exc).__name__}") from None
                if metadata["split"] != split:
                    raise ValueError("split metadata changed since registered preflight")
                split_rows[split] += 1
                split_wordpieces[split] += result["wordpieces"]
                split_windows[split] += result["windows"]
                if result["wordpieces"] + 2 > 512:
                    long_rows[split] += 1
                maximum = max(maximum, result["wordpieces"])
                maximum_windows = max(maximum_windows, result["windows"])
                maximum_token = max(maximum_token, result["max_source_token_wordpieces"])
                unknown_fallbacks[split] += result["unknown_fallback_source_tokens"]
    return {
        "model": MODEL,
        "revision": REVISION,
        "content_window_capacity_wordpieces": CONTENT_CAPACITY,
        "overlap_target_wordpieces": OVERLAP_PIECES,
        "rows_by_split": dict(split_rows),
        "wordpieces_by_split": dict(split_wordpieces),
        "total_windows_by_split": dict(split_windows),
        "rows_longer_than_single_model_window_by_split": dict(long_rows),
        "max_context_wordpieces": maximum,
        "max_windows_for_one_context": maximum_windows,
        "max_subwords_for_one_source_token": maximum_token,
        "source_tokens_mapped_to_unk_by_split": dict(unknown_fallbacks),
        "all_source_tokens_covered": True,
    }


def self_test():
    class StubEncoded:
        def __init__(self, tokens):
            self.input_ids = list(range(len(tokens)))
        def word_ids(self):
            return list(range(len(self.input_ids)))

    class StubTokenizer:
        sep_token_id = -1
        def __call__(self, tokens, **kwargs):
            return StubEncoded(tokens)

    result = wordpiece_windows([["a"] * 600], StubTokenizer())
    assert result["wordpieces"] == 600
    assert result["windows"] == 2
    assert result["max_source_token_wordpieces"] == 1
    print("PASS: complete deterministic overlap and source-token coverage fixture")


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
