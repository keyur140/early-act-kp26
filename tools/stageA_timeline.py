# EARLY-ACT KP26: open, preregistered early warning of food price spikes worldwide
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Write results/stageA/timeline.json: when the plan was registered on OSF, and when each Stage A start began.

usage: python tools/stageA_timeline.py <runs_dir> [--out results/stageA/timeline.json]

The registration time is read from the public OSF API (no token needed; OSF_TOKEN is used if set, never printed).
Each confirmatory run's start is its folder time stamp (UTC) and the first line of its run.log. The tool stops if
any Stage A start is not after the registration time.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import sys
import urllib.request
from pathlib import Path

REG = "8eyxk"


def main(runs: Path, out: Path) -> None:
    h = {"Authorization": f"Bearer {os.environ['OSF_TOKEN']}"} if os.environ.get("OSF_TOKEN") else {}
    a = json.load(urllib.request.urlopen(urllib.request.Request(f"https://api.osf.io/v2/registrations/{REG}/", headers=h),
                                         timeout=60))["data"]["attributes"]
    reg = dt.datetime.fromisoformat(a["date_registered"]).replace(tzinfo=dt.timezone.utc)
    starts = []
    for d in sorted(Path(runs).glob("*_confirmatory")):
        t0 = dt.datetime.strptime(d.name[:16], "%Y%m%dT%H%M%SZ").replace(tzinfo=dt.timezone.utc)
        log = d / "logs" / "run.log"
        first = log.read_text(encoding="utf-8").splitlines()[0][:19] if log.exists() and log.stat().st_size else None
        sealed = (d / "RUN_FINGERPRINT.txt").exists()
        starts.append({"run": d.name, "started_utc": t0.isoformat(timespec="seconds"),
                       "first_log_line_utc": first, "sealed": sealed,
                       "hours_after_registration": round((t0 - reg).total_seconds() / 3600, 2)})
        if t0 <= reg:
            raise SystemExit(f"{d.name} started before the OSF registration; stop and find out why.")
    res = {"osf_registration": f"https://osf.io/{REG}/", "registered_utc": reg.isoformat(timespec="seconds"),
           "public": a.get("public"), "withdrawn": a.get("withdrawn"), "stage_a_starts": starts}
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    o = Path(sys.argv[sys.argv.index("--out") + 1]) if "--out" in sys.argv else Path("results/stageA/timeline.json")
    main(Path(sys.argv[1]), o)
