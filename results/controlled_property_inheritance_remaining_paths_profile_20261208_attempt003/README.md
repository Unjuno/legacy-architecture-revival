# Remaining-path resource profile — attempt003

**Raw runner status: `PASS_REMAINING_PATHS_PROFILE_ONLY`; interpretation: partial resource profile, not a complete budget pass.** The data-free route harness completed on profile-only seed 909091. It processed 700 synthetic evaluation worlds, decoded 42000 BIO-tagged facts, selected 10 H2 worlds, ran 35700 H3 query rows, and independently replayed 64120 route records. It recorded 5.856 parent CPU-s and 315188 KiB peak RSS. No pretrained weights, registered data, teacher outputs, trained H3 model, or task metrics were used.

## Scope boundary found on audit

The 10,000 paired cluster-bootstrap resamples were generated, but the harness did not execute the preregistered percentile-bound extraction. Accordingly the recorded budget projection omits that last statistical operation and must not be treated as closing the resource gate. Attempt004 adds percentile-bound computation and measures it before any outcome data. The original `profile.json` is unchanged.

This is a resource profile only: oracle-aligned synthetic BIO labels, valid synthetic parser inputs, and random untrained MLP heads cannot establish extraction quality, trained H3 behavior, or any H1/H2/H3 outcome. The full profile and current-attempt runner snapshot are checksum-bound.
