# EARLY-ACT KP26: open, preregistered early warning of food price spikes worldwide
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Draw the pictures used in the documents (docs/img/*.png).

usage: python tools/make_visuals.py <east_africa_run_dir> <india_run_dir>

Every number in a results picture is read from the runs' own tables/summary.json, so the pictures can be
regenerated and checked. Explainer pictures (how it works, timeline, what a spike is) contain no results.
Colours: East Africa is always blue, India always orange; green and red are used only for "passed / not passed"
and always come with words, so no picture depends on colour alone.
"""
import json
import shutil
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
IMG = ROOT / "docs" / "img"
SURF, INK, INK2, MUTE, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#8a8983", "#e6e4de"
BLUE, ORANGE = "#2a78d6", "#eb6834"                      # East Africa, India (fixed everywhere)
GOOD, BAD, WARN, GREY = "#0ca30c", "#d03b3b", "#fab219", "#8a8a8a"
TINT = {"blue": "#e8f1fc", "orange": "#fdeee7", "green": "#e7f6e7", "red": "#fbeaea", "yellow": "#fff5db",
        "grey": "#f0efec", "violet": "#eeebfb"}
NICE = {"M0_persistence": "M0 no change", "M1_seasonal_naive": "M1 same as last year",
        "M2_drift_climatology": "M2 usual change", "M3_pooled_linear": "M3 linear",
        "M4_boosted_trees": "M4 boosted trees", "M5_neural_net": "M5 neural net", "M6_ensemble": "M6 ensemble",
        "M7_ensemble_conformal": "M7 ensemble + calibration"}
REG = {"east_africa": ("East Africa (10 countries)", BLUE), "india": ("India", ORANGE)}

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": GRID, "axes.labelcolor": INK2,
                     "xtick.color": INK2, "ytick.color": INK2, "text.color": INK, "figure.facecolor": SURF,
                     "axes.facecolor": SURF, "savefig.facecolor": SURF, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.grid": False, "legend.frameon": False})


def save(fig, name):
    IMG.mkdir(parents=True, exist_ok=True)
    fig.savefig(IMG / name, dpi=200, bbox_inches="tight", pad_inches=0.12)
    plt.close(fig)
    print("drawn", name)


def box(ax, x, y, w, h, title, lines, fill, edge, title_size=9, size=7.6):
    """A rounded box with a bold title and small lines. Text offsets are in inches so they look the same in any figure."""
    fh = ax.figure.get_figheight()
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.0,rounding_size=0.018", fc=fill, ec=edge, lw=1.2, clip_on=False))
    ax.text(x + w / 2, y + h - 0.11 / fh, title, ha="center", va="top", fontsize=title_size, fontweight="bold", color=INK)
    ax.text(x + w / 2, y + h - 0.36 / fh, "\n".join(lines), ha="center", va="top", fontsize=size, color=INK2, linespacing=1.4)


def arrow(ax, x0, y0, x1, y1):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>", mutation_scale=13, lw=1.4, color=INK2))


def blank(w, h):
    fig, ax = plt.subplots(figsize=(w, h))
    fig.subplots_adjust(left=0.02, right=0.98, top=0.98, bottom=0.02)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    return fig, ax


# ------------------------------------------------------------------------------------------- explainers
def fig_how_it_works():
    fig, ax = blank(7.6, 3.8)
    ax.text(0, 0.99, "How EARLY-ACT KP26 works, from free data to a public track record", fontsize=11, fontweight="bold", va="top")
    w, h, y1, y2 = 0.222, 0.36, 0.50, 0.03
    xs = [0.0, 0.259, 0.518, 0.778]
    box(ax, xs[0], y1, w, h, "1. Free public data", ["Food prices (WFP)", "Rainfall at 5 km (CHIRPS)", "Conflict events (UCDP)", "World cereal prices (FAO)", "Exchange rates"], TINT["blue"], BLUE)
    box(ax, xs[1], y1, w, h, "2. Safety checks", ["Hidden years stay hidden.", "Future-data guard:", "any peek ahead", "stops the run"], TINT["yellow"], "#c98500")
    box(ax, xs[2], y1, w, h, "3. Eight models", ["From 'no change'", "up to an ensemble.", "Each step must beat", "the simpler one"], TINT["violet"], "#6250d6")
    box(ax, xs[3], y1, w, h, "4. Forecast", ["A price range 1 to 12", "months ahead and the", "chance of a spike,", "for every market"], TINT["orange"], ORANGE)
    box(ax, xs[3], y2, w, h, "5. Sealed", ["SHA-256 fingerprint,", "published on OSF and", "time-stamped BEFORE", "the real prices exist"], TINT["grey"], INK2)
    box(ax, xs[2], y2, w, h, "6. Scored in public", ["Checked against real", "prices when they arrive.", "Hits, misses and false", "alarms are all counted"], TINT["green"], GOOD)
    box(ax, xs[1], y2, w, h, "7. Website", ["Easy view: traffic lights", "and plain sentences.", "Expert view: ranges,", "scores, track record"], TINT["blue"], BLUE)
    box(ax, xs[0], y2, w, h, "8. People decide", ["Agencies and planners", "use it as a first screen.", "A warning means", "'get ready'"], TINT["red"], BAD)
    for i in range(3):
        arrow(ax, xs[i] + w + 0.005, y1 + h / 2, xs[i + 1] - 0.005, y1 + h / 2)
    arrow(ax, xs[3] + w / 2, y1 - 0.012, xs[3] + w / 2, y2 + h + 0.014)
    for i in range(3, 0, -1):
        arrow(ax, xs[i] - 0.005, y2 + h / 2, xs[i - 1] + w + 0.005, y2 + h / 2)
    save(fig, "how_it_works.png")


def fig_seal():
    fig, ax = blank(7.6, 1.95)
    ax.text(0, 0.98, "Why nobody can cheat: the forecast is locked before the answer exists", fontsize=11, fontweight="bold", va="top")
    steps = [("Forecast made", ["all markets,", "one month's issue"], TINT["orange"], ORANGE),
             ("Fingerprint", ["SHA-256 of every file", "+ one Merkle root"], TINT["grey"], INK2),
             ("Published", ["uploaded to OSF", "and time-stamped"], TINT["blue"], BLUE),
             ("Wait", ["real prices arrive", "months later"], TINT["yellow"], "#c98500"),
             ("Scored", ["refused if even one", "byte has changed"], TINT["green"], GOOD)]
    w, h, gap = 0.172, 0.50, 0.035
    for i, (tt, ls, f, e) in enumerate(steps):
        x = i * (w + gap)
        box(ax, x, 0.12, w, h, tt, ls, f, e)
        if i < len(steps) - 1:
            arrow(ax, x + w + 0.004, 0.12 + h / 2, x + w + gap - 0.004, 0.12 + h / 2)
    save(fig, "sealed_forecasts.png")


def fig_timeline():
    fig, ax = plt.subplots(figsize=(7.6, 3.2))
    ax.set_xlim(-0.8, 28.5); ax.set_ylim(-2.75, 3.5); ax.axis("off")
    ax.text(-0.8, 3.45, "Timeline of the study", fontsize=11, fontweight="bold", va="top")
    bars = [(0, 1, 2.3, "Register the plan on OSF", TINT["grey"], INK2),
            (0.5, 4, 1.7, "Stage A: test on the hidden years (2020 onward)", TINT["blue"], BLUE),
            (1, 1, 1.1, "Practice issue (not counted)", TINT["yellow"], "#c98500"),
            (2, 12, 0.5, "Stage B: 12 sealed monthly issues", TINT["orange"], ORANGE),
            (7, 20, -0.1, "", TINT["green"], GOOD)]
    for x, w, y, lab, f, e in bars:
        ax.add_patch(FancyBboxPatch((x, y), w, 0.42, boxstyle="round,pad=0.0,rounding_size=0.12", fc=f, ec=e, lw=1.2))
        ax.text(x + w + 0.3, y + 0.21, lab, va="center", fontsize=8.5, color=INK)
    ax.text(17, 0.11, "Scoring as real prices arrive", va="center", ha="center", fontsize=8.5, color=INK)
    ax.plot([-0.3, 28], [-0.7, -0.7], color=INK2, lw=1)
    for m, lab in [(0, "Nov\n2026"), (2, "Jan\n2027"), (8, "Jul\n2027"), (14, "Jan\n2028"), (20, "Jul\n2028"), (26, "Jan\n2029")]:
        ax.plot([m, m], [-0.7, -0.57], color=INK2, lw=1)
        ax.text(m, -0.83, lab, ha="center", va="top", fontsize=8, color=INK2)
    for m, lab, c in [(18.6, "main live result\n(3-month test)", GOOD), (27, "last 12-month\nforecasts scored", MUTE)]:
        ax.plot([m], [-1.75], marker="^", ms=8, color=c)
        ax.plot([m, m], [-1.6, -0.7], color=c, lw=1)
        ax.text(m, -1.98, lab, ha="center", va="top", fontsize=8, color=INK)
    save(fig, "timeline.png")


def fig_spike():
    rng = np.random.default_rng(11)
    n_hist, n_fut = 25, 7
    hist = 100 + 4 * np.sin(np.arange(n_hist) / 3.2) + rng.normal(0, 1.1, n_hist)
    k = np.arange(n_fut)
    fut = hist[-1] * np.exp(0.055 * k + rng.normal(0, 0.006, n_fut)); fut[0] = hist[-1]
    usual = hist[-1] * np.exp(0.004 * k)
    thr = hist[-1] * np.exp(0.004 * k + 0.045 * np.sqrt(k / 3))
    t = np.arange(n_hist); tf = n_hist - 1 + k
    fig, ax = plt.subplots(figsize=(7.6, 3.1))
    ax.plot(t, hist, color=INK2, lw=2, solid_capstyle="round")
    ax.plot(tf, fut, color=BAD, lw=2, solid_capstyle="round")
    ax.plot(tf, usual, color=MUTE, lw=1.2)
    ax.plot(tf, thr, color=WARN, lw=2)
    ax.fill_between(tf, usual, thr, color=WARN, alpha=0.14, lw=0)
    ax.plot([n_hist - 1], [hist[-1]], "o", ms=8, color=INK, mec=SURF, mew=2, zorder=5)
    ax.plot([tf[3]], [fut[3]], "o", ms=8, color=BAD, mec=SURF, mew=2, zorder=5)
    ax.set_ylim(hist.min() - 14, fut.max() + 6)
    ax.annotate("today: the last known price", (n_hist - 1, hist[-1]), (12.5, hist[-1] + 13), fontsize=8.5, ha="center",
                arrowprops=dict(arrowstyle="-", color=MUTE, lw=0.8))
    ax.annotate("3 months later the price is above\nthe spike line: this is a spike", (tf[3], fut[3]), (19.5, fut[3] + 14), fontsize=8.5, ha="center",
                arrowprops=dict(arrowstyle="-", color=MUTE, lw=0.8))
    ax.annotate("spike line = usual change\n+ one 'usual spread'", (tf[4], thr[4]), (25.6, hist.min() - 4.5), fontsize=8.5, ha="center", va="top", color=INK2,
                arrowprops=dict(arrowstyle="-", color=MUTE, lw=0.8))
    ax.set_xticks([0, 12, 24, 27, 30]); ax.set_xticklabels(["2 years ago", "1 year ago", "today", "+3 mo", "+6 mo"])
    ax.set_ylabel("price (illustration)"); ax.yaxis.grid(True, color=GRID, lw=0.8); ax.set_axisbelow(True)
    ax.set_title("What counts as a 'spike' (made-up example, not real data)", loc="left", fontsize=11, fontweight="bold", pad=10)
    save(fig, "what_is_a_spike.png")


def fig_traffic(sites):
    fig, ax = blank(7.4, 2.35)
    ax.text(0, 0.98, "The four traffic lights, and how many markets got each in the example websites", fontsize=11, fontweight="bold", va="top")
    rows = [("red", BAD, "Likely spike", "spike chance 50% or more"), ("amber", WARN, "Watch", "spike chance 20% to 50%"),
            ("green", GOOD, "Calm", "spike chance under 20%"), ("grey", GREY, "Too uncertain", "range covers both a fall and a spike")]
    ax.text(0.60, 0.80, "East Africa", fontsize=8.5, fontweight="bold", ha="right"); ax.text(0.76, 0.80, "India", fontsize=8.5, fontweight="bold", ha="right")
    for i, (k, c, name, rule) in enumerate(rows):
        y = 0.66 - i * 0.17
        ax.plot([0.03], [y], "o", ms=15, color=c, mec=SURF, mew=2)
        ax.text(0.075, y, name, va="center", fontsize=9.5, fontweight="bold")
        ax.text(0.245, y, rule, va="center", fontsize=8.5, color=INK2)
        ax.text(0.60, y, f"{sites['east_africa'].get(k, 0):,}", va="center", ha="right", fontsize=9.5)
        ax.text(0.76, y, f"{sites['india'].get(k, 0):,}", va="center", ha="right", fontsize=9.5)
    ax.text(0.80, 0.66, "Forecasts made from\nDecember 2019 data\n(a demo, not current\nwarnings)", fontsize=8, color=INK2, va="top")
    save(fig, "traffic_lights.png")


# ------------------------------------------------------------------------------------------- results
def fig_skill(S):
    hs = sorted({r["h"] for r in S["east_africa"]["skill_all"] if r["group"] == "all"})
    fig, ax = plt.subplots(figsize=(7.4, 3.1))
    wbar = 0.34
    for k, (key, (lab, col)) in enumerate(REG.items()):
        rows = {r["h"]: r for r in S[key]["skill_all"] if r["group"] == "all"}
        x = np.arange(len(hs)) + (k - 0.5) * (wbar + 0.03)
        v = [100 * rows[h]["skill"] for h in hs]
        ax.bar(x, v, wbar, color=col, label=lab, zorder=3)
        if key == "east_africa":
            lo = [100 * (rows[h]["skill"] - rows[h]["lo95"]) for h in hs]; hi = [100 * (rows[h]["hi95"] - rows[h]["skill"]) for h in hs]
            ax.errorbar(x, v, yerr=[lo, hi], fmt="none", ecolor=INK, elinewidth=1, capsize=3, zorder=4)
        for xi, h, vi in zip(x, hs, v):
            top = 100 * rows[h]["hi95"] if key == "east_africa" else vi      # label clear of the range line
            bot = 100 * rows[h]["lo95"] if key == "east_africa" else vi
            ax.text(xi, (max(top, vi) + 0.7) if vi >= 0 else (min(bot, vi) - 0.7), f"{vi:+.1f}%", ha="center",
                    va="bottom" if vi >= 0 else "top", fontsize=8, color=INK)
    ax.axhline(0, color=INK2, lw=1)
    ax.set_xticks(np.arange(len(hs))); ax.set_xticklabels([f"{h} month{'s' if h > 1 else ''} ahead" for h in hs])
    ax.set_ylabel("better than 'no change' (%)"); ax.yaxis.grid(True, color=GRID, lw=0.8); ax.set_axisbelow(True)
    ax.set_ylim(-16, 22)
    ax.legend(loc="lower left", ncol=2, fontsize=8.5)
    ax.set_title("How far ahead do the forecasts help? (practice years 2012 to 2019)", loc="left", fontsize=11, fontweight="bold", pad=10)
    ax.text(0, -0.2, "Bars above zero: the main model beat the 'no change' guess. Black lines: 95% range for East Africa (10 countries resampled).\n"
            "At 12 months both are below zero: the model is not useful that far ahead yet.", transform=ax.transAxes, fontsize=8, color=INK2, va="top")
    save(fig, "results_skill_by_horizon.png")


def fig_ladder(S):
    fig, axes = plt.subplots(1, 2, figsize=(7.4, 3.2), sharey=True)
    order = list(NICE)
    for ax, (key, (lab, col)) in zip(axes, REG.items()):
        ph = S[key]["primary_horizon"]
        rows = {r["model"]: r for r in S[key]["ladder_all"] if r["h"] == ph}
        v = [100 * rows[m]["wis_skill_vs_persistence"] for m in order]
        y = np.arange(len(order))[::-1]
        ax.barh(y, v, 0.56, color=[col if m == "M7_ensemble_conformal" else "#b9c0c9" for m in order], zorder=3)
        for yi, vi in zip(y, v):
            ax.text(vi + (0.8 if vi >= 0 else -0.8), yi, f"{vi:+.1f}%", va="center", ha="left" if vi >= 0 else "right", fontsize=8)
        ax.axvline(0, color=INK2, lw=1); ax.set_xlim(-42, 22)
        ax.set_yticks(y); ax.set_yticklabels([NICE[m] for m in order], fontsize=8.5)
        ax.xaxis.grid(True, color=GRID, lw=0.8); ax.set_axisbelow(True)
        ax.set_title(lab, loc="left", fontsize=9.5, fontweight="bold", color=INK)
        ax.set_xlabel("better than 'no change' (%)")
    fig.suptitle("The model ladder at 3 months: each step against the 'no change' guess", x=0.01, ha="left", fontsize=11, fontweight="bold", y=1.02)
    fig.text(0.01, -0.05, "Coloured bar: the main model (M7). Grey bars: the other steps. 'Same as last year' is much worse than 'no change'.", fontsize=8, color=INK2)
    save(fig, "results_model_ladder.png")


def fig_coverage(S):
    fig, ax = plt.subplots(figsize=(7.4, 3.0))
    order = list(NICE)
    y = np.arange(len(order))[::-1]
    ax.axvspan(75, 85, color=GOOD, alpha=0.10, lw=0); ax.axvline(80, color=GOOD, lw=1.2)
    for k, (key, (lab, col)) in enumerate(REG.items()):
        ph = S[key]["primary_horizon"]
        rows = {r["model"]: r for r in S[key]["ladder_all"] if r["h"] == ph}
        ax.plot([100 * rows[m]["cov80"] for m in order], y + (0.14 if k == 0 else -0.14), "o", ms=8, color=col, mec=SURF, mew=2, label=lab, zorder=3)
    ax.set_yticks(y); ax.set_yticklabels([NICE[m] for m in order], fontsize=8.5)
    ax.set_xlim(60, 92); ax.set_xlabel("share of real prices that fell inside the '80% range' (%)")
    ax.xaxis.grid(True, color=GRID, lw=0.8); ax.set_axisbelow(True)
    ax.set_ylim(-0.9, len(order) - 0.4)
    ax.text(80.25, -0.72, "honest zone: 75 to 85%", ha="left", fontsize=8, color=INK2)
    ax.legend(loc="lower left", fontsize=8.5)
    ax.set_title("Are the ranges honest? (an '80% range' should hold the real price 80% of the time)", loc="left", fontsize=10, fontweight="bold", pad=10, x=-0.26)
    fig.text(0.01, -0.06, "Boosted trees alone are too confident (ranges too narrow). The calibration step in M7 brings the ranges back to 80%.", fontsize=8, color=INK2)
    save(fig, "results_honest_ranges.png")


def fig_scoreboard(S):
    q = [("H1a", "Beats 'no change'?"), ("H1b", "Beats 'same as last year'?"), ("H2", "Beats each market's own\npast spike rate?"),
         ("H3", "80% ranges honest\n(75 to 85%)?"), ("H4", "Does rainfall help?")]
    fig, ax = blank(7.6, 4.0)
    ax.text(0, 0.99, "Practice scoreboard: the five preregistered questions (years 2012 to 2019)", fontsize=11, fontweight="bold", va="top")
    cx = {"east_africa": 0.60, "india": 0.86}
    for key, (lab, col) in REG.items():
        short = lab.split(" (")[0]
        ax.plot([cx[key] - 0.075], [0.865], "s", ms=8, color=col)
        ax.text(cx[key] - 0.055, 0.865, short, fontsize=9.5, fontweight="bold", va="center")
    for k, (hid, text) in enumerate(q):
        y = 0.745 - k * 0.135
        ax.text(0.0, y, hid, fontsize=10, fontweight="bold", va="center")
        ax.text(0.085, y, text, fontsize=9, va="center", linespacing=1.25)
        for key in REG:
            r = next(h for h in S[key]["hypotheses"] if h["id"] == hid)
            ok = r["verdict"] == "supported"
            val = f"{100 * r['estimate']:.1f}% inside" if r["kind"] == "coverage_equivalence" else f"{100 * r['rel_change']:+.1f}% error"
            ax.add_patch(FancyBboxPatch((cx[key] - 0.115, y - 0.052), 0.23, 0.104, boxstyle="round,pad=0.0,rounding_size=0.018",
                                        fc=TINT["green"] if ok else TINT["red"], ec=GOOD if ok else BAD, lw=1.2, clip_on=False))
            ax.text(cx[key], y + 0.019, ("\u2713 yes" if ok else "\u2717 not shown"), ha="center", va="center", fontsize=9.5, fontweight="bold")
            ax.text(cx[key], y - 0.026, val, ha="center", va="center", fontsize=8, color=INK2)
    ax.text(0, 0.0, "These years were used to build the models, so this is a rehearsal, not a result. The real answers come from the hidden\n"
            "years (2020 onward) and the 12 live months. 'Not shown' means the test did not pass; it does not prove the opposite.", fontsize=8, color=INK2, va="bottom")
    save(fig, "results_scoreboard.png")


def fig_warnings(S):
    fig, axes = plt.subplots(2, 1, figsize=(7.4, 3.3))
    for ax, (title, parts) in zip(axes, [("Of all real spikes, how many got a red warning first?", ("hits", "misses", "warned", "missed", GOOD, "#b9c0c9")),
                                           ("Of all red warnings, how many were right?", ("hits", "false_alarms", "right", "false alarm", GOOD, BAD))]):
        a_key, b_key, a_lab, b_lab, ca, cb = parts
        for i, (key, (lab, _)) in enumerate(REG.items()):
            w = S[key]["warnings"]; a, b = w[a_key], w[b_key]; tot = a + b; yy = 1 - i
            ax.barh(yy, 100 * a / tot, 0.5, color=ca, zorder=3)
            ax.barh(yy, 100 * b / tot - 0.5, 0.5, left=100 * a / tot + 0.5, color=cb, zorder=3)
            ax.text(-1.5, yy, lab.split(" (")[0], ha="right", va="center", fontsize=8.5)
            ax.text(101.5, yy, f"{a:,} {a_lab} ({100 * a / tot:.0f}%), {b:,} {b_lab}", va="center", fontsize=8.5)
        ax.set_xlim(0, 100); ax.set_ylim(-0.5, 1.5); ax.set_yticks([]); ax.set_xticks([0, 25, 50, 75, 100])
        ax.set_xticklabels(["0%", "25%", "50%", "75%", "100%"], fontsize=8)
        ax.spines["left"].set_visible(False)
        ax.set_title(title, loc="left", fontsize=9.5, fontweight="bold")
    fig.subplots_adjust(hspace=0.75, right=0.60, left=0.13)
    fig.suptitle("Red warnings (spike chance 50% or more) are rare", x=0.01, ha="left", fontsize=11, fontweight="bold", y=1.04)
    fig.text(0.01, -0.06, "The lower 'watch' (amber) level catches more spikes, with more false alarms. The 50% line does not affect any of the five test questions.", fontsize=8, color=INK2)
    save(fig, "results_warnings.png")


def fig_data(S):
    fig, ax = plt.subplots(figsize=(7.4, 3.0))
    rows = [(r["iso3"], int(r["series"]), BLUE) for r in S["east_africa"]["data"]["by_country"]] + \
           [(r["iso3"], int(r["series"]), ORANGE) for r in S["india"]["data"]["by_country"]]
    rows.sort(key=lambda r: -r[1])
    x = np.arange(len(rows))
    ax.bar(x, [r[1] for r in rows], 0.6, color=[r[2] for r in rows], zorder=3)
    for xi, r in zip(x, rows):
        ax.text(xi, r[1] + 18, f"{r[1]:,}", ha="center", fontsize=8)
    ax.set_xticks(x); ax.set_xticklabels([r[0] for r in rows]); ax.set_ylabel("price series (market x food)")
    ax.yaxis.grid(True, color=GRID, lw=0.8); ax.set_axisbelow(True)
    ax.bar([0], [0], color=BLUE, label="East Africa"); ax.bar([0], [0], color=ORANGE, label="India"); ax.legend(loc="upper right", fontsize=8.5)
    ax.set_title("How much price data each country has (the two practice runs)", loc="left", fontsize=11, fontweight="bold", pad=10)
    fig.text(0.01, -0.07, "Rwanda (RWA) has about half of the East Africa series. That is why every result is also reported with each country counting the same.", fontsize=8, color=INK2)
    save(fig, "data_by_country.png")


def fig_ranking(S):
    fig, ax = plt.subplots(figsize=(7.4, 2.2))
    labs, vals, cols = [], [], []
    for key, (lab, col) in REG.items():
        labs += [f"{lab.split(' (')[0]}: model's top 25", f"{lab.split(' (')[0]}: random top 25"]
        vals += [S[key]["ranking_primary"]["ndcg"], S[key]["ranking_random"]["ndcg"]]; cols += [col, "#b9c0c9"]
    y = np.arange(len(labs))[::-1]
    ax.barh(y, vals, 0.5, color=cols, zorder=3)
    for yi, v in zip(y, vals):
        ax.text(v + 0.008, yi, f"{v:.2f}", va="center", fontsize=8.5)
    ax.set_yticks(y); ax.set_yticklabels(labs, fontsize=8.5); ax.set_xlim(0, 0.55)
    ax.set_xlabel("ranking quality (NDCG@25: 0 = useless, 1 = perfect)"); ax.xaxis.grid(True, color=GRID, lw=0.8); ax.set_axisbelow(True)
    ax.set_title("Does the monthly 'top 25 markets to watch' list find the real spikes?", loc="left", fontsize=11, fontweight="bold", pad=10)
    save(fig, "results_ranking.png")


def fig_key_numbers(S):
    """Eight tiles: four facts about the design (grey) and four practice numbers (blue = East Africa, orange = India)."""
    fig, ax = blank(7.6, 3.3)
    ax.text(0, 0.99, "EARLY-ACT KP26 in eight numbers", fontsize=11, fontweight="bold", va="top")
    ea, ind = S["east_africa"], S["india"]
    n_models = len({r["model"] for r in ea["ladder_all"] if r["model"] in NICE})
    hs = sorted({int(r["h"]) for r in ea["ladder_all"]})
    tiles = [
        (str(len(hs)), "forecast distances", "1, 2, 3, 6 and 12 months ahead", INK, TINT["grey"]),
        (str(n_models), "models on the ladder", "from 'no change' to an ensemble", INK, TINT["grey"]),
        ("12", "sealed live months", "locked before prices exist", INK, TINT["grey"]),
        ("0", "cost of data and code", "everything is free and open", INK, TINT["grey"]),
        (f"{ea['data']['markets']:,}", "markets, East Africa", f"{ea['data']['series']:,} price series, 10 countries", BLUE, TINT["blue"]),
        (f"{ind['data']['markets']:,}", "city markets, India", f"{ind['data']['series']:,} price series, 4 foods", ORANGE, TINT["orange"]),
        (f"+{100 * ea['headline']['wis_skill']:.1f}%", "better than 'no change'", "East Africa, 3 months (practice)", BLUE, TINT["blue"]),
        (f"+{100 * ind['headline']['wis_skill']:.1f}%", "better than 'no change'", "India, 3 months (practice)", ORANGE, TINT["orange"]),
    ]
    w, h, gap = 0.235, 0.36, 0.02
    for i, (big, lab, sub, col, fill) in enumerate(tiles):
        x = (i % 4) * (w + gap); y = 0.50 if i < 4 else 0.08
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.0,rounding_size=0.018", fc=fill, ec="none", clip_on=False))
        ax.text(x + 0.018, y + h - 0.05, big, fontsize=21, fontweight="bold", color=col, va="top")
        ax.text(x + 0.018, y + 0.125, lab, fontsize=8, fontweight="bold", color=INK, va="center")
        ax.text(x + 0.018, y + 0.055, sub, fontsize=6.6, color=INK2, va="center")
    ax.text(0, 0.0, "Practice numbers come from the years 2012 to 2019, which were used to build the models: a rehearsal, not a result.", fontsize=7.6, color=INK2, va="bottom")
    save(fig, "key_numbers.png")


def fig_reliability(S):
    """Are the spike chances honest? One panel per region; dot area shows how many forecasts are in each group."""
    fig, axes = plt.subplots(1, 2, figsize=(7.4, 3.5), sharey=True)
    for ax, (key, (lab, col)) in zip(axes, REG.items()):
        rel = [r for r in S[key]["reliability"] if r["n"] > 0]
        ax.plot([0, 1], [0, 1], ls="--", color=MUTE, lw=1, zorder=1)
        ax.scatter([r["p_mean"] for r in rel], [r["observed"] for r in rel], s=[14 + 2.2 * r["n"] ** 0.5 for r in rel],
                   color=col, edgecolor="white", linewidth=0.8, zorder=3, clip_on=False)
        ax.set_xlim(0, 1); ax.set_ylim(0, 1.02); ax.set_aspect("equal")
        ax.set_xticks([0, 0.25, 0.5, 0.75, 1]); ax.set_xticklabels(["0%", "25%", "50%", "75%", "100%"])
        ax.set_yticks([0, 0.25, 0.5, 0.75, 1]); ax.set_yticklabels(["0%", "25%", "50%", "75%", "100%"])
        ax.grid(True, color=GRID, lw=0.8); ax.set_axisbelow(True)
        ax.set_title(lab, loc="left", fontsize=9.5, fontweight="bold", color=col)
        ax.set_xlabel("spike chance the model gave")
        ax.text(0.97, 0.05, "below the line =\nchance was too high", ha="right", va="bottom", fontsize=7.6, color=INK2, transform=ax.transAxes)
    axes[0].set_ylabel("how often a spike really followed")
    fig.suptitle("Are the spike chances honest? (dots on the dashed line = perfectly honest)", x=0.01, ha="left", fontsize=11, fontweight="bold", y=1.0)
    fig.text(0.01, -0.03, "Bigger dots hold more forecasts. Most forecasts are small chances (bottom left), where the model is close to honest.", fontsize=8, color=INK2)
    save(fig, "results_reliability.png")


def fig_pit(S):
    """Where the real value fell inside the forecast range, in ten equal slices (flat = honest)."""
    fig, axes = plt.subplots(1, 2, figsize=(7.4, 2.7), sharey=True)
    for ax, (key, (lab, col)) in zip(axes, REG.items()):
        pit = S[key]["pit"]
        ax.bar(np.arange(len(pit)) + 0.5, [100 * v for v in pit], 0.86, color=col, zorder=3)
        ax.axhline(100 / len(pit), ls="--", color=INK2, lw=1, zorder=4)
        ax.set_xlim(0, len(pit)); ax.set_xticks([0, len(pit) / 2, len(pit)]); ax.set_xticklabels(["lowest part\nof the range", "middle", "highest part\nof the range"])
        for tick, ha in zip(ax.get_xticklabels(), ("left", "center", "right")):
            tick.set_ha(ha)
        ax.yaxis.grid(True, color=GRID, lw=0.8); ax.set_axisbelow(True)
        ax.set_title(lab, loc="left", fontsize=9.5, fontweight="bold", color=col)
    axes[0].set_ylabel("share of real values (%)")
    axes[1].text(len(S["india"]["pit"]) - 0.1, 100 / len(S["india"]["pit"]) + 0.4, "perfectly even = 10%", ha="right", va="bottom", fontsize=7.6, color=INK2)
    fig.suptitle("Where did the real price land inside the forecast range? (flat bars = honest)", x=0.01, ha="left", fontsize=11, fontweight="bold", y=1.04)
    save(fig, "results_pit.png")


def main(argv):
    runs = {"east_africa": Path(argv[0]), "india": Path(argv[1])}
    S = {k: json.loads((v / "tables" / "summary.json").read_text()) for k, v in runs.items()}
    sites = {}
    for k, v in runs.items():
        d = json.loads((v / "site" / "data" / "site_data.json").read_text())
        c = {}
        for m in d["markets"]:
            c[m["light"]] = c.get(m["light"], 0) + 1
        sites[k] = c
    fig_how_it_works(); fig_seal(); fig_timeline(); fig_spike(); fig_traffic(sites)
    fig_skill(S); fig_ladder(S); fig_coverage(S); fig_scoreboard(S); fig_warnings(S); fig_data(S); fig_ranking(S); fig_key_numbers(S); fig_reliability(S); fig_pit(S)
    for k, v in runs.items():      # the runs' own charts, copied unchanged
        for f in ("fan_charts.png",):
            shutil.copy(v / "figures" / f, IMG / f"run_{k}_{f}")
    (IMG / "SOURCES.txt").write_text("Pictures in this folder were drawn by tools/make_visuals.py from:\n" + "\n".join(
        f"  {k}: {v.name} (code {S[k]['code_sha256']})" for k, v in runs.items()) +
        "\nwebsite_*.png are screenshots of examples/<region>/website/index.html (see tools/make_screenshots.js).\n", encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1:])
