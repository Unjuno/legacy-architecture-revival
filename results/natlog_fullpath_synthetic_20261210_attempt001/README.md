# NatLog synthetic full-path preflight — attempt001

**Status: `FAIL_RUNNER_ERROR_NO_CASE_RESULT`; semantic route test `NOT_RUN`.** The predeclared route runner loaded the parser and began the first synthetic example but terminated with `KeyError: 'relation'` while comparing the registered expected key `relation` to an observed record that named it `composed_relation`. No structured case output was emitted. This is a project runner bug, not an inference result; the predeclared pass/fail gate could not be adjudicated.

## H / T / D / C / U

- **H:** The fixed route should return YES for the upward `Some dog barks` → `Some animal barks` pair and NO for the downward `Every dog barks` → `Every animal barks` pair, when supplied the registered synthetic extension sets.
- **T:** The preregistered runner in `research/NATLOG_FULL_PATH_SYNTHETIC_PREFLIGHT_20261210.md` executed the parser, scope and alignment path for the first case, then failed in result-field comparison.
- **D:** `FAIL` for the implementation attempt; no semantic case result was produced, so the H hypothesis remains untested. The error is reproducible from the archived runner and log.
- **C:** The failure is a report-key mismatch (`relation` vs `composed_relation`), not evidence about the parser, polarity rules, lexical mapping or answer decoder. An error in test orchestration could conceal downstream issues.
- **U:** No full result, no stage output, and no inference claim. The captured process wall time includes model startup and failure only; it is not a route timing.

## Failure and environment record

`stderr.txt` preserves the traceback; `stdout.txt` is empty. The process exited 1 after 1.3082 seconds wall with 141,340 KiB peak RSS. The run used the same exact MIT parser wheel, spaCy 3.8.0 isolated environment, synthetic case definitions and local audited composition table as predeclared. No corpus, WordNet database, or paid resource was accessed.

The error points to a narrow implementation repair: compare expected `relation` to the final `composed_relation` field. Preserve this attempt unchanged. Attempt002, if run, will keep the same two inputs, feature sets, expectations, scope, and threshold; only this serializer/comparator mapping changes. Overall research remains **ACTIVE / NOT COMPLETE**.
