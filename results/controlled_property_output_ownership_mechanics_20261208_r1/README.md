# Controlled property-inheritance output ownership mechanics, r1

Amendment 028's data-free fixture checks that the runner rejects both preexisting empty and populated output directories without adding or changing files; does not add a failure file when ownership is false; writes a failure record to a newly created owned directory; and never overwrites an existing failure record.

Result: `PASS_MECHANICS_ONLY` on five cases. The temporary fixture directories are created under the repository and removed on exit. No integrated run, task worlds, model assets, or H1/H2/H3 outcomes were involved.

Reproduce with:

```sh
./results/controlled_property_output_ownership_mechanics_20261208_r1/reproduce.sh
```
