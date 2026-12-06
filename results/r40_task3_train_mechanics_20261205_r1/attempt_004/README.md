# Attempt 004 — deictic drop normalization

After per-query temporal clipping, the train screen reached 898/900. The two remaining errors were caused by `drop/discard ... there` facts retaining `there` in the object key, unlike the corrected `put down ... there` pattern. The prior outputs are preserved. The fix strips the deictic suffix from the dropped-object key and records the actor's current location; a fixture covers the case. Train-only; no validation/test access.
