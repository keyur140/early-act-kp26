# EARLY-ACT KP26: open, preregistered early warning of food price spikes worldwide
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: MIT
"""Future-data guard (from MEWS, adapted).

Pick three random cut-off months. Change every value AFTER each cut-off (prices x50 + 7, rainfall turned
negative, conflict x50, currency x50, world index x50) and rebuild the forecast table. If any feature for an
origin at or before the cut-off moves, some feature can see the future: the run stops, because a leak would
make any method look brilliant. Targets (the future prices being predicted) are excluded from the check.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import audit
from .features import H_FEATURES, build_design, feature_columns


def _perturb(tables: dict, t0: pd.Timestamp) -> dict:
    t2 = {k: (v.copy() if isinstance(v, pd.DataFrame) else v) for k, v in tables.items()}
    for name, col, fn in (("prices", "price", lambda x: x * 50 + 7), ("fx", "lcu_per_usd", lambda x: x * 50 + 7),
                          ("conflict", "events", lambda x: x * 50 + 7), ("conflict", "fatalities", lambda x: x * 50 + 7),
                          ("global", "cereals_index", lambda x: x * 50 + 7), ("rain", "rain_mm", lambda x: -x - 99)):
        df = t2.get(name)
        if isinstance(df, pd.DataFrame) and len(df) and col in df:
            m = pd.to_datetime(df["month"]) > t0
            df.loc[m, col] = fn(df.loc[m, col])
    return t2


def leakage_audit(tables: dict, cfg: dict, seed: int, n_points: int = 3, inject_leak: bool = False) -> dict:
    d1 = build_design(tables, cfg, inject_leak=inject_leak)
    origins = np.sort(d1["origin"].unique())
    rng = np.random.default_rng(seed)
    lo, hi = int(len(origins) * 0.3), int(len(origins) * 0.8)
    picks = sorted(pd.Timestamp(origins[i]) for i in rng.choice(np.arange(lo, hi), size=n_points, replace=False))
    cols = sorted({c for h in cfg["target"]["horizons"] for c in feature_columns(d1, h)}
                  | {f"spike_thr_{h}" for h in cfg["target"]["horizons"]}
                  | {f"clim_p_{h}" for h in cfg["target"]["horizons"]})
    points, ok_all = [], True
    for t0 in picks:
        d2 = build_design(_perturb(tables, t0), cfg, inject_leak=inject_leak)
        a = d1[d1["origin"] <= t0].set_index(["series_id", "origin"])[cols].sort_index()
        b = d2[d2["origin"] <= t0].set_index(["series_id", "origin"])[cols].sort_index()
        b = b.reindex(a.index)
        diff = ~np.isclose(a.to_numpy(float), b.to_numpy(float), equal_nan=True, rtol=1e-9, atol=1e-12)
        bad = sorted({cols[j] for j in np.nonzero(diff.any(axis=0))[0]})
        ok = not bad
        ok_all &= ok
        points.append({"cutoff": str(t0.date()), "rows_checked": int(len(a)), "passed": ok, "leaky_features": bad})
    res = {"passed": bool(ok_all), "points": points, "features_checked": cols}
    audit.log("guard_future_data", passed=res["passed"], points=points)
    return res


__all__ = ["leakage_audit", "H_FEATURES"]
