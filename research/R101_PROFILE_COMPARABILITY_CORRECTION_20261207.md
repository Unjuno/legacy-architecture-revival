# R101 pilot 002 pre-data profile count correction

Date: 2026-12-07. This erratum preserves prior files and corrects how their profile counts are summarized.

## Correction

The attempt 017 README said “five preserved full-path projections” spanning 9,149.84–12,211.18 seconds. That count included attempt 014's 10,399.84-second profile. Attempt 014 predates Amendment 011 and its probe-order implementation was found to differ in 159/192 in-memory probes; it is not part of the Amendment 011-era profile set. Do not pool it with later sequential-PCG64 runs.

There are **four** Amendment 011-era full-path projections: attempt 015 run 01 (9,638.76 s), attempt 015 run 02 (11,213.92 s), attempt 016 (12,211.18 s), and attempt 017 (9,149.84 s). Attempts 015 used a dirty worktree; attempts 016–017 used clean heads. Their relevant recorded mechanics/model/smoke source hashes match, but the run conditions still differ. The observed range is 9,149.84–12,211.18 s, 33.5% relative to the minimum. This remains exploratory feasibility information, not a controlled variance estimate or robust timing guarantee.

The original attempt 017 README and checksum manifest remain unmodified. This erratum supersedes only its “five profiles” count; all attempt 017 measurements and source metadata remain unchanged. Attempt 014 remains preserved as its own earlier pre-data audit.

## Follow-up plan

A clean-head sequential repeatability screen is preregistered in [profile repeatability plan 001](R101_PILOT002_PROFILE_REPEATABILITY_PLAN_001.md). It uses five consecutive runs, records each raw output, and predefines the budget/stability decision. It opens no task data and cannot authorize task generation.
