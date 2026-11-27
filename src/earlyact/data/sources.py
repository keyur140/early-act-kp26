# EARLY-ACT KP26: open, preregistered early warning of food price spikes worldwide
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: MIT
"""Free public sources, downloaded into a frozen, fingerprinted snapshot.

Sources (all free; licences in docs/data_cards/):
  wfp       WFP market prices, all countries (HDX "Global - Food Prices", yearly CSV files)
  chirps    CHIRPS v3 monthly rainfall, 0.05 deg (about 5 km), read only at market points from cloud-optimised files
  power     NASA POWER monthly rainfall at the same points (backup if CHIRPS fails; never mixed with CHIRPS)
  ucdp      UCDP Georeferenced Event Dataset (final yearly release) and UCDP Candidate (monthly, recent)
  fao       FAO Food Price Index (global, monthly)

A snapshot lives in data/raw/<UTC time>/ with fetch_log.json and SHA256SUMS. Its fingerprint (SHA-256 of
SHA256SUMS) goes into every run manifest and into the preregistration.
"""
from __future__ import annotations

import concurrent.futures as cf
import datetime as dt
import json
import os
import re
import shutil
from pathlib import Path

import numpy as np
import pandas as pd

from ..config import ROOT, month
from ..integrity import sha256_file, write_sha256sums
from .http import download, get

HDX_PACKAGE = "https://data.humdata.org/api/3/action/package_show"
WFP_DATASET = "global-wfp-food-prices"
CHIRPS_COG = "https://data.chc.ucsb.edu/products/CHIRPS/v3.0/monthly/global/cogs/chirps-v3.0.{y}.{m:02d}.cog"
POWER_API = "https://power.larc.nasa.gov/api/temporal/monthly/point"
UCDP_DOWNLOADS = "https://ucdp.uu.se/downloads/"
FAO_PAGE = "https://www.fao.org/worldfoodsituation/foodpricesindex/en/"
CHIRPS_FIRST_YEAR = 1981


def _gdal_env() -> None:
    ca = os.environ.get("REQUESTS_CA_BUNDLE") or os.environ.get("SSL_CERT_FILE") or os.environ.get("CURL_CA_BUNDLE")
    if ca and Path(ca).exists():
        os.environ.setdefault("GDAL_HTTP_CAINFO", ca)
    os.environ.setdefault("GDAL_DISABLE_READDIR_ON_OPEN", "EMPTY_DIR")
    os.environ.setdefault("CPL_VSIL_CURL_ALLOWED_EXTENSIONS", ".cog,.tif")
    os.environ.setdefault("GDAL_HTTP_MAX_RETRY", "8")
    os.environ.setdefault("GDAL_HTTP_RETRY_DELAY", "2")


# --------------------------------------------------------------------------- WFP prices
def fetch_wfp(dest: Path, years: list[int]) -> list[dict]:
    meta = get(HDX_PACKAGE, params={"id": WFP_DATASET}).json()["result"]
    logs = [{"source": "wfp", "dataset": meta.get("title"), "dataset_date": meta.get("dataset_date"),
             "metadata_modified": meta.get("metadata_modified")}]
    for res in meta["resources"]:
        m = re.search(r"wfp_food_prices_global_(\d{4})\.csv", res.get("url", ""))
        if m and int(m.group(1)) in years:
            rec = download(res["url"], dest / f"wfp_food_prices_global_{m.group(1)}.csv",
                           expected_size=int(res["size"]) if res.get("size") else None)
            rec.update({"source": "wfp", "year": int(m.group(1)), "hdx_resource_id": res.get("id"),
                        "hdx_last_modified": res.get("last_modified")})
            logs.append(rec)
    return logs


def wfp_markets(wfp_dir: Path, countries: list[str] | None) -> pd.DataFrame:
    rows = []
    for f in sorted(Path(wfp_dir).glob("*.csv")):
        d = pd.read_csv(f, usecols=["countryiso3", "market_id", "latitude", "longitude"], low_memory=False)
        rows.append(d.drop_duplicates("market_id"))
    m = pd.concat(rows).drop_duplicates("market_id").dropna(subset=["latitude", "longitude"])
    m = m[(m.latitude.abs() <= 60) & (m.longitude.abs() <= 180)]
    if countries:
        m = m[m.countryiso3.isin(countries)]
    m["lat_r"] = (m.latitude / 0.05).round().astype(int) * 0.05   # snap to the CHIRPS grid (about 5 km)
    m["lon_r"] = (m.longitude / 0.05).round().astype(int) * 0.05
    return m.reset_index(drop=True)


