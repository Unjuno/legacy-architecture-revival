# SHRUTI bounded bank/switch mechanics r2

**Status: UNCERTAIN / INCOMPLETE_ARCHIVE.** This clean rerun archived all 576 query predictions and a per-seed/k ledger of final banks, ordered ignored activation identities, duplicate identities, and aggregate join/firing counts. It still omits the full successful ground firing sequence required by the registered verifier gate. Do not assign BANK_AUDIT_PASS to r2. It is preserved as an incomplete archive; a further complete-ledger run must use a new directory.

Run was bound to source commit `f268f65c69772fb7fd728274e22c376e172e92cc`, executed by checking out that exact commit detached because the branch HEAD contained later documentation commits. The summary reports 576 rows and reproduces r1's query accuracy curve (k=1 34/144; k=2 56/144; k=4 100/144; k=8 144/144). The outputs are checksum-protected; no efficiency claim follows.
