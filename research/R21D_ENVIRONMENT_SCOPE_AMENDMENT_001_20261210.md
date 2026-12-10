# R21d amendment 001: observed environment class

Registered before any R21d workload generation or timing, on 2026-12-10. This amendment narrows the interpretation of the [R21d preregistration](R21D_CROSS_HOST_REPLAY_PREREGISTRATION_20261210.md); it does not change the frozen runner, input schedule, measurements, or analysis.

## Triggering observation

The current executor reports AMD EPYC 9V74 80-Core Processor, KVM, x86_64, Python 3.12.14, Linux 6.18.64, NetworkX 3.7, and five visible CPUs. The original R21c report also records an AMD EPYC 9V74 host advertised through KVM, Python 3.12.14 and Linux 6.18.64. The CPU scaling governor is unavailable. The physical host identity and degree of processor contention are unknown. Thus the available evidence does **not** establish a different hardware class or independently controlled hardware.

## Scope correction

Call R21d a **fresh-environment repeat on the same advertised CPU class**, not a cross-host or cross-hardware comparison. Retain the same graph seeds intentionally. Output equality remains checked on all 60 same-shape instances. Timing ratios and intervals are environment-specific descriptive repeat measurements; differences from R21c cannot be causally attributed to hardware, and confidence intervals must not be pooled. No H3 efficiency decision follows.

## H / T / D / C / U

- **H:** The fixed R21c output contract is reproduced in the new environment; the observed timing ratio is recorded without a directional hypothesis.
- **T:** Run the already frozen runner once, then use its independent verifier and analysis script. Capture exactly the available host details and mark physical host/governor information unavailable.
- **D:** Require exact M0/Mpath/Q0 output parity for all 60 instances. Report timing estimates regardless of direction; do not apply a speed threshold.
- **C:** Same model/virtualization label does not guarantee same physical host, frequency, load, or scheduler. Timing changes can result from these unobserved factors or run noise.
- **U:** This is still a same-workload repeat, not independent task data, a hardware-generalization study, H1/H2/H3 evidence, or a historical-cause test.

Overall objective remains **ACTIVE / NOT COMPLETE**.
