# EARLY-ACT KP26: open, preregistered early warning of food price spikes worldwide
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: MIT
"""Turn a raw snapshot into clean monthly tables, and enforce the locked period.

Every reader recognises a file by its CONTENT (column names), not by its file name (MEWS issues 1 and 2).
Output tables (the same shape is produced by the fake-world generator, so the rest of the code is shared):

  prices    series_id, iso3, market_id, market, admin1, admin2, lat, lon, lat_r, lon_r, commodity, unit,
            currency, month, price
  fx        iso3, month, lcu_per_usd          (implied by WFP's own local and USD prices)
  rain      lat_r, lon_r, month, rain_mm, source
  conflict  market_id, month, events, fatalities   (UCDP events within the radius of the market)
  global    month, cereals_index              (FAO Food Price Index, cereals)
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from .. import audit
from ..config import month

WFP_COLS = ["countryiso3", "date", "admin1", "admin2", "market", "market_id", "latitude", "longitude", "category",
            "commodity", "unit", "priceflag", "pricetype", "currency", "price", "usdprice"]
EARTH_R_KM = 6371.0


def _is_wfp(path: Path) -> bool:
    try:
        head = pd.read_csv(path, nrows=2)
    except Exception:  # noqa: BLE001
        return False
    return {"countryiso3", "market_id", "commodity", "price"}.issubset(head.columns)


def read_wfp(folder: Path, cfg: dict, countries: list[str] | None, start: pd.Timestamp,
             end_exclusive: pd.Timestamp) -> tuple[pd.DataFrame, pd.DataFrame]:
    u = cfg["unit"]
    parts, fx_parts = [], []
    files = [f for f in sorted(Path(folder).rglob("*")) if f.is_file() and f.suffix.lower() in (".csv", "") and _is_wfp(f)]
    if not files:
        audit.log("data_quality", source="wfp", note="no usable WFP price file found")
    for f in files:
        d = pd.read_csv(f, usecols=lambda c: c in WFP_COLS, low_memory=False)
        d["month"] = pd.to_datetime(d["date"]).dt.to_period("M").dt.to_timestamp()
        d = d[(d["month"] >= start) & (d["month"] < end_exclusive)]
        if countries:
            d = d[d["countryiso3"].isin(countries)]
        ok_fx = d[(d["price"] > 0) & (d["usdprice"] > 0) & (d["category"] != "non-food")]
        fx_parts.append(ok_fx.assign(rate=ok_fx["price"] / ok_fx["usdprice"])
                        .groupby(["countryiso3", "month"], as_index=False)["rate"].median())
        d = d[d["category"].isin(u["categories"]) & d["pricetype"].isin(u["price_types"])
              & d["priceflag"].isin(u["price_flags"]) & (d["price"] > 0)]
        parts.append(d)
    if not parts:
        return pd.DataFrame(), pd.DataFrame(columns=["iso3", "month", "lcu_per_usd"])
    p = pd.concat(parts, ignore_index=True).rename(columns={"countryiso3": "iso3", "latitude": "lat", "longitude": "lon"})
    p = p.dropna(subset=["lat", "lon"])
    p["series_id"] = (p["iso3"] + "|" + p["market_id"].astype(str) + "|" + p["commodity"] + "|" + p["unit"]
                      + "|" + p["currency"])
    meta_cols = ["series_id", "iso3", "market_id", "market", "admin1", "admin2", "lat", "lon", "commodity", "unit",
                 "currency"]
    meta = p.drop_duplicates("series_id")[meta_cols]
    vals = p.groupby(["series_id", "month"], as_index=False)["price"].median()
    prices = vals.merge(meta, on="series_id")
    prices["lat_r"] = (prices["lat"] / 0.05).round().astype(int) * 0.05
    prices["lon_r"] = (prices["lon"] / 0.05).round().astype(int) * 0.05
    fx = (pd.concat(fx_parts).groupby(["countryiso3", "month"], as_index=False)["rate"].median()
          .rename(columns={"countryiso3": "iso3", "rate": "lcu_per_usd"}))
    return prices, fx


def read_rain(folder: Path) -> pd.DataFrame:
    folder = Path(folder)
    for name, label in (("chirps_points.csv", "CHIRPS v3.0 (5 km)"), ("power_points.csv", "NASA POWER (backup)")):
        f = folder / name
        if f.exists():
            r = pd.read_csv(f)
            if {"lat_r", "lon_r", "month", "rain_mm"}.issubset(r.columns):
                r["month"] = pd.to_datetime(r["month"]).dt.to_period("M").dt.to_timestamp()
                r["lat_r"] = r["lat_r"].round(2)
                r["lon_r"] = r["lon_r"].round(2)
                r["source"] = label
                if label.startswith("NASA"):
                    audit.log("data_quality", source="rain", note="CHIRPS unavailable; ALL points use NASA POWER")
                return r
    audit.log("data_quality", source="rain", note="no rainfall file; rainfall features and H4 not testable")
    return pd.DataFrame(columns=["lat_r", "lon_r", "month", "rain_mm", "source"])


def read_ucdp(folder: Path, start: pd.Timestamp, end_exclusive: pd.Timestamp) -> pd.DataFrame:
    import zipfile
    frames = []
    for f in sorted(Path(folder).glob("*")):
        try:
            if f.suffix == ".zip":
                with zipfile.ZipFile(f) as z:
                    inner = [n for n in z.namelist() if n.lower().endswith(".csv")][0]
                    with z.open(inner) as fh:
                        d = pd.read_csv(fh, usecols=["id", "date_start", "latitude", "longitude", "best"], low_memory=False)
            elif f.suffix == ".csv":
                d = pd.read_csv(f, usecols=["id", "date_start", "latitude", "longitude", "best"], low_memory=False)
            else:
                continue
        except Exception as e:  # noqa: BLE001
            audit.log("data_quality", source="ucdp", file=f.name, note=f"unreadable: {str(e)[:120]}")
            continue
        frames.append(d)
    if not frames:
        audit.log("data_quality", source="ucdp", note="no UCDP file; conflict features set to zero")
        return pd.DataFrame(columns=["id", "month", "lat", "lon", "fatalities"])
    e = pd.concat(frames).drop_duplicates("id")   # final GED wins over candidate rows with the same id
    e["month"] = pd.to_datetime(e["date_start"]).dt.to_period("M").dt.to_timestamp()
    e = e[(e["month"] >= start) & (e["month"] < end_exclusive)]
    return e.rename(columns={"latitude": "lat", "longitude": "lon", "best": "fatalities"})[
        ["id", "month", "lat", "lon", "fatalities"]]


def conflict_near_markets(events: pd.DataFrame, markets: pd.DataFrame, radius_km: float) -> pd.DataFrame:
    if events.empty or markets.empty:
        return pd.DataFrame(columns=["market_id", "month", "events", "fatalities"])
    from sklearn.neighbors import BallTree
    tree = BallTree(np.radians(events[["lat", "lon"]].to_numpy()), metric="haversine")
    idx = tree.query_radius(np.radians(markets[["lat", "lon"]].to_numpy()), r=radius_km / EARTH_R_KM)
    rows = []
    ev = events.reset_index(drop=True)
    for mid, ii in zip(markets["market_id"], idx):
        if len(ii):
            sub = ev.iloc[ii]
            g = sub.groupby("month").agg(events=("id", "size"), fatalities=("fatalities", "sum")).reset_index()
            g["market_id"] = mid
            rows.append(g)
    if not rows:
        return pd.DataFrame(columns=["market_id", "month", "events", "fatalities"])
    return pd.concat(rows, ignore_index=True)


def read_fao(folder: Path) -> pd.DataFrame:
    for f in sorted(Path(folder).glob("*")):
        try:
            raw = pd.read_csv(f, header=None, dtype=str, encoding="utf-8-sig")
        except Exception:  # noqa: BLE001
            continue
        hdr = raw.index[raw.iloc[:, 0].astype(str).str.strip().eq("Date")]
        if len(hdr):
            d = pd.read_csv(f, skiprows=int(hdr[0]), encoding="utf-8-sig")
            d = d[["Date", "Cereals"]].dropna()
            d = d[d["Date"].astype(str).str.match(r"^\d{4}-\d{2}$")]
            return pd.DataFrame({"month": pd.to_datetime(d["Date"]), "cereals_index": d["Cereals"].astype(float)})
    audit.log("data_quality", source="fao", note="no FAO index file; global feature set to zero")
    return pd.DataFrame(columns=["month", "cereals_index"])


def load_snapshot(snap: Path, cfg: dict, stage: str, countries: list[str] | None = None) -> dict:
    """Read a snapshot into clean tables. Exploratory stage: every month from lock_start on is removed here,
    before anything else can see it (the locked period)."""
    snap = Path(snap)
    start = month(cfg["periods"]["data_start"])
    end_excl = month(cfg["periods"]["lock_start"]) if stage == "exploratory" else pd.Timestamp("2100-01-01")
    prices, fx = read_wfp(snap / "wfp", cfg, countries, start, end_excl)
    rain = read_rain(snap / "rain")
    rain = rain[rain["month"] < end_excl]
    events = read_ucdp(snap / "ucdp", start, end_excl)
    markets = prices.drop_duplicates("market_id")[["market_id", "iso3", "lat", "lon"]] if len(prices) else pd.DataFrame()
    conflict = conflict_near_markets(events, markets, cfg["features"]["conflict_radius_km"])
    glob = read_fao(snap / "fao")
    glob = glob[glob["month"] < end_excl]
    tables = {"prices": prices, "fx": fx, "rain": rain, "conflict": conflict, "global": glob,
              "lock": {"stage": stage, "hidden_from": str(end_excl.date()) if stage == "exploratory" else None}}
    if len(prices):
        assert prices["month"].max() < end_excl, "locked months leaked into the exploratory tables"
    return tables
