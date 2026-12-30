# Attempt 001 — rejected member path

The frozen audit runner attempted `tasks_1-20_v1-2/en-valid/qa3_three-supporting-facts_train.txt`; the archive did not contain this member, so `tarfile.getmember` stopped before any dataset payload was read or extracted. A tar member-name-only listing showed that the English-valid subset uses `tasks_1-20_v1-2/en-valid/qa3_train.txt`. The protocol and runner were corrected based on that metadata and committed before reading the train payload. This is a source-path correction, not an evaluation-gate change.
