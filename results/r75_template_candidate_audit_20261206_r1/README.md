# R75 draft template candidate audit — r1

Disposition: **REJECTED BEFORE DATA GENERATION**. The audit is a mechanical screen of 140 project-authored candidate sentence forms; it did not generate corpus rows, labels, graph queries, or model outputs. The candidate registry remains archived as rejected and must not be used by a generator.

The registry has 28 forms per label and 140 unique normalized forms, with no placeholder or exact prior-template errors. That is insufficient for acceptance: six phrases overlap prior R1 cue strings, and 49 recurrent word types occur in only one relation label across the candidate (D: 15, S: 8, C: 20, F: 5, I: 1). These cues could make held-out extraction depend on lexical markers rather than robust construction of the source relations. A formal project review is still needed; this screen does not certify sentence truth conditions.

Prior references are restricted to repository template/cue manifests. The script reports the precise files, counts, outputs, and hashes. No previous generated evaluation corpus was read. The candidate is not a frozen benchmark and no data generation is authorized under it.

Reproduce:

```bash
python scripts/audit_faustus_r75_template_candidate.py
```
