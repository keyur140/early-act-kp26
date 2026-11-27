# EARLY-ACT KP26: open, preregistered early warning of food price spikes worldwide
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: MIT
"""The live (prospective) study: 12 monthly forecast issues, frozen and fingerprinted BEFORE the real prices exist.

Monthly cycle (see docs/LIVE_PROTOCOL.md):
  1. `earlyact fetch`                    new data snapshot (fingerprinted)
  2. `earlyact issue --month YYYY-MM`     forecasts for the next 1, 2, 3 and 6 months, using the frozen code
  3. upload the issue folder to OSF       (or `earlyact osf-upload`), and stamp ISSUE_ROOT.txt with OpenTimestamps
  4. later: `earlyact score --month YYYY-MM` once the real prices are published (vintage rule below)
  5. after the 12th issue is scored: `earlyact live-final`  (the confirmatory test, stage B)

Vintage rule: a forecast for target month T is scored with the first snapshot fetched at least 2 full months
after the end of T (so late WFP uploads are included), and that snapshot's fingerprint is recorded.
Nothing in an issue folder may change after it is published: scoring re-checks every fingerprint first.
"""
from __future__ import annotations

import datetime as dt
import json
import shutil
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd

from . import __version__
from .backtest import _long, model_spike_probability, qcols, run_backtest, score_rows
from .config import ROOT, authors, load_yaml, month
from .integrity import code_fingerprint, folder_merkle_root, sha256_file, verify_sha256sums, write_sha256sums
from .models.core import conformal_adjust, fit_predict_block

LIVE = ROOT / "live"


def _issues_dir(practice: bool) -> Path:
    """Counted issues live in live/issues/; practice issues (never counted) in live/practice/."""
    return LIVE / ("practice" if practice else "issues")


def _scores_dir(practice: bool) -> Path:
    return LIVE / ("practice_scores" if practice else "scores")


def forecast_at_origin(design: pd.DataFrame, cfg: dict, origin: pd.Timestamp, log=print,
                       calibrate: bool = True) -> pd.DataFrame:
    """Fit every model on what is known at `origin` and forecast every series observed at `origin`."""
    qs = np.asarray(cfg["quantiles"])
    seed = cfg["project"]["master_seed"]
    test = design[design["origin"] == origin]
    frames = []
    for h in cfg["target"]["horizons"]:
        train = design[design["origin"] + pd.DateOffset(months=h) <= origin]
        preds = fit_predict_block(train, test, h, cfg, seed=seed + origin.year * 10 + h)
        if "M6_ensemble" in preds and calibrate:
            start = origin - pd.DateOffset(months=cfg["models"]["conformal"]["calibration_months"] + h + 12)
            hist = run_backtest(design[design["origin"] <= origin], cfg, str(start.date()), str(origin.date()),
                                horizons=[h], extra_variants=False, log=lambda *_: None)
            hist = hist[(hist["model"] == "M6_ensemble") & hist["y"].notna()]
            hist = hist[hist["origin"] + pd.DateOffset(months=h) <= origin]
            preds["M7_ensemble_conformal"] = conformal_adjust(
                preds["M6_ensemble"], hist[qcols(qs)].to_numpy(), hist["y"].to_numpy(), hist["sd"].to_numpy(),
                test[f"hist_sd_{h}"].to_numpy(), qs, cfg["models"]["conformal"]["min_calibration_points"])
        for name, q in preds.items():
            frames.append(_long(test, h, name, q, qs))
        log(f"  forecast h={h}: {len(test):,} series, {len(preds)} models")
    out = pd.concat(frames, ignore_index=True)
    out["p_spike"] = model_spike_probability(out, qs)
    out["target_month"] = [o + pd.DateOffset(months=int(h)) for o, h in zip(out["origin"], out["h"])]
    return out


def issue_origin(issue_month: str, cfg: dict) -> pd.Timestamp:
    """The data month an issue starts from: the issue month minus the price publication delay."""
    return month(issue_month) - pd.DateOffset(months=cfg["publication_lag_months"]["prices"])


