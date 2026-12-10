"""Fail-closed intake for independent R83 semantic review artifacts."""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
EXPECTED_HEADERS = [
    "cue_id", "split", "exact_template", "author_label", "reviewer_interpretation",
    "exactly_one_x_to_y", "reverse_or_extra_implication", "fragment_scope_ok",
    "naturalness", "disposition", "rationale",
]
REQUIRED_REVIEW_PATHS = {
    "research/R83_H1_PROTOCOL.md",
    "research/R83_H1_PROTOCOL_AMENDMENT_001.md",
    "research/R83_H1_PROTOCOL_AMENDMENT_002.md",
    "research/R83_H1_PROTOCOL_AMENDMENT_003.md",
    "research/R83_H1_PROTOCOL_AMENDMENT_004.md",
    "research/R83_INDEPENDENT_SEMANTIC_REVIEW_PACKET_002.md",
    "research/R83_CUE_SEMANTIC_REVIEW_WORKSHEET_001.csv",
    "experiments/r83_logic_inference/README.md",
    "experiments/r83_logic_inference/cue_families.json",
    "experiments/r83_logic_inference/semantics.py",
    "experiments/r83_logic_inference/controlled_language.py",
    "experiments/r83_logic_inference/generator.py",
    "experiments/r83_logic_inference/oracle.py",
    "experiments/r83_logic_inference/executor.py",
    "experiments/r83_logic_inference/baseline_a.py",
    "experiments/r83_logic_inference/evaluate.py",
    "experiments/r83_logic_inference/train_head.py",
    "experiments/r83_logic_inference/feature_extractor.py",
    "experiments/r83_logic_inference/registration.schema.json",
    "experiments/r83_logic_inference/model_manifest.json",
    "experiments/r83_logic_inference/requirements.in",
    "experiments/r83_logic_inference/requirements-lock.txt",
    "experiments/r83_logic_inference/environment.py",
    "experiments/r83_logic_inference/review_gate.py",
    "scripts/verify_r83_generated.py",
    "scripts/smoke_r83_review_gate.py",
    "scripts/r83_budget_probe.py",
    "results/r83_resource_projection_20261208_attempt001/README.md",
    "results/r83_resource_projection_20261208_attempt001/projection.json",
    "results/r83_resource_projection_20261208_attempt001/probe.json",
    "results/r83_prereg_review_20261207_r1/README.md",
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _fail(message: str) -> None:
    raise SystemExit(f"independent semantic review gate: {message}")


def validate_review_gate(registration: dict, source_manifest: Path,
                         workbook: Path, attestation_path: Path,
                         cue_manifest_path: Path) -> dict:
    """Validate exact review bindings and required independent approvals.

    Human identity and conflict facts remain maintainer-validated inputs; this
    function verifies that those declarations and the completed decisions are
    present and bound to the exact registered candidate.
    """
    bindings = {
        "review_source_manifest_sha256": (source_manifest, "source manifest"),
        "review_workbook_sha256": (workbook, "review workbook"),
        "review_attestation_sha256": (attestation_path, "review attestation"),
    }
    for field, (path, label) in bindings.items():
        if not path.is_file():
            _fail(f"missing {label}")
        if registration.get(field) != sha256(path):
            _fail(f"registration hash does not bind the supplied {label}")

    seen_paths = set()
    for line_no, line in enumerate(source_manifest.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            expected, relative = line.split(maxsplit=1)
        except ValueError:
            _fail(f"malformed source manifest line {line_no}")
        relative = relative.lstrip(" *")
        if relative in seen_paths:
            _fail(f"duplicate source manifest path: {relative}")
        seen_paths.add(relative)
        path = ROOT / relative
        if not path.is_file() or sha256(path) != expected:
            _fail(f"reviewed source file is missing or stale: {relative}")
    missing_sources = REQUIRED_REVIEW_PATHS - seen_paths
    if missing_sources:
        _fail(f"review source manifest is incomplete: {sorted(missing_sources)}")

    cue_manifest = json.loads(cue_manifest_path.read_text(encoding="utf-8"))
    expected_rows = []
    for key, split in (("training", "fit"), ("development_heldout", "development"),
                       ("confirmation_heldout", "confirmation"), ("shared_controls", "shared_control")):
        expected_rows.extend((split, row["id"], row["template"], row["label"])
                             for row in cue_manifest[key])
    try:
        with workbook.open(encoding="utf-8", newline="") as stream:
            reader = csv.DictReader(stream)
            if reader.fieldnames != EXPECTED_HEADERS:
                _fail("review workbook headers differ from the frozen worksheet")
            rows = list(reader)
    except (OSError, csv.Error) as error:
        _fail(f"cannot read review workbook: {error}")
    if len(rows) != len(expected_rows):
        _fail("review workbook row count differs from the frozen cue manifest")

    for row, (split, cue_id, template, author_label) in zip(rows, expected_rows):
        if (row["cue_id"], row["split"], row["exact_template"], row["author_label"]) != (
            cue_id, split, template, author_label
        ):
            _fail(f"review workbook row does not match frozen cue {cue_id}")
        if any(not row[field].strip() for field in EXPECTED_HEADERS[4:]):
            _fail(f"review response is incomplete for cue {cue_id}")
        if row["disposition"] != "APPROVE":
            _fail(f"cue {cue_id} is not approved ({row['disposition']})")
        expected_interpretation = "X_TO_Y" if author_label == "X_TO_Y" else "NO_IMPLICATION"
        expected_edge = "YES" if author_label == "X_TO_Y" else "NO"
        if (row["reviewer_interpretation"] != expected_interpretation
                or row["exactly_one_x_to_y"] != expected_edge
                or row["reverse_or_extra_implication"] != "NONE"
                or row["fragment_scope_ok"] != "YES"
                or row["naturalness"] not in {"NATURAL", "ACCEPTABLE_CONTROLLED"}):
            _fail(f"cue {cue_id} response does not support the registered meaning")

    attestation = json.loads(attestation_path.read_text(encoding="utf-8"))
    if attestation.get("status") != "PASS_INDEPENDENT_SEMANTIC_REVIEW":
        _fail("attestation status is not PASS_INDEPENDENT_SEMANTIC_REVIEW")
    if attestation.get("source_manifest_sha256") != sha256(source_manifest):
        _fail("attestation is bound to a different source manifest")
    if attestation.get("review_workbook_sha256") != sha256(workbook):
        _fail("attestation is bound to a different completed workbook")
    reviewer = attestation.get("reviewer", {})
    required_reviewer = ("identity", "affiliation_role", "date", "expertise", "conflict_statement")
    if any(not isinstance(reviewer.get(key), str) or not reviewer[key].strip() for key in required_reviewer):
        _fail("reviewer identity, role, date, expertise, and conflict statement are required")
    if reviewer.get("independent_of_authorship") is not True:
        _fail("reviewer independence is not declared")
    if reviewer.get("contributed_to_candidate") is not False:
        _fail("reviewer must declare no authorship/implementation contribution")
    maintainer = attestation.get("maintainer_validation", {})
    if maintainer.get("status") != "PASS":
        _fail("maintainer identity/conflict validation is not PASS")
    if any(maintainer.get(key) is not True for key in (
        "identity_verified", "role_verified", "independence_checked", "conflict_checked"
    )):
        _fail("maintainer validation is incomplete")
    if not maintainer.get("checked_by") or not maintainer.get("date"):
        _fail("maintainer checker identity and date are required")
    if maintainer["checked_by"].strip().casefold() == reviewer["identity"].strip().casefold():
        _fail("maintainer checker cannot be the semantic reviewer")

    return {
        "status": "PASS_INDEPENDENT_SEMANTIC_REVIEW",
        "reviewed_cues": len(rows),
        "source_manifest_sha256": sha256(source_manifest),
        "review_workbook_sha256": sha256(workbook),
        "review_attestation_sha256": sha256(attestation_path),
    }
