# R107 exhaustive tiny-graph oracle parity

Status: **`PASS_EXHAUSTIVE_TINY_GRAPH_PARITY`; no generated task data used.** The run compared the independent closure-based auditor against the regex-position oracle at commit `b043f5fe7093f14b24a508eaeb1477a90b1e60b0`. SHA-256 values of both implementations and the runner are recorded in `parity.json`.

## H / T / D / C / U

- **H:** For every tiny graph in the enumerated families, the auditor's accepted `(marker,node,property)` halves and the Table-3 six-bit candidate vectors match the separate regex-position implementation.
- **T:** Exhaustively enumerate all fact subsets up to the stated limits over the complete non-self directed relation universe. Test one or two marker origins, one or two designated targets, and every candidate class vector. The runner uses no random numbers, split IDs, generator calls, saved prototype graph, or model.
- **D:** All 128,981 graph-role enumeration cases matched; 191,250 candidate vectors were compared. There were zero accepted-half or candidate-vector mismatches. Status is a mechanics/parity PASS only.
- **C:** Both programs encode the same source-derived Table-2/Table-3 specification, so shared transcription mistakes remain possible. The limited graph sizes do not cover all long paths, high-degree graphs, generator provenance, split duplicates, or realistic resource costs.
- **U:** Agreement on a bounded exhaustive domain raises confidence in implementation parity but does not establish semantic validity, full FAUSTUS behavior, task representativeness, H1/H2/H3, or historical failure causes.

## Enumerated domains

| Family | Node count | Fact subsets | Role setup | Cases |
|---|---:|---:|---|---:|
| Four-node graphs | 4 | 0–3 of 72 possible facts | origins 0,1; targets 2,3 | 62,269 |
| Three-node graphs | 3 | 0–4 of 36 possible facts | origins 0,1; target 2 | 66,712 |

The fact universe includes six relation labels, all ordered non-self endpoints, and therefore covers directed cycles, branching, disconnected edges, multiple relation labels on an ordered pair, and relation-specific inverse traversal channels when projected into the traversal graph. The 27 all-property D* path-length fixtures remain a separate previously archived check; these tiny-graph cases do not replace them.

## Reproduction

From repository root:

```bash
python scripts/check_r107_small_graph_oracle_parity.py
```

The exact machine-readable output is `parity.json`. Its runner hash and the hashes of `auditor.py` and `contracts.py` bind the result to the implementation. The runtime commit is also recorded. Later documentation-only commits do not change those source hashes.

Overall objective remains **ACTIVE / NOT COMPLETE**. R107 remains not preregistered, and registered generation remains disabled pending independent source/code review and a clean protocol freeze.
