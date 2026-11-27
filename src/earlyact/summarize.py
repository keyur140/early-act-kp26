# EARLY-ACT KP26: open, preregistered early warning of food price spikes worldwide
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: MIT
"""Turn scored forecasts into the summary tables used by reports, the website and verification."""
from __future__ import annotations

import numpy as np
import pandas as pd

from .metrics import auc, average_precision, ndcg_at_k, pit_values, relative_economic_value, warning_table
from .stats_tests import cluster_bootstrap_means


def ladder_table(bt: pd.DataFrame, base: str = "M0_persistence") -> pd.DataFrame:
    rows = []
    for (h, m), d in bt.groupby(["h", "model"]):
        ok = d.dropna(subset=["y"])
        sp = ok.dropna(subset=["spike"])
        rows.append({"h": h, "model": m, "n": len(ok), "wis": ok["wis"].mean(), "cov50": ok["cov50"].mean(),
                     "cov80": ok["cov80"].mean(), "cov95": ok["cov95"].mean(), "brier": sp["brier"].mean(),
                     "auc": auc(sp["p_spike"].to_numpy(), sp["spike"].to_numpy()),
                     "ap": average_precision(sp["p_spike"].to_numpy(), sp["spike"].to_numpy()),
                     "spike_rate": sp["spike"].mean(), "dir_right": ok["dir_right"].mean(),
                     "median_abs_err": ok["abs_err"].median()})
    t = pd.DataFrame(rows)
    b = t[t["model"] == base].set_index("h")["wis"]
    t["wis_skill_vs_persistence"] = 1 - t["wis"] / t["h"].map(b)
    return t.sort_values(["h", "model"]).reset_index(drop=True)


def skill_by_horizon(bt: pd.DataFrame, model: str, base: str, B: int, seed: int, group: str | None = None) -> pd.DataFrame:
    rows = []
    groups = [(None, bt)] if group is None else list(bt.groupby(group))
    for g, dd in groups:
        for h, d in dd.groupby("h"):
            a = d[d["model"] == model].set_index(["series_id", "origin"])["wis"]
            b = d[d["model"] == base].set_index(["series_id", "origin"])["wis"]
            j = pd.concat([a.rename("a"), b.rename("b")], axis=1, join="inner").dropna()
            if len(j) < 30:
                continue
            cl = d[d["model"] == model].set_index(["series_id", "origin"]).loc[j.index, "iso3" if group is None else "market_id"]
            # skill = 1 - sum(a)/sum(b); bootstrap the ratio by resampling clusters
            rng = np.random.default_rng(seed + h)
            df = pd.DataFrame({"a": j["a"].to_numpy(), "b": j["b"].to_numpy(), "c": cl.to_numpy()})
            agg = df.groupby("c")[["a", "b"]].sum()
            A, Bv = agg["a"].to_numpy(), agg["b"].to_numpy()
            idx = rng.integers(0, len(A), size=(B, len(A)))
            boots = 1 - A[idx].sum(1) / Bv[idx].sum(1)
            rows.append({"group": g if g is not None else "all", "h": h, "n": len(j), "clusters": len(A),
                         "skill": 1 - A.sum() / Bv.sum(), "lo95": float(np.quantile(boots, 0.025)),
                         "hi95": float(np.quantile(boots, 0.975))})
    return pd.DataFrame(rows)


def useful_horizon(sk: pd.DataFrame) -> pd.DataFrame:
    out = []
    for g, d in sk.groupby("group"):
        good = d[d["lo95"] > 0]["h"]
        out.append({"group": g, "useful_up_to_months": int(good.max()) if len(good) else 0})
    return pd.DataFrame(out)


def warnings_summary(bt: pd.DataFrame, model: str, h: int, trigger: float, ratios) -> dict:
    d = bt[(bt["model"] == model) & (bt["h"] == h)].dropna(subset=["spike"])
    return {"model": model, "h": h, "trigger_probability": trigger,
            **warning_table(d["p_spike"].to_numpy(), d["spike"].to_numpy(), trigger),
            "economic_value": relative_economic_value(d["p_spike"].to_numpy(), d["spike"].to_numpy(), ratios)}


