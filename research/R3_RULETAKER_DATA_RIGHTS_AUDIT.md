# R3 RuleTaker release and mirror audit

Status: **source and metadata audit only; no train/dev/test examples retrieved or evaluated** (2026-12-04). The only bytes read from the official data ZIP were the central-directory metadata and its top-level README; the README contains an illustrative record, but no split JSONL was accessed.

## Sources pinned and inspected

1. Official [`allenai/ruletaker`](https://github.com/allenai/ruletaker) at commit [`abaacec9364992eff5ec4555b837e20fee2f2ff0`](https://github.com/allenai/ruletaker/tree/abaacec9364992eff5ec4555b837e20fee2f2ff0).
   - `LICENSE` identifies Copyright 2020 Allen Institute for AI and Apache License 2.0.
   - `README.md` describes the repository as generation/inference tools, says the original RuleTaker generator and inference engine were in Lisp and this is a re-engineered Python version, and links the separate data release ZIP. The README's License section is phrased for “this file” / software; it does not explicitly name or license the separate ZIP payload.
2. Official data ZIP linked by that README: [`rule-reasoning-dataset-V2020.2.5.zip`](https://aristo-data-public.s3-us-west-2.amazonaws.com/ruletaker/rule-reasoning-dataset-V2020.2.5.zip).
   - Read-only HEAD: 154,789,986 bytes, Last-Modified `Sat, 19 Dec 2020 00:33:27 GMT`, multipart ETag `4312c341283ca8176f8f685822710c05-19`.
   - A byte-range read of the final 1 MiB exposed only the ZIP central directory (211 entries). No filename resembling `LICENSE`, `COPYING` or `NOTICE` appears. The ZIP contains a top-level README; that README describes `original` and `problog` data, `depth-0/1/2/3/5`, `depth-3ext`, `depth-3ext-NatLang`, and train/dev/test files, but has no license heading or rights statement. Its metadata section says original `meta-*.jsonl` files include natural-language-to-logical-form mappings. No split files were fetched.
3. Hugging Face [`tasksource/ruletaker`](https://huggingface.co/datasets/tasksource/ruletaker) at revision [`a3e0880baeb6ec3d478f4c4d85afe04b21b6cf7f`](https://huggingface.co/datasets/tasksource/ruletaker/tree/a3e0880baeb6ec3d478f4c4d85afe04b21b6cf7f).
   - Its dataset card explicitly declares `apache-2.0`, describes 480,152 train, 75,872 dev, and 151,911 test rows, with `context`, `question`, `label`, and `config` fields, and cites the official RuleTaker repository/paper.
   - The mirror contains Parquet files at this pinned revision, but its card does not explain who granted the license or whether the declaration applies to the separate upstream ZIP. The card's license field is useful positive metadata; the official archive README has no corresponding notice. The repository is a third-party mirror, not the AI2 source repository.

## Rights conclusion

There is a source/rights gap: official code is Apache-2.0; the separately linked official data ZIP has no license file or license statement in its own README; the third-party mirror marks the dataset Apache-2.0 without explaining that grant. We cannot infer the ZIP's redistribution terms solely from the code license or an unexplained mirror field. Therefore **do not download, redistribute, or publish RuleTaker split text, logical forms, per-example predictions, or derived corpus rows in the project yet**. An explicit grant attached to the data release or confirmation from its rights holder would resolve this. No messages have been sent.

The dataset remains scientifically promising: the original paper explicitly targets reasoning over generated natural-language rule theories; the archive README documents proof depths and a crowdsourced `NatLang` condition; and the original metadata appears to align language with symbolic structures. However, the official paper describes the benchmark and experiments rather than establishing why an earlier classical system failed. Any future positive H1/H2 result would be modern task-specific evidence, not historical causation.

## Next steps

- Keep RuleTaker as the leading **conditional H1/H2 candidate**, with `depth-3ext-NatLang` the most relevant condition if rights are resolved.
- Until then, prioritize a redistribution-cleared source or project-authored challenge. The bAbI Task 19 candidate is now separately supported by a recovered original v1.2 archive with an embedded CC BY 3.0 data license; see [the updated bAbI audit](R3_BABI_TASK_AUDIT.md).
- Do not open or tune on RuleTaker test examples. If the data grant is verified, register exact source file hashes, split/storybase separation, teacher revision/prompt, deterministic parser coverage, student training, and complete path measurements before retrieving any evaluation split.
