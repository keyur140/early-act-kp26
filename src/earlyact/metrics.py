# EARLY-ACT KP26: open, preregistered early warning of food price spikes worldwide
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: MIT
"""Scores. Each one is written so it can be recomputed a second, independent way in verify.py.

WIS        weighted interval score of the whole forecast range (lower is better; Bracher et al. 2021)
coverage   share of real values inside the 50%, 80%, 90% and 95% ranges
Brier      mean squared error of spike probabilities (lower is better)
AUC        chance that a real spike got a higher probability than a non-spike (0.5 = coin flip)
AP         average precision (area under the precision-recall curve), honest when spikes are rare
hit / FA   hit rate and false-alarm ratio of warnings at the preregistered trigger probability
d'         signal-detection sensitivity z(hit rate) - z(false-alarm rate) (from Logic-XAI)
REV        relative economic value of acting on warnings, for each cost/loss ratio (0 = no better than
           always/never acting, 1 = perfect)
NDCG@k     quality of the monthly "which markets will spike next" list
PIT        probability integral transform histogram (flat = honest ranges)
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import norm


def pinball(q: np.ndarray, y: np.ndarray, tau: float) -> np.ndarray:
    e = y - q
    return np.maximum(tau * e, (tau - 1) * e)


def wis(qpred: np.ndarray, y: np.ndarray, qs) -> np.ndarray:
    """Interval form: (0.5|y - median| + sum_k alpha_k/2 * IS_alpha_k) / (K + 0.5)."""
    qs = np.asarray(qs)
    K = len(qs) // 2
    m = qpred[:, K]
    total = 0.5 * np.abs(y - m)
    for i in range(K):
        lo, hi = qpred[:, i], qpred[:, len(qs) - 1 - i]
        alpha = 1 - (qs[len(qs) - 1 - i] - qs[i])
        IS = (hi - lo) + (2 / alpha) * (lo - y) * (y < lo) + (2 / alpha) * (y - hi) * (y > hi)
        total = total + alpha / 2 * IS
    return total / (K + 0.5)


def wis_from_pinball(qpred: np.ndarray, y: np.ndarray, qs) -> np.ndarray:
    """Second way: WIS = (1 / (K + 0.5)) * sum over all quantiles of the pinball loss (Bracher et al. 2021, eq. 4)."""
    qs = np.asarray(qs)
    K = len(qs) // 2
    s = sum(pinball(qpred[:, j], y, qs[j]) for j in range(len(qs)))
    return s / (K + 0.5)


def coverage(qpred: np.ndarray, y: np.ndarray, qs, level: float) -> np.ndarray:
    qs = np.asarray(qs)
    lo_tau, hi_tau = (1 - level) / 2, 1 - (1 - level) / 2
    i = int(np.argmin(np.abs(qs - lo_tau)))
    j = int(np.argmin(np.abs(qs - hi_tau)))
    return ((y >= qpred[:, i]) & (y <= qpred[:, j])).astype(float)


def brier(p: np.ndarray, o: np.ndarray) -> np.ndarray:
    return (p - o) ** 2


def auc(p: np.ndarray, o: np.ndarray) -> float:
    """Mann-Whitney form with average ranks for ties."""
    o = o.astype(bool)
    n1, n0 = o.sum(), (~o).sum()
    if n1 == 0 or n0 == 0:
        return float("nan")
    r = pd.Series(p).rank(method="average").to_numpy()
    return float((r[o].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def average_precision(p: np.ndarray, o: np.ndarray) -> float:
    o = o.astype(bool)
    if o.sum() == 0:
        return float("nan")
    order = np.argsort(-p, kind="mergesort")
    hits = o[order]
    prec = np.cumsum(hits) / np.arange(1, len(hits) + 1)
    return float(prec[hits].mean())


def warning_table(p: np.ndarray, o: np.ndarray, trigger: float) -> dict:
    w = p >= trigger
    o = o.astype(bool)
    hits, misses = int((w & o).sum()), int((~w & o).sum())
    fa, cn = int((w & ~o).sum()), int((~w & ~o).sum())
    hr = hits / (hits + misses) if hits + misses else float("nan")
    far_ratio = fa / (hits + fa) if hits + fa else float("nan")
    pofd = fa / (fa + cn) if fa + cn else float("nan")
    n = len(o)
    hr_c = min(max(hr, 0.5 / max(hits + misses, 1)), 1 - 0.5 / max(hits + misses, 1)) if np.isfinite(hr) else np.nan
    f_c = min(max(pofd, 0.5 / max(fa + cn, 1)), 1 - 0.5 / max(fa + cn, 1)) if np.isfinite(pofd) else np.nan
    dprime = float(norm.ppf(hr_c) - norm.ppf(f_c)) if np.isfinite(hr_c) and np.isfinite(f_c) else float("nan")
    return {"n": n, "hits": hits, "misses": misses, "false_alarms": fa, "correct_quiet": cn, "hit_rate": hr,
            "false_alarm_ratio": far_ratio, "false_alarm_rate": pofd, "d_prime": dprime}


def relative_economic_value(p: np.ndarray, o: np.ndarray, ratios) -> list[dict]:
    o = o.astype(bool)
    s = o.mean()
    out = []
    for r in ratios:
        act = p >= r
        e_f = r * act.mean() + (~act & o).mean()
        e_c = min(r, s)
        e_p = s * r
        v = (e_c - e_f) / (e_c - e_p) if e_c - e_p > 0 else float("nan")
        out.append({"cost_loss": r, "value": float(v)})
    return out


def ndcg_at_k(df: pd.DataFrame, score_col: str, outcome_col: str, k: int, group_col: str = "origin") -> pd.DataFrame:
    rows = []
    for g, d in df.groupby(group_col):
        rel = d[outcome_col].to_numpy()
        if rel.sum() == 0:
            continue
        order = np.argsort(-d[score_col].to_numpy(), kind="mergesort")
        disc = 1 / np.log2(np.arange(2, k + 2))
        top = rel[order][:k]
        dcg = float((top * disc[: len(top)]).sum())
        ideal = np.sort(rel)[::-1][:k]
        idcg = float((ideal * disc[: len(ideal)]).sum())
        rows.append({group_col: g, "ndcg": dcg / idcg if idcg > 0 else np.nan, "n": len(d), "spikes": int(rel.sum()),
                     "hits_in_top_k": int(top.sum())})
    return pd.DataFrame(rows)


def pit_values(qpred: np.ndarray, y: np.ndarray, qs) -> np.ndarray:
    qs = np.asarray(qs)
    out = np.empty(len(y))
    for r in range(len(y)):
        q = qpred[r]
        if y[r] <= q[0]:
            out[r] = qs[0] / 2
        elif y[r] >= q[-1]:
            out[r] = 1 - (1 - qs[-1]) / 2
        else:
            u = np.unique(q, return_index=True)[1]
            out[r] = np.interp(y[r], q[u], qs[u])
    return out
