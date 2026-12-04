# EARLY-ACT KP26: open, preregistered early warning of food price spikes worldwide
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""The registered Stage A analysis: the frozen tests on target months from 2020-01 onward only (ISSUES #20).

usage: python tools/stageA_registered.py <confirmatory_run_dir> <out_dir>

The preregistration (section 2.2) defines Stage A as "target months 2020-01 to the last month in the frozen
snapshot". The frozen pipeline instead tested every rolling-origin month from 2012 onward, mixing in development
years. This tool reads the run's own sealed forecasts (tables/forecasts_backtest.csv.gz, checked against the run's
SHA256SUMS first), keeps the rows whose target month (origin + h months) is on or after periods.lock_start, and calls
the frozen functions exactly as the pipeline's step 4 does, with the same settings and seed. Nothing is refit and no
forecast or score is changed. Outside the code fingerprint; writes only to <out_dir>, never to the run folder.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))


def target_rows(run: Path, start: pd.Timestamp) -> pd.DataFrame:
    keep = []
    for ch in pd.read_csv(run / "tables" / "forecasts_backtest.csv.gz", chunksize=2_000_000, parse_dates=["origin"]):
        tgt = ch["origin"].values.astype("datetime64[M]") + ch["h"].to_numpy().astype("timedelta64[M]")
        keep.append(ch[tgt >= np.datetime64(start, "M")])
    return pd.concat(keep, ignore_index=True)


def main(run: Path, out: Path) -> None:
    from earlyact.config import load_config, lock_start
    from earlyact.hypotheses import evaluate, focus_check
    from earlyact.integrity import sha256_file, write_sha256sums
    from earlyact.pipeline import _clean
    from earlyact.summarize import (ladder_table, pit_hist, ranking_table, reliability, skill_by_horizon,
                                    useful_horizon, warnings_summary)

    run = Path(run).resolve()
    sums = dict(reversed(l.split("  ", 1)) for l in (run / "SHA256SUMS").read_text().splitlines() if l.strip())
    got = sha256_file(run / "tables" / "forecasts_backtest.csv.gz")
    if sums.get("tables/forecasts_backtest.csv.gz") != got:
        raise SystemExit("The forecast table does not match the run's SHA256SUMS; stopping.")
    cfg = load_config()
    S = json.loads((run / "tables" / "summary.json").read_text())
    seed = cfg["project"]["master_seed"]
    ph, pm = cfg["target"]["primary_horizon"], cfg["models"]["primary"]
    qs = cfg["quantiles"]
    start = lock_start(cfg)
    bt = target_rows(run, start)
    tgt = bt["origin"].values.astype("datetime64[M]") + bt["h"].to_numpy().astype("timedelta64[M]")
    print(f"rows with target month >= {start:%Y-%m}: {len(bt):,}; target months {str(tgt.min())} to {str(tgt.max())}")

    T = out / "tables"
    T.mkdir(parents=True, exist_ok=True)
    # --- the same calls, settings and seed as step 4 of the frozen pipeline ---
    B = cfg["evaluation"]["bootstrap_resamples"]
    lad = ladder_table(bt)
    lad.to_csv(T / "ladder.csv", index=False)
    hyp = evaluate(bt, cfg, cluster="iso3" if bt["iso3"].nunique() >= 3 else "market_id")
    hyp.to_csv(T / "hypotheses.csv", index=False)
    foc = focus_check(bt, cfg) if bt["iso3"].nunique() > 1 else None
    if foc is not None:
        foc.to_csv(T / f"hypotheses_focus_{cfg['focus_country']}.csv", index=False)
    sk = skill_by_horizon(bt, pm, cfg["models"]["baseline_primary"], B, seed)
    skc = skill_by_horizon(bt, pm, cfg["models"]["baseline_primary"], B, seed, group="iso3")
    sk.to_csv(T / "skill_by_horizon.csv", index=False)
    skc.to_csv(T / "skill_by_horizon_country.csv", index=False)
    uh = useful_horizon(skc)
    warn = warnings_summary(bt, pm, ph, cfg["evaluation"]["trigger_probability"], cfg["evaluation"]["cost_loss_ratios"])
    warn["hits_plus_misses"] = warn["hits"] + warn["misses"]
    rank = ranking_table(bt, ph, cfg["evaluation"]["ndcg_k"], seed,
                         [pm, "M4_boosted_trees", "M2_drift_climatology", "M0_persistence"])
    rank.to_csv(T / "ranking.csv", index=False)
    rel = reliability(bt, pm, ph)
    pit = pit_hist(bt, pm, ph, qs)
    head = lad[(lad["model"] == pm) & (lad["h"] == ph)].iloc[0]
    # --- summary in the same shape as the run's own summary.json, so the report reads both the same way ---
    sub = dict(S)
    sub.update({
        "headline": {"n": int(head["n"]), "wis_skill": float(head["wis_skill_vs_persistence"]),
                     "cov80": float(head["cov80"]), "cov95": float(head["cov95"]), "auc": float(head["auc"])},
        "ladder_primary": lad[lad["h"] == ph].to_dict("records"), "ladder_all": lad.to_dict("records"),
        "skill_all": sk.to_dict("records"), "useful_by_country": uh.to_dict("records"), "warnings": warn,
        "ranking": rank.to_dict("records"), "ranking_primary": rank[rank["model"] == pm].iloc[0].to_dict(),
        "ranking_random": rank[rank["model"] == "random order"].iloc[0].to_dict(),
        "hypotheses": hyp.to_dict("records"), "reliability": rel.to_dict("records"), "pit": pit,
        "focus_hypotheses": foc.to_dict("records") if foc is not None else None,
        "registered_subset": {"rule": "target month (origin + h) on or after periods.lock_start (preregistration section 2.2)",
                              "lock_start": f"{start:%Y-%m}", "first_target": str(tgt.min()), "last_target": str(tgt.max()),
                              "rows": int(len(bt)), "countries_scored": int(bt["iso3"].nunique()),
                              "series_scored": int(bt["series_id"].nunique()),
                              "source_run": run.name, "source_run_sha256sums": sha256_file(run / "SHA256SUMS"),
                              "forecast_table_sha256": got, "tool": "tools/stageA_registered.py (ISSUES #20)"},
    })
    with open(T / "summary.json", "w", encoding="utf-8") as fh:
        json.dump(_clean(sub), fh, indent=2, default=str, sort_keys=True)
    write_sha256sums(out)
    print(hyp[["id", "n", "n_clusters", "rel_change", "estimate", "p_holm", "verdict", "country_equal_check"]].to_string())


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
