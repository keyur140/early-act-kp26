# EARLY-ACT KP26: open, preregistered early warning of food price spikes worldwide
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: MIT
"""Forecast design: one row per (price series, origin month), with past-only features and future targets.

Time convention. The ORIGIN month L is the latest month whose price is known when the forecast is made.
A forecast "h months ahead" is for month L + h. In the live study a forecast issued in month I uses
L = I - 1 (prices are published with a one-month delay), so "3 months ahead" is the month I + 2.

Every feature uses data from month L or earlier only. Every "normal" (seasonal price pattern, rainfall
normal, a series' usual size of change) is computed from EARLIER data only (MEWS issue 12: a fixed
2009-2013 weather normal leaked later weather into earlier rows). The future-data guard (guards.py)
checks this on every run.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import audit

BASE_FEATURES = ["d1", "d3", "d6", "d12", "vol12", "dev_ma12", "country_d3", "commodity_d3", "fx_d1", "fx_d3",
                 "global_d3", "conflict_ev3", "conflict_fat3", "conflict_chg", "rain_z3", "rain_z1",
                 "month_sin", "month_cos", "n_hist"]
H_FEATURES = ["sexp", "snaive", "hist_mean", "hist_sd"]


def _expanding_mean_sd(x: np.ndarray, min_n: int) -> tuple[np.ndarray, np.ndarray]:
    """Row-wise expanding mean and SD along time (axis 1) ignoring NaN; NaN where fewer than min_n values."""
    ok = np.isfinite(x)
    v = np.where(ok, x, 0.0)
    n = np.cumsum(ok, axis=1)
    s1 = np.cumsum(v, axis=1)
    s2 = np.cumsum(v * v, axis=1)
    with np.errstate(invalid="ignore", divide="ignore"):
        mean = s1 / n
        var = (s2 - n * mean * mean) / (n - 1)
    sd = np.sqrt(np.clip(var, 0, None))
    bad = n < min_n
    mean[bad] = np.nan
    sd[bad] = np.nan
    return mean, sd


def _shift(a: np.ndarray, k: int) -> np.ndarray:
    """a[:, t - k] placed at t (k > 0 looks back, k < 0 looks forward)."""
    out = np.full_like(a, np.nan)
    if k > 0:
        out[:, k:] = a[:, :-k]
    elif k < 0:
        out[:, :k] = a[:, -k:]
    else:
        out[:] = a
    return out


def _rolling_sum(a: np.ndarray, w: int) -> np.ndarray:
    out = np.zeros_like(a)
    for k in range(w):
        out += np.nan_to_num(_shift(a, k))
    return out


def price_matrix(prices: pd.DataFrame, cfg: dict, through=None) -> tuple[np.ndarray, pd.DataFrame, pd.DatetimeIndex]:
    """Series x month matrix of log prices. `through` extends the months (live issues: up to the origin month)."""
    end = max(prices["month"].max(), pd.Timestamp(through)) if through is not None else prices["month"].max()
    months = pd.date_range(prices["month"].min(), end, freq="MS")
    meta = prices.drop_duplicates("series_id").set_index("series_id").sort_index()
    piv = (prices.assign(lp=np.log(prices["price"])).pivot_table(index="series_id", columns="month", values="lp")
           .reindex(index=meta.index, columns=months))
    lp = piv.to_numpy(dtype=float)
    # Fill short gaps by carrying the last value forward (at most max_gap_fill_months), never backward.
    filled = lp.copy()
    gap = cfg["unit"]["max_gap_fill_months"]
    last = np.full(lp.shape[0], np.nan)
    run = np.zeros(lp.shape[0], dtype=int)
    for t in range(lp.shape[1]):
        col = lp[:, t]
        obs = np.isfinite(col)
        run = np.where(obs, 0, run + 1)
        last = np.where(obs, col, last)
        filled[:, t] = np.where(obs, col, np.where(run <= gap, last, np.nan))
    return filled, meta.reset_index(), months


def build_design(tables: dict, cfg: dict, inject_leak: bool = False, through=None) -> pd.DataFrame:
    prices = tables["prices"]
    lp, meta, months = price_matrix(prices, cfg, through)
    S, T = lp.shape
    H = cfg["target"]["horizons"]
    minc = cfg["target"]["min_changes_for_threshold"]
    lag = cfg["publication_lag_months"]
    feats: dict[str, np.ndarray] = {}

    d1 = lp - _shift(lp, 1)
    for k in (1, 3, 6, 12):
        feats[f"d{k}"] = lp - _shift(lp, k)
    sq = np.zeros((S, T))
    cnt = np.zeros((S, T))
    for k in range(12):
        x = _shift(d1, k)
        ok = np.isfinite(x)
        sq += np.where(ok, x * x, 0)
        cnt += ok
    with np.errstate(invalid="ignore", divide="ignore"):
        feats["vol12"] = np.where(cnt >= 6, np.sqrt(sq / cnt), np.nan)
    ma = np.zeros((S, T))
    mc = np.zeros((S, T))
    for k in range(12):
        x = _shift(lp, k)
        ma += np.nan_to_num(x)
        mc += np.isfinite(x)
    with np.errstate(invalid="ignore", divide="ignore"):
        feats["dev_ma12"] = lp - np.where(mc >= 6, ma / mc, np.nan)
    n_hist = np.cumsum(np.isfinite(lp), axis=1).astype(float)
    feats["n_hist"] = n_hist

    # Cross-sectional context: country and commodity medians of the 3-month change (same month, all known).
    d3 = feats["d3"]
    for key, col in (("country_d3", "iso3"), ("commodity_d3", "commodity")):
        out = np.full((S, T), np.nan)
        for _, idx in meta.groupby(col).indices.items():
            with np.errstate(all="ignore"):
                import warnings
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore", RuntimeWarning)
                    med = np.nanmedian(d3[idx], axis=0)
            out[idx] = med
        feats[key] = out

    # Currency: country exchange rate (local currency per USD), log changes.
    fx = tables.get("fx", pd.DataFrame())
    fx_off = lag["fx"] - lag["prices"]
    if len(fx):
        fpiv = (fx.assign(l=np.log(fx["lcu_per_usd"])).pivot_table(index="iso3", columns="month", values="l")
                .reindex(columns=months))
        fl = fpiv.reindex(meta["iso3"]).to_numpy(dtype=float)
        fl = _shift(fl, fx_off) if fx_off else fl
        feats["fx_d1"] = fl - _shift(fl, 1)
        feats["fx_d3"] = fl - _shift(fl, 3)
    else:
        feats["fx_d1"] = feats["fx_d3"] = np.full((S, T), np.nan)

    # Global cereal prices (FAO index), log 3-month change.
    g = tables.get("global", pd.DataFrame())
    if len(g):
        gs = g.set_index("month")["cereals_index"].reindex(months).to_numpy(dtype=float)
        gl = np.log(gs)
        go = lag["global_index"] - lag["prices"]
        gl2 = _shift(gl[None, :], go)[0] if go else gl
        gd3 = gl2 - _shift(gl2[None, :], 3)[0]
        feats["global_d3"] = np.tile(gd3, (S, 1))
    else:
        feats["global_d3"] = np.full((S, T), np.nan)

    # Conflict within the radius of each market, last 3 months.
    c = tables.get("conflict", pd.DataFrame())
    w = cfg["features"]["conflict_window_months"]
    if len(c):
        cev = (c.pivot_table(index="market_id", columns="month", values="events", aggfunc="sum")
               .reindex(columns=months).reindex(meta["market_id"]).fillna(0).to_numpy(dtype=float))
        cft = (c.pivot_table(index="market_id", columns="month", values="fatalities", aggfunc="sum")
               .reindex(columns=months).reindex(meta["market_id"]).fillna(0).to_numpy(dtype=float))
        off = lag["conflict"] - lag["prices"]
        if off:
            cev, cft = _shift(cev, off), _shift(cft, off)
        e3 = _rolling_sum(cev, w)
        feats["conflict_ev3"] = np.log1p(e3)
        feats["conflict_fat3"] = np.log1p(_rolling_sum(cft, w))
        feats["conflict_chg"] = np.log1p(e3) - np.log1p(_shift(e3, w))
    else:
        for k in ("conflict_ev3", "conflict_fat3", "conflict_chg"):
            feats[k] = np.zeros((S, T))

    # Rainfall anomaly at the market's 5 km cell: last 3 months (and last month) against the PAST-ONLY normal.
    r = tables.get("rain", pd.DataFrame())
    feats["rain_z3"], feats["rain_z1"] = _rain_anomalies(r, meta, months, cfg) if len(r) else (
        np.full((S, T), np.nan), np.full((S, T), np.nan))

    cal = months.month.to_numpy()
    feats["month_sin"] = np.tile(np.sin(2 * np.pi * cal / 12), (S, 1))
    feats["month_cos"] = np.tile(np.cos(2 * np.pi * cal / 12), (S, 1))

    if inject_leak:  # fake-world W3 only: a feature that peeks at next month (the guard must catch it)
        feats["leak_peek"] = _shift(lp, -1) - lp

    # Seasonal mean monthly change by calendar month, past-only (expanding over t <= L).
    seas = np.full((12, S, T), np.nan)
    for cm in range(1, 13):
        x = np.where(cal[None, :] == cm, d1, np.nan)
        m_, _ = _expanding_mean_sd(x, 2)
        seas[cm - 1] = pd.DataFrame(m_).ffill(axis=1).to_numpy()

    ph = cfg["target"]["primary_horizon"]
    _, sd_primary = _expanding_mean_sd(lp - _shift(lp, ph), minc)
    sd_floor = cfg["target"].get("min_sd", 0.01)
    keep = np.isfinite(lp) & (n_hist >= cfg["unit"]["min_history_months"]) & np.isfinite(sd_primary)
    si, ti = np.nonzero(keep)
    out = pd.DataFrame({"series_idx": si, "t": ti})
    for k, a in feats.items():
        out[k] = a[keep]
    out["lp"] = lp[keep]
    seas_t = seas.transpose(1, 2, 0)
    for h in H:
        dh = lp - _shift(lp, h)
        mean_h, sd_h = _expanding_mean_sd(dh, minc)
        # Fewer past h-month changes than needed (longer horizons), or a price that never moved: fall back to the
        # primary-horizon spread scaled by sqrt(h / primary), and never below a 1% usual change (issue log #1).
        sd_h = np.where(np.isfinite(sd_h), sd_h, sd_primary * np.sqrt(h / ph))
        sd_h = np.maximum(sd_h, sd_floor)
        mean_h = np.where(np.isfinite(mean_h), mean_h, 0.0)
        y = _shift(lp, -h) - lp
        sexp = np.zeros((S, T))
        for k in range(1, h + 1):
            cm_future = (cal - 1 + k) % 12  # calendar-month index of L + k
            sexp += np.take_along_axis(seas_t, np.broadcast_to(cm_future[None, :, None], (S, T, 1)), axis=2)[:, :, 0]
        z = (y - mean_h) / sd_h
        sp = np.where(np.isfinite(z), (z >= cfg["target"]["spike_z"]).astype(float), np.nan)
        out[f"y_{h}"] = y[keep]
        out[f"hist_mean_{h}"] = mean_h[keep]
        out[f"hist_sd_{h}"] = sd_h[keep]
        out[f"sexp_{h}"] = sexp[keep]
        out[f"snaive_{h}"] = (_shift(lp, 12 - h) - _shift(lp, 12))[keep]
        out[f"spike_{h}"] = sp[keep]
        out[f"spike_thr_{h}"] = (mean_h + cfg["target"]["spike_z"] * sd_h)[keep]
        # Climatology for the yes/no event, used only as M2's spike chance (never a model input): the series' own
        # past spike rate over changes whose outcome was known at L, shrunk toward the all-series rate known at L
        # as if `climatology_prior_months` extra months at that rate had been seen (issue log #8).
        okl = np.isfinite(sp)
        k_c = np.nan_to_num(_shift(np.cumsum(np.where(okl, sp, 0.0), axis=1), h))
        n_c = np.nan_to_num(_shift(np.cumsum(okl, axis=1).astype(float), h))
        m0 = float(cfg["models"]["climatology_prior_months"])
        with np.errstate(invalid="ignore", divide="ignore"):
            pool = k_c.sum(axis=0) / n_c.sum(axis=0)
            clim = (k_c + m0 * pool[None, :]) / (n_c + m0)
        out[f"clim_p_{h}"] = clim[keep]
    out["origin"] = months[ti]
    for col in ("series_id", "iso3", "commodity", "market_id"):
        out[col] = meta[col].to_numpy()[si]
    audit.log("design", rows=len(out), series=int(out["series_id"].nunique()) if len(out) else 0)
    return out


def _rain_anomalies(r: pd.DataFrame, meta: pd.DataFrame, months: pd.DatetimeIndex, cfg: dict):
    S, T = len(meta), len(months)
    off = cfg["publication_lag_months"]["rainfall"] - cfg["publication_lag_months"]["prices"]
    min_years = cfg["features"]["rain_clim_min_years"]
    win = cfg["features"]["rain_window_months"]
    allm = pd.date_range(min(r["month"].min(), months[0]), months[-1], freq="MS")
    key = r["lat_r"].round(2).astype(str) + "," + r["lon_r"].round(2).astype(str)
    piv = r.assign(k=key).pivot_table(index="k", columns="month", values="rain_mm").reindex(columns=allm)
    a = piv.to_numpy(dtype=float)
    a3 = np.full_like(a, np.nan)
    for t in range(win - 1, a.shape[1]):
        a3[:, t] = a[:, t - win + 1:t + 1].sum(axis=1)
    cal = allm.month.to_numpy()
    yr = allm.year.to_numpy()
    z3 = np.full_like(a, np.nan)
    z1 = np.full_like(a, np.nan)
    for cm in range(1, 13):
        cols = np.where(cal == cm)[0]
        for j, t in enumerate(cols):
            prev = cols[:j]                      # same calendar month, EARLIER years only
            prev = prev[yr[prev] < yr[t]]
            if len(prev) < min_years:
                continue
            for src, dst in ((a3, z3), (a, z1)):
                hist = src[:, prev]
                mu = np.nanmean(hist, axis=1)
                sd = np.nanstd(hist, axis=1, ddof=1)
                with np.errstate(invalid="ignore", divide="ignore"):
                    dst[:, t] = np.where(sd > 0, (src[:, t] - mu) / sd, 0.0)
    if off:
        z3, z1 = _shift(z3, off), _shift(z1, off)
    idx = pd.Index(piv.index)
    mk = meta["lat_r"].round(2).astype(str) + "," + meta["lon_r"].round(2).astype(str) if "lat_r" in meta else None
    pos = idx.get_indexer(mk) if mk is not None else np.full(S, -1)
    tpos = allm.get_indexer(months)
    out3 = np.full((S, T), np.nan)
    out1 = np.full((S, T), np.nan)
    ok = pos >= 0
    out3[ok] = z3[pos[ok]][:, tpos]
    out1[ok] = z1[pos[ok]][:, tpos]
    return out3, out1


def feature_columns(design: pd.DataFrame, h: int, use_rain: bool = True) -> list[str]:
    cols = [c for c in BASE_FEATURES if c in design.columns]
    if "leak_peek" in design.columns:
        cols.append("leak_peek")
    if not use_rain:
        cols = [c for c in cols if not c.startswith("rain_")]
    return cols + [f"{k}_{h}" for k in H_FEATURES]
