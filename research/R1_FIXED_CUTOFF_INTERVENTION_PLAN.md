# R1 fixed marker-count cutoff intervention (registered before run)

Status: **NOT_RUN**. This is a deliberately simplified synthetic sensitivity intervention motivated by Norvig (1989) §8.3. It is not a reproduction of dynamic antipromiscuity, nor a semantic-inference or H1/H2/H3 experiment.

## Question

How does a simple fixed per-concept marker-count cap trade Table 3 candidate volume against retention of candidates supported by planted path witnesses, on the same synthetic graphs that produced candidate explosion in the combined-DFA audit?

Primary source: Norvig (1989), “Marker Passing as a Weak Method for Text Inferencing,” DOI [10.1016/0364-0213(89)90024-4](https://doi.org/10.1016/0364-0213(89)90024-4), §8.3, printed pp. 601–603. The source describes a dynamic rule: rank concepts by accumulated markers on a representative sample and suppress selected inference classes at promiscuous concepts, while continuing marker propagation. This experiment deliberately substitutes a fixed unique-marker-count threshold and suppresses all candidate classes at a concept above threshold. It does not claim source fidelity.

## H/T/D/C/U

- **H:** For each fixed graph, higher marker-count cutoffs retain a superset of the candidate suggestions retained by lower cutoffs. Lower cutoffs reduce candidate volume but may discard known suggestions from the planted path witnesses.
- **T:** Reuse the 24 graph configurations and seeds `401,409,419` from `R1_COMBINED_DFA_AUDIT_PLAN.md`. Run the combined Figure 8 recognizer once per graph; then filter its Table 3 outputs using unique accepted-marker counts per concept at thresholds `K={2,4,8,16,32}` plus an uncut baseline. A concept is cut when its unique marker count is strictly greater than K. Count all inference classes as cut at that concept. Define the known planted candidate set only from the generator's assigned marker path properties at the shared hub; do not call other candidates false positives.
- **D:** Mechanics PASS if uncut candidate count, accepted-record count, state expansions, and edge attempts match the archived combined-DFA run for all 24 graphs; candidate retention is monotone nondecreasing in K per graph; and each filtered set is a subset of the uncut set. The archived run stores candidate counts but not candidate IDs, so exact uncut candidate-set identity to that archive cannot be checked; the current run will check its filtered sets against its own recomputed uncut set. No universal precision/recall or speed threshold is used.
- **C:** The shared hub is intentionally collision-heavy; background edges create additional unknown candidates. The fixed threshold is not the paper's corpus-ranked top-m rule, all-class suppression is harsher than source-described class-specific decisions, and planted candidates are only known positives. Candidate reduction does not imply runtime savings because propagation and marker counting still run.
- **U:** Same synthetic generator, only three seeds, no representative text corpus, no KODIAK knowledge base, no semantic validity, no agenda, no measured collision runtime/memory, no confidence intervals. This can show a synthetic candidate-volume/known-witness tradeoff only.

## Frozen procedure

Regenerate the 24 graph inputs with the same seeded construction as the combined-DFA audit and verify uncut aggregate counts/work equal the archived run. Compute unique accepted marker counts by concept. For each K, drop proposals whose concept count exceeds K; preserve all candidates elsewhere. Derive planted candidate pairs from marker-to-path-property assignments and Table 3; report the number retained and recall against this known subset separately from total candidate retention. Preserve per-graph outputs, counts, source commit, environment, command, and checksums. No threshold adjustment after observing results.
