# R747–752 | Cost of identifying a marker rule

The R743 executor fires when a hidden unordered triple (repetitions allowed) is contained in a five-marker bag. Both use the same five labels. There are 35 rules and 126 legal probes. Each answer is one bit. We vary the acquisition policy only. The resulting rule ID goes straight to r743.compile_triple. No model is called by the replay program. This synthetic census bounds every possible proposal model using only this interface. It does not evaluate historical FAUSTUS, model inference speed, or H1–H3.

## Exact results

* [R747](../r747/report.json) FAIL. Neither the inherited batch nor any other four probes allow complete recovery with four more adaptive probes. The bitmask solver tries every distinct nonconstant binary partition of the surviving rules and requires both children to succeed. A depth d subtree cannot accommodate more than 2^d rules.
* [R748](../r748/report.json) PASS. **Nine is the exact worst-case minimum even with immediate feedback.** Follow four negative answers. Order does not affect the survivors. Replacing duplicates with unused probes can only shrink this set. Under the R746 label permutation enumeration, 89,937 representatives cover 10,009,125 distinct four-probe sets. Every such path retains 12–31 rules, so a correct policy cannot terminate earlier along it. Independent set recursion using triples drawn from bag positions found zero such residuals separable in four further probes. A tree for a superset would also work on a subset. Conversely the archived first batch [1,25,32,40] and adaptive continuation identify every rule. Counts at depths 5 through 9 are 3,6,10,8,8.
* [R749](../r749/report.json) FAIL. Nine simultaneous probes require at least 59 total positive answers across rules (at most one zero code, nine singleton codes, 25 others of weight at least two). At least four probes must detect pure triples to distinguish five pure rules, and each can detect at most one. For 4 through 9 such probes the respective incidence ceilings from the largest distinct probe counts are 54,51,48,45,42,36. Duplicate probes cannot help. Exhaustive search also rejects 4+5 across all first batches.
* [R750](../r750/report.json) FAIL. Even 4+4+1 fails across all prefixes. A last probe can separate any pair, so the preceding batch need only reduce each cell to at most two rules.
* [R751](../r751/report.json) FAIL for three rounds with the **fixed R748 prefix**. Among all 16 ordered compositions of five, only suffixes 212, 1112, 2111 and 11111 succeed. Their respective total query counts across 35 keys are 269,265,262,257. Thus 4+2+1+2 trades 12 extra questions across the census for two fewer worst-case rounds. Other prefixes and round layouts remain open. No expected-cost optimum claimed.

Search detail. R749–751 prune a cell of size n when d remaining batch bits and t possible survivors per code cannot hold it (n > t·2^d). Each cell needs at least max(0,n−t) + max(0,n−t(d+1)) ones across the remaining bits by counting codes of weight zero and at most one. Sum across cells and reject if even the d largest available column counts cannot supply this. Flipping an entire column preserves distinguishability. R751 counts the smaller side over the parent and uses binary capacity for later rounds. Initial slow enumeration attempts were interrupted and replaced with pruned exact search. Shared orbit enumeration is a common dependency.

## One adversarial error

[R752](../r752/report.json) PASS for the lower bound. After four truthful negative answers at least 12 rules can still incur one flip. Six remaining probes yield 64 transcripts. Each rule requires seven distinct transcripts (truth or the first difference at any of six positions, padding after termination). Since 84 exceeds 64, even ten adaptive probes fail. **11–27** is a bracket, not an exact minimum. Three votes per probe suffice with at most one bad answer overall. This triples query cost and assumes repeatable probes.

Suffix | Correct | Wrong | Missing branch
---|---:|---:|---:
212 |46|202|67
1112|50|204|61
2111|53|205|57
11111|58|206|51

Each row covers 35 rules times nine flip slots. All correct single-vote outcomes come from a flip after early stopping, since a different branch cannot return the same rule in these trees. Triplicated policies each recovered 945/945 padded cases. Flip −1 denotes clean replay, null denotes abstention. No sampling intervals apply. Persistent label errors are outside the model. Next test a policy tracking zero-error and one-error survivors separately to reduce the repetition budget.

## Reproduction

Protocols in research/R747.md through R752.md. Python 3.12.14 with inherited NumPy 2.3.5 and scikit-learn 1.8.0 imports, GCC C++17, single CPU execution, uncontrolled frequency. Integer counts, no random training, timing or power claim. From repository root with archived R748 present (prefix input), use a fresh directory.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
for n in 747 748 749 750 751; do mkdir "$D/r$n"; done
g++ -std=c++17 -O3 -march=native scripts/r749_fast.cpp -o "$D/sep5"
g++ -std=c++17 -O3 -march=native -DLAST_BIT scripts/r749_fast.cpp -o "$D/sep4"
python scripts/r747.py "$D/r747"
python scripts/r748.py "$D/r748"
python scripts/r749.py "$D/r749" "$D/sep5"
python scripts/r750.py "$D/r750" "$D/sep4"
python scripts/r751.py "$D/r751"
python scripts/check_r749.py "$D"
python scripts/r752.py "$D" "$D/errors.json"
cmp "$D/errors.json" results/r752/report.json
```

For standard-library-only witness replay use python scripts/r752.py results /tmp/new-replay.json with a fresh output path. IDs are zero-based lexicographic combinations with replacement. Each R751 node stores a batch of probe IDs and children indexed by answer strings, or an integer rule leaf.
