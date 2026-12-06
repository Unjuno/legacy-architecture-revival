#!/usr/bin/env python3
"""Build a fresh R75 wording candidate from authored strings, without data generation.

This file intentionally does not import or reuse the v2-v7 registry builders.
All exact forms remain pending independent human semantic review.
"""
from __future__ import annotations
import hashlib, json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "experiments/faustus_r75/template_registry_candidate_v8_r6.json"
DOI = "10.1016/0364-0213(89)90024-4"
SOURCE = "Table 1"
ROLES = {
    "I": ("individual", "class"),
    "D": ("subclass", "superclass"),
    "S": ("frame_or_class", "relation_slot"),
    "C": ("relation_slot", "filler_type"),
    "F": ("relation_slot", "actual_filler"),
}

# Each row is a proposed minimal-contrast lineage. These strings were authored
# for this candidate; they are not copied from previous R75 registries.
FORMS = {
"I": [
"The catalogue lists individual {a} among the members of class {b}.",
"For class {b}, the register names object {a} as one of its members.",
"The entry identifies {a} as an instance belonging to type {b}.",
"Object {a} appears in the membership list for category {b}.",
"In the inventory, class {b} includes individual {a} as a member.",
"The classification assigns the particular object {a} to class {b}.",
"The class record for {b} names {a} among its individual instances.",
"Within category {b}, object {a} is registered as a member.",
"The ontology places individual {a} in the extension of class {b}.",
"The member roster for type {b} includes the instance {a}.",
"The catalog records {a}, an individual object, as belonging to {b}.",
"Class {b} has object {a} in its list of individual instances.",
"The type assignment links the instance {a} to class {b}.",
"The registry files object {a} under class {b} as a member.",
"Among the members of category {b}, the record includes individual {a}.",
"The model marks {a} as an instance of the class named {b}.",
"In the class listing, individual {a} is grouped with members of {b}.",
"Type {b} includes the concrete object {a} in its member record.",
"The directory identifies object {a} as belonging to class {b}.",
"The membership entry for class {b} names individual {a}.",
"The schema records {a} as an object that instantiates class {b}.",
"The class roster places individual {a} among the instances of {b}.",
"Object {a} is listed as a member within category {b}.",
"The record assigns instance {a} to the class whose identifier is {b}.",
"In this classification, {a} is an individual member of type {b}.",
"Class {b} is the recorded category for the instance {a}.",
"The ontology entry associates individual {a} with its class {b}.",
"The inventory treats {a} as a particular member of class {b}.",
],
"D": [
"In the hierarchy, class {a} is more specific than broader class {b}.",
"The taxonomy places narrower class {a} beneath superclass {b}.",
"Class {a} is a specialized type under the more general class {b}.",
"The type ordering links subclass {a} upward to superclass {b}.",
"The hierarchy lists class {b} as the parent of narrower class {a}.",
"Class {a} inherits its broader classification from superclass {b}.",
"The taxonomy records {a} as a refinement of general class {b}.",
"In the class tree, the narrower category {a} descends from {b}.",
"The ontology defines class {a} as a specialization of class {b}.",
"Superclass {b} is the broader type above subclass {a}.",
"The classification hierarchy makes {a} a more specific class than {b}.",
"Class {b} generalizes the narrower class {a} in the type system.",
"The graph contains a subclass link from class {a} to superclass {b}.",
"Within the taxonomy, class {a} is subordinate to broader class {b}.",
"The type hierarchy places {a} as a child class of parent {b}.",
"Class {a} refines the more inclusive category {b}.",
"The ontology lists {b} as the superclass of the specific class {a}.",
"In the ordering of classes, {a} is narrower than its parent {b}.",
"The class definition makes {a} a subtype of the broader type {b}.",
"The taxonomy connects general class {b} to its narrower subclass {a}.",
"Class {a} is derived beneath superclass {b} in the hierarchy.",
"The parent type {b} subsumes the more specific class {a}.",
"The classification tree records {a} as a descendant class of {b}.",
"A specialization relation orders class {a} under general class {b}.",
"Class {b} is broader than class {a}, which is its subclass.",
"The type graph identifies {a} as a child of superclass {b}.",
"In the hierarchy, {b} is the parent class and {a} its specialization.",
"The ontology treats class {a} as a narrower form of class {b}.",
],
"S": [
"Frame {a} has relation slot {b} in its description.",
"The schema for frame {a} lists {b} as one of its relation slots.",
"The frame record assigns relation position {b} to frame {a}.",
"Class {a} is defined with a named slot called {b}.",
"The relation inventory for {a} contains the slot {b}.",
"In the frame specification, {a} includes relation field {b}.",
"The ontology declares slot {b} for frame {a}.",
"Frame {a} provides a relation position identified by {b}.",
"The schema attaches relation slot {b} to class {a}.",
"The structure of {a} includes a named relation called {b}.",
"For frame {a}, the listed relation slot is {b}.",
"The class description for {a} specifies slot {b}.",
"Relation {b} is one of the fields declared for frame {a}.",
"The model of class {a} includes relation position {b}.",
"The record type {a} lists {b} among its named relations.",
"A relation slot identified as {b} belongs to the frame description {a}.",
"The frame schema associates {a} with the slot {b}.",
"The definition of class {a} contains relation field {b}.",
"In the ontology, {a} is specified as having slot {b}.",
"The slot list for frame {a} contains relation {b}.",
"Class {a} is described as having the relation position {b}.",
"The schema for {a} reserves a named field, {b}.",
"Frame {a} is defined to include relation slot {b}.",
"The frame registry records slot designation {b} for {a}.",
"Relation {b} appears in the declared field list of class {a}.",
"The structure assigned to frame {a} contains named slot {b}.",
"The ontology's slot inventory links frame {a} with relation {b}.",
"A relation position named {b} is part of the description of {a}.",
],
"C": [
"Every permitted value for relation slot {a} must be an instance of type {b}.",
"The range condition for slot {a} requires all admissible fillers to belong to class {b}.",
"For relation {a}, any allowed value must belong to type {b}.",
"The schema restricts each possible filler of {a} to class {b}.",
"Only objects of type {b} are admissible values for relation slot {a}.",
"Every value that may occupy slot {a} is required to instantiate class {b}.",
"The type rule for relation {a} says all allowed fillers belong to {b}.",
"Any object permitted in slot {a} must be a member of class {b}.",
"The allowed range of {a} consists only of instances of type {b}.",
"For slot {a}, class {b} is the required type of every possible value.",
"All admissible objects for relation {a} are restricted to category {b}.",
"The constraint on {a} requires each allowable filler to be of type {b}.",
"No object outside class {b} is an allowed value of relation slot {a}.",
"The schema permits a value in {a} only if it belongs to class {b}.",
"Each possible filler of relation {a} must fall within type {b}.",
"Class {b} is the range type assigned to every permissible value of {a}.",
"For all values allowed in slot {a}, the required class is {b}.",
"The range restriction makes every permitted filler of {a} an instance of {b}.",
"Relation {a} accepts only values classified as members of type {b}.",
"Every object that could fill {a} has to instantiate class {b}.",
"The type constraint for slot {a} excludes values outside category {b}.",
"Any admissible value of relation {a} belongs to the specified class {b}.",
"The definition of {a} requires each allowed filler to be a member of {b}.",
"For slot {a}, all possible fillers satisfy the type requirement {b}.",
"The schema states that every value of {a}, if allowed, is of class {b}.",
"Only members of category {b} meet the range condition for relation {a}.",
"The admissibility rule assigns type {b} to every possible filler of {a}.",
"Each value that may fill relation slot {a} must belong to class {b}.",
],
"F": [
"In this record, the actual value of relation slot {a} is object {b}.",
"The instance entry stores object {b} as the particular value for slot {a}.",
"The specific object {b} serves as the recorded value for relation {a}.",
"The recorded assignment gives slot {a} the value {b}.",
"Object {b} is the actual filler recorded for relation slot {a}.",
"For this instance, the value stored under {a} is object {b}.",
"The record names {b} as the concrete value occupying relation {a}.",
"The particular object assigned to slot {a} is {b}.",
"In the instance data, relation {a} points to its recorded value {b}.",
"The stored entry for slot {a} contains the specific object {b}.",
"Relation {a} has object {b} as its actual value in this case.",
"The frame instance records {b} in the value position for slot {a}.",
"The database entry assigns the concrete filler {b} to relation {a}.",
"The actual object held by relation slot {a} is {b}.",
"For the present record, {b} is the value assigned to slot {a}.",
"The instance record identifies {b} as the value of relation {a}.",
"Slot {a} contains the particular recorded object {b}.",
"The fact stores object {b} as the current filler of relation {a}.",
"The value field for relation {a} records object {b}.",
"Object {b} occupies the actual value position of slot {a}.",
"The record links relation {a} to the specific value object {b}.",
"For this frame instance, the assigned value of {a} is {b}.",
"The entry for relation slot {a} specifies {b} as its actual content.",
"The concrete object recorded in slot {a} is {b}.",
"The instance data give {b} as the particular filler for relation {a}.",
"The record's value for slot {a} is the object {b}.",
"Relation {a} is assigned the specific object {b} in the instance record.",
"The stored relation entry places {b} in slot {a} as its value.",
],
}

