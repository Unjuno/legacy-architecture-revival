# R327 · Aborted before first result

The initial implementation incorrectly required a sixth state on
the last edge. Prefix encoding raised IndexError at offset 561.
No task rows were emitted. Retain the initial training sample.
Restore the R181 five-state cap and repeat unchanged seeds and
thresholds in [retry](../r327_retry/README.md).
