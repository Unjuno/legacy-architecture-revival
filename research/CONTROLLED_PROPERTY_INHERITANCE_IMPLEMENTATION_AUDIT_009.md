# Controlled property-inheritance implementation audit 009: run-bundle completeness

Date: 2026-12-08. Static audit of the Amendment 012/013 manifest, dataset auditor, and preregistered route needs. No registered dataset was read or generated.

## Finding 1: executable count drift

Amendment 003 froze 2,000/200/500 worlds per seed, and Amendment 005 retained those partition totals. `study_spec_001.json` and the generator's default path still had 20,000/2,000/5,000. Because no registered data had been generated, Amendment 014 synchronized the executable config before use. Its count-only fixture passes; the tiny generator/auditor mechanics fixture also passes with explicit temporary overrides.

## Finding 2: manifest does not represent train/evaluation inputs separately

Manifest v1 has one `worlds` artifact and one `partition` value. The prediction replay verifier constructs expected prediction keys from every world it receives. Supplying both train and development examples to the verifier would require train predictions; supplying only development worlds would leave the training input outside the run manifest. There is no `training_worlds`/`fit_data` artifact identity or training-data hash cross-link. Confirmation adds a development-manifest reference but does not prove that the exact trained head used for confirmation was produced from the same train data and fit procedure.

## Finding 3: learned model artifacts are absent

`model_artifacts` only inventories pinned pretrained MiniLM/FLAN checkpoints. It has no inventory for the five learned H1 token-classifier heads, the ten H3 scale-by-seed MLP heads, or an optional F comparator. A run could therefore bind the base transformer and predictions while failing to identify the learned weights used to make them. No model runner should emit a claim-bearing PASS bundle until trained artifacts are hashed and linked to their fit inputs/seeds/configuration.

## Finding 4: dataset auditor is structural, not inventory-complete

The independent auditor validates each provided world and checks scale balance, contiguous per-group indices, and cross-partition composition overlap. It does not require all five registered seeds, all requested partitions, or their exact frozen per-seed/per-scale counts. A strict subset can pass its local structural audit. The run manifest similarly has no expected `(seed, partition, scale) → count` inventory for the auditor and prediction replay to consume.

## Required correction before runner implementation

Register a manifest schema amendment that separately hashes fit data and evaluation data; declares the exact expected world inventory by seed/partition/scale; binds learned route/seed/scale artifacts and fit configuration; and makes the prediction replay scope refer to the selected evaluation partition while hashing the combined validated data inventory. The auditor must independently recompute the expected inventory. Confirmation must link the learned artifacts to the development authorization and exact fit-data/checkpoint hashes. Then add synthetic missing-seed, missing-world, swapped-head, changed-fit-input and train/evaluation leakage controls. Keep the registered data gate closed until this schema and runner pass source audit.

## H / T / D / C / U

- **H:** A complete run manifest can distinguish fit from evaluation inputs and bind every learned weight to its exact fit provenance, while independently requiring the full registered data inventory.
- **T:** Before model execution, build temporary bundles and mutate each dimension: omit a seed/scale, omit one world, alter fit data, swap a learned head, or leak fit data into evaluation. All should fail; the complete synthetic bundle should pass.
- **D:** No run receives manifest `PASS` or becomes eligible for gate adjudication until all inventories, learned artifacts and fit/evaluation boundaries are verified.
- **C:** Hash-bound provenance cannot show that a fit implementation followed its declared hyperparameters; source review and independent output replay remain required.
- **U:** No task outcome is established. H1/H2/H3 remain `NOT_RUN`; full runner implementation is deferred until the schema correction is frozen.
