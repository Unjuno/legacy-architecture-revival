# Amendment 001 — ensure diagnostic cases satisfy shared executor schema

Date: 2026-12-10. This amendment is committed before attempt003.

The preregistered unsupported cases omitted the shared executor's required `expected` mapping. Attempt002 therefore stopped at N1 with `KeyError: expected`, before producing a complete result. The failure is preserved unchanged. Amendment001 adds an empty expected mapping to each unsupported case; the verifier continues to adjudicate status and the absence of an answer independently. No cases, expected statuses, decision threshold, data boundary, or scientific claim change. The rerun uses the same frozen seven-case inventory and source route. This repair addresses harness schema only; it does not authorize benchmark payload access.
