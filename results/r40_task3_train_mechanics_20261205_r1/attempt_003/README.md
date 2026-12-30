# Attempt 003 — future-fact leakage diagnostic

The corrected lexical/state screen scored 762/900 (84.67%) while parsing every fact. Train error inspection showed `answer_story` passed the complete story's event list to every query, including facts after the query line. This violates online QA semantics and can overwrite the relevant prior location. The pre-correction output/profile are preserved here. The fix filters events to `event.line_id < query.line_id` per query and adds a fixture where a later repeat visit must not change the earlier answer. Train-only; no validation/test access.
