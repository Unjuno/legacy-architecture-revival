# R102 attempt 002 interruption reconciliation

**Current resolved status (2026-12-08): `DEV_SCREEN_FAIL / NOT_RUN_CONFIRMATION`.** The development screen later completed via the separately versioned continuation/replay process described below. The initial state snapshot and its proposed next action remain historical evidence and must not be read as the current run status.

**State: `INTERRUPTED_INCOMPLETE`; development screen incomplete; confirmation not run.** This is an operationally interrupted run, not a preregistered `DEV_SCREEN_FAIL`, H3 result, or overall research conclusion.

## Reconciled evidence

- The run began at 2026-12-08 00:11:53 UTC with the frozen source revision 002, on the CPU environment described in `run_environment.json`.
- The pre-label audit passed all 240 new fit/development/confirmation graph inputs. The independent regex-position BFS audit passed all 240 complete M0 targets and all fit-only prefix targets through step 15 with zero mismatches. The training file-open guard was installed and progress records `confirmation_files_read: false`.
- Four model rows are durably recorded in `models/model_results.jsonl`: E/P seeds 104001 and 104003. They include development selection metrics, per-depth route timings, checkpoint hashes and model histories.
- E seed 104007 has a 30-epoch history and a final checkpoint. Its completed fitting is visible in `models/endpoint/e_seed_104007_epochs.jsonl` and `models/endpoint/e_seed_104007.pt`, but there is no result row for it in `model_results.jsonl`. Its postfit threshold selection and route-timing pass therefore cannot be asserted complete from the preserved record.
- P seed 104007 and both modes for seeds 104009 and 104011 have no completed model rows. `models/progress.json` is the last atomic progress snapshot from after P seed 104003 (4/10); it is retained unchanged. `models/run_observation.json` is the initial process observation, not a terminal status record.
- No `development_screen.json`, `selected_config.json`, confirmation output directory, or confirmation score exists. The confirmation runner was not eligible under the registered gate and was not run.

The trainer process was absent after the workspace transport returned. The original live process session could not be recovered, and its terminal exit status/exception output is unavailable. The exact cause and the point at which it exited are therefore **unknown**; attributing the interruption to a particular model, tool timeout, or code defect would be speculation. The saved checkpoint/log mismatch is preserved as-is rather than represented as a fully recorded model result.

## What the available numbers do and do not say

The four recorded development rows have P macro-cell micro-F1 around 0.565–0.579 and exact-set accuracy 0–0.001875 across the two candidate depths; E rows have micro-F1 around 0.497–0.564 and zero exact-set accuracy in these rows. These are partial per-seed development results, not the registered five-seed screen. They do not establish `DEV_SCREEN_FAIL`, H3, H_aux, an essential architecture limit, or a historical failure cause. No confirmation labels were scored and no end-to-end efficiency result was produced.

## Next action

Before any continuation, use a separately versioned recovery/continuation driver that verifies freeze 002 and the data audits, recognizes and never retrains the five already trained models, records E seed 104007 as postfit-incomplete unless its development pass is independently replayed, and counts elapsed wall time against the original amended 22,000-second cap. It must append durable progress after every model and preserve this reconciliation. If that cap cannot accommodate a valid five-seed screen, leave this attempt `INTERRUPTED_INCOMPLETE / NOT_RUN_CONFIRMATION`; do not infer or manufacture missing measurements. Any changed compute plan or sample count requires a new pre-evaluation amendment and a distinct attempt archive.

## Addendum — recovery and final adjudication (2026-12-08)

The continuation driver was implemented outside the frozen source set. It verified the frozen revision and audits, recovered development-only postfit metrics from saved checkpoints where available, replayed E104011 in a separate directory after its partial 23-epoch run, and fit only the remaining missing models. The partial files were preserved. A continuation assertion initially failed because it compared E104011's partial best-so-far epoch 20 with the later completed replay's best epoch 25; the checker was corrected to compare the partial state against its own epoch history and the replay prefix. This recovery-script defect did not alter frozen training code or checkpoint data.

The final `model_results.jsonl` contains exactly ten unique E/P × seed rows, all canonical checkpoint hashes match, all three audits remain PASS, and an independent recomputation matches the saved development screen exactly. P fails the frozen dev gate at both depths (K=8 micro-F1/exact-set 0.547319/0; K=16 0.566730/0.000750). Confirmation remains unopened and not run. The exact current result and limitations are in [`DEVELOPMENT_SCREEN_REPORT.md`](DEVELOPMENT_SCREEN_REPORT.md).

The original `training_seconds` values for E seeds 104007 and 104011 were not durably recorded. They remain null. The other eight recorded durations sum to 8,009.723019 s; finalization occurred 12,013.63 s after registered start, including interruptions and recovery, below the 22,000 s cap. Neither quantity is represented as pure training time. These operational interruptions do not change the preregistered failed-gate decision, and the exact original process exit cause remains unknown.
