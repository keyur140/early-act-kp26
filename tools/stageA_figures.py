# EARLY-ACT KP26: open, preregistered early warning of food price spikes worldwide
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Draw the figures of the Stage A paper from the registered result files. Outside the code fingerprint.

usage: python tools/stageA_figures.py <run_dir> --registered DIR --details CSV --timeline JSON [--out docs/img/stageA]

Every plotted value is read from the registered Stage A files (target months 2020-01 onward), never from the run's
all-years figures. Figure 2 is a schematic of the registered spike rule and shows no data. Writes PNG files and
figures.json (file name, SHA-256 and the source files of each figure).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from stageA_preprint_md import cname  # noqa: E402

BLUE, ORANGE, AQUA, YELLOW = "#257de0", "#f47230", "#00b894", "#f2a600"
INK, INK2, GRID, BAND = "#191919", "#666666", "#e6e6e6", "#efefef"
NAME = {"M0_persistence": "M0 persistence", "M1_seasonal_naive": "M1 seasonal naive",
        "M2_drift_climatology": "M2 drift climatology", "M3_pooled_linear": "M3 ridge regression",
        "M4_boosted_trees": "M4 boosted trees", "M4_boosted_trees_no_rain": "M4 boosted trees, no rain",
        "M5_neural_net": "M5 neural network", "M6_ensemble": "M6 ensemble", "M7_ensemble_conformal": "M7 conformal ensemble"}

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": INK2, "axes.labelcolor": INK, "axes.titlesize": 10,
    "axes.titleweight": "bold", "axes.titlelocation": "left", "xtick.color": INK2, "ytick.color": INK2,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6,
    "axes.axisbelow": True, "legend.frameon": False, "savefig.dpi": 220, "savefig.bbox": "tight", "figure.facecolor": "white"})


