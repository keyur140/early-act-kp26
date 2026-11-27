# EARLY-ACT KP26: open, preregistered early warning of food price spikes worldwide
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: MIT
"""Fake worlds with a KNOWN truth, used to test the whole pipeline before any real data is looked at.

W1_planted   prices react to rainfall shortfalls (2-3 months later), currency falls and nearby conflict
W2_null      prices are a pure random walk; rainfall, currency and conflict have NO effect
W3_leak_trap W1 plus a feature that peeks at next month's price: the future-data guard must stop the run
W4_shock     W1 plus a sudden currency collapse in half the countries in the middle of the test years

Synthetic data are never results. Every synthetic run is labelled SYNTHETIC in its folder name and report.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

WORLDS = ("W1_planted", "W2_null", "W3_leak_trap", "W4_shock")


def make_world(world: str, seed: int, n_countries: int = 12, markets_per_country: int = 8,
               commodities=("Maize", "Sorghum"), start: str = "2000-01", end: str = "2024-12",
               rain_start: str = "1985-01") -> dict:
    if world not in WORLDS:
        raise ValueError(f"unknown world {world}")
    rng = np.random.default_rng(seed)
    months = pd.date_range(start, end, freq="MS")
    rmonths = pd.date_range(rain_start, end, freq="MS")
    T, TR = len(months), len(rmonths)
    planted = world != "W2_null"
    countries = [f"C{i:02d}" for i in range(n_countries)]

    # Markets on a coarse grid (so each market has its own 5 km rainfall cell).
    mk = []
    for ci, c in enumerate(countries):
        lat0, lon0 = -10 + 3 * (ci % 6), 20 + 4 * (ci // 6)
        for j in range(markets_per_country):
            mk.append({"iso3": c, "market_id": ci * 100 + j, "market": f"M{ci:02d}-{j}",
                       "lat": round(lat0 + rng.uniform(0, 2), 2), "lon": round(lon0 + rng.uniform(0, 2), 2)})
    markets = pd.DataFrame(mk)
    markets["lat_r"] = (markets["lat"] / 0.05).round().astype(int) * 0.05
    markets["lon_r"] = (markets["lon"] / 0.05).round().astype(int) * 0.05

    # Rainfall: seasonal cycle + persistent anomalies (droughts), monthly mm.
    cal_r = rmonths.month.to_numpy()
    rain_rows, rain_z = [], {}
    for _, m in markets.iterrows():
        phase = rng.uniform(0, 2 * np.pi)
        clim = 80 + 60 * np.sin(2 * np.pi * cal_r / 12 + phase)
        anom = np.zeros(TR)
        for t in range(1, TR):
            anom[t] = 0.6 * anom[t - 1] + rng.normal(0, 1)
        if rng.uniform() < 0.5:   # occasional multi-month droughts
            for _ in range(3):
                t0 = rng.integers(12, TR - 6)
                anom[t0:t0 + 4] -= 2.0
        mm = np.clip(clim * (1 + 0.35 * anom / 1.25), 0, None)
        rain_rows.append(pd.DataFrame({"lat_r": m.lat_r, "lon_r": m.lon_r, "month": rmonths, "rain_mm": mm}))
        z = pd.Series(anom, index=rmonths).rolling(3).mean().reindex(months).to_numpy()
        rain_z[m.market_id] = np.nan_to_num(z)
    rain = pd.concat(rain_rows, ignore_index=True)
    rain["source"] = "SYNTHETIC"

    # Currency: random walk with rare devaluations; W4 adds a collapse in half the countries.
    fx_rows, fxd = [], {}
    shock_countries = set(countries[: n_countries // 2]) if world == "W4_shock" else set()
    shock_t = months.get_loc(pd.Timestamp("2016-06-01"))
    for c in countries:
        d = rng.normal(0.003, 0.01, T)
        d[rng.uniform(size=T) < 0.01] += rng.uniform(0.08, 0.2)
        if c in shock_countries:
            d[shock_t:shock_t + 3] += 0.2
        lvl = 100 * np.exp(np.cumsum(d))
        fxd[c] = d
        fx_rows.append(pd.DataFrame({"iso3": c, "month": months, "lcu_per_usd": lvl}))
    fx = pd.concat(fx_rows, ignore_index=True)

    # Conflict events near markets: mostly zero, with bursts.
    conf_rows, conf_burst = [], {}
    for _, m in markets.iterrows():
        lam = np.full(T, 0.2)
        for _ in range(rng.integers(0, 3)):
            t0 = rng.integers(0, T - 6)
            lam[t0:t0 + 5] += rng.uniform(3, 8)
        ev = rng.poisson(lam)
        conf_burst[m.market_id] = np.log1p(ev)
        conf_rows.append(pd.DataFrame({"market_id": m.market_id, "month": months, "events": ev,
                                       "fatalities": ev * rng.integers(0, 4, T)}))
    conflict = pd.concat(conf_rows, ignore_index=True)
    conflict = conflict[conflict["events"] > 0]

    # Global cereal index: random walk.
    gd = rng.normal(0.002, 0.03, T)
    glob = pd.DataFrame({"month": months, "cereals_index": 100 * np.exp(np.cumsum(gd))})

    # Prices.
    cal = months.month.to_numpy()
    rows = []
    for _, m in markets.iterrows():
        cshock = rng.normal(0, 0.01, T)
        for com in commodities:
            seas_amp = rng.uniform(0.02, 0.05) if planted else 0.0
            phase = rng.uniform(0, 2 * np.pi)
            d = rng.normal(0, 0.035, T) + cshock
            if planted:
                d += seas_amp * np.cos(2 * np.pi * cal / 12 + phase)
                rz = rain_z[m.market_id]
                d[2:] += -0.02 * rz[:-2]                            # drought 2 months ago -> prices rise
                d[1:] += 0.6 * fxd[m.iso3][:-1]                      # currency fall last month -> prices rise
                d[1:] += 0.02 * conf_burst[m.market_id][:-1]         # conflict last month -> prices rise
                d[1:] += 0.25 * gd[:-1]                              # world cereal prices pass through
            lp = np.log(rng.uniform(20, 200)) + np.cumsum(d)
            first = rng.integers(0, 48)
            obs = np.ones(T, bool)
            obs[:first] = False
            obs &= rng.uniform(size=T) > 0.05
            rows.append(pd.DataFrame({
                "series_id": f"{m.iso3}|{m.market_id}|{com}|KG|LCU", "iso3": m.iso3, "market_id": m.market_id,
                "market": m.market, "admin1": f"{m.iso3}-A", "admin2": f"{m.iso3}-B", "lat": m.lat, "lon": m.lon,
                "lat_r": m.lat_r, "lon_r": m.lon_r, "commodity": com, "unit": "KG", "currency": "LCU",
                "month": months[obs], "price": np.exp(lp[obs])}))
    prices = pd.concat(rows, ignore_index=True)
    return {"prices": prices, "fx": fx, "rain": rain, "conflict": conflict, "global": glob,
            "lock": {"stage": "synthetic", "hidden_from": None}, "world": world,
            "shock": {"countries": sorted(shock_countries), "month": "2016-06"} if shock_countries else None}


def apply_lock(tables: dict, lock_start: pd.Timestamp) -> dict:
    """Remove locked months from a fake world exactly as the real loader does in the exploratory stage."""
    out = dict(tables)
    for k in ("prices", "fx", "rain", "conflict", "global"):
        df = tables[k]
        out[k] = df[df["month"] < lock_start].reset_index(drop=True)
    out["lock"] = {"stage": "exploratory", "hidden_from": str(lock_start.date())}
    return out
