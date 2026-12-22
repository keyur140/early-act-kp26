# EARLY-ACT KP26: open, preregistered early warning of food price spikes worldwide
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""The monthly routine's data download: the registered `fetch`, made reliable on GitHub. Outside the code fingerprint.

usage: python tools/live_fetch.py

It runs the frozen earlyact.data.sources.fetch_all, so the sources, the files and the values are the registered ones.
Only the way the rainfall is asked for changes (ISSUES.md #27):

- CHIRPS (main source) is read in 10 MB pieces. The default 16 KB pieces mean many small requests per map, and the
  server refuses a computer that asks too often (HTTP 429). Months that fail are asked for again, in rounds, within CHIRPS_MINUTES.
- NASA POWER (backup) is asked for a few places at a time instead of one at a time, so that it fits in the time limit
  of a GitHub job, and places without an answer are asked for again. The file is the same, line by line.

The registered rule does not change: CHIRPS if every month could be read, otherwise ALL points use POWER, never mixed.
The rainfall source that was used is printed and written to live/snapshots/<snapshot>_sources.json.
"""
from __future__ import annotations

import concurrent.futures as cf
import json
import os
import sys
import tempfile
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

READ_SETTINGS = {                                   # GDAL reads these; set before rasterio is imported
    "CPL_VSIL_CURL_CHUNK_SIZE": str(10 * 1024 * 1024),
    "CPL_VSIL_CURL_CACHE_SIZE": str(512 * 1024 * 1024),
    "CPL_VSIL_CURL_NON_CACHED": "/vsicurl/https://data.chc.ucsb.edu",   # a failed read is not remembered
    "GDAL_HTTP_CONNECTTIMEOUT": "30",
    "GDAL_HTTP_LOW_SPEED_TIME": "60",               # give up on a connection that has gone silent
    "GDAL_HTTP_LOW_SPEED_LIMIT": "1000",
    "GDAL_HTTP_MAX_RETRY": "3",
}
CHIRPS_MINUTES = 150       # then the backup; leaves time for it and for sealing within the job's 340 minutes
PAUSE_SECONDS = 180        # between rounds, so a busy server can recover
STOP_ROUND_AFTER = 6       # failures in a row: the server is not answering, so end this round early
POWER_THREADS = 4
POWER_PASSES = 4           # places without an answer are asked for again, up to 3 times

RAIN = {"chirps_points.csv": "CHIRPS v3.0 (5 km)", "power_points.csv": "NASA POWER (backup, about 50 km)"}


def chirps_in_rounds(sources, minutes: float = CHIRPS_MINUTES, pause: float = PAUSE_SECONDS,
                     clock=time.monotonic, sleep=time.sleep):
    """The frozen CHIRPS download, repeated for the months that failed (it keeps the finished ones itself)."""
    fetch, read_month = sources.fetch_chirps_points, sources._chirps_month

    def run(dest, markets, first_year, last_month, **kw):
        end, lock, state = clock() + minutes * 60, threading.Lock(), {"bad": 0}

        def month(y, m, pts):
            if state["bad"] >= STOP_ROUND_AFTER or clock() > end:
                return f"{y}-{m:02d}", None, "not tried in this round"
            r = read_month(y, m, pts)
            with lock:
                state["bad"] = state["bad"] + 1 if r[1] is None else 0
            return r

        sources._chirps_month = month
        rounds = 0
        try:
            while True:
                rounds, state["bad"] = rounds + 1, 0
                log = fetch(dest, markets, first_year, last_month, **kw)
                e = log[0]
                print(f"CHIRPS round {rounds}: {e['months_ok']} of {e['months_requested']} months read, "
                      f"{e['months_failed']} missing {list(e['errors'].items())[:2] or ''}", file=sys.stderr, flush=True)
                if not e["months_failed"] or clock() + pause > end:
                    break
                sleep(pause)
        finally:
            sources._chirps_month = read_month
        e["rounds"] = rounds
        return log
    return run


def power_in_parallel(sources, threads: int = POWER_THREADS, passes: int = POWER_PASSES, pause: float = PAUSE_SECONDS,
                      sleep=time.sleep):
    """The frozen NASA POWER download, run on slices of the places, `threads` at a time. Places that got no answer are
    asked for again. The text of each place is kept as the frozen code wrote it and joined in the frozen order."""
    fetch = sources.fetch_power_points

    def run(dest, markets, first_year, last_year):
        pts = markets[["lat_r", "lon_r"]].drop_duplicates().reset_index(drop=True)
        order = [f"{float(a)},{float(b)}" for a, b in zip(pts.lat_r, pts.lon_r)]
        head, lines = "", {}                        # place -> its lines
        for n in range(1, passes + 1):
            todo = pts[[k not in lines for k in order]]
            if todo.empty:
                break
            if n > 1:
                print(f"NASA POWER: {len(todo)} of {len(pts)} places without an answer, asking again", file=sys.stderr,
                      flush=True)
                sleep(pause)
            slices = [todo.iloc[i:i + 25] for i in range(0, len(todo), 25)]
            with tempfile.TemporaryDirectory() as tmp:
                dirs = [Path(tmp) / f"{i:05d}" for i in range(len(slices))]
                for d in dirs:
                    d.mkdir()
                with cf.ThreadPoolExecutor(max_workers=threads) as ex:
                    list(ex.map(lambda a: fetch(a[0], a[1], first_year, last_year), zip(dirs, slices)))
                for d in dirs:
                    f = d / "power_points.csv"
                    if f.exists():
                        head, *body = f.read_text(encoding="utf-8").splitlines(keepends=True)
                        for x in body:
                            lines.setdefault(",".join(x.split(",")[1:3]), []).append(x)
        found = [k for k in order if k in lines]
        if len(found) != len(lines):
            raise RuntimeError("NASA POWER returned a place that was not asked for")
        if found:
            with open(Path(dest) / "power_points.csv", "w", encoding="utf-8", newline="") as out:
                out.write(head)
                out.writelines(x for k in found for x in lines[k])
        return [{"source": "power", "points": len(pts), "errors": len(pts) - len(found),
                 "rows": sum(len(v) for v in lines.values()), "passes": n if todo.shape[0] else n - 1}]
    return run


def rain_source(snap: Path) -> str:
    """The source the registered code will use: the same order as earlyact.data.harmonise.read_rain."""
    return next((label for name, label in RAIN.items() if (Path(snap) / "rain" / name).exists()), "none")


def sources_record(snap: Path) -> dict:
    """Small public note of what this snapshot is made of, from its own fetch log."""
    from earlyact.data.sources import snapshot_info
    log = json.loads((snap / "fetch_log.json").read_text())
    rain = [e for e in log["entries"] if e.get("source") in ("chirps", "power")]
    failed = [e for e in log["entries"] if e.get("status") == "failed"]
    return {"snapshot": snap.name, "snapshot_sha256": snapshot_info(snap)["snapshot_sha256"],
            "started_utc": log["started_utc"], "finished_utc": log.get("finished_utc"),
            "rain_source": rain_source(snap), "rain_log": rain, "failed_sources": failed}


def main() -> None:
    for k, v in READ_SETTINGS.items():
        os.environ.setdefault(k, v)
    from earlyact.config import load_config
    from earlyact.data import sources
    sources.fetch_chirps_points = chirps_in_rounds(sources)
    sources.fetch_power_points = power_in_parallel(sources)
    snap = sources.fetch_all(load_config())
    rec = sources_record(snap)
    out = ROOT / "live" / "snapshots"
    out.mkdir(parents=True, exist_ok=True)
    (out / f"{snap.name}_sources.json").write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")
    if not rec["rain_source"].startswith("CHIRPS"):
        print(f"::warning::CHIRPS could not be read completely. Rainfall source of this snapshot: {rec['rain_source']}",
              file=sys.stderr)
    for e in rec["failed_sources"]:
        print(f"::warning::Source {e['source']} failed: {e.get('error')}", file=sys.stderr)
    print(json.dumps({**sources.snapshot_info(snap), "rain_source": rec["rain_source"]}, indent=2))


if __name__ == "__main__":
    main()
