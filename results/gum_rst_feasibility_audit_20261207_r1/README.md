# R93 GUM feasibility gate audit r1

Date: 2026-12-07. **Metadata-only gate complete; candidate parked; no corpus text or annotation payload accessed.**

## Decision

`PARKED_INSUFFICIENT_LICENSED_SAMPLE_AND_NO_SOUND_INFERENCE_QUERY`.

The official GUM V12.2.0 `splits.md` at pinned commit `1d999e5a0327ecb83015007774f6a9be23ecbc41` lists 301 unique document IDs: 211 train, 32 dev, 32 test and 26 test2, with no document ID appearing in multiple splits. The official `LICENSE.md` states that Academic source texts come from sources each carrying CC BY 4.0; other genres have distinct or mixed terms. Restricting to the declared Academic group leaves 14 train, 2 dev, 2 test and 0 test2 documents. The 2-document dev/test partitions cannot support the registered project's independent multi-seed and uncertainty requirements. Using other genres needs source-specific rights checks that cannot be completed from the non-text split list alone.

RST/eRST edges are rhetorical/discourse annotations, not by themselves logical entailment edges or sound proof links. This candidate currently lacks a justified FAUSTUS-style query semantics and independent answer oracle. It is parked before payload access.

## Exact Academic document IDs

- Train (14): `GUM_academic_art`, `GUM_academic_census`, `GUM_academic_economics`, `GUM_academic_enjambment`, `GUM_academic_epistemic`, `GUM_academic_games`, `GUM_academic_huh`, `GUM_academic_implicature`, `GUM_academic_lighting`, `GUM_academic_mutation`, `GUM_academic_replication`, `GUM_academic_salinity`, `GUM_academic_theropod`, `GUM_academic_thrones`.
- Dev (2): `GUM_academic_exposure`, `GUM_academic_librarians`.
- Test (2): `GUM_academic_discrimination`, `GUM_academic_eegimaa`.
- Test2: none.

These are split-file identifiers only. No content-bearing file was fetched. The aggregate counts do not prove source-level independence or quality.

## Reproduction

```bash
base=https://raw.githubusercontent.com/amir-zeldes/gum/1d999e5a0327ecb83015007774f6a9be23ecbc41
curl -fsSL "$base/splits.md" -o /tmp/gum_splits_r93.md
curl -fsSL "$base/LICENSE.md" -o /tmp/gum_license_r93.md
sha256sum /tmp/gum_splits_r93.md /tmp/gum_license_r93.md
```

Observed source hashes: `splits.md` `7a1b51ab332ae84d9693824ef067ec1dbfad4275111608231eb5e409437ea6d7`; `LICENSE.md` `54ce03d1784ed081d6e829d811d41d3f25e35041df1afec14417590b18a70257`.

## Scope

No text/annotation payload, source document, model, or result was opened or generated. H1/H2/H3 and historical-cause claims remain `NOT_RUN`. The detailed H/T/D/C/U reasoning is in [`research/R93_GUM_FEASIBILITY_AMENDMENT_001.md`](../../research/R93_GUM_FEASIBILITY_AMENDMENT_001.md). Overall research objective remains ACTIVE.
