# EARLY-ACT KP26: open, preregistered early warning of food price spikes worldwide
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: MIT
"""Model ladder implementation (see models/__init__.py for the plain-language list)."""
from __future__ import annotations

import warnings

import numpy as np
import pandas as pd
from scipy.stats import norm

from .. import audit
from ..features import feature_columns
from .nn import QuantileMLP

LADDER = ["M0_persistence", "M1_seasonal_naive", "M2_drift_climatology", "M3_pooled_linear", "M4_boosted_trees",
          "M5_neural_net", "M6_ensemble", "M7_ensemble_conformal"]


def _normal_quantiles(center: np.ndarray, sd: np.ndarray, qs: np.ndarray) -> np.ndarray:
    return center[:, None] + sd[:, None] * norm.ppf(qs)[None, :]


def _matrix(df: pd.DataFrame, cols: list[str], stats: dict | None = None):
    X = df[cols].to_numpy(dtype=float)
    if stats is None:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            mu = np.nanmean(X, axis=0)
            sd = np.nanstd(X, axis=0)
        mu = np.nan_to_num(mu)
        sd = np.where(np.isfinite(sd) & (sd > 0), sd, 1.0)
        stats = {"mu": mu, "sd": sd}
    Z = (X - stats["mu"]) / stats["sd"]
    Z = np.clip(np.nan_to_num(Z, nan=0.0), -8, 8)
    return Z, stats


def _sorted(q: np.ndarray) -> np.ndarray:
    return np.sort(q, axis=1)


def fit_predict_block(train: pd.DataFrame, test: pd.DataFrame, h: int, cfg: dict, seed: int,
                      use_rain: bool = True, which: tuple[str, ...] | None = None) -> dict[str, np.ndarray]:
    """Fit on `train` (rows whose target is already known) and forecast `test`. Returns quantiles of y_h."""
    qs = np.asarray(cfg["quantiles"])
    which = which or tuple(LADDER[:6])
    out: dict[str, np.ndarray] = {}
    sd_te = test[f"hist_sd_{h}"].to_numpy()
    n = len(test)
    if "M0_persistence" in which:
        out["M0_persistence"] = _normal_quantiles(np.zeros(n), sd_te, qs)
    if "M1_seasonal_naive" in which:
        c = test[f"snaive_{h}"].to_numpy()
        c = np.where(np.isfinite(c), c, np.nan_to_num(test[f"sexp_{h}"].to_numpy()))
        out["M1_seasonal_naive"] = _normal_quantiles(c, sd_te, qs)
    if "M2_drift_climatology" in which:
        out["M2_drift_climatology"] = _normal_quantiles(test[f"hist_mean_{h}"].to_numpy(), sd_te, qs)

    learn = [m for m in ("M3_pooled_linear", "M4_boosted_trees", "M5_neural_net") if m in which]
    if not learn:
        return out
    tr = train.dropna(subset=[f"y_{h}"]).sort_values("origin")
    if len(tr) < 500:
        audit.log("model_skipped", h=h, reason=f"only {len(tr)} training rows")
        return out
    cols = feature_columns(tr, h, use_rain=use_rain)
    ytr = (tr[f"y_{h}"] / tr[f"hist_sd_{h}"]).to_numpy()
    ytr = np.clip(ytr, -10, 10)
    Xtr, st = _matrix(tr, cols)
    Xte, _ = _matrix(test, cols, st)
    scale = sd_te[:, None]
    cap = cfg["models"]["safety_cap_log"]

    if "M3_pooled_linear" in learn:
        from sklearn.linear_model import Ridge
        mdl = Ridge(alpha=10.0).fit(Xtr, ytr)
        res = ytr - mdl.predict(Xtr)
        rq = np.quantile(res, qs)
        out["M3_pooled_linear"] = (mdl.predict(Xte)[:, None] + rq[None, :]) * scale
    if "M4_boosted_trees" in learn:
        import lightgbm as lgb
        g = cfg["models"]["gbm"]
        preds = []
        for q in qs:
            mdl = lgb.LGBMRegressor(objective="quantile", alpha=float(q), n_estimators=g["n_estimators"],
                                    learning_rate=g["learning_rate"], num_leaves=g["num_leaves"],
                                    min_child_samples=g["min_child_samples"], subsample=g["subsample"],
                                    subsample_freq=1, colsample_bytree=g["colsample_bytree"], random_state=seed,
                                    deterministic=True, force_row_wise=True, n_jobs=1, verbose=-1)
            mdl.fit(Xtr, ytr)
            preds.append(mdl.predict(Xte))
        out["M4_boosted_trees"] = _sorted(np.column_stack(preds)) * scale
    if "M5_neural_net" in learn:
        c = cfg["models"]["nn"]
        mdl = QuantileMLP(qs, hidden=c["hidden"], epochs=c["epochs"], batch_size=c["batch_size"],
                          learning_rate=c["learning_rate"], weight_decay=c["weight_decay"], patience=c["patience"],
                          seed=seed).fit(Xtr, ytr)
        out["M5_neural_net"] = _sorted(mdl.predict(Xte)) * scale
    for k in list(out):
        capped = np.abs(out[k]) > cap
        if capped.any():
            audit.log("safety_cap", model=k, h=h, n_values=int(capped.sum()))
        out[k] = np.clip(out[k], -cap, cap)
    members = [m for m in cfg["models"]["ensemble_members"] if m in out]
    if members:
        out["M6_ensemble"] = _sorted(np.mean([out[m] for m in members], axis=0))
    return out


