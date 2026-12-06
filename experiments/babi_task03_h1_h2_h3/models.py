"""Compact direct-answer MLP baselines for R40 groups F and G.

F trains on gold train answers. G trains on hard teacher labels emitted by D;
because Q is deterministic, each teacher distribution is degenerate one-hot.
The module has no spaCy or attention-model dependency at inference.
"""
from __future__ import annotations


class DirectAnswerMLP:
    """One hidden layer over a fixed character n-gram hashing representation."""

    def __init__(self, seed: int = 0):
        self.seed = int(seed)
        self._fitted = False

    def fit(self, inputs, labels):
        import warnings
        import numpy as np
        from sklearn.feature_extraction.text import HashingVectorizer
        from sklearn.neural_network import MLPClassifier

        self.vectorizer = HashingVectorizer(
            analyzer="char", ngram_range=(2, 5), n_features=1 << 14,
            alternate_sign=False, norm="l2", dtype=np.float32,
        )
        X = self.vectorizer.transform(list(inputs))
        self.model = MLPClassifier(
            hidden_layer_sizes=(64,), activation="relu", solver="adam",
            alpha=1e-4, batch_size=64, learning_rate_init=1e-3,
            max_iter=150, shuffle=True, random_state=self.seed,
            early_stopping=False, tol=1e-4, n_iter_no_change=150,
        )
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            self.model.fit(X, list(labels))
        self.fit_diagnostics = {
            "n_iter": int(self.model.n_iter_),
            "final_loss": float(self.model.loss_),
            "warnings": [str(w.message) for w in caught],
        }
        self._fitted = True
        return self

    def predict(self, text: str) -> str:
        if not self._fitted:
            raise RuntimeError("model not fit")
        return str(self.model.predict(self.vectorizer.transform([text]))[0])

    def predict_proba(self, text: str) -> dict[str, float]:
        if not self._fitted:
            raise RuntimeError("model not fit")
        values = self.model.predict_proba(self.vectorizer.transform([text]))[0]
        return {str(label): float(score) for label, score in zip(self.model.classes_, values)}

    def serialized_bytes(self) -> bytes:
        if not self._fitted:
            raise RuntimeError("model not fit")
        import pickle
        return pickle.dumps(self, protocol=pickle.HIGHEST_PROTOCOL)


def query_input(facts: list[tuple[int, str]], question: str, query_line: int) -> str:
    """Raw text path; future story lines are excluded; support IDs are absent."""
    visible = [text for line, text in facts if line < query_line]
    return "\n".join(visible + [question])
