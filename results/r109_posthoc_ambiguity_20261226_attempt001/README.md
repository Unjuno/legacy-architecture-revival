# R109 post-hoc observation ambiguity diagnostic — attempt001

Status: **EXPLORATORY_POSTHOC_DIAGNOSTIC; R109 registered decision unchanged**. The R109 test set had already been opened and its registered results inspected before this diagnostic was specified. Do not treat this as confirmation or a new held-out evaluation.

## Question and decision

This separates two possible contributors to the direct MLP failure: insufficient information in 12 membership observations, and a predictor that does not fit even those observations. The diagnostic independently enumerates the fixed 1,028-structure grammar and checks the frozen MLP rows. It does not fit or modify a model. The registered result remains: H08/H10 fail the bounded R109 pilot gates.

## Results

All 154/154 gold targets appear in the candidate set at every observation count. With 12 observations, the candidate count has median 3, mean 6.99, range 1–36; only 30/154 tasks are uniquely identifiable within this finite grammar. The first lexicographic candidate is equivalent to the target on 59/154 tasks, matching the saved exhaustive baseline.

Among those 30 uniquely identifiable tasks, the MLP fails to fit the observed labels on all 30 tasks for each of seeds 11, 22 and 33. On the remaining 124 ambiguous tasks, it also fails to fit the observations on 118, 121 and 121 tasks respectively. The saved MLP observation-fit totals remain 6/154, 3/154 and 3/154. This shows that ambiguity exists, but ambiguity alone cannot explain the direct model's failure: even tasks uniquely determined by the 12 observations were not recovered by the trained predictor. The diagnostic does not identify whether this comes from training, representation, output parameterization, or optimization.

The descriptive candidate-count curves at k={0,1,2,4,8,12}, all task-level rows, and seed cross-tabs are in `diagnostic.json`. The nested prefixes use the immutable observation order in each saved task. This is not an adaptive query strategy and no new oracle queries were executed.

## H/T/D/C/U

- **H:** The bounded failure contains both a grammar-level ambiguity component and a predictor inconsistency component; the two can be measured separately in the opened split.
- **T:** Enumerate all canonical minimal three-state DFAs and filter against the first k saved observations for k=0,1,2,4,8,12. Cross-tab k=12 identifiability against saved MLP fit/equivalence outcomes for the three fixed seeds.
- **D:** Implementation validity requires candidate coverage 154/154 and candidate catalog size 1,028; both pass. Report counts descriptively; no PASS/FAIL hypothesis decision or interval is assigned.
- **C:** Test reuse/post-hoc analysis; finite grammar and canonical representation; observation order; model-family prior; training/optimization inadequacy.
- **U:** Census only of an already-opened 154-structure synthetic test split. No CI or population claim.

Runtime was 0.890 s on the current CPU process (Python 3.12.14; thread controls not set). No energy or peak memory measured. No pretrained model, external API, GPU, or model refit was used.

## Reproduction

```bash
python experiments/faustus_minimal/dfa_reconstruction/ambiguity_diagnostic.py \
  results/r109_dfa_direct_structure_20261226_attempt001/data.json \
  results/r109_dfa_direct_structure_20261226_attempt001/metrics.json \
  --out results/r109_posthoc_ambiguity_20261226_attempt001/diagnostic.json
```

The script uses its own grammar enumeration and DFA execution/equivalence routines; it does not import the R109 model runner. Files under this attempt are append-only and checksummed.
