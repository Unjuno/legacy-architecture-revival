# R67 execution amendment 005 — outcome replay config schema

Date: 2026-12-06. The first confirmation bootstrap was generated for program 6673. The independent outcome replay aborted before replaying predictions because it expected `cfg.teacher.seeds`; R67's frozen global config defines `teacher_seeds` at top level. No confirmation outcome audit was completed; the bootstrap is retained and will be reproduced identically after the auditor-only correction.

Update the replay auditor to read top-level `teacher_seeds`, global `runtime` timing settings, and the registered teacher width from the immutable program-specific teacher config. This only aligns the independent checker to the already frozen split configs and does not alter prediction generation, outcomes, bootstrap draws, or gates. Commit this amendment and failure record before rerunning audits.
