# WHiC provider adapter attempt003

Date: 2026-12-10. Status: **FAIL_RUNNER_MISSING_MINILM_RESOURCE_STUB**. The amended TF-IDF synthetic fit completed, but the harness then called the MiniLM adapter without a loaded encoder/tokenizer. The run intentionally did not load weights, so this was a harness wiring error; no benchmark payload was accessed. Nine already registered WordNet noun cases ran first. The exception was `RuntimeError: MiniLM provider requires loaded encoder/tokenizer and fitted head`.

The failure record is in `failure.json`. The successful amended rerun is separately archived as [attempt004](../natlog_provider_adapter_verification_20261210_attempt004/README.md). See amendment004 for the preregistered in-memory feature stub correction. License notice is in `LICENSE_NOTICE.txt`.
