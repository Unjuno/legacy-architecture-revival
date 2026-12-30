# Controlled property-inheritance implementation audit 006

Date: 2026-12-08. Scope: development-to-confirmation lane eligibility.

## Finding

The preregistration said confirmation may proceed after “all registered development adequacy checks” pass, but did not say whether a failed H1 representation or H2 teacher adequacy gate blocks the independent H3 confirmation. H3 has no development accuracy/speed adequacy threshold, while H1 and H2 have explicit thresholds. Treating the phrase as one global outcome gate would couple the hypotheses and could suppress an independently useful H3 falsification.

## Correction and mechanics

Amendment 011 freezes global data/replay/timing/source prerequisites plus lane-specific outcome eligibility. H1 uses B's frozen adequacy threshold; H2 uses D's frozen teacher threshold; H3 has no outcome-based development stopping rule and proceeds when paired prediction and timing coverage pass. A lane failure marks only that lane `NOT_RUN`; confirmation data may be generated once if at least one lane is eligible, and only eligible lanes may be scored. Global integrity failure still blocks all lanes.

The pure policy mechanics fixture covers all-pass, H1 failure, H2 teacher failure, global replay failure and H3 timing-coverage failure, including deliberately poor H3 development accuracy. It passes in [the archive](../results/controlled_property_confirmation_gate_mechanics_20261208_r1/README.md).

## Limits

No registered data or outcomes were accessed. This policy is not yet connected to raw-data manifest validation, the final statistical adjudicator, or the integrated runner. Confirmation remains closed until those systems pass source audit and a lane authorization record is committed.
