# R505 · Invalid parity before timing

**UNCERTAIN.** [Plan](../../research/R505.md) c6c90f31. Initial
runner f043dad7 aborted on [assertion](raw.txt) before timing.
[Diagnostic](diagnostic.txt) fields are zero-based graph, arm,
native and Python choices, native and expected wins. For graph 14
and fit 50401, identical features at indices 10 and 12 received
slightly different NumPy scores. Native code chose 10 instead of
12. Both earned 60/64. No timing accepted. See [R506](../r506/README.md)
for preregistered tie stabilization. Reproduce the original comparison
with the R506 commands omitting the stable argument, using another
fresh directory. The discrepancy may depend on numerical libraries.
