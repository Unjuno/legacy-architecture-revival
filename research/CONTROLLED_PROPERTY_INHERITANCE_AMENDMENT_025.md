# Controlled property-inheritance Amendment 025: source-audit report packaging

Registered 2026-12-08 before world generation or model outcomes. This amendment fixes a pre-data integration defect in Amendment 024; it changes no data, model, route, estimand, threshold, or confirmation rule.

## H / T / D / C / U

- **H:** A commit-bound independent source-audit report can be verified against the exact clean source HEAD and preserved in the resulting run bundle without requiring a self-referential Git commit.
- **T:** Accept the report as a regular local file independent of the source tree. Validate its PASS status, exact HEAD, complete path/hash inventory, development recommendation and retained confirmation gate before reading task worlds. Copy its bytes to `source_audit.json` in the new run directory, revalidate that copy against the same HEAD, and bind the copy into the schema-v2 manifest.
- **D:** The source audit can truthfully name the exact code commit while remaining outside that commit; the exact copied report is hash-bound as a run artifact. Mechanics may validate the file-copy and hash contract with synthetic metadata only. No registered world or model route is opened for this check.
- **C:** This removes the repository self-reference, but it does not authenticate reviewer identity or establish independence; those remain obligations of the review process. A same-author or fabricated PASS report remains invalid evidence.
- **U:** The production orchestrator remains unrun. The final report must be produced by an independent reviewer after the target source commit exists. No task outcome or efficiency claim follows.

## Correction

The initial Amendment 024 runner required the audit report itself to reside inside the repository while also requiring a clean tree and `report.commit == HEAD`. Committing a report with that exact HEAD would change the commit hash it names; leaving it untracked would make the tree dirty. The condition was unsatisfiable. The runner now accepts the report as an external local file, verifies it before any world access, copies it into the newly created run directory, and revalidates the preserved copy before proceeding. The run manifest points to the copied artifact. External report location does not authorize network or paid-service use.

The next registered-data gate remains the exact-commit second-person review plus the already specified complete-run resource gate. Overall objective ACTIVE / NOT COMPLETE.
