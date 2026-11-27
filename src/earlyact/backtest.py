# EARLY-ACT KP26: open, preregistered early warning of food price spikes worldwide
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: MIT
"""Rolling-origin test: refit once a year on what was known at that time, forecast the next 12 origins.

At a refit for year Y the models see only rows whose target month is December of year Y - 1 or earlier,
so no forecast is ever scored with a model that saw its answer. The conformal step (M7) for origin L uses
only M6 forecasts whose real values were already known at L.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import audit
from .config import month
from .models.core import LADDER, conformal_adjust, fit_predict_block, spike_probability


def run_backtest(design: pd.DataFrame, cfg: dict, start: str, end: str, horizons=None, seed: int | None = None,
                 extra_variants: bool = True, log=print) -> pd.DataFrame:
    """Return a long table: one row per (series, origin, horizon, model) with quantiles, outcome and scores."""
    qs = np.asarray(cfg["quantiles"])
    horizons = horizons or cfg["target"]["horizons"]
    seed = cfg["project"]["master_seed"] if seed is None else seed
    start_m, end_m = month(start), month(end)
    years = sorted({t.year for t in pd.date_range(start_m, end_m, freq="MS")})
    cc = cfg["models"]["conformal"]
    frames = []
    for h in horizons:
        hist_m6 = []  # past out-of-sample M6 forecasts for conformal calibration
        for y in years:
            fit_end = pd.Timestamp(f"{y - 1}-12-01")
            test = design[(design["origin"].dt.year == y) & (design["origin"] >= start_m) & (design["origin"] <= end_m)]
            test = test[test["origin"] + pd.DateOffset(months=h) <= end_m]
            if test.empty:
                continue
            train = design[design["origin"] + pd.DateOffset(months=h) <= fit_end]
            preds = fit_predict_block(train, test, h, cfg, seed=seed + y * 10 + h)
            if extra_variants and h == cfg["target"]["primary_horizon"]:
                nr = fit_predict_block(train, test, h, cfg, seed=seed + y * 10 + h, use_rain=False,
                                       which=("M4_boosted_trees",))
                if "M4_boosted_trees" in nr:
                    preds["M4_boosted_trees_no_rain"] = nr["M4_boosted_trees"]
            log(f"  h={h} year={y}: trained on {len(train):,} rows, forecast {len(test):,} rows, models {len(preds)}")
            if "M6_ensemble" in preds:
                m6 = preds["M6_ensemble"]
                m7 = np.empty_like(m6)
                calib = pd.concat(hist_m6) if hist_m6 else None
                for L, idx in test.groupby("origin").indices.items():
                    if calib is not None:
                        lo = L - pd.DateOffset(months=cc["calibration_months"] + h)
                        sel = calib[(calib["origin"] + pd.DateOffset(months=h) <= L) & (calib["origin"] > lo)]
                    else:
                        sel = None
                    if sel is None or len(sel) < cc["min_calibration_points"]:
                        m7[idx] = m6[idx]
                        audit.log("conformal_skipped", h=h, origin=str(L.date()),
                                  n=0 if sel is None else len(sel))
                        continue
                    m7[idx] = conformal_adjust(m6[idx], np.vstack(sel["q"].to_numpy()), sel["y"].to_numpy(),
                                               sel["sd"].to_numpy(), test[f"hist_sd_{h}"].to_numpy()[idx], qs,
                                               cc["min_calibration_points"])
                preds["M7_ensemble_conformal"] = m7
                ok = np.isfinite(test[f"y_{h}"].to_numpy())
                hist_m6.append(pd.DataFrame({"origin": test["origin"].to_numpy()[ok], "y": test[f"y_{h}"].to_numpy()[ok],
                                             "sd": test[f"hist_sd_{h}"].to_numpy()[ok],
                                             "q": list(m6[ok])}))
            for name, q in preds.items():
                frames.append(_long(test, h, name, q, qs))
    if not frames:
        return pd.DataFrame()
    out = pd.concat(frames, ignore_index=True)
    return score_rows(out, cfg)


def _long(test: pd.DataFrame, h: int, name: str, q: np.ndarray, qs) -> pd.DataFrame:
    d = pd.DataFrame({"series_id": test["series_id"].to_numpy(), "iso3": test["iso3"].to_numpy(),
                      "market_id": test["market_id"].to_numpy(), "commodity": test["commodity"].to_numpy(),
                      "origin": test["origin"].to_numpy(), "h": h, "model": name,
                      "y": test[f"y_{h}"].to_numpy(), "spike": test[f"spike_{h}"].to_numpy(),
                      "thr": test[f"spike_thr_{h}"].to_numpy(), "sd": test[f"hist_sd_{h}"].to_numpy(),
                      "lp": test["lp"].to_numpy()})
    if f"clim_p_{h}" in test.columns:
        d["clim_p"] = test[f"clim_p_{h}"].to_numpy()
    for j, tau in enumerate(qs):
        d[f"q{tau:g}"] = q[:, j]
    return d


def qcols(qs) -> list[str]:
    return [f"q{t:g}" for t in qs]


def model_spike_probability(df: pd.DataFrame, qs) -> np.ndarray:
    """P(spike) read from each model's forecast quantiles. For M2 (climatology) it is the series' own past
    spike rate (column clim_p), which is what hypothesis H2 compares against (issue log #8)."""
    p = spike_probability(df[qcols(qs)].to_numpy(), df["thr"].to_numpy(), qs)
    if "clim_p" in df.columns:
        c = pd.to_numeric(df["clim_p"], errors="coerce").to_numpy(dtype=float)
        m2 = (df["model"].to_numpy() == "M2_drift_climatology") & np.isfinite(c)
        p[m2] = np.round(np.clip(c[m2], 0.001, 0.999), 10)
    return p


def score_rows(df: pd.DataFrame, cfg: dict, recompute_p: bool = True) -> pd.DataFrame:
    """Add scores. recompute_p=False keeps the probabilities already in df (live: score what was published)."""
    from .metrics import coverage, wis
    qs = np.asarray(cfg["quantiles"])
    Q = df[qcols(qs)].to_numpy()
    if recompute_p or "p_spike" not in df.columns:
        df["p_spike"] = model_spike_probability(df, qs)
    ok = np.isfinite(df["y"].to_numpy())
    y = df["y"].to_numpy()
    w = np.full(len(df), np.nan)
    w[ok] = wis(Q[ok], y[ok], qs)
    df["wis"] = w
    for lvl in (0.5, 0.8, 0.9, 0.95):
        c = np.full(len(df), np.nan)
        c[ok] = coverage(Q[ok], y[ok], qs, lvl)
        df[f"cov{int(lvl * 100)}"] = c
    df["brier"] = np.where(np.isfinite(df["spike"]), (df["p_spike"] - df["spike"]) ** 2, np.nan)
    df["abs_err"] = np.abs(df[f"q{0.5:g}"] - df["y"])
    df["dir_right"] = np.where(ok & (np.abs(y) > 1e-9) & (np.abs(df[f"q{0.5:g}"].to_numpy()) > 1e-12), (np.sign(df[f"q{0.5:g}"]) == np.sign(y)).astype(float), np.nan)
    return df


LADDER_ALL = LADDER + ["M4_boosted_trees_no_rain"]
