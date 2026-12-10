# R46 attempt 2

The corrected train-only parity calculation completed but failed while serializing its aggregate profile: a local span list shadowed the compressed source payload variable, causing a TypeError at source hashing. No profile was emitted, and no text/IDs/labels/dev/test data were saved. The name collision is fixed in the runner before the next execution. The completed calculation was not archived as a result; rerun uses the same preregistered method and source boundary.
