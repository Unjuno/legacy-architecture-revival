#!/usr/bin/env python3
"""Post-hoc R110 train-set fit diagnostic; loads but never refits models."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import joblib
import numpy as np


def canonical(transitions):
    order = [0]
    for state in order:
        for symbol in range(2):
            dest = transitions[2 * state + symbol]
            if dest not in order:
                order.append(dest)
    if len(order) != 4:
        return False
    mapping = {old: new for new, old in enumerate(order)}
    return tuple(mapping[transitions[2 * old + symbol]] for old in order for symbol in range(2)) == tuple(transitions)


def minimal(transitions, mask):
    for start_a in range(4):
        for start_b in range(start_a + 1, 4):
            todo = [(start_a, start_b)]
            seen = {(start_a, start_b)}
            separated = False
            while todo:
                a, b = todo.pop()
                if ((mask >> a) & 1) != ((mask >> b) & 1):
                    separated = True
                    break
                for symbol in range(2):
                    pair = (transitions[2 * a + symbol], transitions[2 * b + symbol])
                    if pair not in seen:
                        seen.add(pair)
                        todo.append(pair)
            if not separated:
                return False
    return True


def accepts(dfa, word):
    transitions, mask = dfa
    state = 0
    for char in word:
        state = transitions[2 * state + int(char == "b")]
    return (mask >> state) & 1


def equivalent(left, right):
    queue = [(0, 0)]
    seen = {(0, 0)}
    while queue:
        a, b = queue.pop(0)
        if ((left[1] >> a) & 1) != ((right[1] >> b) & 1):
            return False
        for symbol in range(2):
            pair = (left[0][2 * a + symbol], right[0][2 * b + symbol])
            if pair not in seen:
                seen.add(pair)
                queue.append(pair)
    return True


def encode(row, word_count):
    x = np.zeros(2 * word_count, dtype=np.float32)
    for word_id, label in row["observations"]:
        x[word_id] = 1
        x[word_count + word_id] = float(label)
    return x


def decode(output):
    transitions = tuple(int(np.argmax(output[j * 4:(j + 1) * 4])) for j in range(8))
    mask = sum((1 << j) for j in range(4) if output[32 + j] >= 0.5)
    return transitions, mask


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--train-dev", type=Path, required=True)
    p.add_argument("--dev-results", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    args = p.parse_args()
    data = json.loads(args.train_dev.read_text())
    train = data["train"]
    word_count = len(data["words"])
    X = np.stack([encode(row, word_count) for row in train])
    result = {"status": "EXPLORATORY_POSTHOC_TRAIN_RESUBSTITUTION_DIAGNOSTIC",
              "test_data_accessed": False, "models_refit": False, "train_n": len(train), "seeds": {}}
    for seed in (17, 23, 41):
        model_path = args.dev_results.parent / "models" / f"seed_{seed}.joblib"
        model = joblib.load(model_path)
        outputs = model.predict(X)
        per_task = []
        for row, output in zip(train, outputs):
            predicted = decode(output)
            target = (tuple(row["target"]["transitions"]), row["target"]["accept_mask"])
            valid = canonical(predicted[0]) and minimal(*predicted)
            fit = all(accepts(predicted, data["words"][int(q)]) == y for q, y in row["observations"])
            per_task.append({"id": row["id"], "grammar_valid": bool(valid), "observed_fit": bool(fit),
                             "exact_structure": predicted == target,
                             "functional_equivalence": equivalent(predicted, target),
                             "predicted": {"transitions": list(predicted[0]), "accept_mask": predicted[1]}})
        result["seeds"][str(seed)] = {
            "model_sha256": __import__("hashlib").sha256(model_path.read_bytes()).hexdigest(),
            "grammar_valid": sum(r["grammar_valid"] for r in per_task),
            "observed_fit": sum(r["observed_fit"] for r in per_task),
            "exact_structure": sum(r["exact_structure"] for r in per_task),
            "functional_equivalence": sum(r["functional_equivalence"] for r in per_task),
            "n": len(per_task), "rows": per_task,
        }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({seed: {k: v for k, v in block.items() if k not in ("rows", "model_sha256")}
                      for seed, block in result["seeds"].items()}, indent=2))


if __name__ == "__main__":
    main()
