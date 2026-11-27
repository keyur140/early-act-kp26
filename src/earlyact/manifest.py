# EARLY-ACT KP26: open, preregistered early warning of food price spikes worldwide
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: MIT
"""Run records: every run gets its own folder with a manifest, logs, outputs and their fingerprints."""
from __future__ import annotations

import csv
import datetime as dt
import json
import logging
import os
import platform
import sys
from importlib import metadata
from pathlib import Path

from . import __version__, audit
from .config import ROOT, authors
from .integrity import code_fingerprint, folder_merkle_root, sha256_file, write_sha256sums

PACKAGES = ["numpy", "pandas", "scipy", "scikit-learn", "statsmodels", "lightgbm", "rasterio", "matplotlib",
            "reportlab", "requests", "PyYAML"]


def environment() -> dict:
    pk = {}
    for p in PACKAGES:
        try:
            pk[p] = metadata.version(p)
        except metadata.PackageNotFoundError:
            pk[p] = None
    return {"python": sys.version.split()[0], "platform": platform.platform(), "machine": platform.machine(),
            "cpu_count": os.cpu_count(), "packages": pk, "argv": sys.argv}


class Run:
    """One run folder: runs/<UTC time>_<stage>[_SYNTHETIC][_label]/."""

    def __init__(self, stage: str, cfg: dict, synthetic: bool = False, label: str = "", base: Path | None = None):
        ts = dt.datetime.now(dt.timezone.utc)
        tag = f"{ts:%Y%m%dT%H%M%SZ}_{stage}" + ("_SYNTHETIC" if synthetic else "") + (f"_{label}" if label else "")
        self.base = Path(base) if base else ROOT / "runs"
        # A run folder is never shared: two runs started in the same second get _2, _3, ... (issue log #12).
        k = 1
        while True:
            cand = self.base / (tag if k == 1 else f"{tag}_{k}")
            try:
                cand.mkdir(parents=True, exist_ok=False)
                break
            except FileExistsError:
                k += 1
        tag = cand.name
        self.dir = cand
        for sub in ("tables", "figures", "reports", "logs", "forecasts", "site"):
            (self.dir / sub).mkdir(parents=True, exist_ok=True)
        self.id = tag
        self.stage = stage
        self.synthetic = synthetic
        self.cfg = cfg
        self.started = ts
        self.steps: list[dict] = []
        audit.start(self.dir / "logs" / "audit.jsonl")
        self.log = logging.getLogger(f"earlyact.{tag}")
        self.log.setLevel(logging.INFO)
        fh = logging.FileHandler(self.dir / "logs" / "run.log", encoding="utf-8")
        fh.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
        self.log.addHandler(fh)
        sh = logging.StreamHandler(sys.stdout)
        sh.setFormatter(logging.Formatter("%(message)s"))
        self.log.addHandler(sh)
        with open(self.dir / "config_effective.json", "w", encoding="utf-8") as f:
            json.dump(cfg, f, indent=2, default=str)

    def step(self, name: str, **info) -> None:
        rec = {"step": name, "time": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), **info}
        self.steps.append(rec)
        self.log.info("[%s] %s %s", self.id, name, json.dumps(info, default=str) if info else "")

    def save_json(self, rel: str, obj) -> Path:
        p = self.dir / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        with open(p, "w", encoding="utf-8") as fh:
            json.dump(obj, fh, indent=2, default=str, sort_keys=True)
        return p

    def finish(self, summary: dict, data_snapshot: dict | None = None) -> dict:
        code = code_fingerprint()
        a = authors()
        manifest = {
            "run_id": self.id, "stage": self.stage, "synthetic": self.synthetic,
            "project": a["project"], "title": a["title"], "software_version": __version__,
            "authors": a["authors"], "note": a["note"], "ai_use": a["ai_use"], "licence": a["licence"],
            "started_utc": self.started.isoformat(timespec="seconds"),
            "finished_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
            "seed": self.cfg["project"]["master_seed"],
            "code_sha256": code["code_sha256"], "code_files": code["files"],
            "config_sha256": sha256_file(ROOT / "config" / "config.yaml"),
            "data_snapshot": data_snapshot or {}, "environment": environment(), "steps": self.steps,
            "audit_counts": audit.counts(), "summary": summary,
        }
        self.save_json("manifest.json", manifest)
        write_sha256sums(self.dir)
        root = folder_merkle_root(self.dir)
        run_fp = sha256_file(self.dir / "SHA256SUMS")
        (self.dir / "RUN_FINGERPRINT.txt").write_text(
            f"run_id: {self.id}\nSHA-256 of SHA256SUMS: {run_fp}\nMerkle root of all files: {root}\n", encoding="utf-8")
        index = self.base / "index.csv"
        new = not index.exists()
        with open(index, "a", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            if new:
                w.writerow(["run_id", "stage", "synthetic", "finished_utc", "run_fingerprint", "merkle_root"])
            w.writerow([self.id, self.stage, self.synthetic, manifest["finished_utc"], run_fp, root])
        self.log.info("Run finished: %s (fingerprint %s)", self.dir, run_fp[:16])
        return {"run_fingerprint": run_fp, "merkle_root": root}