def pctfmt(ax, axis="y"):
    f = matplotlib.ticker.FuncFormatter(lambda x, _: f"{100 * x:.0f}%" if abs(100 * x - round(100 * x)) < 1e-9 else f"{100 * x:.1f}%")
    (ax.yaxis if axis == "y" else ax.xaxis).set_major_formatter(f)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("run")
    ap.add_argument("--registered", required=True)
    ap.add_argument("--details", required=True)
    ap.add_argument("--timeline", required=True)
    ap.add_argument("--out", default="docs/img/stageA")
    a = ap.parse_args()
    run, T, out = Path(a.run), Path(a.registered) / "tables", Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    S = json.loads((T / "summary.json").read_text())
    CE = json.loads((run / "config_effective.json").read_text())
    TL = json.loads(Path(a.timeline).read_text())
    RS, W, pm, ph = S["registered_subset"], S["warnings"], S["primary_model"], S["primary_horizon"]
    SK, SKC = pd.read_csv(T / "skill_by_horizon.csv"), pd.read_csv(T / "skill_by_horizon_country.csv")
    LAD, H, F = pd.read_csv(T / "ladder.csv"), pd.read_csv(T / "hypotheses.csv"), pd.read_csv(T / "hypotheses_focus_IND.csv")
    DET = pd.read_csv(a.details)
    made = []

    def save(fig, name, title, sources):
        p = out / name
        fig.savefig(p)
        plt.close(fig)
        made.append({"file": name, "title": title, "sha256": hashlib.sha256(p.read_bytes()).hexdigest(), "sources": sources})

    # ---- Figure 1: timeline of the study ---------------------------------------------------------------
    P = CE["periods"]
    d = lambda s: pd.Timestamp(s[:7] + "-01")  # noqa: E731
    reg = pd.Timestamp(TL["registered_utc"][:10])
    fig, ax = plt.subplots(figsize=(7.2, 2.1))
    rows = [("Development years (seen while building)", d(P["dev_start"]), d(P["dev_end"]) + pd.offsets.MonthEnd(0), INK2),
            ("Stage A: hidden years", d(RS["first_target"]),
             d(RS["last_target"]) + pd.offsets.MonthEnd(0), BLUE),
            (f"Stage B: {P['live_n_issues']} live monthly issues", d(P["live_first_issue"]),
             d(P["live_first_issue"]) + pd.DateOffset(months=int(P["live_n_issues"])) - pd.Timedelta(days=1), ORANGE)]
    for i, (lab, s, e, c) in enumerate(rows):
        ax.barh(2 - i, (e - s).days, left=s, height=0.5, color=c)
        if i < 2:
            ax.text(s + pd.Timedelta(days=60), 2 - i, lab, fontsize=8, color="white", va="center", weight="bold")
        else:
            ax.text(s, 2 - i + 0.32, lab, fontsize=8, color=INK, va="bottom")
    ax.axvline(reg, color=INK, lw=1.2, ls="--")
    ax.text(reg, -0.75, f" Registration {reg:%d %b %Y}\n Stage A run the same day", fontsize=7.5, color=INK, va="bottom", ha="right")
    ax.set_yticks([])
    ax.set_ylim(-0.8, 2.7)
    ax.xaxis.set_major_locator(mdates.YearLocator(2))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax.grid(axis="y", visible=False)
    save(fig, "fig1_timeline.png", "Timeline of the study", ["config_effective.json periods", "timeline.json", "summary.json registered_subset"])

    # ---- Figure 2: schematic of the spike rule -----------------------------------------------------------
    z = float(CE["target"]["spike_z"])
    x = np.linspace(-4, 4, 400)
    y = np.exp(-x ** 2 / 2) / np.sqrt(2 * np.pi)
    fig, ax = plt.subplots(figsize=(6.4, 2.6))
    ax.plot(x, y, color=BLUE, lw=2)
    ax.fill_between(x[x >= z], y[x >= z], color=ORANGE, alpha=0.85, lw=0)
    ax.axvline(0, color=INK2, lw=1, ls=":")
    ax.axvline(z, color=INK, lw=1.2, ls="--")
    ax.text(-1.4, 0.33, "dotted line m:\nthe series' usual change", fontsize=8, color=INK2, ha="right")
    ax.text(z, 0.3, f" m + {z:g} s: spike line", fontsize=8, color=INK)
    ax.text(z + 0.9, 0.06, "spike", fontsize=9, color=INK, weight="bold")
    ax.set_xticks([-2, -1, 0, 1, 2], ["m − 2s", "m − s", "m", "m + s", "m + 2s"])
    ax.set_yticks([])
    ax.set_xlabel("Change in log price over h months (past changes of the same series only)")
    ax.grid(False)
    save(fig, "fig2_spike_rule.png", "The registered spike rule (schematic)", ["config_effective.json target.spike_z"])

    # ---- Figure 3: skill by horizon ----------------------------------------------------------------------
    sk = SK[SK["group"] == "all"].sort_values("h")
    fig, ax = plt.subplots(figsize=(6.4, 2.9))
    ax.errorbar(sk["h"], sk["skill"], yerr=[sk["skill"] - sk["lo95"], sk["hi95"] - sk["skill"]], color=BLUE, lw=2,
                marker="o", ms=7, mfc=BLUE, mec="white", mew=1.5, capsize=4, elinewidth=1.2)
    for _, r in sk.iterrows():
        ax.text(r["h"], r["hi95"] + 0.006, f"{100 * r['skill']:.1f}%", ha="center", fontsize=8, color=INK)
    ax.axhline(0, color=INK2, lw=1)
    ax.set_xticks(sk["h"])
    ax.set_xlabel("Forecast horizon (months ahead)")
    ax.set_ylabel("Less error than 'no change'")
    ax.set_ylim(min(0, sk["lo95"].min()) - 0.01, sk["hi95"].max() + 0.03)
    pctfmt(ax)
    save(fig, "fig4_skill_by_horizon.png", "Skill by horizon", ["tables/skill_by_horizon.csv"])

    # ---- Figure 4: model ladder at the primary horizon --------------------------------------------------
    lad = LAD[LAD["h"] == ph].sort_values("wis_skill_vs_persistence")
    fig, axs = plt.subplots(1, 2, figsize=(7.4, 3.2), sharey=True, gridspec_kw={"wspace": 0.08})
    yy = np.arange(len(lad))
    cols = [ORANGE if m == pm else BLUE for m in lad["model"]]
    axs[0].barh(yy, lad["wis_skill_vs_persistence"], color=cols, height=0.6)
    axs[0].axvline(0, color=INK2, lw=1)
    for i, v in enumerate(lad["wis_skill_vs_persistence"]):
        axs[0].text(v + (0.006 if v >= 0 else -0.006), i, f"{100 * v:+.1f}%", va="center", ha="left" if v >= 0 else "right", fontsize=7.5)
    axs[0].set_yticks(yy, [NAME.get(m, m) for m in lad["model"]])
    axs[0].set_xlabel("Less error than 'no change' (WIS)")
    axs[0].set_xlim(lad["wis_skill_vs_persistence"].min() - 0.13, lad["wis_skill_vs_persistence"].max() + 0.08)
    pctfmt(axs[0], "x")
    axs[1].axvspan(0.75, 0.85, color=BAND, lw=0)
    axs[1].axvline(0.80, color=INK2, lw=1, ls=":")
    axs[1].scatter(lad["cov80"], yy, color=cols, s=40, zorder=3, edgecolor="white", linewidth=1)
    axs[1].set_xlabel("Share inside the 80% range (shaded: 75% to 85%)")
    axs[1].set_xlim(0.6, 0.95)
    pctfmt(axs[1], "x")
    save(fig, "fig6_model_ladder.png", "Model ladder at the primary horizon", ["tables/ladder.csv"])

    # ---- Figure 5: skill by country at the primary horizon -------------------------------------------------
    c3 = SKC[SKC["h"] == ph].copy()
    c3["name"] = c3["group"].map(cname).replace({"Congo, The Democratic Republic of the": "Congo (Dem. Rep.)"})
    c3 = c3.sort_values("skill", ascending=False).reset_index(drop=True)
    half = (len(c3) + 1) // 2
    allv = sk.set_index("h").loc[ph, "skill"]
    lo, hi = min(c3["lo95"].min(), c3["skill"].min()) - 0.02, max(c3["hi95"].max(), c3["skill"].max()) + 0.02
    fig, axs = plt.subplots(1, 2, figsize=(7.4, 0.15 * half + 1.6), gridspec_kw={"wspace": 0.5})
    for ax, part in zip(axs, (c3.iloc[:half], c3.iloc[half:])):
        part = part.iloc[::-1]
        multi = (part["clusters"] >= 2).values
        yy = np.arange(len(part))
        ax.hlines(yy[multi], part["lo95"][multi], part["hi95"][multi], color=BLUE, lw=1.3, alpha=0.6)
        ax.scatter(part["skill"][multi], yy[multi], color=BLUE, s=14, zorder=3, label="several markets (95% interval)")
        ax.scatter(part["skill"][~multi], yy[~multi], color=YELLOW, marker="D", s=14, zorder=3, edgecolor=INK2,
                   linewidth=0.5, label="one market (no interval)")
        ax.axvline(0, color=INK, lw=1)
        ax.axvline(allv, color=ORANGE, lw=1.2, ls="--", label=f"all countries: {100 * allv:.1f}%")
        ax.set_yticks(yy, part["name"], fontsize=6.8)
        ax.set_ylim(-1, len(part))
        ax.set_xlim(lo, hi)
        ax.set_xlabel("Less error than 'no change' (WIS)", fontsize=8)
        pctfmt(ax, "x")
    h_, l_ = axs[1].get_legend_handles_labels()
    fig.legend(h_, l_, loc="lower center", ncol=3, fontsize=7.5, bbox_to_anchor=(0.5, -0.02))
    fig.subplots_adjust(bottom=0.09)
    save(fig, "fig5_skill_by_country.png", "Skill by country", ["tables/skill_by_horizon_country.csv"])

    # ---- Figure 6: 80% coverage by country --------------------------------------------------------------
    d3 = DET[DET["h"] == ph]
    fig, ax = plt.subplots(figsize=(6.4, 2.8))
    ax.axvspan(0.75, 0.85, color=BAND, lw=0, label="registered range 75% to 85%")
    bins = np.arange(np.floor(d3["cov80"].min() * 40) / 40, 1.0001, 0.025)
    ax.hist(d3["cov80"], bins=bins, color=BLUE, edgecolor="white", linewidth=2)
    ax.axvline(S["headline"]["cov80"], color=ORANGE, lw=1.5, ls="--", label=f"all forecasts: {100 * S['headline']['cov80']:.1f}%")
    ax.set_xlabel("Share of real prices inside the 80% range, by country (3 months ahead)")
    ax.set_ylabel("Countries")
    ax.yaxis.set_major_locator(matplotlib.ticker.MaxNLocator(integer=True))
    pctfmt(ax, "x")
    ax.legend(fontsize=7.5, loc="upper left")
    save(fig, "fig9_coverage_by_country.png", "80% coverage by country", ["country_details.csv"])

    # ---- Figure 7: reliability and PIT -----------------------------------------------------------------------
    rel = pd.DataFrame(S["reliability"])
    fig, axs = plt.subplots(1, 2, figsize=(7.4, 3.0), gridspec_kw={"wspace": 0.3})
    axs[0].plot([0, 1], [0, 1], color=INK2, lw=1, ls=":")
    sz = 12 + 220 * np.sqrt(rel["n"] / rel["n"].max())
    axs[0].scatter(rel["p_mean"], rel["observed"], s=sz, color=BLUE, edgecolor="white", linewidth=1, zorder=3)
    axs[0].axvline(W["trigger_probability"], color=ORANGE, lw=1.2, ls="--")
    axs[0].text(W["trigger_probability"], 0.92, " warning trigger", color=INK, fontsize=7.5)
    axs[0].set_xlim(0, 1)
    axs[0].set_ylim(0, 1)
    axs[0].set_xlabel("Spike chance given (bin mean)")
    axs[0].set_ylabel("Share that really spiked")
    pctfmt(axs[0])
    pctfmt(axs[0], "x")
    axs[0].set_title("a. Reliability (dot size: forecasts)", fontsize=9)
    pit = np.array(S["pit"])
    axs[1].bar(np.arange(len(pit)) + 0.5, pit, width=0.92, color=BLUE)
    axs[1].axhline(1 / len(pit), color=ORANGE, lw=1.2, ls="--")
    axs[1].text(0.1, 1 / len(pit) + 0.004, "perfect: 10% each", color=INK, fontsize=7.5)
    axs[1].set_xticks(range(0, len(pit) + 1, 2), [f"{10 * i}%" for i in range(0, len(pit) + 1, 2)])
    axs[1].set_xlabel("Position of the real value in the forecast range")
    axs[1].set_ylabel("Share of forecasts")
    pctfmt(axs[1])
    axs[1].set_title("b. PIT histogram", fontsize=9)
    save(fig, "fig7_reliability_pit.png", "Reliability and PIT", ["summary.json reliability", "summary.json pit"])

    # ---- Figure 8: warnings ---------------------------------------------------------------------------------
    fig, axs = plt.subplots(1, 2, figsize=(7.4, 2.9), gridspec_kw={"wspace": 0.35, "width_ratios": [1, 1.3]})
    cats = ["Spikes\nwarned (hits)", "Spikes\nmissed", "False\nalarms"]
    vals = [int(W["hits"]), int(W["misses"]), int(W["false_alarms"])]
    axs[0].bar(cats, vals, color=[BLUE, ORANGE, YELLOW], width=0.6)
    for i, v in enumerate(vals):
        axs[0].text(i, v, f"{v:,}", ha="center", va="bottom", fontsize=8)
    axs[0].set_ylabel("Forecasts")
    axs[0].yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda x, _: f"{x:,.0f}"))
    axs[0].tick_params(axis="x", labelsize=7.5)
    axs[0].set_title(f"a. At the trigger of {W['trigger_probability']:g}", fontsize=9)
    ev = pd.DataFrame(W["economic_value"])
    axs[1].axhline(0, color=INK2, lw=1)
    axs[1].plot(ev["cost_loss"], ev["value"], color=BLUE, lw=2, marker="o", ms=6, mfc=BLUE, mec="white", mew=1.2)
    axs[1].set_xlabel("Cost of acting / loss avoided")
    axs[1].set_ylabel("Relative economic value")
    axs[1].set_title("b. Value of acting on warnings", fontsize=9)
    save(fig, "fig8_warnings.png", "Warnings and economic value", ["summary.json warnings"])

    # ---- Figure 9: world and India -------------------------------------------------------------------------
    ids = ["H1a", "H1b", "H2", "H4"]
    hw, hi = H.set_index("id"), F.set_index("id")
    fig, ax = plt.subplots(figsize=(6.4, 2.8))
    xx = np.arange(len(ids))
    ax.bar(xx - 0.19, [hw.loc[i, "rel_change"] for i in ids], width=0.36, color=BLUE, label=f"all countries ({int(hw['n_clusters'].iloc[0])})")
    ax.bar(xx + 0.19, [hi.loc[i, "rel_change"] for i in ids], width=0.36, color=ORANGE,
           label=f"India ({int(hi['n_clusters'].iloc[0])} markets)")
    for j, (tab, off) in enumerate(((hw, -0.19), (hi, 0.19))):
        for k, i in enumerate(ids):
            v = tab.loc[i, "rel_change"]
            ax.text(k + off, v + (0.008 if v >= 0 else -0.008), f"{100 * v:+.{2 if abs(v) < 0.005 else 1}f}%", ha="center",
                    va="bottom" if v >= 0 else "top", fontsize=7.5)
    ax.axhline(0, color=INK2, lw=1)
    ax.set_xticks(xx, ["H1a\nvs no change", "H1b\nvs seasonal naive", "H2\nspike chances", "H4\nrainfall"], fontsize=8)
    ax.set_ylim(min(hw.loc[ids, "rel_change"].min(), hi.loc[ids, "rel_change"].min()) - 0.05, 0.05)
    ax.set_ylabel("Relative change in error\n(negative = less error)")
    pctfmt(ax)
    ax.legend(fontsize=7.5, loc="lower right")
    save(fig, "fig3_world_india.png", "World and India", ["tables/hypotheses.csv", "tables/hypotheses_focus_IND.csv"])

    (out / "figures.json").write_text(json.dumps(made, indent=1), encoding="utf-8")
    print("\n".join(f"{m['file']}  {m['sha256'][:16]}" for m in made))


if __name__ == "__main__":
    main()
