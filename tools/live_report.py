# EARLY-ACT KP26: open, preregistered early warning of food price spikes worldwide
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Monthly live results report (live/LIVE_RESULTS.md), rebuilt by the monthly routine. Outside the code fingerprint.

usage: python tools/live_report.py

Descriptive only: counts and running averages of the forecasts scored so far. The registered test of the live
stage (H1a to H4, Holm) runs once, with `python -m earlyact live-final`, after all 12 issues are scored at 3 months.
Every number here is computed from live/scores/ and live/practice_scores/; nothing is typed by hand.
"""
from __future__ import annotations

import datetime as dt
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
LIVE = ROOT / "live"
M7, M0 = "M7_ensemble_conformal", "M0_persistence"
TRIGGER = 0.5


def load(kind: str) -> pd.DataFrame:
    d = LIVE / ("scores" if kind == "counted" else "practice_scores")
    parts = []
    for f in sorted(d.glob("scores_*.csv")) if d.exists() else []:
        s = pd.read_csv(f, usecols=lambda c: c in {"series_id", "origin", "target_month", "h", "model", "y", "wis",
                                                   "cov80", "p_spike", "spike"})
        s["issue"] = f.stem.replace("scores_", "")
        parts.append(s)
    return pd.concat(parts, ignore_index=True) if parts else pd.DataFrame()


def table(s: pd.DataFrame) -> list[str]:
    if s.empty:
        return ["No forecasts are scored yet. A forecast is scored once its target month is at least two full months "
                "in the past (vintage rule), so the first 1-month scores appear in the routine run three months after the first issue (for example April 2027 for the 2027-01 issue)."]
    rows = ["| Issue | Months ahead | Forecasts | Scored | Error vs \"no change\" (main model) | Real value inside 80% range | Spikes | Warned (hits) | Missed | False alarms |",
            "|---|---|---|---|---|---|---|---|---|---|"]
    key = ["issue", "series_id", "h"]
    a = s[s["model"] == M7]
    b = s[s["model"] == M0][key + ["wis"]].rename(columns={"wis": "wis0"})
    m = a.merge(b, on=key, how="left")
    for (iss, h), g in m.groupby(["issue", "h"]):
        sc = g[g["y"].notna()]
        n = len(sc)
        if n:
            pair = sc[sc["wis0"].notna()]
            skill = 1 - pair["wis"].mean() / pair["wis0"].mean() if len(pair) and pair["wis0"].mean() > 0 else np.nan
            cov = sc["cov80"].mean()
            sp = sc["spike"] == 1
            warn = sc["p_spike"] >= TRIGGER
            vals = [f"{100 * skill:+.1f}% {'lower' if skill > 0 else 'higher'}" if np.isfinite(skill) else "n/a",
                    f"{100 * cov:.1f}%", f"{int(sp.sum()):,}", f"{int((sp & warn).sum()):,}",
                    f"{int((sp & ~warn).sum()):,}", f"{int((~sp & warn).sum()):,}"]
        else:
            vals = ["not yet"] * 6
        rows.append(f"| {iss} | {int(h)} | {len(g):,} | {n:,} | " + " | ".join(vals) + " |")
    return rows


def main() -> None:
    today = dt.datetime.now(dt.timezone.utc).date().isoformat()
    L = ["# EARLY-ACT KP26: live results so far", "",
         "**Author:** KEYUR SHAILESHKUMAR PATEL · ORCID https://orcid.org/0009-0008-5261-043X · "
         "Preregistration https://doi.org/10.17605/OSF.IO/8EYXK", "",
         f"*Rebuilt automatically on {today} by the monthly routine from the scores in `live/scores/`. "
         "Descriptive only: the registered test of the live stage runs once, after all 12 issues are scored at "
         "3 months ahead (about May 2028). Until then these numbers can still change as late prices arrive.*", "",
         "> **In easy words:** each month we publish sealed forecasts. Once the real prices are known (we wait two "
         "full months after each target month), each forecast is checked. In the column \"error vs no change\", \"lower\" means our "
         "forecasts beat simply assuming prices stay the same, and \"higher\" means they did worse. Misses and false alarms are shown "
         "as clearly as hits.", "",
         "## Counted issues (2027-01 onward)", ""]
    L += table(load("counted"))
    L += ["", "## Practice issue (2026-12, never counted)", ""]
    L += table(load("practice"))
    L += ["", "Main model: M7 (ensemble with calibrated ranges). \"No change\": M0 persistence. A warning is a spike "
          f"probability of at least {TRIGGER:.0%}. Rules: `docs/LIVE_PROTOCOL.md`; seals and OSF records: "
          "`live/issues/`, `live/practice/` and the GitHub releases."]
    reps = sorted((LIVE / "reports").glob("*.md")) if (LIVE / "reports").exists() else []
    if reps:
        L += ["", "## Issue reports (what each sealed issue forecasts, before any outcome)", ""]
        L += [f"- [{r.stem}](reports/{r.name})" + (f" ([PDF](reports/{r.stem}.pdf))" if r.with_suffix(".pdf").exists() else "")
              for r in reps]
    out = LIVE / "LIVE_RESULTS.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"written {out}")


if __name__ == "__main__":
    main()
