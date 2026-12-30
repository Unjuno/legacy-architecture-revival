# R109 direct DFA structure pilot, attempt001

**Status: `FAIL_PILOT_GATES`.** This is a synthetic, bounded structural prediction experiment, not a test of a pretrained LLM, natural-language specifications, or a generalized “Structural Hypernetwork.”

## Question and setup

Can a small model emit an executable complete DFA from a small set of membership observations, and does it improve on same-information classical candidate elimination? A deterministic classical generator enumerated all 1,028 reachable minimal canonical three-state DFAs over `{a,b}`. The split was by complete target structure: 720 train, 154 development, 154 test. Each task supplied 12 labeled strings of length 0–5. The MLP receives a fixed 126-bit observation representation and emits six transition choices plus three accept bits in one pass. No repair or extra query was allowed. The classical comparator scanned the same 1,028-structure class and selected the lexicographically first consistent DFA.

The data were created after source freeze `6b97fbf`; the audit/measurement correction was preregistered in amendment001 and the unchanged predictor was rerun from `972ad8b`. A separate `independent_audit.py` implementation checked all data labels, candidate outputs, generated structure validity, observed membership, and product-BFS functional equivalence. It imports no runner code. All independent checks passed.

## Results

On 154 held-out DFA structures, candidate elimination returned a valid structure for 154/154 and was functionally equivalent to the teacher for 59/154 (38.31%). Direct MLP outputs were valid for 122/154 (79.22%), 115/154 (74.68%), and 109/154 (70.78%) at seeds 11/22/33. Functional equivalence was 1/154 (0.65%), 0/154, and 0/154. The model fit the 12 supplied observations for only 6, 3, and 3 test tasks. Exact canonical structure match was the same as equivalence here because the targets are minimal canonical DFAs.

Paired structure-level 10,000-resample percentile 95% intervals for MLP minus candidate-equivalence rate were [-46.10, -29.87], [-46.10, -30.52], and [-46.10, -31.17] percentage points by seed. H08's preregistered >=95% structural-validity gate fails in all seeds. H10's improvement gate fails: every interval is entirely below zero. The same data expose an important limitation: with only 12 membership observations, many target languages are ambiguous (candidate count median 3). The MLP still usually fails to fit even those observations; this is a pilot model/representation failure, not evidence that all direct structure predictors fail.

## Cost and scope

Candidate filtering took 0.177 s over 154 test tasks (about 1.15 ms/task) on this host, excluding correctness checking. MLP training took 0.52–0.56 s per seed; batched forward-and-decode took 0.0014–0.0029 s for all 154 test tasks. Training-data generation, independent verification timing, repeated timing distributions, and energy were not measured. Because output quality fails and the inference timing batches every task while the candidate scan loops per task, these numbers do not establish a useful speed advantage. The MLP has 103,701 FP32 parameters (about 0.40 MiB raw weights). No attention, GPU, external model, or API was used.

## Reproduction

From the repository root, use Python 3.12 with `torch==2.6.0+cpu`:

```bash
python experiments/faustus_minimal/dfa_reconstruction/pilot.py build --data /tmp/r109-data.json
python experiments/faustus_minimal/dfa_reconstruction/pilot.py verify --data /tmp/r109-data.json
python experiments/faustus_minimal/dfa_reconstruction/pilot.py run --data /tmp/r109-data.json --out /tmp/r109-metrics.json --epochs 30
python experiments/faustus_minimal/dfa_reconstruction/independent_audit.py /tmp/r109-data.json /tmp/r109-metrics.json
python scripts/analyze_r109_dfa.py /tmp/r109-metrics.json
```

Committed `data.json` and `metrics.json` preserve the exact evaluated observations, targets, and outputs. Statistical intervals and independent-audit result are separately archived. Timing is host-specific and not a confirmatory benchmark.

## Hypothesis disposition

- **H08:** `FAIL_PILOT_GATES` for this fixed 3-state/12-observation MLP; executable structural validity is below 95% for every seed.
- **H10:** `FAIL_PILOT_GATES` for this setup; direct structure prediction is significantly below same-information candidate elimination on the held-out family.
- **H01–H07, H09, H11, H12:** not tested by this pilot. No historical failure cause is inferred.
- **Next experiment:** use an ambiguity-aware output objective or set-to-candidate selection and increase observation count under a separately frozen protocol; preserve structure-family held-out evaluation and a no-generation candidate baseline. First diagnose whether model train performance is recoverable before broadening the grammar.
