#!/usr/bin/env python3
"""Train and generate one paired R82 route/seed on development only."""
from __future__ import annotations
import argparse, hashlib, json, os, platform, random, resource, subprocess, sys, time
from pathlib import Path

for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[key] = "1"
import numpy as np
import torch
from transformers import AutoModelForSeq2SeqLM, AutoTokenizer, get_linear_schedule_with_warmup
from importlib.metadata import version

sys.path.insert(0, str(Path(__file__).resolve().parent))
from record_order_invariant import compile_record

ROOT = Path(__file__).resolve().parents[2]
MODEL_ID = "google/flan-t5-small"
MODEL_REVISION = "0fc9ddf78a1e988dac52e2dac162b0ede4fd74ab"
SEEDS = (101, 113, 127)
EPOCHS = 2
BATCH = 4
MAX_SOURCE = 384
MAX_TARGET = 256

def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()

def file_sha(p: Path) -> str:
    return sha(p.read_bytes())

def model_digest(model: torch.nn.Module) -> str:
    h = hashlib.sha256()
    for name, tensor in sorted(model.state_dict().items()):
        t = tensor.detach().cpu().contiguous()
        h.update(name.encode() + b"\0" + str(t.dtype).encode() + b"\0")
        h.update(str(tuple(t.shape)).encode() + b"\0" + t.numpy().tobytes())
    return h.hexdigest()

def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text().splitlines() if line]

def cpu_environment() -> dict:
    cpu_model = None
    try:
        for line in Path("/proc/cpuinfo").read_text().splitlines():
            if line.lower().startswith("model name"):
                cpu_model = line.split(":", 1)[1].strip(); break
    except OSError: pass
    try: affinity = sorted(os.sched_getaffinity(0))
    except (AttributeError, OSError): affinity = None
    try: governor = Path("/sys/devices/system/cpu/cpu0/cpufreq/scaling_governor").read_text().strip()
    except OSError: governor = "unavailable"
    return {"cpu_model": cpu_model, "cpu_affinity": affinity, "cpu_governor": governor}

class Tee:
    def __init__(self, *streams): self.streams = streams
    def write(self, s):
        for stream in self.streams: stream.write(s); stream.flush()
    def flush(self):
        for stream in self.streams: stream.flush()

def set_seed(seed: int) -> None:
    random.seed(seed); np.random.seed(seed); torch.manual_seed(seed)
    torch.use_deterministic_algorithms(True)

def tensor_batch(rows: list[dict], tokenizer, method: str, device) -> dict:
    x = tokenizer([r["input"] for r in rows], padding=True, truncation=True,
                  max_length=MAX_SOURCE, return_tensors="pt")
    targets = [r["target_A" if method == "A_direct" else "target_B"] for r in rows]
    y = tokenizer(text_target=targets, padding=True, truncation=True,
                  max_length=MAX_TARGET, return_tensors="pt")["input_ids"]
    y[y == tokenizer.pad_token_id] = -100
    x["labels"] = y
    return {k: v.to(device) for k, v in x.items()}

def write_json(path: Path, value: dict) -> None:
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")
    os.replace(tmp, path)

