#!/usr/bin/env python3
"""Hand-calculated synthetic check for R104 marker/pooling mechanics only."""
from __future__ import annotations

import json
import sys
import argparse
import hashlib
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from experiments.r104_role_aware_pooling.features import mark_mentions_by_surface_order, ordered_pair_features


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--tokenizer", type=Path)
    args = parser.parse_args()
    marked = mark_mentions_by_surface_order("Earlier: r104_b follows r104_a.", "r104_a", "r104_b")
    assert marked.text == "Earlier: [E1] follows [E2]."
    # [E1] starts at 9; [E2] starts at 22. Offsets deliberately include
    # two subtokens per marker, as some tokenizers split punctuation markers.
    offsets = ((0, 7), (9, 11), (11, 13), (14, 21), (22, 24), (24, 26), (26, 27))
    hidden = np.array([
        [1, 0], [2, 0], [4, 0], [0, 2], [0, 3], [0, 5], [1, 1],
    ], dtype=np.float32)
    mask = np.array([1, 1, 1, 1, 1, 1, 0], dtype=np.int64)
    got = ordered_pair_features(hidden, mask, offsets, marked.e1_span, marked.e2_span)
    # Active-token mean=(7/6, 5/3); E1=(3,0); E2=(0,4); E1−E2=(3,-4).
    expected = np.array([7 / 6, 5 / 3, 3, 0, 0, 4, 3, -4], dtype=np.float32)
    assert np.allclose(got, expected, rtol=0, atol=1e-6), (got, expected)

    invalid = []
    for a, b, sentence in [
        ("missing", "r104_b", "Only r104_b is present"),
        ("r104_a", "r104_a", "r104_a repeats r104_a"),
        ("r104_a", "r104_b", "r104_a and r104_a"),
        ("abc", "bc", "abc"),
    ]:
        try:
            mark_mentions_by_surface_order(sentence, a, b)
        except ValueError:
            invalid.append(True)
        else:
            invalid.append(False)
    assert all(invalid), invalid
    try:
        ordered_pair_features(hidden, mask, offsets, (100, 104), marked.e2_span)
    except ValueError:
        pass
    else:
        raise AssertionError("missing marker offsets were accepted")

    tokenizer_report = {"status": "NOT_RUN"}
    if args.tokenizer:
        tokenizer_path = args.tokenizer.resolve()
        from tokenizers import Tokenizer
        tokenizer = Tokenizer.from_file(str(tokenizer_path))
        encoding = tokenizer.encode(marked.text)
        token_offsets = tuple(tuple(map(int, pair)) for pair in encoding.offsets)
        ids_e1 = [i for i, (a, b) in enumerate(token_offsets) if b > a and a < marked.e1_span[1] and b > marked.e1_span[0]]
        ids_e2 = [i for i, (a, b) in enumerate(token_offsets) if b > a and a < marked.e2_span[1] and b > marked.e2_span[0]]
        assert ids_e1 == [3, 4, 5, 6], ids_e1
        assert ids_e2 == [8, 9, 10, 11], ids_e2
        token_hidden = np.stack((np.arange(len(token_offsets)), np.arange(len(token_offsets)) ** 2), axis=1).astype(np.float32)
        token_mask = np.asarray(encoding.attention_mask, dtype=np.int64)
        features = ordered_pair_features(token_hidden, token_mask, token_offsets, marked.e1_span, marked.e2_span)
        tokenizer_report = {
            "status": "PASS_PINNED_TOKENIZER_OFFSETS",
            "tokenizer_path": str(tokenizer_path),
            "tokenizer_sha256": hashlib.sha256(tokenizer_path.read_bytes()).hexdigest(),
            "e1_token_indices": ids_e1,
            "e2_token_indices": ids_e2,
            "tokenizer_feature_length": int(features.shape[0]),
        }

    print(json.dumps({
        "status": "PASS_DATA_FREE_MECHANICS_ONLY",
        "surface_order_text": marked.text,
        "ordered_features": got.tolist(),
        "malformed_mention_cases_rejected": len(invalid),
        "missing_marker_offsets_rejected": True,
                "tokenizer_offset_check": tokenizer_report,
        "scope": "hand-authored strings and synthetic hidden states; optional pinned-tokenizer offsets only; no ONNX inference or data rows",
    }, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
