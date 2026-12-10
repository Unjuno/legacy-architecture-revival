# R80 generation-cap and syntax audit — attempt001

**Status: `POSTHOC_DIAGNOSTIC; CAP_NOT_SUFFICIENT`.** This analysis used the six already-opened HAILFINDER development generations from R80 attempt001. It did not fit a model, access confirmation/test data, or tune the R80 run.

The run generated 1,122 component outputs. The code allows 256 new tokens; recorded sequence lengths include a T5 decoder-start token, so length >=257 is reported as reaching the configured allowance. Since token IDs were not retained, this cannot establish whether EOS was emitted at that boundary.

| Generation length | Count | Standalone ProbLog construction failures | Construction successes |
|---|---:|---:|---:|
| At configured allowance | 215 | 215 | 0 |
| Below allowance | 907 | 784 | 123 |

Failure classes at the allowance: 200 `ParseError`, 12 `UnmatchedCharacter`, 1 `UnexpectedCharacter`, 2 `GroundingError`. Below the allowance: 353 `ParseError`, 333 `UnmatchedCharacter`, 93 `UnknownClause`, 5 `GroundingError`. The ceiling may affect some records but cannot by itself account for the failure: most outputs were below the limit and most of those still failed construction. Conversely, 123 components built individually, while the original joined answer routes all failed; this is consistent with an additional cross-component compatibility/semantic problem but is not a causal diagnosis.

The analysis is posthoc, single-network descriptive evidence. It is not H1/H2/H3, does not explain why the models learned invalid mappings, and cannot establish an intrinsic limit of ProbLog, T5, or classical inference. No thresholds changed; all original failed outputs remain preserved.

Reproduce with the command in [the research note](../../research/R80_GENERATION_CAP_SYNTAX_DIAGNOSTIC_20261210.md). Environment: the existing local verification environment containing ProbLog 2.3.0. Raw per-example text was read from the preserved parent attempt, but this archive stores only aggregate counts.
