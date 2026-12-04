# EARLY-ACT KP26: open, preregistered early warning of food price spikes worldwide
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Helpers for the monthly live routine (.github/workflows/live-monthly.yml). Outside the code fingerprint.

usage:
  python tools/live_cycle.py plan [--today YYYY-MM-DD]   decide this month's job; prints key=value lines
  python tools/live_cycle.py check-code                  stop unless the code fingerprint is the registered one
  python tools/live_cycle.py score                       score every sealed issue under the vintage rule
  python tools/live_cycle.py record <snapshot-folder>    write the small public record (summary, snapshot sums)

Rules applied here, all from the preregistration (section 2.2, 3.5) and docs/LIVE_PROTOCOL.md:
- The practice issue is 2026-12 (never counted). Counted issues start in the first live month: 2027-01 if the
  registration was public by 2026-12-31, otherwise the first month after it became public.
- Exactly 12 counted issues; a month that cannot be issued is skipped, within at most 3 extra months.
- An issue folder that exists is never re-made (the issue command also refuses).
- Vintage rule: a forecast for target month T is scored only with a snapshot fetched on or after the first day of
  the month T + 3 (at least 2 full months after the end of T). The frozen `score` command scores every target that
  has a price, so the rule is applied here by giving it only the prices of target months that are old enough
  (ISSUES.md #16). The first valid scoring of each forecast is kept by the frozen code.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
LIVE = ROOT / "live"
PRACTICE_MONTH = "2026-12"
N_ISSUES, EXTRA_MONTHS = 12, 3


def _ym(d: dt.date) -> str:
    return f"{d.year:04d}-{d.month:02d}"


def _add_months(ym: str, k: int) -> str:
    y, m = map(int, ym.split("-"))
    t = y * 12 + (m - 1) + k
    return f"{t // 12:04d}-{t % 12 + 1:02d}"


def _lock() -> dict:
    import yaml
    return yaml.safe_load((ROOT / "config" / "prereg_lock.yaml").read_text()) or {}


def first_live_month(lock: dict) -> str | None:
    reg = str(lock.get("registered_on") or "")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", reg):
        return None
    if reg <= "2026-12-31":
        return "2027-01"
    return _add_months(reg[:7], 1)


def sealed(kind: str) -> list[str]:
    d = LIVE / kind
    return sorted(p.name for p in d.iterdir() if p.is_dir() and (p / "ISSUE_ROOT.txt").exists()) if d.exists() else []


def plan(today: dt.date) -> dict:
    lock = _lock()
    month = _ym(today)
    first = first_live_month(lock)
    counted, practice = sealed("issues"), sealed("practice")
    out = {"month": month, "mode": "none", "reason": "", "first_live_month": first or "",
           "counted_sealed": len(counted), "practice_sealed": len(practice),
           "score": "yes" if (counted or practice) else "no"}
    if not lock.get("osf_url") or first is None:
        out["reason"] = "not registered: config/prereg_lock.yaml has no OSF registration"
    elif month == PRACTICE_MONTH and month < first:
        out.update(mode="practice" if month not in practice else "none",
                   reason="practice issue (never counted)" if month not in practice else "practice issue already sealed")
    elif month < first:
        out["reason"] = f"before the first live month {first}"
    elif month in counted:
        out["reason"] = f"issue {month} already sealed"
    elif len(counted) >= N_ISSUES:
        out["reason"] = f"all {N_ISSUES} issues are sealed; next: scoring, then live-final when the protocol allows"
    elif month > _add_months(first, N_ISSUES - 1 + EXTRA_MONTHS):
        out["reason"] = "past the last allowed month (12 issues plus 3 extra months); record in docs/deviations.md"
    else:
        out.update(mode="counted", reason=f"counted issue {len(counted) + 1} of {N_ISSUES}")
    # which sealed issue the website shows: this month's new one, else the newest counted, else the newest practice
    site = month if out["mode"] != "none" else (counted[-1] if counted else (practice[-1] if practice else ""))
    out["site_issue"] = site
    out["site_practice"] = "yes" if (site and (out["mode"] == "practice" or (out["mode"] == "none" and not counted))) else "no"
    return out


def check_code() -> None:
    from earlyact.integrity import code_fingerprint
    reg = _lock().get("code_sha256")
    now = code_fingerprint()["code_sha256"]
    print(f"code fingerprint {now}\nregistered       {reg}")
    if reg and now != reg:
        raise SystemExit("The code fingerprint differs from the registered one. Stop and find out why "
                         "(docs/LIVE_PROTOCOL.md, 'If something goes wrong').")


def snapshot_date(snap: Path) -> dt.date:
    m = re.match(r"(\d{4})(\d{2})(\d{2})T", snap.name)
    if not m:
        raise SystemExit(f"Cannot read the fetch date from the snapshot name {snap.name}")
    return dt.date(int(m[1]), int(m[2]), int(m[3]))


def score_all() -> None:
    import pandas as pd
    from earlyact.config import load_config
    from earlyact.data.harmonise import load_snapshot
    from earlyact.data.sources import latest_snapshot, snapshot_info
    from earlyact.features import build_design
    from earlyact import live

    todo = [(m, False) for m in sealed("issues")] + [(m, True) for m in sealed("practice")]
    if not todo:
        print("No sealed issue to score.")
        return
    cfg = load_config()
    snap = latest_snapshot()
    fetched = snapshot_date(snap)
    last_target = _add_months(_ym(fetched), -3)        # T + 3 months <= fetch month
    print(f"Snapshot {snap.name} fetched {fetched}: targets up to {last_target} may be scored (vintage rule)")
    design = build_design(load_snapshot(snap, cfg, "live"), cfg)
    design = design[design["origin"] <= pd.Timestamp(last_target + "-01")]
    for m, practice in todo:
        live.score(m, design, cfg, snapshot_info(snap), practice=practice)


def record(snap: Path) -> None:
    """Small public files kept in git: snapshot checksums and a scoreboard summary (counts only)."""
    import pandas as pd
    snap = Path(snap)
    d = LIVE / "snapshots"
    d.mkdir(parents=True, exist_ok=True)
    (d / f"{snap.name}_SHA256SUMS").write_bytes((snap / "SHA256SUMS").read_bytes())
    rows = []
    for kind, sdir in (("counted", LIVE / "scores"), ("practice", LIVE / "practice_scores")):
        for f in sorted(sdir.glob("scores_*.csv")) if sdir.exists() else []:
            s = pd.read_csv(f, usecols=lambda c: c in {"h", "model", "y", "scored_with_snapshot"})
            for h, g in s.groupby("h"):
                rows.append({"kind": kind, "issue": f.stem.replace("scores_", ""), "h": int(h),
                             "forecasts": len(g), "scored": int(g["y"].notna().sum())})
    if rows:
        pd.DataFrame(rows).to_csv(LIVE / "scoring_progress.csv", index=False)
    print(json.dumps({"snapshot": snap.name, "progress_rows": len(rows)}))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("plan")
    p.add_argument("--today")
    sub.add_parser("check-code")
    sub.add_parser("score")
    r = sub.add_parser("record")
    r.add_argument("snapshot")
    a = ap.parse_args()
    if a.cmd == "plan":
        res = plan(dt.date.fromisoformat(a.today) if a.today else dt.datetime.now(dt.timezone.utc).date())
        for k, v in res.items():
            print(f"{k}={v}")
    elif a.cmd == "check-code":
        check_code()
    elif a.cmd == "score":
        score_all()
    else:
        record(Path(a.snapshot))