# --------------------------------------------------------------------------- rainfall
def _chirps_month(y: int, mo: int, pts: list[tuple[float, float]]) -> tuple[str, list[float] | None, str | None]:
    import rasterio
    url = CHIRPS_COG.format(y=y, m=mo)
    try:
        with rasterio.open("/vsicurl/" + url) as r:
            vals = [float(v[0]) for v in r.sample(pts)]
        vals = [np.nan if (v < -1 or not np.isfinite(v)) else v for v in vals]
        return f"{y}-{mo:02d}", vals, None
    except Exception as e:  # noqa: BLE001
        return f"{y}-{mo:02d}", None, str(e)[:300]


def fetch_chirps_points(dest: Path, markets: pd.DataFrame, first_year: int, last_month: str,
                        threads: int = 4) -> list[dict]:
    """Rainfall (mm per month) at every market's 5 km grid cell, for every month from first_year."""
    _gdal_env()
    pts_df = markets[["lat_r", "lon_r"]].drop_duplicates().reset_index(drop=True)
    pts = list(zip(pts_df.lon_r, pts_df.lat_r))
    end = month(last_month)
    months = pd.date_range(f"{first_year}-01-01", end, freq="MS")
    cache = dest / "chirps_points_cache.json"
    done = json.loads(cache.read_text()) if cache.exists() else {}
    todo = [(t.year, t.month) for t in months if f"{t.year}-{t.month:02d}" not in done]
    errors = {}
    with cf.ThreadPoolExecutor(max_workers=threads) as ex:
        for key, vals, err in ex.map(lambda ym: _chirps_month(ym[0], ym[1], pts), todo):
            if vals is None:
                errors[key] = err
            else:
                done[key] = vals
            if len(done) % 24 == 0:
                cache.write_text(json.dumps(done))
    cache.write_text(json.dumps(done))
    log = [{"source": "chirps", "product": "CHIRPS v3.0 monthly global COG", "points": len(pts),
            "months_requested": len(months), "months_ok": len(done), "months_failed": len(errors),
            "errors": dict(list(errors.items())[:10])}]
    if not errors:
        recs = []
        for key, vals in sorted(done.items()):
            recs.append(pd.DataFrame({"month": key, "lat_r": pts_df.lat_r, "lon_r": pts_df.lon_r, "rain_mm": vals}))
        pd.concat(recs).to_csv(dest / "chirps_points.csv", index=False)
        cache.unlink()
    return log


def fetch_power_points(dest: Path, markets: pd.DataFrame, first_year: int, last_year: int) -> list[dict]:
    """Backup: NASA POWER (MERRA-2 based) monthly rainfall at the same points, about 0.5 deg."""
    pts_df = markets[["lat_r", "lon_r"]].drop_duplicates().reset_index(drop=True)
    recs, errors = [], 0
    for _, p in pts_df.iterrows():
        try:
            j = get(POWER_API, params={"parameters": "PRECTOTCORR", "community": "AG", "longitude": p.lon_r,
                                       "latitude": p.lat_r, "start": first_year, "end": last_year,
                                       "format": "JSON"}).json()
            for k, v in j["properties"]["parameter"]["PRECTOTCORR"].items():
                if k.endswith("13") or v is None or v < 0:
                    continue
                t = pd.Timestamp(f"{k[:4]}-{k[4:]}-01")
                recs.append({"month": f"{t:%Y-%m}", "lat_r": p.lat_r, "lon_r": p.lon_r,
                             "rain_mm": float(v) * t.days_in_month})
        except Exception:  # noqa: BLE001
            errors += 1
    if recs:
        pd.DataFrame(recs).to_csv(dest / "power_points.csv", index=False)
    return [{"source": "power", "points": len(pts_df), "errors": errors, "rows": len(recs)}]


def chirps_window(month_str: str, bbox: tuple[float, float, float, float], overview_level: int | None = None):
    """Read one month of CHIRPS for a lon/lat box (west, south, east, north). Returns (array, transform)."""
    import rasterio
    from rasterio.windows import from_bounds
    _gdal_env()
    t = month(month_str)
    url = "/vsicurl/" + CHIRPS_COG.format(y=t.year, m=t.month)
    kw = {"overview_level": overview_level} if overview_level is not None else {}
    with rasterio.open(url, **kw) as r:
        w = from_bounds(*bbox, transform=r.transform).round_offsets().round_lengths()
        a = r.read(1, window=w).astype("float32")
        tr = r.window_transform(w)
    a[a < -1] = np.nan
    return a, tr


