# EARLY-ACT KP26: open, preregistered early warning of food price spikes worldwide
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: MIT
"""Statistical tests. All resample whole countries (clusters), because markets in one country move together.

paired_less   is model A's average score lower than model B's on the same forecasts? (one-sided)
tost_range    is a share (for example 80%-range coverage) inside [low, high]? (two one-sided tests)
holm          Holm's correction for a family of tests

Main estimates count every forecast equally. Each test also reports a pre-specified country-equal check
(every country counts the same: the mean of country means, tested across countries). The check is not part
of the Holm family; if it disagrees with the main result, the report says so.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats


def _cluster_sums(values: np.ndarray, clusters: np.ndarray):
    df = pd.DataFrame({"v": values, "c": clusters}).dropna()
    g = df.groupby("c")["v"].agg(["sum", "count"])
    return g["sum"].to_numpy(), g["count"].to_numpy()


def cluster_bootstrap_means(values, clusters, B: int, seed: int) -> tuple[float, np.ndarray]:
    s, n = _cluster_sums(np.asarray(values, float), np.asarray(clusters))
    rng = np.random.default_rng(seed)
    k = len(s)
    idx = rng.integers(0, k, size=(B, k))
    boots = s[idx].sum(axis=1) / n[idx].sum(axis=1)
    return float(s.sum() / n.sum()), boots


def paired_less(a: np.ndarray, b: np.ndarray, clusters: np.ndarray, B: int, seed: int) -> dict:
    """H: mean(a) < mean(b). Returns relative change, 95% CI of the mean difference and a one-sided p-value."""
    d = np.asarray(a, float) - np.asarray(b, float)
    ok = np.isfinite(d)
    if ok.sum() < 30 or len(np.unique(np.asarray(clusters)[ok])) < 3:
        return {"testable": False, "reason": f"too few paired forecasts ({int(ok.sum())}) or countries"}
    est, boots = cluster_bootstrap_means(d[ok], np.asarray(clusters)[ok], B, seed)
    p = (1 + np.sum(boots >= 0)) / (B + 1)
    mb = float(np.mean(np.asarray(b, float)[ok]))
    # Second way (cross-check): t-test on country-level mean differences.
    cm = pd.DataFrame({"d": d[ok], "c": np.asarray(clusters)[ok]}).groupby("c")["d"].mean()
    t_p = float(stats.ttest_1samp(cm, 0.0, alternative="less").pvalue) if len(cm) >= 3 else float("nan")
    # Country-equal check: every country counts the same (mean of country means), tested across countries.
    cb = pd.DataFrame({"b": np.asarray(b, float)[ok], "c": np.asarray(clusters)[ok]}).groupby("c")["b"].mean()
    ce = float(cm.mean())
    return {"testable": True, "n": int(ok.sum()), "n_clusters": int(len(cm)), "mean_diff": est,
            "rel_change": est / mb if mb else float("nan"), "ci95": [float(np.quantile(boots, 0.025)),
                                                                       float(np.quantile(boots, 0.975))],
            "p": float(p), "p_cluster_t": t_p,
            "country_equal_mean_diff": ce, "country_equal_rel_change": ce / float(cb.mean()) if cb.mean() else float("nan"),
            "country_equal_p": t_p, "countries_better": int((cm < 0).sum())}


def tost_range(values: np.ndarray, clusters: np.ndarray, low: float, high: float, B: int, seed: int) -> dict:
    v = np.asarray(values, float)
    ok = np.isfinite(v)
    if ok.sum() < 30:
        return {"testable": False, "reason": "too few forecasts"}
    est, boots = cluster_bootstrap_means(v[ok], np.asarray(clusters)[ok], B, seed)
    p_low = (1 + np.sum(boots <= low)) / (B + 1)     # H: mean > low
    p_high = (1 + np.sum(boots >= high)) / (B + 1)   # H: mean < high
    cm = pd.DataFrame({"v": v[ok], "c": np.asarray(clusters)[ok]}).groupby("c")["v"].mean()
    if len(cm) >= 3:   # country-equal check: TOST t-tests across country means
        p_ce = max(float(stats.ttest_1samp(cm, low, alternative="greater").pvalue),
                   float(stats.ttest_1samp(cm, high, alternative="less").pvalue))
    else:
        p_ce = float("nan")
    return {"testable": True, "n": int(ok.sum()), "estimate": est,
            "ci90": [float(np.quantile(boots, 0.05)), float(np.quantile(boots, 0.95))],
            "p": float(max(p_low, p_high)), "bounds": [low, high],
            "country_equal_estimate": float(cm.mean()), "country_equal_p": p_ce,
            "countries_inside": int(((cm >= low) & (cm <= high)).sum()), "n_clusters": int(len(cm))}


def holm(pvals: dict[str, float]) -> dict[str, float]:
    items = sorted(((k, v) for k, v in pvals.items() if v is not None and np.isfinite(v)), key=lambda kv: kv[1])
    m = len(items)
    out, running = {}, 0.0
    for i, (k, p) in enumerate(items):
        adj = min(1.0, (m - i) * p)
        running = max(running, adj)
        out[k] = running
    return out
