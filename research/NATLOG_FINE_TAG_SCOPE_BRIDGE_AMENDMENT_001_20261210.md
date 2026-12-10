# Amendment 001 — use a parser-confirmed JJS fixture

Date: 2026-12-10. Committed before attempt008.

Attempt007 remains `FAIL`: the fine tag was forwarded, but the chosen predicative sentence “Dogs are tallest” is tagged `JJ` by the pinned model, so it does not exercise the registered `JJS` branch and incorrectly reaches a positive answer. A data-free parser-only candidate screen (no route scoring or corpus access) found “Tallest dogs bark.” gives the premise token `Tallest` tag `JJS`; the paired hypothesis is “Tallest animals bark.” The case is amended to this parser-confirmed fixture. The test still requires the current implementation to detect the JJS operator and return nonmonotone/unsupported with no answer. The definite-article control remains unchanged. This changes no code or decision threshold; it corrects the authored input so the preregistered branch is exercised.