def issue(design: pd.DataFrame, tables: dict, cfg: dict, issue_month: str, snapshot: dict, log=print,
          practice: bool = False) -> Path:
    """Create live/issues/<YYYY-MM>/ (or live/practice/<YYYY-MM>/) with forecasts, manifest, SHA256SUMS and
    ISSUE_ROOT.txt. A market is forecast if its latest price is at most `max_gap_fill_months` older than the
    origin month (the same carry-forward rule as in the past test)."""
    I = month(issue_month)
    origin = issue_origin(issue_month, cfg)
    folder = _issues_dir(practice) / f"{I:%Y-%m}"
    if folder.exists():
        raise SystemExit(f"Issue {I:%Y-%m} already exists. Published issues are never overwritten.")
    if not (design["origin"] == origin).any():
        raise SystemExit(f"No market has a price within {cfg['unit']['max_gap_fill_months']} months of {origin:%Y-%m}. "
                         "Fetch a newer snapshot, or skip this month and record it in docs/deviations.md.")
    lock = load_yaml("prereg_lock.yaml")
    code = code_fingerprint()
    deviations = []
    if lock.get("code_sha256") and lock["code_sha256"] != code["code_sha256"]:
        deviations.append("code fingerprint differs from the registered one (record in docs/deviations.md)")
    if not lock.get("osf_url"):
        deviations.append("no OSF registration recorded in config/prereg_lock.yaml (this is a DRY RUN, not a live issue)")
    if practice:
        deviations.append("PRACTICE ISSUE: a rehearsal of the monthly routine, never counted in the confirmatory test")
    fc = forecast_at_origin(design, cfg, origin, log=log)
    folder.mkdir(parents=True)
    pub = fc[fc["model"].isin([cfg["models"]["primary"], cfg["models"]["baseline_primary"],
                                cfg["models"]["baseline_secondary"], "M2_drift_climatology"])].copy()
    pub.to_csv(folder / "forecasts.csv", index=False, float_format="%.10g")
    fc.to_csv(folder / "forecasts_all_models.csv", index=False, float_format="%.10g")
    a = authors()
    man = {"issue_month": f"{I:%Y-%m}", "origin_month": f"{origin:%Y-%m}", "target_months": sorted(
        {f"{t:%Y-%m}" for t in fc["target_month"]}), "created_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "project": a["project"], "authors": a["authors"], "note": a["note"], "ai_use": a["ai_use"],
        "software_version": __version__, "code_sha256": code["code_sha256"], "data_snapshot": snapshot,
        "prereg_lock": lock, "n_series": int(fc["series_id"].nunique()), "deviations": deviations,
        "practice": bool(practice),
        "vintage_rule": "scored with the first snapshot fetched >= 2 full months after the end of each target month"}
    (folder / "issue_manifest.json").write_text(json.dumps(man, indent=2, default=str), encoding="utf-8")
    write_sha256sums(folder)
    root = folder_merkle_root(folder)
    sums_sha = sha256_file(folder / "SHA256SUMS")
    kind = "PRACTICE issue (not counted)" if practice else "live issue"
    (folder / "ISSUE_ROOT.txt").write_text(f"EARLY-ACT KP26 {kind} {I:%Y-%m}\nSHA-256 of SHA256SUMS: {sums_sha}\n"
                                           f"Merkle root: {root}\n", encoding="utf-8")
    if shutil.which("ots"):
        try:
            subprocess.run(["ots", "stamp", str(folder / "ISSUE_ROOT.txt")], check=True, timeout=120)
        except Exception as e:  # noqa: BLE001
            log(f"OpenTimestamps stamp failed ({e}); stamp ISSUE_ROOT.txt by hand (see docs/LIVE_PROTOCOL.md)")
    else:
        log("OpenTimestamps client not installed: `pip install opentimestamps-client`, then `ots stamp ISSUE_ROOT.txt`")
    log(f"Issue written: {folder}\nSHA-256 of SHA256SUMS: {sums_sha}\nMerkle root: {root}")
    return folder


