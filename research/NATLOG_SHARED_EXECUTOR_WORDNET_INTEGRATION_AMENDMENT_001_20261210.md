# Amendment 001 — exercise the deployed noun-only wrapper

Date: 2026-12-10. Committed before attempt002.

Attempt001 remains immutable and passes the lower-level integration contract. Source review after that run found its cases called `WordNetNounProvider` directly, whereas the registered static A path is `ParsedNounOnlyStaticProvider`, which reparses both contexts, resolves target tokens, enforces NOUN POS, and then calls WordNet. Attempt002 will use this wrapper for A and for B's WordNet fallback. This increases the measured path to include the production wrapper's POS and context parsing work; no case, expected relation, data boundary, or pass criterion changes. Attempt001's times are only low-level direct-provider wiring costs and must not represent the wrapper path. The wrapper addition is required to call the run a complete static A provider smoke.
