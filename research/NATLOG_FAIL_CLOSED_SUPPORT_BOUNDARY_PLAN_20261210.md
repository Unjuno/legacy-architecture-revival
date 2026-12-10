# NatLog fail-closed support-boundary probe plan (2026-12-10)

Status before execution: **PREREGISTERED DATA-FREE MECHANICS PROBE; NO CORPUS OR LEARNED LEXICON**. This follows the synthetic full-path attempt002 and the static coverage audit. It is a narrow contract diagnostic, not a language benchmark.

## H / T / D / C / U

- **H:** The current parser→scope→alignment→lexical-map→composition route returns the expected answers for its two supported one-substitution controls and returns explicit non-answer statuses for insertion, deletion, multiple substitutions, nonmonotone polarity, and non-hypernym lexical evidence. Unsupported inputs must not be silently coerced into any of the five sentence relations or YES/NO/UNKNOWN.
- **T:** Run the exact two existing synthetic controls (U1/D1) plus five authored boundary cases through the pinned `en_core_web_sm` route. Cases are: one insertion, one deletion, two content substitutions, a `most` restrictor substitution (NONMONOTONE), and disjoint artificial lexical extensions (fallback-required). Record route status, alignment operations, lexical sentinel where reached, parser/model versions, and process cost. Then independently adjudicate the saved JSON with a separate verifier.
- **D:** `PASS_FAIL_CLOSED_MECHANICS_ONLY` iff U1 is YES with `@`, D1 is NO with `A`, insertion/deletion/multi-substitution each return `UNSUPPORTED_ALIGNMENT_SHAPE`, the `most` case returns `UNSUPPORTED_POLARITY`, and disjoint extensions return `UNSUPPORTED_LEXICAL_RELATION`; every unsupported row must have no answer field. Any mismatch is FAIL; import/setup failure is NOT_RUN. No speed threshold applies.
- **C:** Authored examples are selected to match known code branches; the finite extensions are supplied, not acquired. A pass can establish only that these current branches stop as declared. It cannot estimate the frequency of such inputs or show the remaining accepted branch is linguistically correct.
- **U:** No FraCaS/WHiC rows, no learned model, no real lexical lookup, no multi-premise or sense-conflict case, no accuracy/coverage estimate, no H1/H2/H3, and no historical-cause claim. Measured startup/RSS/timing are descriptive only and do not authorize payload access.

## Frozen cases

| ID | Premise → hypothesis | Target | Lexical evidence | Expected |
|---|---|---|---|---|
| U1 | Some dog barks. → Some animal barks. | dog→animal | dog={d1}; animal={d1,d2} | PASS, UP, `@`, YES |
| D1 | Every dog barks. → Every animal barks. | dog→animal | dog={d1}; animal={d1,d2} | PASS, DOWN, `A`, NO |
| I1 | Some dog barks. → Some dog loudly barks. | dog→dog | identical nonempty extension | `UNSUPPORTED_ALIGNMENT_SHAPE` |
| X1 | Some dog loudly barks. → Some dog barks. | dog→dog | identical nonempty extension | `UNSUPPORTED_ALIGNMENT_SHAPE` |
| M1 | Some dog chases cat. → Some animal chases vehicle. | dog→animal | dog={d1}; animal={d1,d2} | `UNSUPPORTED_POLARITY` (parser scope rejects before alignment policy; alignment record must still show two SUBs) |
| N1 | She is the tallest dog. → She is the tallest animal. | dog→animal | dog={d1}; animal={d1,d2} | `UNSUPPORTED_POLARITY`; do not infer the specific cause from status alone |
| L1 | Some dog barks. → Some vehicle barks. | dog→vehicle | dog={d1}; vehicle={v1} | `UNSUPPORTED_LEXICAL_RELATION` |

The probe must not add a fallback implementation or alter route behavior. Preserve any failure as an immutable attempt. A generic unsupported status on N1 demonstrates safe rejection only, not successful nonmonotone-scope recognition; report this limitation even if the decision rule passes. Continue to prohibit WHiC test and FraCaS access under the parked candidate disposition. The next gate after this probe is a separate, source-reviewed support-denominator and answer-policy decision; this probe cannot pass that gate.
