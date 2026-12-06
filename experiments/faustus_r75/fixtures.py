"""Hand-authored mechanics fixtures; these are not benchmark examples."""

POSITIVE_D_CYCLE_DUPLICATE = (
    ("origin_e", "I", "class_1"),
    ("class_1", "D", "class_2"),
    ("class_2", "D", "class_3"),
    ("class_3", "D", "class_2"),  # cycle in D-star closure
    ("class_3", "S", "slot_r"),
    ("class_2", "S", "slot_r"),  # alternate valid Elaboration endpoint
    ("slot_r", "C", "allowed_type"),
    ("allowed_type", "D", "target"),
    ("entity_a", "S", "slot_r"),
    ("slot_r", "F", "origin_f"),
    ("entity_a", "I", "target"),
    ("slot_r", "F", "origin_f"),  # repeated edge must not change answer
)

MISSING_FILLER = tuple(e for e in POSITIVE_D_CYCLE_DUPLICATE if e[1] != "F")
WRONG_CONSTRAINT = tuple(
    (s, label, "other_type" if (s, label, t) == ("slot_r", "C", "allowed_type") else t)
    for s, label, t in POSITIVE_D_CYCLE_DUPLICATE
)
FILLER_OTHER_TARGET = tuple(
    (s, label, "other_target" if (s, label, t) == ("entity_a", "I", "target") else t)
    for s, label, t in POSITIVE_D_CYCLE_DUPLICATE
)

QUERY = (
    "Do markers from origin_e by Elaboration and from origin_f by Filler "
    "collide at target as Concretion?"
)

# A second, independently reachable terminal for both marker paths.
TWO_COLLISION_TARGETS = POSITIVE_D_CYCLE_DUPLICATE + (
    ("target", "D", "target_2"),
)
