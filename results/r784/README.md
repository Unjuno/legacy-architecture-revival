# R784–787 | A one-bit change makes collision support identifiable

**Result.** For the 15 unordered pairs of five marker shapes, every one of 32768 possible rule supports can be identified by 15 simultaneous five-marker probes with a single threshold bit each. Ordinary any-event probes distinguish only 19071 supports, even if all 126 bags are tried. This is a change to the observation interface, not a learned improvement or a claim about natural language.

## Scope and implementation

See the [R595 source boundary](../r595/README.md) and [evidence matrix](../../research/FAUSTUS_IMPLEMENTATION_EVIDENCE_MATRIX.md). Norvig (1989), DOI 10.1207/s15516709cog1304_4, Tables 2–3 and Fig. 8. We reuse R694 accepted marker facts and experiments/faustus_minimal/collision_program.py. Each probe supplies distinct marker IDs at one concept. Shapes may repeat. For each active unordered shape pair each compatible unordered marker pair contributes one event. The unknown knowledge base is a subset of 15 rules. The inference mechanism is fixed. Labels, full semantic conclusions and KODIAK are outside the identification theorem. Five rules match the number of shape pairs in the repository's Table 3 transcription. Other supports and multiplicities are synthetic.

## R784 and R785 · Why a stronger learner cannot always help

R784 PASS. With exactly five active pairs, the 3003 possible supports give distinct any-event signatures over all five-marker bags. Independent position counts agree with the compiled executor. R785 PASS for a density boundary. At six rules only 4926 of 5005 signatures are distinct classes. Masks 571 and 573 give identical answers on every five-marker bag. Thus no adaptive choice among those questions distinguishes them. Under a uniform prior over all supports, even unlimited any-event probing has exact recovery at most 19071/32768. A decoder choosing one representative per class achieves this bound. The full signature has 126 bits. Two-marker probes can isolate each rule directly if permitted.

[R784 summary](summary.json) · [density census](../r785/summary.json). R784 rows follow lexicographic combinations of five rule IDs. R785 classes files give the first matching mask at the same density for each integer mask. Shape IDs follow sorted PATTERNS, rule IDs are combinations with replacement of two IDs in lexicographic order. Bags use that same convention.

## R786 · Optimal threshold and proof

[Counts](../r786/counts.jsonl) are indexed by 15-bit support mask, columns by [probe design](../r786/summary.json). Let e(a,b) be 0 or 1 for presence of the rule. For diagonal a, query five copies of a. The count is 10 e(a,a). For distinct a and b use two copies of a and three of b. Count marker pairs to obtain

    count = e(a,a) + 3 e(b,b) + 6 e(a,b).

An absent cross rule gives at most four events. A present cross rule gives at least six. Thresholding at either five or six (inclusive) therefore reads exactly one support bit. R786 PASS by complete executor replay. Fewer than 15 binary answers cannot encode 32768 alternatives, even adaptively. This is an unrestricted-support worst-case statement, not a minimum for five-rule tables.

These are the only injective integer thresholds in 1–10. Removing a single cross rule from the full support loses at most six out of ten events, so thresholds up to four cannot detect its removal. A lone cross rule produces at most six events and thus looks empty at thresholds seven or higher. For capped counts the smallest sufficient cap is five by the same argument. The sensor must see enough events to compute its bit. A learner receiving only any-event answers cannot emulate it.

## R787 · Transfer to stock graph proposals

The stock executor emits two labels for one pair. The safe bit counts distinct unordered marker-ID pairs at the calibration concept. The teacher emits only the bit to the decoder. In this simulation the sensor computes it from full proposals. The bits activate a compiled single-label program. Hold propagation fixed on 12 seeds × 2 graph generators × 16 update batches. Compare projected sets of concept, unordered marker IDs and unordered shape names. There were 91009 projected target events across batches.

Method | Exact batches / 384 | Extra events | Missing
---|---:|---:|---:
Any event on the same 15 bags, read directly as rule bits |60|88402|0
Threshold five on raw rows |384|0|0
Threshold five on distinct marker pairs |384|0|0
Isolated two-marker tests |384|0|0
R595 full labeled demonstration |384|0|0

R787 PASS on stock. The any-event row is a deliberately naive decoder, not the full 126-bag R784 control. Only the labeled demonstration was also required to match ordered labeled proposals. On 5005 interventions giving an active diagonal two labels, raw thresholding misidentified 4440 supports and deduplication recovered all. This counts interventions, not distinct knowledge bases. The variation by shape ID reflects which side of the 2+3 probe the duplicated diagonal occupies. No independent semantic ground truth was obtained. Do not compare speed across sensors on these results.

[Graphs](../r787/graphs.jsonl) store extra, missing and exact indicators. [Multiplicity rows](../r787/multiplicity.jsonl) store duplicated shape ID, true mask, raw mask and distinct mask. The [checker](../../scripts/check_r787.py) verifies threshold equations on all supports, counterexamples, interventions and graph totals. Finite censuses need no sampling intervals. Graph results are descriptive on the sampled fixtures only.

## Reproduction

Protocols research/R784.md through R787.md. CPython 3.12.14, NumPy 2.3.5, scikit-learn 1.8.0 and SciPy 1.17.0 via existing imports. CPU integer arithmetic. No timing claim. R787 uses seeds 78701–78712 with R692 copies and dense generators. R785 checks against the archived R784 counts.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
mkdir "$D"/r{784..787}
for n in 784 785 786 787; do python scripts/r$n.py "$D/r$n"; done
python scripts/check_r787.py "$D"
```

Next compare equal-bit error tolerance and full sensor costs against the isolated-pair control. If full labels are available, keep R595 acquisition rather than discarding labels.
