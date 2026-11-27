# EARLY-ACT KP26: open, preregistered early warning of food price spikes worldwide
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: MIT
"""One full run: load data, guard, build forecasts, test, explain, report, website, verify, fingerprint."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from . import audit
from .backtest import run_backtest
from .config import load_yaml, lock_start, month
from .data.harmonise import load_snapshot
from .data.sources import snapshot_info
from .explain import explain, facts_for, llm_available
from .features import build_design
from .figures import fan_charts, ladder_bars, pit_plot, reliability_plot, skill_curve
from .guards import leakage_audit
from .hypotheses import evaluate, focus_check
from .live import forecast_at_origin
from .manifest import Run
from .report import NICE, build_pdf
from .site import build_site, rain_overlay
from .summarize import (coverage_by_period, data_summary, ladder_table, pit_hist, ranking_table, reliability,
                        skill_by_horizon, useful_horizon, warnings_summary)
from .synthetic import apply_lock, make_world
from .verify import verify_run

FAST = {"models": {"gbm": {"n_estimators": 120}, "nn": {"epochs": 25}},
        "evaluation": {"bootstrap_resamples": 500}}


def _clean(o):
    if isinstance(o, dict):
        return {k: _clean(v) for k, v in o.items()}
    if isinstance(o, list):
        return [_clean(v) for v in o]
    if isinstance(o, (np.floating,)):
        return None if not np.isfinite(o) else float(o)
    if isinstance(o, float) and not np.isfinite(o):
        return None
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (pd.Timestamp,)):
        return str(o.date())
    return o


def run(cfg: dict, stage: str = "exploratory", snapshot: Path | None = None, world: str | None = None,
        countries: list[str] | None = None, use_llm: bool | None = None, label: str = "",
        make_site: bool = True, rain_map: bool = True, base: Path | None = None) -> dict:
    synthetic = world is not None
    R = Run(stage, cfg, synthetic=synthetic, label=label or (world or ""), base=base)
    log = R.log.info
    seed = cfg["project"]["master_seed"]
    ph, pm = cfg["target"]["primary_horizon"], cfg["models"]["primary"]
    qs = cfg["quantiles"]

    # 1. data ---------------------------------------------------------------------------------------------
    if synthetic:
        tables = make_world(world, seed)
        tables = apply_lock(tables, lock_start(cfg))
        snap = {"synthetic_world": world, "seed": seed}
    else:
        if stage == "confirmatory":
            lock = load_yaml("prereg_lock.yaml")
            if not lock.get("osf_url"):
                raise SystemExit("Confirmatory run refused: register on OSF first and fill config/prereg_lock.yaml.")
        tables = load_snapshot(snapshot, cfg, stage, countries)
        snap = snapshot_info(snapshot)
    R.step("data", rows=len(tables["prices"]), lock=tables["lock"])

    # 2. future-data guard --------------------------------------------------------------------------------
    guard = leakage_audit(tables, cfg, seed, inject_leak=(world == "W3_leak_trap"))
    R.save_json("tables/leakage_audit.json", guard)
    R.step("guard", passed=guard["passed"])
    if not guard["passed"]:
        summary = {"stage": stage, "run_id": R.id, "stopped": "future-data guard failed", "guard": guard,
                   "world": world}
        R.save_json("tables/summary.json", _clean(summary))
        fp = R.finish(_clean(summary), snap)
        log("STOPPED: the future-data guard found a leak: %s", [p["leaky_features"] for p in guard["points"]])
        return {"run_dir": R.dir, "summary": summary, **fp}

    # 3. forecasts and backtest ---------------------------------------------------------------------------
    design = build_design(tables, cfg, inject_leak=False)
    R.step("design", rows=len(design), series=int(design["series_id"].nunique()))
    end = str((tables["prices"]["month"].max()).date())
    start = cfg["periods"]["first_test_origin"]
    bt = run_backtest(design, cfg, start, end, log=log)
    bt.to_csv(R.dir / "tables" / "forecasts_backtest.csv.gz", index=False, float_format="%.12g", compression="gzip")
    R.step("backtest", rows=len(bt))

    # Layer 3 of verification: re-run one seeded block and compare.
    first_year = int(start[:4])
    rerun = run_backtest(design[design["origin"].dt.year <= first_year], cfg, start, f"{first_year}-12-01",
                         horizons=[ph], extra_variants=False, log=lambda *_: None)
    a = bt[(bt["h"] == ph) & (bt["origin"].dt.year == first_year) & bt["model"].isin(rerun["model"].unique())]
    a = a[a["origin"] + pd.DateOffset(months=ph) <= pd.Timestamp(f"{first_year}-12-01")]
    key = ["series_id", "origin", "model"]
    j = a.set_index(key)[["q0.5", "q0.9"]].join(rerun.set_index(key)[["q0.5", "q0.9"]], rsuffix="_r", how="inner")
    same = bool(len(j) and np.allclose(j["q0.5"], j["q0.5_r"], rtol=0, atol=1e-12)
                and np.allclose(j["q0.9"], j["q0.9_r"], rtol=0, atol=1e-12))
    R.save_json("tables/reexecution.json", {"name": "re-execution of a seeded block", "passed": same, "rows": len(j)})

    # 4. summaries and tests ------------------------------------------------------------------------------
    B = cfg["evaluation"]["bootstrap_resamples"]
    lad = ladder_table(bt)
    lad.to_csv(R.dir / "tables" / "ladder.csv", index=False)
    hyp = evaluate(bt, cfg, cluster="iso3" if bt["iso3"].nunique() >= 3 else "market_id")
    hyp.to_csv(R.dir / "tables" / "hypotheses.csv", index=False)
    foc = focus_check(bt, cfg) if bt["iso3"].nunique() > 1 else None
    if foc is not None:
        foc.to_csv(R.dir / "tables" / f"hypotheses_focus_{cfg['focus_country']}.csv", index=False)
    sk = skill_by_horizon(bt, pm, cfg["models"]["baseline_primary"], B, seed)
    skc = skill_by_horizon(bt, pm, cfg["models"]["baseline_primary"], B, seed, group="iso3")
    sk.to_csv(R.dir / "tables" / "skill_by_horizon.csv", index=False)
    skc.to_csv(R.dir / "tables" / "skill_by_horizon_country.csv", index=False)
    uh = useful_horizon(skc)
    warn = warnings_summary(bt, pm, ph, cfg["evaluation"]["trigger_probability"], cfg["evaluation"]["cost_loss_ratios"])
    warn["hits_plus_misses"] = warn["hits"] + warn["misses"]
    rank = ranking_table(bt, ph, cfg["evaluation"]["ndcg_k"], seed,
                         [pm, "M4_boosted_trees", "M2_drift_climatology", "M0_persistence"])
    rank.to_csv(R.dir / "tables" / "ranking.csv", index=False)
    rel = reliability(bt, pm, ph)
    pit = pit_hist(bt, pm, ph, qs)
    periods = None
    if synthetic and tables.get("shock"):
        sh = pd.Timestamp("2016-06-01")
        periods = {"shock countries, 6 months from the shock": (sh - pd.DateOffset(months=ph), sh + pd.DateOffset(months=6),
                                                               tables["shock"]["countries"]),
                   "all other months and countries": (pd.Timestamp("1900-01-01"), pd.Timestamp("2100-01-01"), None)}
    cov_p = coverage_by_period(bt, pm, ph, periods) if periods else None
    head = lad[(lad["model"] == pm) & (lad["h"] == ph)].iloc[0]

    # 5. outlook from the latest month (what a live issue would publish) -------------------------------------
    last = design["origin"].max()
    outlook = forecast_at_origin(design, cfg, last, log=log)
    meta = tables["prices"].drop_duplicates("series_id")[["series_id", "market", "lat", "lon", "admin1", "admin2"]]
    outlook = outlook.merge(meta, on="series_id", how="left")
    outlook.to_csv(R.dir / "forecasts" / f"outlook_from_{last:%Y-%m}.csv", index=False, float_format="%.6g")
    use_llm = llm_available(cfg) if use_llm is None else use_llm
    prim = outlook[(outlook["model"] == pm) & (outlook["h"] == ph)].sort_values("p_spike", ascending=False)
    feats = design[design["origin"] == last].set_index("series_id")
    expl, first_try = {}, []
    for i, (_, r) in enumerate(prim.iterrows()):
        f = facts_for(r, feats.loc[r["series_id"]] if r["series_id"] in feats.index else None, qs)
        e = explain(f, cfg, R.dir / "logs" / "llm_calls.jsonl", use_llm and i < 40)
        expl[r["series_id"]] = e
        if "first_try" in e:
            first_try.append(e["first_try"])
    R.save_json("tables/explanations.json", expl)
    R.step("outlook", origin=str(last.date()), series=len(prim), explainer="local AI" if use_llm else "template")

    # 6. figures ------------------------------------------------------------------------------------------
    F = R.dir / "figures"
    figs = {"ladder": ladder_bars(lad, ph, F / "ladder.png"), "skill": skill_curve(sk, F / "skill_by_horizon.png"),
            "reliability": reliability_plot(rel, F / "reliability.png"), "pit": pit_plot(pit, F / "pit.png")}
    top_series = (bt[(bt["model"] == pm) & (bt["h"] == ph)].groupby("series_id")["spike"].sum()
                  .sort_values(ascending=False).index[:3].tolist())
    if top_series:
        figs["fans"] = fan_charts(tables["prices"], bt, pm, ph, top_series, qs, F / "fan_charts.png")

    # 7. summary, report, verification --------------------------------------------------------------------
    import hashlib
    from .config import ROOT
    from .integrity import code_fingerprint
    lp = lad[lad["h"] == ph]
    summary = _clean({
        "stage": stage, "run_id": R.id, "seed": seed, "world": world, "synthetic": synthetic,
        "primary_model": pm, "primary_horizon": ph, "data": data_summary(tables, design), "guard": guard,
        "headline": {"n": int(head["n"]), "wis_skill": float(head["wis_skill_vs_persistence"]),
                     "cov80": float(head["cov80"]), "cov95": float(head["cov95"]), "auc": float(head["auc"])},
        "ladder_primary": lp.to_dict("records"), "ladder_all": lad.to_dict("records"),
        "skill_all": sk.to_dict("records"), "useful_by_country": uh.to_dict("records"),
        "warnings": warn, "ranking": rank.to_dict("records"),
        "ranking_primary": rank[rank["model"] == pm].iloc[0].to_dict(),
        "ranking_random": rank[rank["model"] == "random order"].iloc[0].to_dict(),
        "hypotheses": hyp.to_dict("records"), "reliability": rel.to_dict("records"), "pit": pit,
        "focus_hypotheses": foc.to_dict("records") if foc is not None else None,
        "coverage_periods": cov_p.to_dict("records") if cov_p is not None else None,
        "outlook_origin": str(last.date()), "n_fans": len(top_series),
        "outlook_examples": [{"series_id": k, **v} for k, v in list(expl.items())[:6]],
        "explainer_first_try_pass": (float(np.mean(first_try)) if first_try else None),
        "audit_counts": audit.counts(), "code_sha256": code_fingerprint()["code_sha256"],
        "config_sha256": hashlib.sha256((ROOT / "config" / "config.yaml").read_bytes()).hexdigest(),
        "data_snapshot": snap, "reexecution_identical": same,
        "data_notes": _data_notes(R.dir)})
    R.save_json("tables/summary.json", summary)
    build_pdf(R.dir, summary, figs, synthetic)
    ver = verify_run(R.dir, cfg)
    summary["verification_line"] = f"{ver['passed']} of {ver['applicable']} passed"
    R.save_json("tables/summary.json", _clean(summary))
    build_pdf(R.dir, summary, figs, synthetic)   # rebuild so the PDF shows the verification line
    ver = verify_run(R.dir, cfg)
    R.save_json("verification.json", ver)
    R.step("verification", passed=ver["passed"], applicable=ver["applicable"])

    # 8. website ------------------------------------------------------------------------------------------
    if make_site:
        rain = None
        if rain_map and not synthetic and len(outlook):
            pad = 1.0
            bbox = (float(outlook["lon"].min() - pad), float(outlook["lat"].min() - pad),
                    float(outlook["lon"].max() + pad), float(outlook["lat"].max() + pad))
            rain = rain_overlay(R.dir / "site" / "data", f"{last:%Y-%m}", bbox, cfg, log=log)
        hist = tables["prices"][tables["prices"]["month"] > last - pd.DateOffset(months=36)][["series_id", "month", "price"]]
        tl = lad[lad["model"].isin([pm, "M0_persistence", "M1_seasonal_naive", "M4_boosted_trees"])].copy()
        tl["model"] = tl["model"].map(NICE)
        track = {"headline": summary["headline"], "ladder": _clean(tl.to_dict("records")), "warnings": _clean(warn),
                 "easy": (f"In tests on past years, the main model's forecast ranges were "
                          f"{round(100 * summary['headline']['wis_skill'])}% more accurate than assuming no change, and "
                          f"its 80% ranges held the real price {round(100 * summary['headline']['cov80'])}% of the time."),
                 "source": f"Backtest {start[:7]} to {end[:7]} ({'SYNTHETIC fake world' if synthetic else stage}); "
                           f"run {R.id}. The live 12-month track record replaces this once scored."}
        banner = ("SYNTHETIC DEMO: fake data with a planted truth. Not real places, not real forecasts." if synthetic else
                  f"EXPLORATORY DEMO: forecasts made from {last:%B %Y} using development-period data only. "
                  "They are a test of the system, not current warnings.")
        build_site(R.dir / "site", outlook, hist, track, cfg, rain, banner, expl)
    fp = R.finish(summary, snap)
    return {"run_dir": R.dir, "summary": summary, "verification": ver, **fp}


def _data_notes(run_dir: Path) -> list[str]:
    p = run_dir / "logs" / "audit.jsonl"
    notes = []
    if p.exists():
        for line in p.read_text().splitlines():
            r = json.loads(line)
            if r["kind"] == "data_quality":
                notes.append(f"{r.get('source')}: {r.get('note')}")
    return notes
