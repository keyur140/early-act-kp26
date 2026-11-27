# EARLY-ACT KP26: open, preregistered early warning of food price spikes worldwide
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: MIT
"""Figures for the run report (PNG, 150 dpi). Colours are colour-blind safe."""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

BLUE, ORANGE, GREY, GREEN, RED = "#2a6fbb", "#e07b10", "#8a8a8a", "#2e8b57", "#c0392b"
NICE = {"M0_persistence": "M0 no change", "M1_seasonal_naive": "M1 same as last year",
        "M2_drift_climatology": "M2 usual change", "M3_pooled_linear": "M3 linear",
        "M4_boosted_trees": "M4 boosted trees", "M4_boosted_trees_no_rain": "M4 without rainfall",
        "M5_neural_net": "M5 neural net", "M6_ensemble": "M6 ensemble", "M7_ensemble_conformal": "M7 ensemble + conformal"}


def _save(fig, path: Path) -> Path:
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def ladder_bars(ladder: pd.DataFrame, h: int, path: Path) -> Path:
    d = ladder[ladder["h"] == h].copy()
    d["name"] = d["model"].map(NICE).fillna(d["model"])
    fig, ax = plt.subplots(figsize=(7, 3.6))
    cols = [GREY if m.startswith(("M0", "M1", "M2")) else BLUE for m in d["model"]]
    ax.barh(d["name"], d["wis_skill_vs_persistence"] * 100, color=cols)
    ax.axvline(0, color="black", lw=0.8)
    ax.set_xlabel("% lower forecast error than 'no change' (above 0 = better)")
    ax.set_title(f"Model ladder, {h} months ahead")
    ax.invert_yaxis()
    return _save(fig, path)


def skill_curve(sk: pd.DataFrame, path: Path) -> Path:
    fig, ax = plt.subplots(figsize=(6, 3.4))
    d = sk[sk["group"] == "all"].sort_values("h")
    ax.plot(d["h"], d["skill"] * 100, "o-", color=BLUE)
    ax.fill_between(d["h"], d["lo95"] * 100, d["hi95"] * 100, color=BLUE, alpha=0.2)
    ax.axhline(0, color="black", lw=0.8)
    ax.set_xlabel("months ahead")
    ax.set_ylabel("% better than 'no change'")
    ax.set_title("How far ahead the main model helps (95% band)")
    return _save(fig, path)


def reliability_plot(rel: pd.DataFrame, path: Path) -> Path:
    fig, ax = plt.subplots(figsize=(4.2, 4.2))
    ax.plot([0, 1], [0, 1], "--", color=GREY)
    ax.scatter(rel["p_mean"], rel["observed"], s=np.clip(rel["n"] / rel["n"].max() * 200, 10, 200), color=ORANGE)
    ax.set_xlabel("forecast chance of a spike")
    ax.set_ylabel("how often a spike really happened")
    ax.set_title("Are the chances honest?")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    return _save(fig, path)


def pit_plot(pit: list[float], path: Path) -> Path:
    fig, ax = plt.subplots(figsize=(4.6, 3.0))
    ax.bar(np.arange(len(pit)) / len(pit) + 0.05, pit, width=0.09, color=BLUE)
    ax.axhline(1 / len(pit), color="black", lw=0.8, ls="--")
    ax.set_title("Where real values fell inside the forecast range (flat = honest)")
    ax.set_xlabel("position inside the forecast distribution")
    return _save(fig, path)


def fan_charts(prices: pd.DataFrame, bt: pd.DataFrame, model: str, h: int, series: list[str], qs, path: Path) -> Path:
    n = len(series)
    fig, axes = plt.subplots(n, 1, figsize=(7, 2.2 * n), squeeze=False)
    for ax, sid in zip(axes[:, 0], series):
        p = prices[prices["series_id"] == sid].sort_values("month")
        d = bt[(bt["series_id"] == sid) & (bt["model"] == model) & (bt["h"] == h)].sort_values("origin")
        tgt = d["origin"] + pd.DateOffset(months=h)
        base = np.exp(d["lp"])
        ax.plot(p["month"], p["price"], color=ORANGE, lw=1.2, label="real price")
        ax.plot(tgt, base * np.exp(d["q0.5"]), color=BLUE, lw=1, label=f"forecast made {h} months before")
        ax.fill_between(tgt, base * np.exp(d["q0.1"]), base * np.exp(d["q0.9"]), color=BLUE, alpha=0.2, label="80% range")
        sp = d[d["spike"] == 1]
        ax.scatter(sp["origin"] + pd.DateOffset(months=h), np.exp(sp["lp"] + sp["y"]), color=RED, s=10, label="spike month", zorder=3)
        ax.set_title(sid.replace("|", " | "), fontsize=8)
        ax.tick_params(labelsize=7)
    axes[0, 0].legend(fontsize=7, loc="upper left")
    return _save(fig, path)