def score(issue_month: str, design: pd.DataFrame, cfg: dict, snapshot: dict, log=print,
          practice: bool = False) -> pd.DataFrame:
    """Score a published issue against real prices, using the probabilities exactly as published.
    Refuses if the issue changed since publication."""
    folder = _issues_dir(practice) / issue_month
    chk = verify_sha256sums(folder)
    if not chk["passed"]:
        raise SystemExit(f"Issue {issue_month} has changed since publication ({chk}). It cannot be scored.")
    fc = pd.read_csv(folder / "forecasts_all_models.csv", parse_dates=["origin", "target_month"])
    truth = design[["series_id", "origin", "lp"]].rename(columns={"origin": "target_month", "lp": "lp_target"})
    fc = fc.drop(columns=[c for c in ("y", "spike") if c in fc.columns]).merge(truth, on=["series_id", "target_month"], how="left")
    fc["y"] = fc["lp_target"] - fc["lp"]
    fc["spike"] = np.where(fc["y"].notna(), (fc["y"] >= fc["thr"]).astype(float), np.nan)
    fc = score_rows(fc, cfg, recompute_p=False)
    out = _scores_dir(practice)
    out.mkdir(parents=True, exist_ok=True)
    fc["scored_with_snapshot"] = np.where(fc["y"].notna(), snapshot.get("snapshot_sha256"), None)
    prev_f = out / f"scores_{issue_month}.csv"
    if prev_f.exists():   # the first valid scoring of each forecast is kept (vintage rule)
        prev = pd.read_csv(prev_f, parse_dates=["origin", "target_month"])
        key = ["series_id", "h", "model"]
        keep = prev[prev["y"].notna()].set_index(key)
        fc = fc.set_index(key)
        fc = pd.concat([keep, fc[~fc.index.isin(keep.index)]]).reset_index()
    fc.to_csv(prev_f, index=False, float_format="%.10g")
    log(f"Scored issue {issue_month}: {int(fc['y'].notna().sum()):,} of {len(fc):,} forecasts have real values")
    return fc


def scoreboard() -> pd.DataFrame:
    files = sorted((LIVE / "scores").glob("scores_*.csv"))
    if not files:
        return pd.DataFrame()
    return pd.concat([pd.read_csv(f, parse_dates=["origin", "target_month"]) for f in files], ignore_index=True)


def build_issue_site(issue_month: str, tables: dict, cfg: dict, use_llm: bool, log=print,
                     practice: bool = False) -> Path:
    """Website for a sealed live issue, with the live track record once issues are scored."""
    from .explain import explain, facts_for
    from .site import build_site
    from .summarize import warnings_summary
    folder = _issues_dir(practice) / issue_month
    if not verify_sha256sums(folder)["passed"]:
        raise SystemExit(f"Issue {issue_month} has changed since publication; no site is built from it.")
    fc = pd.read_csv(folder / "forecasts_all_models.csv", parse_dates=["origin", "target_month"])
    meta = tables["prices"].drop_duplicates("series_id")[["series_id", "market", "lat", "lon"]]
    fc = fc.merge(meta, on="series_id", how="left")
    pm, ph, qs = cfg["models"]["primary"], cfg["target"]["primary_horizon"], cfg["quantiles"]
    expl = {}
    for i, (_, r) in enumerate(fc[(fc["model"] == pm) & (fc["h"] == ph)].sort_values("p_spike", ascending=False).iterrows()):
        expl[r["series_id"]] = explain(facts_for(r, None, qs), cfg, LIVE / "site_llm_calls.jsonl", use_llm and i < 40)
    sb = scoreboard()
    track = {}
    if len(sb) and sb["y"].notna().any():
        d = sb[sb["y"].notna()]
        w = warnings_summary(d, pm, ph, cfg["evaluation"]["trigger_probability"], cfg["evaluation"]["cost_loss_ratios"])
        lad = d.groupby(["model", "h"]).agg(wis=("wis", "mean"), cov80=("cov80", "mean")).reset_index()
        base = lad[lad["model"] == cfg["models"]["baseline_primary"]].set_index("h")["wis"]
        lad["wis_skill_vs_persistence"] = 1 - lad["wis"] / lad["h"].map(base)
        lad["auc"] = None
        head = lad[(lad["model"] == pm) & (lad["h"] == ph)]
        track = {"headline": {"n": int(len(d))}, "ladder": lad.to_dict("records"), "warnings": w,
                 "easy": (f"Live record so far: {w['hits']} spikes warned, {w['misses']} missed, "
                          f"{w['false_alarms']} false alarms." + (f" The 80% ranges held the real price "
                          f"{round(100 * float(head['cov80'].iloc[0]))}% of the time." if len(head) else "")),
                 "source": f"Live sealed issues scored so far ({sb['origin'].nunique()} issues)."}
    hist = tables["prices"][tables["prices"]["month"] > fc["origin"].max() - pd.DateOffset(months=36)][
        ["series_id", "month", "price"]]
    banner = (f"{'PRACTICE ISSUE (not counted)' if practice else 'LIVE ISSUE'} {issue_month}: sealed forecasts (SHA-256 in the issue folder). "
              "A warning means get ready, not that it will happen.")
    return build_site(LIVE / ("practice_site" if practice else "site"), fc, hist, track, cfg, None, banner, expl)
