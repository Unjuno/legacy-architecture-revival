# Static preflight attempt 001 correction

The initial arithmetic report counted 20,000 graph encodings total for marker plus three GNN seeds, but omitted the four separate Q settings. It therefore represented one Q setting (or a shared setup across Q), not four independent full-route timing settings. Under independent graph-to-answer calls for Q={1,16,64,256}, the corrected count is 80,000 total, or 20,000 per Q setting. If graph setup is shared once across all four Q sizes, the total remains 20,000; the preregistered timing design must choose and name one boundary.

No graph, model, or benchmark ran in either calculation. The corrected value is in `static_estimate.json`. The preflight script now refuses to overwrite existing output files so future attempts remain append-only.