def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main() -> None:
    if OUT.exists():
        raise FileExistsError(OUT)
    if any(len(v) != 28 for v in FORMS.values()):
        raise RuntimeError("each label requires exactly 28 fresh authored forms")
    lineages = []
    for i in range(1, 29):
        lid = f"L{i:03d}"
        if i <= 12:
            split = "train"; high = i <= 8; count = 167 if high else 166
        elif i <= 20:
            split = "validation"; high = i <= 16; count = 63 if high else 62
        else:
            split = "confirmation"; count = 125
        templates = {}
        for label in ("I", "D", "S", "C", "F"):
            text = FORMS[label][i - 1]
            order = [m.group(1) for m in sorted(re.finditer(r"\{([ab])\}", text), key=lambda m: m.start())]
            source_role, target_role = ROLES[label]
            truth = {
                "I": "The source is an individual member or instance of the target class.",
                "D": "The source class is narrower than and a subclass of the target superclass.",
                "S": "The source frame or class has the named target relation slot.",
                "C": "Every admissible value of the source relation slot is of the target filler type.",
                "F": "The target object is the specific actual value assigned to the source relation slot.",
            }[label]
            non_entailments = {
                "I": ["No subclass ordering is asserted.", "No relation-slot or filler fact is asserted."],
                "D": ["No individual membership in the superclass is asserted.", "No reverse subclass relation is asserted."],
                "S": ["No actual value for the slot is asserted.", "No constraint on admissible value types is asserted."],
                "C": ["No particular actual filler is asserted.", "No instance-of edge from the slot to its type is asserted."],
                "F": ["No type restriction on all possible values is asserted.", "No class membership for the actual value is asserted."],
            }[label]
            triggers = {
                "I": ["individual", "member", "instance", "class"],
                "D": ["class", "subclass", "broader", "hierarchy"],
                "S": ["frame", "class", "relation", "slot"],
                "C": ["every", "all", "allowed", "type", "value"],
                "F": ["actual", "recorded", "specific", "value", "object"],
            }[label]
            templates[label] = {
                "template_id": f"R75V8-{lid}-{label}",
                "text": text,
                "source_role": source_role,
                "target_role": target_role,
                "surface_argument_order": order,
                "source_label": SOURCE,
                "source_doi": DOI,
                "truth_condition": truth,
                "non_entailments": non_entailments,
                "contrast_group_id": f"{lid}-{'CF' if label in ('C','F') else 'ID'}" if label in ("C","F","I","D") else None,
                "primary_triggers": triggers,
                "linguistic_tags": {"voice": "PENDING_REVIEW", "construction": "PENDING_REVIEW", "negation": "none", "modifiers": "PENDING_REVIEW"},
                "review": {"decision": "PENDING", "reviewer_role": "PENDING_INDEPENDENT_HUMAN_REVIEW", "review_date": None,
                           "rationale": "Candidate text authored for independent review; no entailment or naturalness review claimed.", "revisions": []},
            }
        lineages.append({"lineage_id": lid, "split": split,
                         "statement_counts": {label: count for label in ("I","D","S","C","F")},
                         "templates": templates})
    bindings = {
        "r75_plan": ROOT / "research/R75_FAUSTUS_RELATION_STRUCTURE_TRANSFER.md",
        "amendment_001": ROOT / "research/R75_PREREGISTRATION_AMENDMENT_001.md",
        "amendment_002": ROOT / "research/R75_PREREGISTRATION_AMENDMENT_002.md",
        "amendment_003": ROOT / "research/R75_PREREGISTRATION_AMENDMENT_003.md",
        "amendment_004": ROOT / "research/R75_PREREGISTRATION_AMENDMENT_004.md",
        "amendment_005": ROOT / "research/R75_PREREGISTRATION_AMENDMENT_005.md",
        "source_crosswalk": ROOT / "research/R75_SOURCE_IMPLEMENTATION_CROSSWALK.md",
        "audit_spec": ROOT / "research/R75_TEMPLATE_REGISTRY_AUDIT_SPEC.md",
    }
    doc = {
        "schema": "lar-r75-template-registry-v1",
        "status": "DRAFT_REQUIRES_INDEPENDENT_HUMAN_REVIEW",
        "license": "CC0-1.0",
        "source_hashes": {name: sha(path) for name, path in bindings.items()},
        "builder_sha256": sha(Path(__file__)),
        "source_candidate_sha256": None,
        "lineages": lineages,
        "near_duplicate_adjudications": [],
        "generation_status": "NO_DATA_GENERATED",
        "decision_note": "Fresh authored wording candidate. Structural choices reuse only preregistered R75 lineage/role/count requirements; no v2-v7 wording builder is imported. All 140 exact forms require independent human review. Candidate status is not a freeze authorization.",
    }
    OUT.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({"output": str(OUT.relative_to(ROOT)), "lineages": len(lineages), "forms": sum(len(x['templates']) for x in lineages), "status": doc['status']}))

if __name__ == "__main__":
    main()
