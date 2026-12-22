# EARLY-ACT KP26: open, preregistered early warning of food price spikes worldwide
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# SPDX-License-Identifier: AGPL-3.0-only
"""Temporary test: the registered CHIRPS download, all months, real markets, with its errors printed."""
import json
import sys
import time
from pathlib import Path

from earlyact.data import sources as s

out = Path("/tmp/rain"); (out / "rain").mkdir(parents=True, exist_ok=True)
t0 = time.time()
print("wfp", [r.get("status") for r in s.fetch_wfp(out / "wfp", list(range(2005, 2027)))], f"{time.time() - t0:.0f} s", flush=True)
mk = s.wfp_markets(out / "wfp", None)
print("markets", len(mk), flush=True)
orig, n, bad = s._chirps_month, [0], [0]


def watch(y, m, pts):
    t = time.time(); r = orig(y, m, pts); n[0] += 1
    if r[2]:
        bad[0] += 1
    if n[0] % 40 == 1 or (r[2] and bad[0] <= 5):
        print(f"{time.time() - t0:.0f} s: {n[0]} months, {bad[0]} failed; {r[0]} took {time.time() - t:.1f} s {r[2] or 'ok'}", flush=True)
    return r


s._chirps_month = watch
t1 = time.time()
log = s.fetch_chirps_points(out / "rain", mk, 1990, "2026-10")
print(json.dumps(log), f"rain {time.time() - t1:.0f} s")
f = out / "rain" / "chirps_points.csv"
if f.exists():
    print("chirps_points.csv sha256", s.sha256_file(f))
