# R63 H1 run 003 — interrupted before scoring

- Status: `NOT_RUN`; no predictions, fitted heads, or metrics were produced.
- Used the frozen train/dev data and MiniLM model with offline batch size 128.
- Interrupted during ONNX embedding after approximately 3 minutes. No model/data error or OOM was observed. Partial output is retained.
- A subsequent audit found extensive exact duplicate normalized sentences (32 unique train strings / 96,000 rows; 16 unique dev strings / 38,400 rows). Addendum 005 preregisters exact-text embedding memoization for run 004, preserving repeated rows in fitting/evaluation. No run-003 embedding will be reused.
