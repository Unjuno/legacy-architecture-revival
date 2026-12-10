# NatLog provider interface attempt001 — runner reporting failure

**Status: `FAIL_RUNNER_REPORTING`; no corpus, labels, WordNet queries or model fit.** The first module-mode synthetic execution reached fixture aggregation but raised `KeyError: 'answer'` when the intentionally unsupported alignment result had only a `status` field. The output formatter assumed every arm returned an answer. No JSON report was emitted, so this is preserved as a runner failure, not a semantic/mechanics decision.

A preceding direct-file invocation also failed before running fixtures because Python did not have the repository root on `sys.path`; subsequent commands used `PYTHONPATH=/workspace/legacy-architecture-revival` and module mode. The next attempt corrected both invocation and output handling. No registered data were accessed.
