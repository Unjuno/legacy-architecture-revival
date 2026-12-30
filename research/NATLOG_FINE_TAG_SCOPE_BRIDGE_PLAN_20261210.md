# NatLog fine-grained tag bridge plan (2026-12-10)

Status before execution: **DATA-FREE IMPLEMENTATION/MECHANICS PREREGISTRATION; NO CORPUS OR LEXICAL MODEL**. Motivated by attempt006's N1 route status and static audit of the parser adapter.

## H / T / D / C / U

- **H:** Forwarding spaCy's fine-grained token tag to the dependency-scope adapter will make its already implemented superlative `JJS` branch reachable, so a controlled bare plural superlative target returns `NONMONOTONE` and no answer. Ordinary definite determiner `the` remains unsupported; this amendment does not broaden its semantic policy.
- **T:** Add an optional fine-tag field to the project `DepToken` record, preserve source compatibility for hand-authored fixtures, pass `token.tag_` from the spaCy bridge, and use the fine tag only for superlative recognition. Rerun the two existing U1/D1 route controls plus (a) “Dogs are tallest.” → “Animals are tallest.”, expecting a nonmonotone refusal, and (b) “The tallest dog barks.”, expecting a fail-closed unknown-determiner refusal. Independently verify the raw POS/tag pair, scope status and absence of answer. Run existing data-free scope mechanics fixture only if it imports under this updated record schema.
- **D:** PASS only if controls stay unchanged; case (a) exposes `pos=ADJ`, `tag=JJS`, scope `NONMONOTONE`, route `UNSUPPORTED_POLARITY`, and no answer; case (b) remains `UNSUPPORTED_POLARITY` with no answer. Any changed supported-case answer or invented answer for case (b) is FAIL. No accuracy or speed threshold.
- **C:** The two parser sentences are authored mechanics fixtures. Forwarding a tag field validates the code contract but not the linguistic correctness or completeness of superlative monotonicity rules.
- **U:** No benchmark data, WordNet/WHiC, learned model, item coverage, H1/H2/H3, efficiency comparison, or historical-cause claim. `the` is not adjudicated as monotone; the existing adapter rejects it conservatively.

The previous attempt001–006 archive remains immutable. This is a scoped interface repair; it does not reopen the parked WHiC→FraCaS candidate. Any code change is committed before execution, and all outcomes including failures are stored in a new attempt directory.