# --------------------------------------------------------------------------- conflict, global index
def fetch_ucdp(dest: Path) -> list[dict]:
    html = get(UCDP_DOWNLOADS).text
    links = sorted(set(re.findall(r'href="(https://ucdp\.uu\.se/downloads/[^"]+)"', html)))
    ged = [u for u in links if re.search(r"/ged/ged\d+-csv\.zip$", u)]
    cand = [u for u in links if re.search(r"/candidateged/GEDEvent_v[\d_]+\.csv$", u)]
    logs = []
    for u in ged[-1:] + cand:
        rec = download(u, dest / u.rsplit("/", 1)[1])
        rec["source"] = "ucdp"
        logs.append(rec)
    return logs


def fetch_fao(dest: Path) -> list[dict]:
    html = get(FAO_PAGE).text
    m = re.search(r'href="([^"]*food_price_indices_data[^"]*\.csv[^"]*)"', html)
    if not m:
        return [{"source": "fao", "status": "failed", "error": "CSV link not found on FAO page"}]
    url = m.group(1).replace("&amp;", "&")
    rec = download(url, dest / "food_price_indices_data.csv")   # clean name (MEWS issue 2)
    rec["source"] = "fao"
    return [rec]


# --------------------------------------------------------------------------- snapshot
def fetch_all(cfg: dict, countries: list[str] | None = None, last_year: int | None = None,
              sources: tuple[str, ...] = ("wfp", "chirps", "ucdp", "fao"), into: Path | None = None) -> Path:
    """Download everything into a new frozen snapshot folder and return its path."""
    ts = dt.datetime.now(dt.timezone.utc)
    snap = Path(into) if into else ROOT / "data" / "raw" / f"{ts:%Y%m%dT%H%M%SZ}"
    snap.mkdir(parents=True, exist_ok=True)
    first = int(cfg["periods"]["data_start"][:4])
    last = last_year or ts.year
    log = {"started_utc": ts.isoformat(timespec="seconds"), "countries": countries or "all",
           "years": [first, last], "entries": []}

    def step(name, fn):
        try:
            log["entries"].extend(fn())
        except Exception as e:  # noqa: BLE001
            log["entries"].append({"source": name, "status": "failed", "error": str(e)[:500]})
        (snap / "fetch_log.json").write_text(json.dumps(log, indent=2, default=str))

    if "wfp" in sources:
        step("wfp", lambda: fetch_wfp(snap / "wfp", list(range(first, last + 1))))
    if "chirps" in sources and (snap / "wfp").exists():
        mk = wfp_markets(snap / "wfp", countries)
        mk.to_csv(snap / "markets.csv", index=False)
        clim_first = max(CHIRPS_FIRST_YEAR, first - 15)
        last_m = f"{last}-12" if last < ts.year else f"{(ts - pd.DateOffset(months=2)):%Y-%m}"
        (snap / "rain").mkdir(exist_ok=True)
        step("chirps", lambda: fetch_chirps_points(snap / "rain", mk, clim_first, last_m))
        if not (snap / "rain" / "chirps_points.csv").exists():
            step("power", lambda: fetch_power_points(snap / "rain", mk, clim_first, last))
    if "ucdp" in sources:
        step("ucdp", lambda: fetch_ucdp(snap / "ucdp"))
    if "fao" in sources:
        step("fao", lambda: fetch_fao(snap / "fao"))
    manual = ROOT / "data" / "manual"
    for src in manual.glob("*/*"):
        if src.is_file():
            tgt = snap / src.parent.name / src.name
            tgt.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, tgt)
            log["entries"].append({"source": src.parent.name, "file": src.name, "status": "added by hand",
                                   "sha256": sha256_file(src)})
    log["finished_utc"] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    (snap / "fetch_log.json").write_text(json.dumps(log, indent=2, default=str))
    write_sha256sums(snap)
    return snap


def snapshot_info(snap: Path) -> dict:
    snap = Path(snap)
    sums = snap / "SHA256SUMS"
    return {"path": str(snap.relative_to(ROOT)) if snap.is_relative_to(ROOT) else str(snap),
            "snapshot_sha256": sha256_file(sums) if sums.exists() else None}


def latest_snapshot() -> Path | None:
    snaps = sorted(p for p in (ROOT / "data" / "raw").glob("*T*Z") if (p / "SHA256SUMS").exists())
    return snaps[-1] if snaps else None
