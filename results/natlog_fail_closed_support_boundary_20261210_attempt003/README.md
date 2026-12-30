# NatLog support-boundary probe — attempt 003

Status: **FAIL_INDEPENDENT_REPLAY**. The run completed all seven cases, but the replay found M1 was rejected at polarity before the alignment status and N1 (“Most dogs bark”) parsed `most` as an adjective and incorrectly received YES. This exposed a bad test sentence and the danger of taking a surface form as proof that the intended scope operator was recognized. Preserve the full run and replay. No benchmark data were accessed. Amendment002 replaced N1 with a parser-compatible superlative structure and recorded M1's observed early rejection.
