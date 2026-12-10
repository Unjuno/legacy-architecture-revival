# R101 teacher depth-adequacy pilot 002 — Amendment 002

Registered 2026-12-07, before implementation, task-row generation, labels, fitting, or scoring. This resolves the probe-graph edge-count ambiguity in pilot 002 and Amendment 001. No outcome from attempt 004 is newly analyzed here. Overall research remains ACTIVE.

## Probe filler construction

The development/fit graph has 30 witness edges across ten disjoint strata, plus 16 distractor edges, for 46 edges. To keep a probe graph at the same 46-edge schema while substituting a two-edge probed component, use the nine witness components **excluding only the fixed `(D0, depth 1)` witness**, whose two edges are replaced by the probe's two edges. The other nine witness components contain 28 edges and 37 nodes. The probe component occupies three additional disjoint nodes and two edges. Exactly 16 unique distractor edges use the remaining 24 nodes. Thus the probe has 28 + 2 + 16 = 46 edges and 37 + 3 + 24 = 64 nodes. For every ordered relation pair, all four heads are queried over that same probe graph; no filler component touches the probe nodes.

This fixes “the other nine witness components” to one deterministic meaning and preserves the registered edge/node counts. The 16 distractor relation counts and graph schema remain unchanged. If any probe construction cannot satisfy node-disjointness, uniqueness, and exact edge counts, the data-free mechanics gate fails; do not redraw or alter the protocol after seeing task data.

## Remaining gate

This amendment authorizes only implementation and data-free mechanics/profile work. The registered task rows remain prohibited until code is committed/frozen, independent input and probe audits pass, the CPU profile meets the four-core-hour fit cap, and independent source review is complete. H1/H2/H3 remain NOT_RUN.
