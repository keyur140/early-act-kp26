# EARLY-ACT KP26: open, preregistered early warning of food price spikes worldwide
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Seal a run whose results were all written but which stopped in its last step (ISSUES #19). Outside the fingerprint.

usage: python tools/finish_stopped_run.py <run_dir> <verify-run-output.json>

Used once, for runs/20261128T120014Z_confirmatory, which ran out of memory inside its own final self-check after it
had written every result. This does only what the frozen `Run.finish` step would have done, with the frozen
integrity functions: it stores the output of the frozen `python -m earlyact verify-run` as verification.json,
writes manifest.json (marked as finished by this tool), SHA256SUMS, RUN_FINGERPRINT.txt and a line in
runs/index.csv. It never changes a result file. It refuses a folder that is already sealed or lacks results.
"""
from __future__ import annotations

import collections
import datetime as dt
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

NOTE = ("This run wrote every result (all tables, summary.json, the report PDF, figures and the outlook) in one "
        "uninterrupted pass of the frozen code, then ran out of memory inside its own final self-check, which reloads "
        "the 32-million-row forecast table while the first copy is still in memory. The frozen self-check was then run "
        "on its own (python -m earlyact verify-run) and stored here as verification.json, and the folder was sealed by "
        "tools/finish_stopped_run.py with the frozen integrity functions. Not done: the demo website (site/ is empty), "
        "and the verification line was not added to summary.json or the report PDF (see verification.json). "
        "No result file was changed. See ISSUES.md #19 and docs/deviations.md #2.")


def main(run: Path, ver_file: Path) -> None:
    import csv

    from earlyact import __version__
    from earlyact.config import ROOT as PKG_ROOT, authors, load_config
    from earlyact.integrity import code_fingerprint, folder_merkle_root, sha256_file, write_sha256sums
    from earlyact.manifest import environment

    run = Path(run).resolve()
    if (run / "SHA256SUMS").exists() or (run / "RUN_FINGERPRINT.txt").exists():
        raise SystemExit(f"{run.name} is already sealed; nothing done.")
    summary = json.loads((run / "tables" / "summary.json").read_text(encoding="utf-8"))
    for need in ("tables/hypotheses.csv", "tables/forecasts_backtest.csv.gz", "reports/report.pdf"):
        if not (run / need).exists():
            raise SystemExit(f"{need} is missing; this tool only seals a run whose results were all written.")
    ver = json.loads(Path(ver_file).read_text(encoding="utf-8"))
    if ver.get("passed") != ver.get("applicable"):
        raise SystemExit(f"The frozen verifier did not pass ({ver.get('passed')} of {ver.get('applicable')}); not sealing.")
    cfg = load_config()
    code = code_fingerprint()
    if code["code_sha256"] != summary.get("code_sha256"):
        raise SystemExit("The code fingerprint now differs from the one the run used; not sealing.")

    steps = []
    for line in (run / "logs" / "run.log").read_text(encoding="utf-8").splitlines():
        m = re.match(r"(\S+ \S+) INFO \[" + re.escape(run.name) + r"\] (\w+) ?(.*)$", line)
        if m:
            info = json.loads(m[3]) if m[3].strip().startswith("{") else {}
            t = dt.datetime.strptime(m[1].split(",")[0], "%Y-%m-%d %H:%M:%S").replace(tzinfo=dt.timezone.utc)
            steps.append({"step": m[2], "time": t.isoformat(timespec="seconds"), **info})
    counts = collections.Counter(json.loads(x)["kind"] for x in (run / "logs" / "audit.jsonl").read_text().splitlines() if x.strip())
    started = dt.datetime.strptime(run.name[:16], "%Y%m%dT%H%M%SZ").replace(tzinfo=dt.timezone.utc)

    def save(rel: str, obj) -> None:
        with open(run / rel, "w", encoding="utf-8") as fh:
            json.dump(obj, fh, indent=2, default=str, sort_keys=True)

    save("verification.json", ver)
    (run / "FINISHED_SEPARATELY.md").write_text(f"# How this run folder was sealed\n\n{NOTE}\n", encoding="utf-8")
    a = authors()
    manifest = {
        "run_id": run.name, "stage": summary.get("stage"), "synthetic": summary.get("synthetic"),
        "project": a["project"], "title": a["title"], "software_version": __version__,
        "authors": a["authors"], "note": a["note"], "ai_use": a["ai_use"], "licence": a["licence"],
        "started_utc": started.isoformat(timespec="seconds"),
        "finished_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "seed": cfg["project"]["master_seed"],
        "code_sha256": code["code_sha256"], "code_files": code["files"],
        "config_sha256": sha256_file(PKG_ROOT / "config" / "config.yaml"),
        "data_snapshot": summary.get("data_snapshot") or {}, "environment": environment(), "steps": steps,
        "audit_counts": dict(counts), "summary": summary,
        "finished_by": "tools/finish_stopped_run.py (ISSUES #19)", "finish_note": NOTE,
    }
    save("manifest.json", manifest)
    write_sha256sums(run)
    root = folder_merkle_root(run)
    run_fp = sha256_file(run / "SHA256SUMS")
    (run / "RUN_FINGERPRINT.txt").write_text(
        f"run_id: {run.name}\nSHA-256 of SHA256SUMS: {run_fp}\nMerkle root of all files: {root}\n", encoding="utf-8")
    index = run.parent / "index.csv"
    with open(index, "a", newline="", encoding="utf-8") as fh:
        csv.writer(fh).writerow([run.name, summary.get("stage"), summary.get("synthetic"), manifest["finished_utc"], run_fp, root])
    print(json.dumps({"run": run.name, "run_fingerprint": run_fp, "merkle_root": root, "steps": len(steps)}))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
