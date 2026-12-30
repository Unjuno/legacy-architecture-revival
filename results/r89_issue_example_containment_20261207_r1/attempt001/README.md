# R89 issue-example containment attempt 001

Status: **INCOMPLETE_PARSER; zero-example output is invalid and is superseded by the corrected parent result.** The initial runner looked only for fenced Markdown code blocks. The GitHub issue API body uses un-fenced plain Markdown, so it falsely reported zero parsed examples and zero matches while leaving `unparsed_nonempty_code_block_count` at zero. That output is preserved in `issue_overlap_initial.json` and must not be interpreted as no overlap.

A source-structure count then found 17 explicit `# text =` examples and 213 tabular token rows in the issue body. The parser was revised to handle plain Markdown, explicit text lines, and headerless CoNLL rows. The corrected result is in the parent [containment report](../README.md); it identifies 18 exact normalized matches, including 17 rows in the 371-row rights-verified subset. No model or split was created.
