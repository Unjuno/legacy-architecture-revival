"""Frozen BGE CLS and ordered proposition-span feature extraction."""

from __future__ import annotations

import re
from pathlib import Path

import numpy as np
import torch
from transformers import AutoModel, AutoTokenizer


MODEL_ID = "BAAI/bge-small-en-v1.5"
MODEL_REVISION = "5c38ec7c405ec4b44b94cc5a9bb96e735b38267a"
MAX_LENGTH = 96
def _char_span(text: str, alias: str) -> tuple[int, int]:
    matches = list(re.finditer(rf"(?<![a-z0-9_]){re.escape(alias)}(?![a-z0-9_])", text))
    if len(matches) != 1:
        raise ValueError(f"expected exactly one mention of {alias!r}, found {len(matches)}")
    return matches[0].span()


class BGEOrderedSpanEncoder:
    """Produce [CLS, candidate A span mean, candidate B span mean] vectors."""

    def __init__(self, model_dir: Path, threads: int = 2, max_length: int = MAX_LENGTH):
        torch.set_num_threads(threads)
        self.tokenizer = AutoTokenizer.from_pretrained(model_dir, local_files_only=True, use_fast=True)
        if not self.tokenizer.is_fast:
            raise RuntimeError("offset-mapped proposition span pooling requires a fast tokenizer")
        self.model = AutoModel.from_pretrained(model_dir, local_files_only=True).eval()
        self.max_length = max_length
        self.hidden_size = int(self.model.config.hidden_size)
        if self.hidden_size != 384:
            raise RuntimeError(f"unexpected BGE hidden size: {self.hidden_size}")

    def encode(self, texts: list[str], pairs: list[tuple[str, str]], batch_size: int = 32) -> np.ndarray:
        if len(texts) != len(pairs):
            raise ValueError("text and candidate-pair counts differ")
        features = []
        with torch.inference_mode():
            for start in range(0, len(texts), batch_size):
                batch_texts = texts[start:start + batch_size]
                batch_pairs = pairs[start:start + batch_size]
                offsets_by_row = []
                for text, pair in zip(batch_texts, batch_pairs):
                    if len(pair) != 2 or pair[0] == pair[1]:
                        raise ValueError("candidate pairs require two distinct proposition aliases")
                    offsets_by_row.append((_char_span(text, pair[0]), _char_span(text, pair[1])))
                tokens = self.tokenizer(
                    batch_texts,
                    padding=True,
                    truncation=True,
                    max_length=self.max_length,
                    return_offsets_mapping=True,
                    return_tensors="pt",
                )
                offsets = tokens.pop("offset_mapping")
                output = self.model(**tokens).last_hidden_state
                for row, ((span_a, span_b), row_offsets) in enumerate(zip(offsets_by_row, offsets)):
                    def pooled(span):
                        start_char, end_char = span
                        mask = []
                        for token_start, token_end in row_offsets.tolist():
                            mask.append(token_end > token_start and token_start < end_char and token_end > start_char)
                        selected = torch.tensor(mask, dtype=torch.bool)
                        if not selected.any():
                            raise ValueError(f"no tokenizer tokens overlap candidate span {span}")
                        return output[row, selected].mean(dim=0)

                    vector = torch.cat((output[row, 0], pooled(span_a), pooled(span_b)))
                    features.append(vector.cpu().numpy().astype(np.float32, copy=False))
        result = np.stack(features) if features else np.empty((0, 3 * self.hidden_size), dtype=np.float32)
        if result.shape != (len(texts), 3 * self.hidden_size) or not np.isfinite(result).all():
            raise RuntimeError("invalid feature matrix shape or non-finite values")
        return result