def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--registered-commit", required=True)
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--model-dir", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--method", choices=("A_direct", "B_typed_ir"), required=True)
    ap.add_argument("--seed", type=int, choices=SEEDS, required=True)
    ap.add_argument("--threads", type=int, choices=(1, 2, 4), default=2)
    ap.add_argument("--resume", action="store_true")
    args = ap.parse_args()

    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    dirty = subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT, text=True).strip()
    if head != args.registered_commit or dirty:
        raise SystemExit("CLEAN_REGISTERED_COMMIT_REQUIRED")
    pinned = {"torch": "2.6.0", "transformers": "4.46.3", "tokenizers": "0.20.3",
              "sentencepiece": "0.2.0", "problog": "2.3.0", "safetensors": "0.4.5", "numpy": "2.3.5"}
    actual = {name: version(name) for name in pinned}
    actual["torch"] = actual["torch"].split("+")[0]
    if actual != pinned:
        raise SystemExit("PINNED_DEPENDENCY_MISMATCH:" + json.dumps(actual, sort_keys=True))
    data_manifest = json.loads((args.data_dir / "data_manifest.json").read_text())
    if data_manifest.get("registered_commit") != head or data_manifest.get("stage") != "DEVELOPMENT_ONLY":
        raise SystemExit("DATA_COMMIT_OR_STAGE_MISMATCH")
    if data_manifest.get("confirmation_created") is not False:
        raise SystemExit("UNEXPECTED_CONFIRMATION_DATA")
    audit_path = args.data_dir / "data_audit.json"
    if not audit_path.is_file():
        raise SystemExit("INDEPENDENT_DATA_AUDIT_REQUIRED")
    audit = json.loads(audit_path.read_text())
    if (audit.get("status") != "DATA_AND_ORACLE_AUDIT_PASS"
            or audit.get("data_manifest_sha256") != file_sha(args.data_dir / "data_manifest.json")
            or not audit.get("gold_oracle_exact") or audit.get("confirmation_created") is not False):
        raise SystemExit("INDEPENDENT_DATA_AUDIT_FAILED_OR_MISMATCHED")
    data_rows = read_jsonl(args.data_dir / "train.jsonl")
    dev_rows = read_jsonl(args.data_dir / "development.jsonl")
    if any("answer" in r for r in data_rows):
        raise SystemExit("ANSWER_LEAKAGE_IN_TRAIN_DATA")
    expected_files = data_manifest["files"]
    for name, profile in expected_files.items():
        if file_sha(args.data_dir / name) != profile["sha256"]:
            raise SystemExit(f"DATA_HASH_MISMATCH:{name}")
    if not args.model_dir.is_dir() or not (args.model_dir / "config.json").exists():
        raise SystemExit("LOCAL_MODEL_SNAPSHOT_REQUIRED")
    weight_file = args.model_dir / "model.safetensors"
    if not weight_file.exists() or file_sha(weight_file) != "495fa51e204676f1a857a9fc13c4c89f3f5ba9f480b898cebca02add25e6d749":
        raise SystemExit("PINNED_MODEL_WEIGHT_HASH_MISMATCH")
    if args.output.exists() and (not args.resume or not any(args.output.iterdir())):
        raise SystemExit("REFUSE_EXISTING_OUTPUT; use --resume for an interrupted run")
    if not args.output.exists():
        args.output.mkdir(parents=True)
    prior_run_manifest = None
    if args.resume:
        prior_path = args.output / "run_manifest.json"
        if not prior_path.exists(): raise SystemExit("RESUME_MANIFEST_MISSING")
        if not (args.output / "checkpoint_latest.pt").exists(): raise SystemExit("NO_RESUMABLE_CHECKPOINT")
        prior_run_manifest = json.loads(prior_path.read_text())
        if prior_run_manifest.get("status") == "GENERATION_COMPLETE": raise SystemExit("RUN_ALREADY_COMPLETE")
        resume_parameters = {"epochs": EPOCHS, "batch_size": BATCH, "learning_rate": 5e-5,
                             "weight_decay": 0.01, "warmup_fraction": 0.10,
                             "max_source_length": MAX_SOURCE, "max_target_length": MAX_TARGET,
                             "training_threads": args.threads, "inference_threads": 1,
                             "device": "cpu", "precision": "fp32"}
        expected_resume = {"method": args.method, "seed": args.seed,
                           "registered_commit": head,
                           "data_manifest_sha256": file_sha(args.data_dir / "data_manifest.json"),
                           "train_sha256": expected_files["train.jsonl"]["sha256"],
                           "development_sha256": expected_files["development.jsonl"]["sha256"],
                           "model_id": MODEL_ID, "model_revision": MODEL_REVISION,
                           "model_weight_sha256": file_sha(weight_file), "parameters": resume_parameters}
        if any(prior_run_manifest.get(k) != v for k, v in expected_resume.items()):
            raise SystemExit("RESUME_MANIFEST_MISMATCH")

    log_file = (args.output / "training.log").open("a", buffering=1)
    sys.stdout = Tee(sys.__stdout__, log_file)
    sys.stderr = Tee(sys.__stderr__, log_file)
    write_json(args.output / "run_manifest.json", {
        "study": "R82 budgeted order-invariant typed-record H1 screen", "stage": "DEVELOPMENT_ONLY",
        "method": args.method, "seed": args.seed, "registered_commit": head,
        "status": "STARTING", "started_unix": time.time(),
        "data_manifest_sha256": file_sha(args.data_dir / "data_manifest.json"),
        "train_sha256": expected_files["train.jsonl"]["sha256"],
        "development_sha256": expected_files["development.jsonl"]["sha256"],
        "model_id": MODEL_ID, "model_revision": MODEL_REVISION,
    })
    torch.set_num_threads(args.threads)
    try: torch.set_num_interop_threads(1)
    except RuntimeError: pass
    set_seed(args.seed)
    device = torch.device("cpu")
    load_start = time.perf_counter()
    tokenizer = AutoTokenizer.from_pretrained(args.model_dir, local_files_only=True)
    model = AutoModelForSeq2SeqLM.from_pretrained(args.model_dir, local_files_only=True).to(device)
    model_load_seconds = time.perf_counter() - load_start
    input_lengths = [len(tokenizer(r["input"], truncation=False)["input_ids"]) for r in data_rows + dev_rows]
    target_key = "target_A" if args.method == "A_direct" else "target_B"
    target_lengths = [len(tokenizer(text_target=r[target_key], truncation=False)["input_ids"]) for r in data_rows]
    if max(input_lengths, default=0) > MAX_SOURCE or max(target_lengths, default=0) > MAX_TARGET:
        raise SystemExit("TOKEN_LENGTH_CAP_WOULD_TRUNCATE")
    length_audit = {"fit_and_development_inputs": len(input_lengths), "input_max": max(input_lengths, default=0),
                    "input_truncated": 0, "fit_targets": len(target_lengths),
                    "target_max": max(target_lengths, default=0), "target_truncated": 0}
    write_json(args.output / "token_length_audit.json", length_audit)
    optimizer = torch.optim.AdamW(model.parameters(), lr=5e-5, weight_decay=0.01)
    steps_per_epoch = (len(data_rows) + BATCH - 1) // BATCH
    total_steps = steps_per_epoch * EPOCHS
    scheduler = get_linear_schedule_with_warmup(optimizer, int(total_steps * 0.10), total_steps)
    ckpt = args.output / "checkpoint_latest.pt"
    start_epoch = 0
    saved_checkpoint = None
    if args.resume:
        if not ckpt.exists(): raise SystemExit("NO_RESUMABLE_CHECKPOINT")
        saved_checkpoint = torch.load(ckpt, map_location="cpu", weights_only=False)
        if (saved_checkpoint["method"], saved_checkpoint["seed"], saved_checkpoint["data_sha256"], saved_checkpoint["model_revision"]) != (
                args.method, args.seed, expected_files["train.jsonl"]["sha256"], MODEL_REVISION):
            raise SystemExit("CHECKPOINT_IDENTITY_MISMATCH")
        model.load_state_dict(saved_checkpoint["model"]); optimizer.load_state_dict(saved_checkpoint["optimizer"])
        scheduler.load_state_dict(saved_checkpoint["scheduler"]); start_epoch = saved_checkpoint["next_epoch"]
        random.setstate(saved_checkpoint["python_rng"]); np.random.set_state(saved_checkpoint["numpy_rng"])
        torch.set_rng_state(saved_checkpoint["torch_rng"])
        if start_epoch > EPOCHS: raise SystemExit("CHECKPOINT_EPOCH_INVALID")
    run_manifest = {
        "study": "R82 budgeted order-invariant typed-record H1 screen", "stage": "DEVELOPMENT_ONLY",
        "method": args.method, "seed": args.seed, "registered_commit": head,
        "data_manifest_sha256": file_sha(args.data_dir / "data_manifest.json"),
        "train_sha256": expected_files["train.jsonl"]["sha256"],
        "development_sha256": expected_files["development.jsonl"]["sha256"],
        "model_id": MODEL_ID, "model_revision": MODEL_REVISION,
        "model_weight_sha256": file_sha(weight_file), "model_load_seconds": model_load_seconds,
        "model_parameter_bytes": sum(p.numel() * p.element_size() for p in model.parameters()),
        "token_length_audit": length_audit,
        "parameters": {"epochs": EPOCHS, "batch_size": BATCH, "learning_rate": 5e-5,
                        "weight_decay": 0.01, "warmup_fraction": 0.10,
                        "max_source_length": MAX_SOURCE, "max_target_length": MAX_TARGET,
                        "training_threads": args.threads, "inference_threads": 1,
                        "device": "cpu", "precision": "fp32"},
        "status": "IN_PROGRESS", "started_unix": time.time(), "python": sys.version.split()[0],
        "platform": platform.platform(), "torch": torch.__version__,
        "dependency_versions": actual,
    }
    if args.resume and prior_run_manifest is not None:
        old = prior_run_manifest
        for key in ("method", "seed", "train_sha256", "development_sha256", "registered_commit",
                    "model_weight_sha256", "parameters"):
            if old.get(key) != run_manifest[key]: raise SystemExit("RESUME_MANIFEST_MISMATCH")
    write_json(args.output / "run_manifest.json", run_manifest)
    print(json.dumps({"event": "training_started", "method": args.method, "seed": args.seed,
                      "fit_rows": len(data_rows), "dev_rows": len(dev_rows), "start_epoch": start_epoch}), flush=True)
    if not ckpt.exists():
        initial = {"model": model.state_dict(), "optimizer": optimizer.state_dict(),
                   "scheduler": scheduler.state_dict(), "next_epoch": 0,
                   "python_rng": random.getstate(), "numpy_rng": np.random.get_state(),
                   "torch_rng": torch.get_rng_state(), "method": args.method, "seed": args.seed,
                   "data_sha256": expected_files["train.jsonl"]["sha256"],
                   "model_revision": MODEL_REVISION}
        init_tmp = ckpt.with_suffix(".pt.tmp")
        torch.save(initial, init_tmp); os.replace(init_tmp, ckpt)

    fit_seconds = 0.0
    metrics_path = args.output / "epoch_metrics.jsonl"
    if args.resume:
        metrics = [json.loads(line) for line in metrics_path.read_text().splitlines() if line] if metrics_path.exists() else []
        fit_seconds = sum(row["seconds"] for row in metrics)
        if start_epoch and not any(row["epoch"] == start_epoch for row in metrics):
            recovered_seconds = float(saved_checkpoint.get("last_epoch_seconds", 0.0))
            recovered = {"epoch": start_epoch, "seconds": recovered_seconds,
                         "steps": steps_per_epoch, "status": "RECOVERED_FROM_ATOMIC_CHECKPOINT",
                         "checkpoint_sha256": file_sha(ckpt)}
            with metrics_path.open("a") as f:
                f.write(json.dumps(recovered, sort_keys=True) + "\n"); f.flush(); os.fsync(f.fileno())
            fit_seconds += recovered_seconds
    for epoch in range(start_epoch, EPOCHS):
        model.train()
        order = np.random.default_rng(args.seed + epoch).permutation(len(data_rows)).tolist()
        losses = []
        epoch_start = time.perf_counter()
        for begin in range(0, len(order), BATCH):
            batch = [data_rows[i] for i in order[begin:begin+BATCH]]
            encoded = tensor_batch(batch, tokenizer, args.method, device)
            optimizer.zero_grad(set_to_none=True)
            loss = model(**encoded).loss
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            optimizer.step(); scheduler.step()
            losses.append(float(loss.detach().cpu()))
            if len(losses) % 100 == 0:
                print(json.dumps({"event": "training_heartbeat", "epoch": epoch + 1,
                                  "steps": len(losses), "total_steps": steps_per_epoch,
                                  "mean_recent_loss": float(np.mean(losses[-100:])),
                                  "elapsed_seconds": time.perf_counter()-epoch_start}), flush=True)
        model.eval()
        epoch_seconds = time.perf_counter() - epoch_start
        print(json.dumps({"event": "checkpoint_write_started", "epoch": epoch + 1}), flush=True)
        state = {"model": model.state_dict(), "optimizer": optimizer.state_dict(),
                 "scheduler": scheduler.state_dict(), "next_epoch": epoch + 1,
                 "python_rng": random.getstate(), "numpy_rng": np.random.get_state(),
                 "torch_rng": torch.get_rng_state(), "method": args.method, "seed": args.seed,
                 "data_sha256": expected_files["train.jsonl"]["sha256"],
                 "model_revision": MODEL_REVISION, "last_epoch_seconds": epoch_seconds}
        tmp = ckpt.with_suffix(".pt.tmp")
        torch.save(state, tmp); os.replace(tmp, ckpt)
        fit_seconds += epoch_seconds
        rec = {"epoch": epoch + 1, "mean_batch_loss": float(np.mean(losses)),
               "seconds": epoch_seconds, "steps": len(losses),
               "checkpoint_sha256": file_sha(ckpt)}
        with metrics_path.open("a") as f:
            f.write(json.dumps(rec, sort_keys=True) + "\n"); f.flush(); os.fsync(f.fileno())
        print(json.dumps({"event": "epoch_complete", **rec}), flush=True)

    final_model_sha = model_digest(model)
    run_manifest.update({"status": "GENERATING", "final_model_state_sha256": final_model_sha,
                         "checkpoint_sha256": file_sha(ckpt), "checkpoint_bytes": ckpt.stat().st_size,
                         "fit_seconds_this_process": fit_seconds, "training_finished_unix": time.time()})
    write_json(args.output / "run_manifest.json", run_manifest)
    torch.set_num_threads(1)
    model.eval()
    predictions = []
    partial_path = args.output / "predictions.partial.jsonl"
    if partial_path.exists():
        interrupted = args.output / f"predictions_interrupted_{time.time_ns()}.jsonl"
        os.replace(partial_path, interrupted)
    partial = partial_path.open("w", buffering=1)
    batch_size = 1
    with torch.inference_mode():
        for idx in range(0, len(dev_rows), batch_size):
            row = dev_rows[idx]
            t0 = time.perf_counter()
            enc = tokenizer(row["input"], truncation=True, max_length=MAX_SOURCE, return_tensors="pt").to(device)
            tok_s = time.perf_counter() - t0
            t0 = time.perf_counter()
            generated = model.generate(**enc, do_sample=False, num_beams=1, max_new_tokens=MAX_TARGET)
            gen_s = time.perf_counter() - t0
            pred = tokenizer.decode(generated[0], skip_special_tokens=True).strip()
            out = {"method": args.method, "seed": args.seed, "row_index": idx,
                   "network_id": row["network_id"], "network_seed": row["network_seed"],
                   "kind": row["kind"], "record_index": row["record_index"], "input": row["input"],
                   "network_schema": row["network_schema"], "target": row["target_A" if args.method == "A_direct" else "target_B"],
                   "predicted_target": pred, "tokenization_seconds": tok_s, "generation_seconds": gen_s}
            for key in ("alias_stratum", "template_stratum", "answer", "gold_premise_program", "gold_qe_program"):
                if key in row: out[key] = row[key]
            if args.method == "B_typed_ir":
                try:
                    out["predicted_program"] = compile_record(pred, row["kind"], row["network_schema"])
                    out["record_parse_status"] = "valid"
                except Exception as exc:
                    out["predicted_program"] = None
                    out["record_parse_status"] = type(exc).__name__
                    out["record_parse_error"] = str(exc)[:240]
            else:
                out["predicted_program"] = pred
                out["record_parse_status"] = "not_applicable"
            predictions.append(out)
            partial.write(json.dumps(out, sort_keys=True, ensure_ascii=False, separators=(",", ":")) + "\n")
            if (idx + 1) % 100 == 0:
                os.fsync(partial.fileno())
                print(json.dumps({"event": "generation_progress", "rows": idx + 1,
                                  "total": len(dev_rows)}), flush=True)
    partial.flush(); os.fsync(partial.fileno()); partial.close()
    pred_path = args.output / "predictions.jsonl"
    os.replace(partial_path, pred_path)
    run_manifest.update({"status": "GENERATION_COMPLETE", "prediction_rows": len(predictions),
                         "predictions_sha256": file_sha(pred_path), "completed_unix": time.time(),
                         "confirmation_created": False, "confirmation_scored": False,
                         "whole_process_peak_rss_bytes": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024,
                         "cpu_processor": platform.processor(), "cpu_machine": platform.machine(),
                         **cpu_environment()})
    write_json(args.output / "run_manifest.json", run_manifest)
    print(json.dumps({"event": "run_complete", "prediction_rows": len(predictions),
                      "predictions_sha256": run_manifest["predictions_sha256"],
                      "model_state_sha256": final_model_sha}), flush=True)
    log_file.close()

if __name__ == "__main__":
    main()
