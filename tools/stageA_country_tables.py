# EARLY-ACT KP26: open, preregistered early warning of food price spikes worldwide
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Per-country details of one finished run, read from its forecasts_backtest.csv.gz. Outside the code fingerprint.

usage: python tools/stageA_country_tables.py <run_dir> <out_dir> [--from-month YYYY-MM]

With --from-month only forecasts whose target month (origin + h) is that month or later are counted
(2020-01 for the registered Stage A period, ISSUES #20).

Writes <out_dir>/country_details.csv: for the primary model at every horizon and country, the number of forecasts,
mean error (WIS) of the primary model and of 'no change' on the same rows, coverage of the 80% and 95% ranges,
Brier score, spikes, hits, misses, false alarms and quiet months at the registered trigger. Descriptive only (the
registered tests are in the run's own tables). The run folder is only read, never changed. The file is read in
chunks so it fits in memory.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

COLS = ["iso3", "h", "model", "series_id", "origin", "y", "spike", "p_spike", "wis", "cov80", "cov95", "brier"]


def main(run: Path, out: Path, from_month: str | None = None) -> None:
    S = json.loads((run / "tables" / "summary.json").read_text())
    pm, trig = S["primary_model"], float(S["warnings"]["trigger_probability"])
    base = "M0_persistence"
    keep = []
    for ch in pd.read_csv(run / "tables" / "forecasts_backtest.csv.gz", usecols=COLS, chunksize=2_000_000,
                          dtype={"iso3": str, "model": str, "series_id": str}):
        ch = ch[ch["model"].isin([pm, base])]
        if from_month:
            tgt = pd.to_datetime(ch["origin"]).values.astype("datetime64[M]") + ch["h"].to_numpy().astype("timedelta64[M]")
            ch = ch[tgt >= np.datetime64(from_month, "M")]
        keep.append(ch)
    d = pd.concat(keep, ignore_index=True)
    del keep
    key = ["iso3", "h", "series_id", "origin"]
    a = d[d["model"] == pm]
    b = d[d["model"] == base][key + ["y", "wis"]].rename(columns={"wis": "wis0", "y": "y0"})
    m = a.merge(b, on=key, how="left", validate="one_to_one")
    same = (m["y"] == m["y0"]) | (m["y"].isna() & m["y0"].isna())
    if not same.all():
        raise SystemExit("Pairing with 'no change' failed: target values differ.")
    sc = m[m["y"].notna()]
    rows = []
    for (c, h), g in sc.groupby(["iso3", "h"]):
        s = g[g["spike"].notna()]
        w = s["p_spike"] >= trig
        z = s["spike"] == 1
        pair = g[g["wis0"].notna()]
        rows.append({"iso3": c, "h": int(h), "forecasts": len(g), "series": g["series_id"].nunique(),
                     "wis": g["wis"].mean(), "wis_no_change": pair["wis0"].mean(),
                     "skill_vs_no_change": 1 - pair["wis"].mean() / pair["wis0"].mean() if len(pair) else np.nan,
                     "cov80": g["cov80"].mean(), "cov95": g["cov95"].mean(), "brier": s["brier"].mean(),
                     "spikes": int(z.sum()), "hits": int((z & w).sum()), "misses": int((z & ~w).sum()),
                     "false_alarms": int((~z & w).sum()), "quiet_correct": int((~z & ~w).sum())})
    out.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(out / "country_details.csv", index=False, float_format="%.10g")
    print(f"written {out / 'country_details.csv'} ({len(rows)} rows)")


if __name__ == "__main__":
    fm = sys.argv[sys.argv.index("--from-month") + 1] if "--from-month" in sys.argv else None
    main(Path(sys.argv[1]), Path(sys.argv[2]), fm)
