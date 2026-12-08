# R57 HDC audit addendum 001: R0 artifact re-verification

Date: 2026-12-08. This addendum records read-only verification of existing R0 HDC digits artifacts; no training or scoring process was run.

## H / T / D / C / U

- **H:** The committed R0 pilot and exact-reproduction archives remain internally consistent and exactly comparable to one another.
- **T:** Re-run the pilot bundle verifier, exact historical-to-run_02 verifier, and all archived SHA256 manifests for R0 run_01/run_02 and the R57 retrospective audit archive.
- **D:** Both R0 verifiers pass; all 21 method/seed rows and 9,450 clean predictions match exactly; all three checksum manifests pass.
- **C:** This checks archived files and verifier behavior only. It does not regenerate predictions, independently reproduce training, estimate performance uncertainty, or validate missing perturbation outputs.
- **U:** No new split or model run was performed. Historical hardware/timing measurements remain as originally recorded; the verifier's printed latency is not a fresh timing result. The task-specific MLP/HDC comparison is unchanged.

Exact command outputs and checks are archived in [`results/hdc_digit_archive_reverification_20261208_r1/`](../results/hdc_digit_archive_reverification_20261208_r1/README.md). This is a reproducibility maintenance update, not new H1/H2/H3 evidence. Overall goal ACTIVE / NOT COMPLETE.