def conformal_adjust(pred: np.ndarray, calib_pred: np.ndarray, calib_y: np.ndarray, calib_sd: np.ndarray,
                     test_sd: np.ndarray, qs: np.ndarray, min_points: int) -> np.ndarray:
    """Conformalised quantile regression (Romano et al. 2019) on the scale of each series' usual change.

    For every symmetric pair of quantiles (for example 10% and 90%), the past-only conformity scores
    max(lower - y, y - upper) tell how much to widen (or narrow) the range so it holds its nominal share.
    The median is unchanged. With too few past points the forecast is returned unchanged (and logged).
    """
    if len(calib_y) < min_points:
        return pred
    lo_hi = [(i, len(qs) - 1 - i) for i in range(len(qs) // 2)]
    out = pred.copy()
    cp = calib_pred / calib_sd[:, None]
    cy = calib_y / calib_sd
    for i, j in lo_hi:
        level = qs[j] - qs[i]
        e = np.maximum(cp[:, i] - cy, cy - cp[:, j])
        n = len(e)
        k = min(1.0, level * (1 + 1 / n))
        adj = np.quantile(e, k)
        out[:, i] = pred[:, i] - adj * test_sd
        out[:, j] = pred[:, j] + adj * test_sd
    return np.sort(out, axis=1)


def spike_probability(qpred: np.ndarray, thr: np.ndarray, qs) -> np.ndarray:
    """P(change >= threshold) from forecast quantiles: straight lines between quantiles, normal-shaped tails."""
    qs = np.asarray(qs)
    p = np.empty(len(thr))
    for r in range(len(thr)):
        q = qpred[r]
        t = thr[r]
        if not np.isfinite(t):
            p[r] = np.nan
            continue
        if t <= q[0]:
            s = max((q[len(q) // 2] - q[0]) / max(norm.ppf(1 - qs[0]), 1e-6), 1e-6)
            p[r] = 1 - norm.cdf((t - q[len(q) // 2]) / s)
        elif t >= q[-1]:
            s = max((q[-1] - q[len(q) // 2]) / max(norm.ppf(qs[-1]), 1e-6), 1e-6)
            p[r] = 1 - norm.cdf((t - q[len(q) // 2]) / s)
        else:
            u = np.unique(q, return_index=True)[1]
            p[r] = 1 - np.interp(t, q[u], qs[u])
    # Rounded to 10 decimals so forecasts that are equal up to floating-point noise are scored as exact ties,
    # in memory and in the saved tables alike (issue log #9).
    return np.round(np.clip(p, 0.001, 0.999), 10)
