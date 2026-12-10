"""Narrow spaCy-to-internal dependency-label mapping for the pinned parser."""


SPACY_TO_INTERNAL_DEP = {
    # UD v2 renamed the legacy Stanford/English parser label `dobj` to `obj`.
    "dobj": "obj",
}


def canonicalize_spacy_dependency_label(label):
    """Map only registered spaCy labels; unknown labels pass through exactly."""
    return SPACY_TO_INTERNAL_DEP.get(label, label)
