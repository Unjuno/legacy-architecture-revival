#!/usr/bin/env python3
"""Record uploader-provided HF license-card metadata; never fetch dataset rows."""
from __future__ import annotations
import argparse, datetime, json, platform, sys, urllib.request
from pathlib import Path

DATASETS = {
    "daccord": ("maximoss/daccord-contradictions", "d1f8bf436c0ed19e72ffd7cba37ac8945e176660"),
    "gqnli_fr": ("maximoss/gqnli-fr", "5172626f7684781fd57f4902035f83ff3e9a46d8"),
    "rte3_fr": ("maximoss/rte3-french", "435d7a223f1cf06786cbd679af6dd486394666c4"),
    "sick_fr": ("maximoss/sick-fr", "bd3072e2a527be0663500c81e02d5572806eac52"),
    "follie_composite": ("maximoss/follie", "7fdca9873c0e988b08a4f426c70209cc9aef018b"),
}
UA = "Legacy-Architecture-Revival-source-metadata-audit/1.0"

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    rows = []
    for key, (dataset, expected) in DATASETS.items():
        req = urllib.request.Request(f"https://huggingface.co/api/datasets/{dataset}", headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=30) as response:
            info = json.load(response)
        if info.get("sha") != expected:
            raise RuntimeError(f"pinned revision changed for {dataset}: {info.get('sha')}")
        rows.append({"key": key, "dataset": info["id"], "revision": info["sha"],
                     "license_card_metadata": info.get("cardData", {}).get("license"),
                     "private": info.get("private"), "gated": info.get("gated"),
                     "card_url": f"https://huggingface.co/datasets/{dataset}"})
    report = {"checked_at_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
              "method": "HF dataset API card metadata only; no dataset rows/files",
              "datasets": rows,
              "limitations": ["Card metadata is uploader-provided and does not establish source rights or exact file scope.",
                              "No XNLI-FR official source license was verified.",
                              "FOLLIE composite license does not by itself resolve inherited source rights."],
              "environment": {"python": sys.version.split()[0], "platform": platform.platform()}}
    output = Path(args.output)
    if output.exists():
        raise FileExistsError(f"refusing to overwrite: {output}")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(report, indent=2, sort_keys=True))

if __name__ == "__main__":
    main()
