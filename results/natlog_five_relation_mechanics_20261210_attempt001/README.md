# NatLog five-relation finite mechanics audit — attempt001

**Status: `PASS_FINITE_FIVE_RELATION_COARSE_COMPOSITION_RECONSTRUCTION`; full H1 protocol remains `DRAFT_ONLY`; no benchmark data/model payload accessed.** This is a data-free mechanics audit only. It is not a reproduction, evaluation, or evidence about historical failure causes.

## Correction and source basis

The preceding FraCaS H1 draft incorrectly said that 2007 NatLog used a seven-relation algebra. Direct inspection of MacCartney & Manning (2007), Table 1, p.195, shows five atomic entailment labels: equivalent (`=`), forward (`@`), reverse (`A`), independent (`#`), exclusive (`|`). The paper's p.197 text gives selected composition laws/examples: `= ◦ r = r`, `# ◦ r = #`, `@` and `A` are transitive, and `@ ◦ A = #`. The first finite set relation prototype used an incompatible seven-label inventory and failed its own identity assertion; it was removed, not used for any data. A subsequent possible-outcome set calculation also failed source parity (`# ◦ @` yielded multiple possible relations). Both errors are preserved here as protocol-design diagnostics, not hidden.

## Audited computation

`experiments/natlog_h1/five_relation_audit.py` defines the five labels with nontrivial Boolean proposition extensions and enumerates all 255 nonempty occupancies of the eight Venn regions for P/H/Q. This generated 193 realizable nontrivial proposition triples across 25 label pairs. A second oracle enumerates all 16,387,064 triples of nonconstant 8-bit truth tables. Both agree on all 25 cells. Because the source system uses a conservative independent label for unresolved composition, the finite possible-result set is collapsed to `#` whenever it contains more than one result. The resulting table matches the explicitly stated source laws, including identity, absorption, directional transitivity, and `@ ◦ A = #`.

Cells not explicitly specified by the paper are a **project-derived completion**, not a transcription of historical NatLog's complete code/table. The finite-world argument proves exhaustiveness for the declared Boolean semantics, not that those semantics or the conservative completion fully reproduce the original code. It excludes contradictory/tautological proposition meanings.

## Measurements and reproducibility

- Script: `python -m experiments.natlog_h1.five_relation_audit`
- Python 3.12; single process, CPU only; no parallel workers.
- Measured runtime 4.94 seconds; process peak RSS 9,600 KiB; 5 CPUs in affinity mask (measurement remains local/runtime-specific).
- Primary PDF fetched from `https://aclanthology.org/W07-1431.pdf`; PDF SHA-256 `fa67e43b7559d5a98eace4ae2bed4f2264fda934eee73abfa30923c493783af3` (PDF is not redistributed in this archive).
- No FraCaS/WHiC rows, data payloads, or model weights were accessed.
- Raw machine output: [audit.json](audit.json); [environment](environment.json). The initial `/usr/bin/time` wrapper was unavailable; environment timing was then measured with Python `perf_counter` and `resource` and this is the archived run.

## Interpretation and next gate

The algebra fixture is now source-aligned at the stated-law level. That does not resolve whether WHiC's binary contextual hypernymy labels can be mapped to NatLog's five-way edit labels, especially under downward/nonmonotone contexts, or whether the applicable FraCaS problems contain enough supported substitutions. Next: source-ground and fixture-check the polarity-sensitive hypernym mapping plus parser/alignment interface without benchmark payload. Re-estimate the full path before any data access. H1/H2/H3 remain `NOT_RUN`.
