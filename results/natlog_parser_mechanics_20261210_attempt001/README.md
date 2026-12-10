# NatLog dependency-scope and token-alignment mechanics — attempt001

**Current status: `PASS_FAIL_CLOSED_SCOPE_FIXTURES_WITH_PROJECT_FEW_SIGNATURE`; parser accuracy, H1/H2/H3, and full-route cost `NOT_RUN`.** The initial committed run passed 14/14 scope and 4/4 alignment fixtures. Independent code review then found that a reachable but root-disconnected target could incorrectly receive default `UP`; connectivity validation fixed that defect. Further review found that an unrelated object quantifier caused unnecessary rejection of a subject-NP target; the adapter ignores that quantifier only in this case. The current audit passes 28/28 scope and 4/4 alignment fixtures, including orphan-target, multiple-root, unknown determiner, functional-token target, non-`if` marker, coordination, embedded-clause, malformed-negation, unsupported `only`/`never` operators, and unrelated-object-quantifier cases. Earlier attempts and defects remain in Git history; this report and `audit.json` record the current state. Fixtures are manually authored structures, not parser outputs or benchmark examples.

## H / T / D / C / U

- **H:** The deliberately narrow adapter assigns its operationalized monotonicity signs for supported subject-determiner, simple-negation, `if`-antecedent and superlative fixtures, and returns `UNSUPPORTED` for structures outside declared coverage. Token Levenshtein alignment returns a deterministic minimum-cost path on the specified fixtures.
- **T:** Run `python -m experiments.natlog_h1.audit_dependency_alignment`. It checks 28 manually specified scope fixtures and four edit-path fixtures, including tie determinism and fail-closed structural/syntactic rejections.
- **D:** PASS requires all expected signs/rejections and paths to match. The current fixture set passes; this is not a linguistic accuracy threshold.
- **C:** The fixture author may encode a wrong syntactic tree or expected label; a real dependency parser can attach determiners, negation or clauses differently. The simplified token alignment is not NatLog's constituent-span alignment and may choose different edits.
- **U:** No independent linguistic annotator, real parser, model, WordNet resource, FraCaS/WHiC row, or gold parse was used. No historical failure cause can be inferred.

## Result and scope

The current audit reports 28/28 expected scope mechanics and 4/4 edit mechanics checks passed. Review found the previous implementation could return default `UP` for a target in a disconnected component; such parse structures now reject. Supported scope mechanics cover one simple clause with a subject determiner among `every`, `each`, `all`, `some`, `a`, `an`, `no`, `few`, and `most`; direct predicate negation; an `if`-marked `advcl` antecedent; and a limited JJS superlative signal. The two `few` fixtures apply the fixed-count project signature only; see the separate quantifier audit for its alternative. Targets must be content words. Unknown determiners, malformed/disconnected trees, non-`if` clause markers, coordination, embedded clauses, and unsupported markers fail closed. An unrelated object quantifier is ignored only for a target inside the subject NP; a target inside the object-quantified NP remains unsupported. Multiple quantifier interactions are not claimed as supported.

The project uses one-cost token substitutions/insertions/deletions and zero-cost case-insensitive identity. It has no constituency spans, learned edit costs, scope-aware alignment or semantic oracle. The finite checks validate code behavior against authored expectations, not the correctness or completeness of a NatLog reimplementation.

## Environment and access boundary

Python 3.12.14; Linux x86_64; 5 CPUs visible and in affinity. `environment.json` records one subprocess wall time; isolated RSS was not measured. No packages were installed. No parser/model weights, lexical database, benchmark payload, or external model were accessed. Verify from repository root with `sha256sum -c results/natlog_parser_mechanics_20261210_attempt001/SHA256SUMS`, or from this result directory with `sha256sum -c SHA256SUMS`. See `audit.json` for the complete corrected fixture output and limitations.

## Next gate

Keep the H1 protocol `DRAFT_ONLY`. Independently review and freeze the supported dependency-scope rules, then validate actual output from an exact pinned parser on newly authored synthetic sentences with independent expected analyses. Include parse failures and out-of-coverage rates, preserve the constituency-parser deviation, and profile the complete tokenize→parse→scope→align→compose→answer path before any benchmark/model payload access. No result here supports quality, transfer, or efficiency claims.
