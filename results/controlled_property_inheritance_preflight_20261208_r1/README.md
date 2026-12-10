# Controlled property-inheritance model preflight

Public Hugging Face metadata for the two preregistered candidate revisions was queried before any generated examples or model weights were accessed. Both model APIs returned HTTP 200; card metadata reports Apache-2.0. The revision API with `blobs=true` also reports the `model.safetensors` byte sizes and LFS SHA-256 values. These are source metadata, not local file hashes from downloaded weights or a model-load/teacher-adequacy result.

The raw API responses and hashes are preserved here. No model weights were downloaded or loaded, no examples were generated, and no H1/H2/H3 evaluation was run. A data-free CPU load/profile is still required before any data generation. See the [study preregistration](../../research/CONTROLLED_PROPERTY_INHERITANCE_H1_H2_H3_PREREGISTRATION_001.md).
