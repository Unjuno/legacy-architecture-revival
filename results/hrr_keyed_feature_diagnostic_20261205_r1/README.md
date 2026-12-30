# R4b attempt r1: invalid before fit

Status: **INVALID / NO METRICS.** The validation-only runner read the archived train/validation data and built features, then failed when constructing `LogisticRegression`: scikit-learn 1.8.0 removed the `multi_class` argument. Training, predictions, accuracy and timing were not computed or written. This is an implementation compatibility error; it is not an outcome. The attempted runner is preserved by commit `ca7b58ba1f80fa5bba471b599a222c8c71051821`; the next attempt removes only the obsolete argument and uses a new output directory.
