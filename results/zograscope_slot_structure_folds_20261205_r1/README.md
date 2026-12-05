# R27 slot-annotated fold manifest attempt 001

Status: **PARTITION_VALID; COUNT_LABEL_AMBIGUOUS**. This was generated before model fitting. Independent fold audit passed for all three seeds: complete partition, zero exact-query or `nl_bracketed` overlap, and all 400 validation labels supported in train. The partition memberships are unchanged in r2.

A supplementary count was named `excluded_validation_rows_due_input_group_support`, but its value was actually the number of eligible-class training rows, not excluded rows. No experiment used this misnamed statistic. Preserve this file as history; use the corrected r2 manifest with explicit `eligible_class_train_rows` and `train_only_class_rows` fields.
