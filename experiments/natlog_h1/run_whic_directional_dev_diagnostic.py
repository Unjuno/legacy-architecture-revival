"""Posthoc directional/fallback diagnostic on the already-opened WHiC dev split."""
from __future__ import annotations

import hashlib
import json
import platform
import resource
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

import joblib
import numpy as np
import sklearn
import spacy
from sklearn.metrics import accuracy_score, balanced_accuracy_score, f1_score

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from experiments.natlog_h1.provider_interface_mechanics import (
    Evidence, Query, from_bidirectional_predictions,
)
from experiments.natlog_h1.whic_provider_adapters import (
    ParsedNounOnlyStaticProvider, WHiCRow, WordNetNounProvider,
    locate_target_token, parse_whic_tsv_line,
)


BASE = Path("/tmp/legacy-whic-train-dev")
RUN = BASE / "fit_attempt001"
FEATURE_FILE = RUN / "minilm_features.npy"
MODEL_DIR = RUN / "models"
WORDNET_DIR = Path("/tmp/legacy-wn30/dict")
SEEDS = (7301, 7302, 7303, 7304, 7305)
EXPECTED = {
    "train": (1521231, "a504076cb1a35cebac32ea11bf6bd2984c58bb91", "4055318b5ee5bde0fb3c240dd7f939840dd0fd88a4c58822242b8cbc47a10972", 15002),
    "dev": (162799, "218291676128b058fb5553a89cb4e78d9274d597", "48718ab116fdc3e47b97e5f0f80ee40086a3af918db022c3f50ad318f1e29186", 1631),
}


