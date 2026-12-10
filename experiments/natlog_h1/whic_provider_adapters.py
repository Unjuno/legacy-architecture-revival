"""Local A/B/C WHiC lexical providers and fail-closed source-schema reader.

This module contains no benchmark payload access. Callers must pass already
validated row records; data/resource loading is explicit and lazy.
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Iterable, Sequence

import numpy as np

from .provider_interface_mechanics import Evidence, Query, from_static_sense_evidence


@dataclass(frozen=True)
class WHiCRow:
    context_left: str
    target_left: str
    context_right: str
    target_right: str
    label: int


def parse_whic_tsv_line(line: str, line_number: int = 1) -> WHiCRow:
    """Parse exactly five physical fields; deliberately does not detect headers."""
    fields = line.rstrip("\r\n").split("\t")
    if len(fields) != 5:
        raise ValueError(f"line {line_number}: expected exactly five TSV fields; got {len(fields)}")
    context_left, target_left, context_right, target_right, label_text = fields
    if label_text not in {"0", "1"}:
        raise ValueError(f"line {line_number}: label must be exactly 0 or 1")
    if not all((context_left, target_left, context_right, target_right)):
        raise ValueError(f"line {line_number}: empty context or target field")
    return WHiCRow(context_left, target_left, context_right, target_right, int(label_text))


def iter_whic_tsv(path: Path) -> Iterable[WHiCRow]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        for line_number, line in enumerate(handle, 1):
            yield parse_whic_tsv_line(line, line_number)


def exact_unique_token(text: str, target: str) -> tuple[int, int]:
    """Return char offsets only for one exact whitespace token occurrence."""
    matches = []
    cursor = 0
    while cursor < len(text):
        while cursor < len(text) and text[cursor].isspace():
            cursor += 1
        start = cursor
        while cursor < len(text) and not text[cursor].isspace():
            cursor += 1
        if start < cursor and text[start:cursor] == target:
            matches.append((start, cursor))
    if len(matches) != 1:
        raise ValueError(f"target must occur as exactly one whitespace token; found {len(matches)}")
    return matches[0]


def locate_target_token(doc, target: str):
    """Find one exact surface token, else one exact stored-lemma token; reject ambiguity."""
    surface = [token for token in doc if token.text == target]
    if len(surface) == 1:
        return surface[0], "SURFACE_UNIQUE"
    if len(surface) > 1:
        raise ValueError("target has multiple exact surface-token matches")
    lemmas = [token for token in doc if token.lemma_.casefold() == target.casefold()]
    if len(lemmas) == 1:
        return lemmas[0], "LEMMA_UNIQUE"
    if len(lemmas) > 1:
        raise ValueError("target has multiple exact lemma-token matches")
    raise ValueError("target has no exact surface or lemma token match")


def target_character_span(text: str, target: str, nlp=None) -> tuple[int, int]:
    """Resolve a target span by the frozen exact-surface/unique-lemma hierarchy."""
    if nlp is None:
        return exact_unique_token(text, target)
    token, _status = locate_target_token(nlp(text), target)
    return token.idx, token.idx + len(token.text)


def miniLM_pair_features(tokenizer, model, rows: Sequence[WHiCRow], *, batch_size=32,
                         max_length=128, nlp=None, target_spans=None) -> np.ndarray:
    """Encode ordered target-in-context pairs as concatenated 384+384 vectors."""
    import torch

    contexts = []
    targets = []
    for row in rows:
        contexts.extend((row.context_left, row.context_right))
        targets.extend((row.target_left, row.target_right))
    if target_spans is not None and len(target_spans) != len(contexts):
        raise ValueError("target_spans must contain one (start,end) pair per context")
    out = np.empty((len(contexts), 384), dtype=np.float32)
    model.eval()
    with torch.inference_mode():
        for lo in range(0, len(contexts), batch_size):
            texts = contexts[lo:lo + batch_size]
            block_targets = targets[lo:lo + batch_size]
            if target_spans is None:
                offsets_chars = [target_character_span(t, w, nlp=nlp) for t, w in zip(texts, block_targets)]
            else:
                offsets_chars = target_spans[lo:lo + len(texts)]
                if any(a < 0 or b <= a or b > len(text) for (a, b), text in zip(offsets_chars, texts)):
                    raise ValueError("invalid precomputed target span")
            enc = tokenizer(texts, return_offsets_mapping=True, padding=True, truncation=True,
                            max_length=max_length, return_tensors="pt")
            offsets = enc.pop("offset_mapping").cpu().numpy()
            hidden = model(**enc).last_hidden_state.cpu().numpy()
            for j, (start, end) in enumerate(offsets_chars):
                mask = (offsets[j, :, 0] < end) & (offsets[j, :, 1] > start)
                if not mask.any():
                    raise ValueError("target token has no represented subword")
                out[lo + j] = hidden[j, mask].mean(axis=0)
    features = out.reshape(len(rows), 2, 384).reshape(len(rows), 768)
    if not np.isfinite(features).all():
        raise ValueError("non-finite MiniLM features")
    return features


def _context_document(row: WHiCRow, side: str) -> str:
    context = row.context_left if side == "left" else row.context_right
    target = row.target_left if side == "left" else row.target_right
    return f"{target} [TARGET] {context}"


class DirectionalHead:
    """Frozen or fitted binary WHiC lexical-entailment head with forward/reverse queries."""
    def __init__(self, representation: str):
        if representation not in {"tfidf", "minilm"}:
            raise ValueError("representation must be tfidf or minilm")
        self.representation = representation
        self.vectorizer = None
        self.model = None
        self.tokenizer = None
        self.encoder = None
        self.parser = None

    def fit_tfidf(self, rows: Sequence[WHiCRow], *, seed: int, vectorizer=None,
                  train_matrix=None):
        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.linear_model import LogisticRegression
        if self.representation != "tfidf":
            raise ValueError("not a TF-IDF provider")
        # The WHiC annotation is a binary relation label; do not treat its
        # negative as the converse positive or manufacture reverse labels.
        pair_docs = [_context_document(row, "left") + " [PAIR] " + _context_document(row, "right")
                     for row in rows]
        self.vectorizer = vectorizer or TfidfVectorizer(ngram_range=(1, 2), min_df=1, max_features=50_000,
                                                        sublinear_tf=True, dtype=np.float32)
        x = self.vectorizer.fit_transform(pair_docs) if train_matrix is None else train_matrix
        self.model = LogisticRegression(solver="saga", max_iter=2_000, tol=1e-4, C=1.0,
                                        random_state=seed)
        y = np.asarray([row.label for row in rows], dtype=np.int64)
        if x.shape[0] != y.shape[0]:
            raise ValueError("TF-IDF pair/label count mismatch")
        self.model.fit(x, y)
        return self

    def fit_minilm(self, features: np.ndarray, labels: Sequence[int], *, seed: int):
        from sklearn.linear_model import LogisticRegression
        if self.representation != "minilm":
            raise ValueError("not a MiniLM provider")
        x = np.asarray(features, dtype=np.float32)
        y = np.asarray(labels, dtype=np.int64)
        if x.ndim != 2 or x.shape[1] != 768 or len(x) != len(y) or not np.isfinite(x).all():
            raise ValueError("expected finite N x 768 MiniLM pair features and N labels")
        self.model = LogisticRegression(solver="saga", max_iter=2_000, tol=1e-4, C=1.0,
                                        random_state=seed)
        self.model.fit(x, y)
        return self

    def _tfidf_predict(self, left_word, left_context, right_word, right_context):
        if self.model is None or self.vectorizer is None:
            raise RuntimeError("TF-IDF head is not fitted")
        left = f"{left_word} [TARGET] {left_context}"
        right = f"{right_word} [TARGET] {right_context}"
        x = self.vectorizer.transform([left + " [PAIR] " + right])
        return bool(self.model.predict(x)[0] == 1)

    def predict_direction(self, left_word: str, left_context: str,
                          right_word: str, right_context: str) -> bool:
        if self.representation == "tfidf":
            return self._tfidf_predict(left_word, left_context, right_word, right_context)
        if self.encoder is None or self.tokenizer is None or self.model is None:
            raise RuntimeError("MiniLM provider requires loaded encoder/tokenizer and fitted head")
        row = WHiCRow(left_context, left_word, right_context, right_word, 0)
        feat = miniLM_pair_features(self.tokenizer, self.encoder, [row], nlp=self.parser)
        return bool(self.model.predict(feat)[0] == 1)

    def __call__(self, query: Query) -> Evidence:
        if self.model is None:
            raise RuntimeError("directional head is not fitted")
        if self.representation == "tfidf":
            if self.vectorizer is None:
                raise RuntimeError("TF-IDF vectorizer is not fitted")
            left = f"{query.left_word} [TARGET] {query.left_context}"
            right = f"{query.right_word} [TARGET] {query.right_context}"
            docs = [left + " [PAIR] " + right, right + " [PAIR] " + left]
            predictions = self.model.predict(self.vectorizer.transform(docs))
        else:
            if self.encoder is None or self.tokenizer is None:
                raise RuntimeError("MiniLM provider requires loaded encoder/tokenizer")
            row = WHiCRow(query.left_context, query.left_word, query.right_context,
                          query.right_word, 0)
            forward = miniLM_pair_features(self.tokenizer, self.encoder, [row], nlp=self.parser)
            reverse = np.concatenate((forward[:, 384:], forward[:, :384]), axis=1)
            predictions = self.model.predict(np.concatenate((forward, reverse), axis=0))
        return _directional_evidence(bool(predictions[0] == 1), bool(predictions[1] == 1))


def _directional_evidence(forward: bool, reverse: bool) -> Evidence:
    if forward and reverse:
        return Evidence.AMBIGUOUS
    if forward:
        return Evidence.LEFT_ENTAILS_RIGHT
    if reverse:
        return Evidence.RIGHT_ENTAILS_LEFT
    return Evidence.FALLBACK_REQUIRED


class WordNetNounProvider:
    """WordNet 3.0 noun-only all-senses relation provider with conservative ambiguity."""
    def __init__(self, dict_dir: Path):
        from .run_wordnet_lookup_resource_preflight_attempt002 import load_hypernym_edges, load_lemma_index
        self.lemma_index = load_lemma_index(dict_dir / "index.noun")
        self.hypernyms, _ = load_hypernym_edges(dict_dir / "data.noun")
        @lru_cache(maxsize=None)
        def ancestors(offset):
            found, stack = set(), list(self.hypernyms.get(offset, ()))
            while stack:
                cur = stack.pop()
                if cur in found:
                    continue
                found.add(cur)
                stack.extend(self.hypernyms.get(cur, ()))
            return frozenset(found)
        self.ancestors = ancestors

    def classify(self, left: str, right: str) -> Evidence:
        left, right = left.casefold().replace(" ", "_").replace("-", "_").replace("'", "") , right.casefold().replace(" ", "_").replace("-", "_").replace("'", "")
        ls, rs = self.lemma_index.get(left, ()), self.lemma_index.get(right, ())
        if not ls or not rs:
            return Evidence.OOV
        categories = []
        lset, rset = set(ls), set(rs)
        if lset & rset:
            categories.append(Evidence.EQUIVALENT)
        if any(r in self.ancestors(l) for l in ls for r in rs):
            categories.append(Evidence.LEFT_ENTAILS_RIGHT)
        if any(l in self.ancestors(r) for l in ls for r in rs):
            categories.append(Evidence.RIGHT_ENTAILS_LEFT)
        return from_static_sense_evidence(categories)

    def __call__(self, query: Query) -> Evidence:
        return self.classify(query.left_word, query.right_word)


class ParsedNounOnlyStaticProvider:
    """Apply the static noun graph only when both parsed target tokens are NOUN."""
    def __init__(self, nlp, wordnet_provider: WordNetNounProvider):
        self.nlp = nlp
        self.wordnet_provider = wordnet_provider
        self.last_status = None

    @staticmethod
    def _target_pos(doc, target):
        try:
            return locate_target_token(doc, target)
        except ValueError:
            return None, "UNRESOLVED"

    def __call__(self, query: Query) -> Evidence:
        left_token, left_match = self._target_pos(self.nlp(query.left_context), query.left_word)
        right_token, right_match = self._target_pos(self.nlp(query.right_context), query.right_word)
        left_pos = left_token.pos_ if left_token is not None else None
        right_pos = right_token.pos_ if right_token is not None else None
        if left_pos != "NOUN" or right_pos != "NOUN":
            self.last_status = {"status": "UNSUPPORTED_STATIC_NON_NOUN",
                                "left_pos": left_pos, "right_pos": right_pos}
            return Evidence.NO_RELATION
        self.last_status = {"status": "WORDNET_NOUN_QUERY", "left_pos": left_pos,
                            "right_pos": right_pos,
                            "left_match": left_match, "right_match": right_match,
                            "left_lemma": left_token.lemma_.lower(),
                            "right_lemma": right_token.lemma_.lower()}
        return self.wordnet_provider.classify(left_token.lemma_.lower(), right_token.lemma_.lower())