def ranking_table(bt: pd.DataFrame, h: int, k: int, seed: int, models) -> pd.DataFrame:
    rows = []
    for m in models:
        d = bt[(bt["model"] == m) & (bt["h"] == h)].dropna(subset=["spike"])
        if d.empty:
            continue
        nd = ndcg_at_k(d, "p_spike", "spike", k)
        rows.append({"model": m, "months": len(nd), "ndcg": nd["ndcg"].mean(),
                     "hits_in_top_k": nd["hits_in_top_k"].sum() / max(np.minimum(nd["spikes"], k).sum(), 1)})
    d = bt[(bt["model"] == models[0]) & (bt["h"] == h)].dropna(subset=["spike"]).copy()
    rng = np.random.default_rng(seed)
    vals = []
    for _ in range(50):
        d["rand"] = rng.uniform(size=len(d))
        vals.append(ndcg_at_k(d, "rand", "spike", k)["ndcg"].mean())
    rows.append({"model": "random order", "months": len(ndcg_at_k(d, "rand", "spike", k)), "ndcg": float(np.mean(vals)),
                 "hits_in_top_k": np.nan})
    return pd.DataFrame(rows)


def reliability(bt: pd.DataFrame, model: str, h: int, bins: int = 10) -> pd.DataFrame:
    d = bt[(bt["model"] == model) & (bt["h"] == h)].dropna(subset=["spike"])
    d = d.assign(bin=np.minimum((d["p_spike"] * bins).astype(int), bins - 1))
    return d.groupby("bin").agg(p_mean=("p_spike", "mean"), observed=("spike", "mean"), n=("spike", "size")).reset_index()


def pit_hist(bt: pd.DataFrame, model: str, h: int, qs, bins: int = 10) -> list[float]:
    d = bt[(bt["model"] == model) & (bt["h"] == h)].dropna(subset=["y"])
    q = d[[f"q{t:g}" for t in qs]].to_numpy()
    pv = pit_values(q, d["y"].to_numpy(), qs)
    hist, _ = np.histogram(pv, bins=bins, range=(0, 1))
    return (hist / max(hist.sum(), 1)).tolist()


def coverage_by_period(bt: pd.DataFrame, model: str, h: int, periods: dict) -> pd.DataFrame:
    rows = []
    d = bt[(bt["model"] == model) & (bt["h"] == h)].dropna(subset=["y"])
    for name, (start, end, countries) in periods.items():
        sel = d[(d["origin"] >= start) & (d["origin"] <= end)]
        if countries:
            sel = sel[sel["iso3"].isin(countries)]
        rows.append({"period": name, "n": len(sel), "cov80": sel["cov80"].mean(), "wis": sel["wis"].mean()})
    return pd.DataFrame(rows)


def data_summary(tables: dict, design: pd.DataFrame) -> dict:
    p = tables["prices"]
    by_c = p.groupby("iso3").agg(series=("series_id", "nunique"), markets=("market_id", "nunique"),
                                 first=("month", "min"), last=("month", "max")).reset_index()
    return {"countries": int(p["iso3"].nunique()), "markets": int(p["market_id"].nunique()),
            "series": int(p["series_id"].nunique()), "price_rows": int(len(p)),
            "first_month": str(p["month"].min().date()), "last_month": str(p["month"].max().date()),
            "design_rows": int(len(design)), "commodities": sorted(p["commodity"].unique().tolist())[:30],
            "rain_source": (tables["rain"]["source"].iloc[0] if len(tables["rain"]) else "none"),
            "conflict_rows": int(len(tables["conflict"])), "by_country": by_c.astype(str).to_dict("records"),
            "lock": tables.get("lock")}


def cluster_mean_ci(values, clusters, B, seed):
    est, boots = cluster_bootstrap_means(values, clusters, B, seed)
    return est, float(np.quantile(boots, 0.025)), float(np.quantile(boots, 0.975))