def sha_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def git_blob_sha1(raw: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def pairkey(row: WHiCRow) -> tuple[str, str]:
    return tuple(sorted((row.target_left.casefold(), row.target_right.casefold())))


def target_pair_hash(row: WHiCRow) -> str:
    return hashlib.sha256("\0".join(pairkey(row)).encode()).hexdigest()


def read_bound_split(name: str) -> list[WHiCRow]:
    size, blob, digest, _ = EXPECTED[name]
    raw = (BASE / f"{name}.tsv").read_bytes()
    if (len(raw), git_blob_sha1(raw), sha_file(BASE / f"{name}.tsv")) != (size, blob, digest):
        raise RuntimeError(f"{name} source binding mismatch")
    return [parse_whic_tsv_line(line, i + 1) for i, line in enumerate(raw.decode("utf-8").splitlines())]


def eligible_noun_rows(nlp, train_rows: list[WHiCRow], dev_rows: list[WHiCRow]) -> list[WHiCRow]:
    train_pairs = {pairkey(row) for row in train_rows}
    dev = [row for row in dev_rows if pairkey(row) not in train_pairs]
    documents = list(nlp.pipe((text for row in dev for text in (row.context_left, row.context_right)), batch_size=256))
    selected = []
    for i, row in enumerate(dev):
        try:
            left, _ = locate_target_token(documents[2 * i], row.target_left)
            right, _ = locate_target_token(documents[2 * i + 1], row.target_right)
        except ValueError:
            continue
        if left.pos_ == "NOUN" and right.pos_ == "NOUN":
            selected.append(row)
    if len(selected) != EXPECTED["dev"][3]:
        raise RuntimeError(f"eligible dev count mismatch: {len(selected)}")
    return selected


def stats(labels: np.ndarray, predictions: list[int], abstained: list[bool]) -> dict:
    pred = np.asarray(predictions, dtype=np.int8)
    abstain = np.asarray(abstained, dtype=bool)
    covered = ~abstain
    return {
        "n": int(len(labels)),
        "coverage_count": int(covered.sum()),
        "coverage": float(covered.mean()),
        "abstentions": int(abstain.sum()),
        "accuracy_all_rows_abstention_wrong": float(np.mean((pred == labels) & covered)),
        "accuracy_covered_only": float(accuracy_score(labels[covered], pred[covered])) if covered.any() else None,
        "balanced_accuracy_all_rows_abstention_wrong": float(balanced_accuracy_score(labels, np.where(covered, pred, 1 - labels))) if len(labels) else None,
        "macro_f1_all_rows_abstention_wrong": float(f1_score(labels, np.where(covered, pred, 1 - labels), labels=[0, 1], average="macro", zero_division=0)),
    }


def main() -> None:
    start = time.perf_counter()
    aggregate = json.loads((RUN / "aggregate.json").read_text())
    if aggregate["test_accessed"] or aggregate["test_fetched"]:
        raise RuntimeError("registered fit metadata unexpectedly says test accessed")
    fit_artifacts = {name: sha_file(RUN / name) for name in aggregate["artifact_sha256"]}
    if fit_artifacts != aggregate["artifact_sha256"]:
        raise RuntimeError("one or more saved fit artifact hashes do not match")

    train = read_bound_split("train")
    dev_all = read_bound_split("dev")
    nlp = spacy.load("en_core_web_sm")
    dev = eligible_noun_rows(nlp, train, dev_all)
    prediction_lines = (RUN / "dev_predictions.tsv").read_text().splitlines()
    header = prediction_lines[0].split("\t")
    saved = [line.split("\t") for line in prediction_lines[1:]]
    if len(saved) != len(dev) or any(len(row) != len(header) for row in saved):
        raise RuntimeError("saved prediction row/field count mismatch")
    columns = {name: i for i, name in enumerate(header)}
    labels = np.asarray([row.label for row in dev], dtype=np.int8)
    if not np.array_equal(labels, np.asarray([int(row[columns["gold"]]) for row in saved], dtype=np.int8)):
        raise RuntimeError("dev label alignment mismatch")
    if [target_pair_hash(row) for row in dev] != [row[columns["pair_key_sha256"]] for row in saved]:
        raise RuntimeError("dev pair alignment mismatch")

    feature_bytes = FEATURE_FILE.read_bytes()
    if hashlib.sha256(feature_bytes).hexdigest() != aggregate["feature_sha256"]:
        raise RuntimeError("cached MiniLM feature hash mismatch")
    features = np.load(FEATURE_FILE, mmap_mode="r")
    split = aggregate["splits"]["train"]["eligible_noun_rows"]
    if tuple(features.shape) != (split + len(dev), 768):
        raise RuntimeError(f"cached MiniLM feature shape mismatch: {features.shape}")
    xdev = np.asarray(features[split:], dtype=np.float32)
    xreverse = np.concatenate((xdev[:, 384:], xdev[:, :384]), axis=1)

    vectorizer = joblib.load(MODEL_DIR / "tfidf_vectorizer.joblib")
    forward_docs = [f"{r.target_left} [TARGET] {r.context_left} [PAIR] {r.target_right} [TARGET] {r.context_right}" for r in dev]
    reverse_docs = [f"{r.target_right} [TARGET] {r.context_right} [PAIR] {r.target_left} [TARGET] {r.context_left}" for r in dev]
    xcf = vectorizer.transform(forward_docs)
    xcr = vectorizer.transform(reverse_docs)

    fallback = ParsedNounOnlyStaticProvider(nlp, WordNetNounProvider(WORDNET_DIR))
    pair_queries = [Query(r.target_left, r.context_left, r.target_right, r.context_right) for r in dev]
    fallback_evidence = [Evidence(fallback(q)) for q in pair_queries]
    fallback_counts = Counter(x.value for x in fallback_evidence)
    static_predictions = []
    static_abstentions = []
    for evidence in fallback_evidence:
        if evidence in {Evidence.LEFT_ENTAILS_RIGHT, Evidence.EQUIVALENT}:
            static_predictions.append(1); static_abstentions.append(False)
        elif evidence == Evidence.RIGHT_ENTAILS_LEFT:
            static_predictions.append(0); static_abstentions.append(False)
        else:
            static_predictions.append(0); static_abstentions.append(True)
    static_route = {
        "evidence_counts": dict(sorted(fallback_counts.items())),
        "same_executor_lexical_query_metrics": stats(labels, static_predictions, static_abstentions),
    }

    cells = []
    integrity_checks = []
    for arm in ("B", "C"):
        for seed in SEEDS:
            model = joblib.load(MODEL_DIR / f"{arm.lower()}_seed{seed}.joblib")
            if arm == "B":
                fwd = model.predict(xdev).astype(np.int8)
                rev = model.predict(xreverse).astype(np.int8)
            else:
                fwd = model.predict(xcf).astype(np.int8)
                rev = model.predict(xcr).astype(np.int8)
            saved_fwd = np.asarray([int(row[columns[f"{arm}{seed}"]]) for row in saved], dtype=np.int8)
            match = bool(np.array_equal(fwd, saved_fwd))
            integrity_checks.append({"arm": arm, "seed": seed, "forward_matches_saved": match})
            if not match:
                raise RuntimeError(f"{arm}{seed} forward replay mismatch")

            statuses = Counter()
            predictions: list[int] = []
            abstained: list[bool] = []
            direct_correct = int(np.sum(fwd == labels))
            for i, (left_positive, right_positive) in enumerate(zip(fwd, rev)):
                evidence = from_bidirectional_predictions(bool(left_positive), bool(right_positive))
                if evidence == Evidence.FALLBACK_REQUIRED:
                    evidence = fallback_evidence[i]
                    statuses["static_fallback:" + evidence.value] += 1
                else:
                    statuses["model_pair:" + evidence.value] += 1
                if evidence in {Evidence.LEFT_ENTAILS_RIGHT, Evidence.EQUIVALENT}:
                    predictions.append(1); abstained.append(False)
                elif evidence == Evidence.RIGHT_ENTAILS_LEFT:
                    predictions.append(0); abstained.append(False)
                else:
                    predictions.append(0); abstained.append(True)
                    statuses["abstain"] += 1
            cells.append({
                "arm": arm,
                "seed": seed,
                "direct_forward_accuracy": float(direct_correct / len(dev)),
                "direct_forward_positive_count": int(fwd.sum()),
                "directional_fallback_status_counts": dict(sorted(statuses.items())),
                "integrated_lexical_query_metrics": stats(labels, predictions, abstained),
            })

    result = {
        "status": "POSTHOC_DIRECTIONAL_DEV_DIAGNOSTIC_COMPLETE",
        "scope": "WHiC noun/noun development lexical-provider UP query only; not parser/alignment/composition over sentence pairs",
        "source_commit": aggregate["source_commit"],
        "train_sha256": EXPECTED["train"][2],
        "dev_sha256": EXPECTED["dev"][2],
        "fit_aggregate_sha256": sha_file(RUN / "aggregate.json"),
        "fit_artifact_sha256": fit_artifacts,
        "features_sha256": sha_file(FEATURE_FILE),
        "dev_predictions_sha256": sha_file(RUN / "dev_predictions.tsv"),
        "wordnet_sha256": {name: sha_file(WORDNET_DIR / name) for name in ("index.noun", "data.noun")},
        "eligible_dev_rows": len(dev),
        "integrity_checks": integrity_checks,
        "all_forward_replays_match": all(x["forward_matches_saved"] for x in integrity_checks),
        "cells": cells,
        "matched_A_static_route": static_route,
        "previous_standalone_A_binary_metrics": aggregate["dev_metrics"]["A"],
        "test_fetched": False,
        "test_accessed": False,
        "fracas_accessed": False,
        "wall_seconds": time.perf_counter() - start,
        "peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        "environment": {
            "python": platform.python_version(), "numpy": np.__version__,
            "sklearn": sklearn.__version__, "spacy": spacy.__version__,
            "spacy_model": nlp.meta.get("version"), "device": "cpu", "model_refit": False,
            "cpu_model": next((line.split(":", 1)[1].strip() for line in Path("/proc/cpuinfo").read_text().splitlines() if line.startswith("model name")), "unknown"),
        },
    }
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
