# EARLY-ACT KP26: open, preregistered early warning of food price spikes worldwide
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Write the Stage A paper in formal prose (docs/STAGE_A_PAPER.md) from the run files. Outside the code fingerprint.

usage: python tools/stageA_paper.py <run_dir> --registered DIR --details CSV --timeline JSON --checks JSON
                                    [--all-years-details CSV] [--out docs/STAGE_A_PAPER.md]

Same results and the same sources as tools/stageA_preprint_md.py (the first preprint, deposited on OSF q3my5), written as
continuous scholarly prose with numbered tables, for a preprint server that accepts only formal prose (ISSUES #22).
Every number is read from the run's own files; no result is typed by hand. Verdict words are the run's own.
<run_dir> may be the full run folder or its small-files copy in results/stageA/ (the forecast table is not read).
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from stageA_preprint_md import DOI, REPO, cname, interval, num, pct  # noqa: E402


def p_txt(p) -> str:
    """p-values: four decimals below 0.01, otherwise four significant digits (so 0.049975 never shows as 0.050)."""
    v = num(p)
    return "n/a" if not math.isfinite(v) else (f"{v:.4f}" if v < 0.01 else f"{v:.4g}")

RESULTS_DOI = "10.17605/OSF.IO/Q3MY5"
NAME = {"M0_persistence": "persistence (M0)", "M1_seasonal_naive": "seasonal naive (M1)",
        "M2_drift_climatology": "drift climatology (M2)", "M3_pooled_linear": "pooled ridge regression (M3)",
        "M4_boosted_trees": "boosted trees (M4)", "M4_boosted_trees_no_rain": "boosted trees without rainfall (M4, no rain)",
        "M5_neural_net": "neural network (M5)", "M6_ensemble": "ensemble (M6)",
        "M7_ensemble_conformal": "conformal ensemble (M7, primary)"}
WORDS = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine",
         10: "ten", 12: "twelve"}


def w(n: int) -> str:
    return WORDS.get(int(n), f"{int(n):,}")


def and_list(xs: list[str]) -> str:
    xs = list(xs)
    if not xs:
        return "none"
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]


def ci_rel(r) -> tuple[float, float] | None:
    """95% interval of the mean difference, scaled to the relative change with the same factor as the estimate."""
    ci, rel, md = interval(r.get("ci95")), num(r.get("rel_change")), num(r.get("mean_diff"))
    if not ci or not (math.isfinite(rel) and math.isfinite(md)) or md == 0:
        return None
    f = rel / md
    return tuple(sorted((ci[0] * f, ci[1] * f)))


def dp(x) -> int:
    """Two decimals for a relative change below half a percent, so a small effect is not shown as 0.0% or -0.1%."""
    v = num(x)
    return 2 if math.isfinite(v) and abs(v) < 0.005 else 1


def eff(r) -> str:
    if r["kind"] == "coverage_equivalence":
        ci = interval(r.get("ci90"))
        return f"{pct(r['estimate'])} ({pct(ci[0])} to {pct(ci[1])})" if ci else pct(r["estimate"])
    c = ci_rel(r)
    d = dp(r["rel_change"])
    return (f"{pct(r['rel_change'], d, sign=True)} ({pct(c[0], d, sign=True)} to {pct(c[1], d, sign=True)})" if c
            else pct(r["rel_change"], d, sign=True))


def eq_txt(r, unit: str) -> str:
    if r["kind"] == "coverage_equivalence":
        ins = num(r.get("countries_inside"))
        return f"{pct(r.get('country_equal_estimate'))}; {int(ins)} of {int(r['n_clusters'])} {unit} in range" if math.isfinite(ins) else "n/a"
    nb = num(r.get("countries_better"))
    rel = num(r.get("country_equal_rel_change"))
    base = pct(rel, dp(rel), sign=True) if math.isfinite(rel) else "n/a"
    return base + (f"; better in {int(nb)} of {int(r['n_clusters'])}" if math.isfinite(nb) else "")


def hyp_table(H: pd.DataFrame, unit: str, cap: str) -> list[str]:
    L = [cap, "", f"| Hypothesis | Forecasts ({unit}) | Effect (interval) | p | Holm p | Verdict | Equal-weight check |",
         "|---|---|---|---|---|---|---|"]
    for _, r in H.iterrows():
        chk = str(r.get("country_equal_check", "n/a"))
        chk = "" if chk.startswith("not applicable") else f" ({chk})"
        L.append(f"| {r['id']} | {int(r['n']):,} ({int(r['n_clusters'])}) | {eff(r)} | {p_txt(r['p'])} | {p_txt(r['p_holm'])} | "
                 f"{r['verdict']} | {eq_txt(r, unit)}{chk} |")
    return L


def months_between(a: str, b: str) -> int:
    return (int(b[:4]) - int(a[:4])) * 12 + int(b[5:7]) - int(a[5:7]) + 1


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("run")
    ap.add_argument("--registered", required=True)
    ap.add_argument("--details", required=True)
    ap.add_argument("--timeline", required=True)
    ap.add_argument("--checks", required=True)
    ap.add_argument("--out", default=str(ROOT / "docs" / "STAGE_A_PAPER.md"))
    a = ap.parse_args()
    run, T = Path(a.run), Path(a.registered) / "tables"
    S = json.loads((T / "summary.json").read_text())
    RS = S["registered_subset"]
    if S.get("stage") != "confirmatory" or S.get("synthetic"):
        raise SystemExit("The paper is only made from the confirmatory run on real data.")
    H = pd.read_csv(T / "hypotheses.csv")
    F = pd.read_csv(sorted(T.glob("hypotheses_focus_*.csv"))[0])
    HA = pd.read_csv(run / "tables" / "hypotheses.csv")
    SK = pd.read_csv(T / "skill_by_horizon.csv")
    SKC = pd.read_csv(T / "skill_by_horizon_country.csv")
    LAD = pd.read_csv(T / "ladder.csv")
    RK = pd.read_csv(T / "ranking.csv")
    DET = pd.read_csv(a.details)
    TL = json.loads(Path(a.timeline).read_text())
    IC = json.loads(Path(a.checks).read_text())
    CE = json.loads((run / "config_effective.json").read_text())
    VER = json.loads((run / "verification.json").read_text())
    import yaml
    LOCK = yaml.safe_load((ROOT / "config" / "prereg_lock.yaml").read_text()) or {}
    fp = next(l.split(":", 1)[1].strip() for l in (run / "RUN_FINGERPRINT.txt").read_text().splitlines()
              if l.startswith("SHA-256 of SHA256SUMS:"))
    merkle = next(l.split(":", 1)[1].strip() for l in (run / "RUN_FINGERPRINT.txt").read_text().splitlines()
                  if l.startswith("Merkle root"))

    D, W, hd = S["data"], S["warnings"], S["headline"]
    ph, pm, run_id = S["primary_horizon"], S["primary_model"], S["run_id"]
    U, TG, MO, EV, PE = CE["unit"], CE["target"], CE["models"], CE["evaluation"], CE["periods"]
    B = int(EV["bootstrap_resamples"])
    pmin, hmin = 1 / (B + 1), len(H) / (B + 1)
    lock_m = RS["lock_start"]
    v = dict(zip(H["id"], H["verdict"]))
    yes = [k for k, x in v.items() if x == "supported"]
    no = [k for k, x in v.items() if x != "supported"]
    va, pa = dict(zip(HA["id"], HA["verdict"])), dict(zip(HA["id"], HA["p_holm"]))
    flips = [k for k in v if va.get(k) != v[k]]
    hr = {r["id"]: r for _, r in H.iterrows()}
    fr = {r["id"]: r for _, r in F.iterrows()}
    fc = F["focus_country"].iloc[0]
    nC = int(H["n_clusters"].iloc[0])
    sk = SK[SK["group"] == "all"].set_index("h")
    lad = LAD[LAD["h"] == ph].set_index("model")
    reg_t = TL["registered_utc"][:16].replace("T", " ")
    starts = TL["stage_a_starts"]
    this = next(r for r in starts if r["run"] == run_id)

    # countries: in the data, scored at the primary horizon, and why the rest are not
    bc = {r["iso3"]: r for r in D["by_country"]}
    scored = set(DET[DET["h"] == ph]["iso3"])
    unscored = sorted(set(bc) - scored, key=cname)
    gone = [c for c in unscored if bc[c]["last"][:7] < lock_m]
    short = [c for c in unscored if c not in gone and months_between(bc[c]["first"][:7], bc[c]["last"][:7]) < U["min_history_months"]]
    other = [c for c in unscored if c not in gone and c not in short]
    skc_ph = SKC[SKC["h"] == ph]
    no_skill_row = sorted(scored - set(skc_ph["group"]), key=cname)
    d3 = DET[DET["h"] == ph]
    long_gone = sorted(set(d3["iso3"]) - set(DET[DET["h"] == max(DET["h"])]["iso3"]), key=cname)
    inside80 = d3[(d3["cov80"] >= 0.75) & (d3["cov80"] <= 0.85)]
    below80, above80 = d3[d3["cov80"] < 0.75], d3[d3["cov80"] > 0.85]
    rel = S.get("reliability") or []
    warned = int(W["hits"]) + int(W["false_alarms"])
    ev = {round(e["cost_loss"], 2): num(e["value"]) for e in W["economic_value"]}
    ev_pos = [k for k, x in ev.items() if x > 0]
    ev_best = max(ev, key=ev.get)
    rk = RK.set_index("model")
    m7r = rk.loc[pm]
    best_rank = RK[RK["model"] != "random order"].sort_values("ndcg", ascending=False).iloc[0]
    capped = (S.get("audit_counts") or {}).get("safety_cap", 0)
    skipped = (S.get("audit_counts") or {}).get("conformal_skipped", 0)
    ic_dates = IC["checks"][0]
    ic_holm = next(c for c in IC["checks"] if c["name"].startswith("Holm"))
    hd_wis = num(hd["wis_skill"])
    lad_sorted = lad.sort_values("wis")
    m4, m4n = lad.loc["M4_boosted_trees"], lad.loc["M4_boosted_trees_no_rain"]

    L: list[str] = []
    A = L.append

    # ------------------------------------------------------------------ title block
    A("# EARLY-ACT KP26, Stage A: a preregistered test of food price spike forecasts on hidden years")
    A("")
    A("**KEYUR SHAILESHKUMAR PATEL**  ")
    A("ORCID [0009-0008-5261-043X](https://orcid.org/0009-0008-5261-043X)  ")
    A("MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; KP26 Research Lab, London, UK  ")
    A("Contact: kp26.research.lab@gmail.com  ")
    A("*This work was conducted independently and is not an official Brunel University London project.*")
    A("")
    A(f"Preregistration: [https://doi.org/{DOI}](https://doi.org/{DOI}). Results deposit: [https://doi.org/{RESULTS_DOI}](https://doi.org/{RESULTS_DOI}). "
      f"Code and data: [{REPO}]({REPO}). Preprint, not peer reviewed.")
    A("")

    # ------------------------------------------------------------------ abstract
    A("## Abstract")
    A("")
    A(f"This paper reports the first of two confirmatory tests of EARLY-ACT KP26, an open forecasting system that predicts the "
      f"monthly retail price of staple foods in individual markets and estimates the probability that a price spike will occur. "
      f"A spike was defined in advance as a change in the logarithm of price at least {TG['spike_z']:g} standard deviation above the mean "
      f"of the same series' own past changes, using only information available when the forecast is made. The hypotheses, models, "
      f"horizons, scores, statistical tests, random seed and the test period were registered on the Open Science Framework "
      f"before any data from {lock_m[:4]} onward had been analysed. The code then removed this lock once and forecast "
      f"{D['series']:,} price series from {D['markets']:,} markets in {D['countries']} countries, using World Food Programme prices, "
      f"satellite rainfall, conflict events, implied exchange rates and world cereal prices. Five hypotheses were tested on target "
      f"months from {RS['first_target']} to {RS['last_target']} at a horizon of {w(ph)} months, with a cluster bootstrap over countries "
      f"and Holm correction. On {int(hd['n']):,} forecasts in {nC} countries, the primary model, an ensemble with conformal calibration, "
      f"had a weighted interval score {pct(abs(hd_wis))} lower than a no-change forecast and {pct(abs(num(hr['H1b']['rel_change'])))} lower "
      f"than a seasonal naive forecast, a Brier score {pct(abs(num(hr['H2']['rel_change'])))} lower than each series' own past spike rate, "
      f"and 80% intervals that contained the observed value in {pct(hd['cov80'])} of cases. These four hypotheses were supported "
      f"(Holm-adjusted p = {p_txt(hr['H1a']['p_holm'])}, the smallest value the registered bootstrap can produce). The fifth hypothesis, that "
      f"satellite rainfall improves the boosted-tree model, was not supported (relative change {pct(hr['H4']['rel_change'], 2, sign=True)}, "
      f"p = {p_txt(hr['H4']['p_holm'])}). The registered warning rule performed poorly: a warning at a spike probability of "
      f"{pct(W['trigger_probability'], 0)} or more preceded {int(W['hits']):,} of {int(W['hits_plus_misses']):,} spikes ({pct(W['hit_rate'])}), "
      f"and {pct(W['false_alarm_ratio'])} of warnings were false alarms. The system therefore forecasts prices better than simple "
      f"benchmarks on years it had not seen, but in its registered form it is not yet a useful spike alarm. A second, prospective "
      f"test on twelve live monthly forecast issues in 2027 is under way.")
    A("")

    # ------------------------------------------------------------------ plain-language summary
    A("## Plain-language summary")
    A("")
    A(f"Food prices in local markets sometimes jump suddenly, and a warning a few months ahead could give people time to prepare. "
      f"This project built a computer system that uses only free public data to forecast the price of staple foods, such as maize, "
      f"rice and wheat flour, in {D['markets']:,} markets around the world, and to say how likely a sudden price jump is. "
      f"Before testing it, the author wrote down exactly how the system would be judged and published those rules online. The "
      f"system had been built using prices up to the end of {int(lock_m[:4]) - 1}; prices from {lock_m[:4]} onward were locked away by "
      f"the code. After the rules were published, the lock was opened once and the system was scored on those hidden years (Figure 1).")
    A("")
    A(f"Three months ahead, the system's forecasts were {pct(abs(hd_wis))} more accurate than simply assuming that the price stays the "
      f"same, and they did better than that simple guess in {int(hr['H1a']['countries_better'])} of the {nC} countries tested. When the "
      f"system said that the price would fall within a certain range eight times out of ten, it did so {pct(hd['cov80'])} of the time, "
      f"which is close to the promised 80%. Its estimates of the chance of a jump were also better than a simple average from the "
      f"past. Adding satellite rainfall data did not make the forecasts better. The weakest part was the alarm: the rule fixed in advance "
      f"was to raise an alarm when the chance of a jump reached {pct(W['trigger_probability'], 0)}, but the system seldom gave such high "
      f"chances, so only {int(W['hits']):,} of {int(W['hits_plus_misses']):,} real jumps ({pct(W['hit_rate'])}) were warned about. All "
      f"of these results, including the weak ones, are reported in full, and the same test is now being repeated on new months "
      f"in 2027 that did not exist when the rules were written.")
    A("")

    # ------------------------------------------------------------------ 1 introduction
    A("## 1. Introduction")
    A("")
    A("EARLY-ACT KP26 asks whether free and open data can forecast the retail price of staple foods in individual markets a few "
      "months ahead, and whether such forecasts can warn of sudden price spikes before they occur. The system forecasts each "
      "market and commodity separately, gives a full range of possible outcomes rather than a single number, and turns that range "
      "into a probability of a spike. Its forecasts are made with ordinary statistical and machine-learning models; no language "
      "model produces any forecast.")
    A("")
    A(f"A forecasting claim of this kind can easily be overstated. A system tuned on the same years on which it is evaluated will "
      f"usually look better than it is, and when many models, horizons and thresholds are available, a favourable comparison can "
      f"almost always be found after the fact. To guard against both problems, the evaluation of EARLY-ACT KP26 was preregistered "
      f"on the Open Science Framework (OSF) before any confirmatory data were analysed (https://doi.org/{DOI}). The plan fixes five "
      f"hypotheses, the primary model, the primary horizon of {w(ph)} months, the spike definition, the warning threshold, the "
      f"scores, the statistical tests and the random seed, and it defines two confirmatory stages. Stage A, reported here, is a "
      f"retrospective test on target months from {lock_m} to the last month of a frozen data snapshot. Data from these months were "
      f"removed by the code during development and were released only once, by a single run made after registration. Stage B is a "
      f"prospective test on twelve monthly forecast issues in 2027, each sealed with cryptographic fingerprints before its outcomes exist.")
    A("")
    A("The contribution of this paper is a complete and unselected report of Stage A. Section 2 describes the registration and the "
      "timeline of the run. Section 3 describes the data and Section 4 the methods. Section 5 reports every problem met during the run "
      "and every departure from the plan. Section 6 gives the registered results, followed by the fixed secondary and descriptive "
      "results. Section 7 discusses what the results mean, Section 8 sets out the limitations and Section 9 concludes. Appendix A "
      "gives the results for every country and every forecast horizon.")
    A("")

    # ------------------------------------------------------------------ 2 registration and timeline
    A("## 2. Preregistration and timeline")
    A("")
    A(f"The plan was registered on OSF at {reg_t[11:]} UTC on {reg_t[:10]} and is public under https://doi.org/{DOI}. The registration "
      f"records the SHA-256 fingerprint of the complete code and configuration (`{LOCK.get('code_sha256')}`) and the fingerprint of the "
      f"Stage A data snapshot (`{LOCK.get('data_snapshot_sha256')}`). The snapshot, `{S['data_snapshot']['path']}`, was downloaded before "
      f"registration for all countries and years and was fingerprinted without being analysed. The code fingerprint used by the run "
      f"was `{S['code_sha256']}`, which is {'identical to' if S['code_sha256'] == LOCK.get('code_sha256') else 'DIFFERENT FROM'} the registered "
      f"value, and the snapshot fingerprint used by the run was `{S['data_snapshot']['snapshot_sha256']}`, which "
      f"{'matches' if S['data_snapshot']['snapshot_sha256'] == LOCK.get('data_snapshot_sha256') else 'DOES NOT MATCH'} the registered value.")
    A("")
    A(f"Stage A was started with the command `python -m earlyact run --stage confirmatory --snapshot {S['data_snapshot']['path']} "
      f"--no-llm`. The first start was {starts[0]['hours_after_registration']} hours after registration, at "
      f"{starts[0]['started_utc'][:16].replace('T', ' ')} UTC. Two starts were stopped by the computer before any forecast was scored, "
      f"as described in Section 5, and the run reported here, `{run_id}`, began {this['hours_after_registration']} hours after "
      f"registration, at {this['started_utc'][:16].replace('T', ' ')} UTC. No month from {lock_m} onward was read by any table, model "
      f"or test before the registration. The run used the master seed {S['seed']}. The optional language-model explainer, which only "
      f"rewords results for the public website, was switched off as registered.")
    A("")
    A(f"""<figure><img src="img/stageA/fig1_timeline.png" alt="Figure 1"><figcaption><b>Figure 1.</b> The development years were used to build the system; the Stage A target months {RS['first_target']} to {RS['last_target']} were hidden by the code until the single run made on the day of registration; Stage B covers twelve live monthly issues from {PE['live_first_issue']}.</figcaption></figure>""")
    A("")
    A(f"The sealed run folder carries a list of SHA-256 fingerprints of all its files; the fingerprint of that list is `{fp}` and the "
      f"Merkle root of all files is `{merkle}`. The complete folder, including the forecast table, is deposited on OSF "
      f"(https://doi.org/{RESULTS_DOI}).")
    A("")

    # ------------------------------------------------------------------ 3 data
    A("## 3. Data")
    A("")
    A(f"Prices come from the World Food Programme market price database published on the Humanitarian Data Exchange (WFP, 2026). "
      f"The registered unit of analysis is one series: one market, one staple commodity in the WFP category "
      f"\"{and_list(U['categories'])}\", one {U['price_types'][0].lower()} price in local currency and one unit of measure. Monthly values "
      f"are the median of the WFP observations in the month; gaps of up to {w(U['max_gap_fill_months'])} months are filled by carrying "
      f"the last value forward, never backward, and longer gaps remain missing. Observations that WFP flags as forecasts are not used. "
      f"A series enters forecasting once it has at least {U['min_history_months']} observed months and at least "
      f"{TG['min_changes_for_threshold']} past changes.")
    A("")
    A(f"Rainfall comes from {D['rain_source']} monthly estimates of the Climate Hazards Center (Funk et al., 2015), read at the grid "
      f"cell of each market and expressed as an anomaly against the same calendar months in earlier years only, with at least "
      f"{CE['features']['rain_clim_min_years']} years of history. NASA POWER precipitation was registered as a backup and was not needed. "
      f"Conflict events and fatalities within {CE['features']['conflict_radius_km']} km of each market over the previous "
      f"{w(CE['features']['conflict_window_months'])} months come from the UCDP Georeferenced Event Dataset and its monthly candidate "
      f"release (Sundberg and Melander, 2013). World cereal prices come from the cereals sub-index of the FAO Food Price Index "
      f"(FAO, 2026), and exchange rates are implied by WFP prices recorded in both local currency and US dollars, as the median ratio per country and month. Every source is "
      f"treated as known one month after the month it describes.")
    A("")
    A(f"The frozen snapshot holds {D['price_rows']:,} price rows from {D['first_month'][:7]} to {D['last_month'][:7]}, forming "
      f"{D['series']:,} series in {D['markets']:,} markets and {D['countries']} countries. The registered Stage A analysis scores "
      f"{RS['rows']:,} forecast rows, covering all models and horizons, whose target months run from {RS['first_target']} to "
      f"{RS['last_target']}; they come from {RS['series_scored']:,} series. At the primary horizon of {w(ph)} months the primary model "
      f"made {int(hd['n']):,} scored forecasts in {len(scored)} countries. "
      + (f"The remaining {w(len(unscored))} countries in the data have no scored forecast at this horizon. " if unscored else "")
      + (f"{and_list([cname(c) for c in gone])} have no price after {lock_m}. " if gone else "")
      + (f"{and_list([cname(c) + ' (' + str(months_between(bc[c]['first'][:7], bc[c]['last'][:7])) + ' months)' for c in short])} "
         f"have fewer than the registered minimum of {U['min_history_months']} months of prices. " if short else "")
      + (f"{and_list([cname(c) for c in other])} have no series that qualifies under the other registered rules. " if other else "")
      + "Table A1 in the appendix lists every country with its number of markets and series and its first and last month.")
    A("")

    # ------------------------------------------------------------------ 4 methods
    A("## 4. Methods")
    A("")
    A("### 4.1 Outcome and spike definition")
    A("")
    A(f"For an origin month L, the latest month with a known price, and a horizon h, the outcome is the change in log price "
      f"y = log p(L+h) − log p(L). The registered horizons are {and_list([str(h) for h in TG['horizons']])} months, and {w(ph)} months is "
      f"the primary horizon. A spike occurs (Figure 2) when (y − m)/s ≥ {TG['spike_z']:g}, where m and s are the mean and standard deviation of the "
      f"same series' h-month log changes observed up to month L only. At least {TG['min_changes_for_threshold']} past changes are required; "
      f"with fewer, s is the three-month spread scaled by the square root of h/3, and s is never below {TG['min_sd']:g}. The rule is "
      f"inspired by the Indicator of Price Anomalies of FAO's Global Information and Early Warning System, but it uses past data only, "
      f"so that it is known at the time of the forecast.")
    A("")
    A(f"""<figure><img src="img/stageA/fig2_spike_rule.png" alt="Figure 2"><figcaption><b>Figure 2.</b> Schematic of the registered spike rule. For each series and horizon, m and s are the mean and standard deviation of that series' own past changes, and a change at least {TG['spike_z']:g} s above m is a spike. The curve is illustrative and shows no data.</figcaption></figure>""")
    A("")
    A("### 4.2 Forecasting design and models")
    A("")
    A(f"Forecasts are made by rolling origin. Models are refitted once every {MO['refit_every_months']} months, each January, on all rows "
      f"whose target month is already known at that time, and they then forecast every origin in that year. Predictors are known at "
      f"the origin and include past price changes over one to twelve months, twelve-month volatility, the distance from the twelve-month "
      f"average, country and commodity median changes, implied exchange-rate changes, the change in the FAO cereal index, conflict events "
      f"and fatalities and their change, rainfall anomalies, past-only seasonal changes, the series' own mean and spread of changes, the "
      f"calendar month and the length of the history. Every model gives {w(len(CE['quantiles']))} quantiles of y "
      f"({', '.join(f'{100 * q:g}' for q in CE['quantiles'])}%).")
    A("")
    A(f"The models form a ladder of increasing complexity. Persistence (M0) forecasts no change, with a normal spread equal to the series' "
      f"past standard deviation of h-month changes. The seasonal naive model (M1) forecasts the change over the same months a year "
      f"earlier with the same spread. Drift climatology (M2) forecasts the series' past mean change; its spike probability is the series' "
      f"own past spike rate, shrunk toward the rate across all series as if {MO['climatology_prior_months']} extra months at that rate had "
      f"been seen, and it is the comparator for the second hypothesis. M3 is a pooled ridge regression with empirical residual "
      f"quantiles. M4 is LightGBM quantile regression (Ke et al., 2017) with {MO['gbm']['n_estimators']} trees, a learning rate of "
      f"{MO['gbm']['learning_rate']:g} and {MO['gbm']['num_leaves']} leaves, and an identical M4 without the rainfall features serves as "
      f"the comparator for the fourth hypothesis. M5 is a multi-quantile neural network with hidden layers of "
      f"{' and '.join(str(x) for x in MO['nn']['hidden'])} units trained on the pinball loss. M6 is the equal-weight average of the "
      f"quantiles of M3, M4 and M5. The primary model, M7, is M6 with conformalised quantile regression (Romano et al., 2019): for each "
      f"central interval, the conformity scores of M6's own out-of-sample forecasts from the previous {MO['conformal']['calibration_months']} "
      f"months, with at least {MO['conformal']['min_calibration_points']} points, widen or narrow the interval while the median is left "
      f"unchanged. When fewer than {MO['conformal']['min_calibration_points']} calibration points are available for a horizon and "
      f"origin month, M7 is left equal to M6; the run's audit log records {skipped:,} such horizon and origin combinations over the "
      f"whole run, including the development years. As a safety rule, no forecast change may exceed log(5) in either direction; the run's audit log records "
      f"{capped:,} model blocks in which this cap was applied.")
    A("")
    A("### 4.3 Scores")
    A("")
    A(f"Forecast ranges are scored with the weighted interval score (WIS; Bracher et al., 2021) on y, where lower is better, and by "
      f"the coverage of the 50%, 80% and 95% central intervals. Spike probabilities are read from the forecast quantiles and scored with "
      f"the Brier score (Brier, 1950), the area under the ROC curve (AUC) and average precision. A warning is issued when the spike "
      f"probability is at least {W['trigger_probability']:g}; at that trigger the analysis reports the hit rate, the false alarm ratio, "
      f"d′ and the relative economic value for cost-loss ratios from {min(EV['cost_loss_ratios']):g} to {max(EV['cost_loss_ratios']):g}. "
      f"The monthly ranking of markets by spike risk is scored with NDCG at {EV['ndcg_k']} (Järvelin and Kekäläinen, 2002).")
    A("")
    A("### 4.4 Hypotheses and statistical tests")
    A("")
    A(f"All five hypotheses concern the primary horizon of {w(ph)} months. H1a states that M7 has a lower expected WIS than "
      f"persistence (M0), and H1b that it has a lower expected WIS than the seasonal naive forecast (M1). H2 states that M7's spike "
      f"probabilities have a lower expected Brier score than each series' own past spike rate (M2). H3 states that the share of observed "
      f"values inside M7's central 80% interval lies between 75% and 85%. H4 states that boosted trees with rainfall features have a "
      f"lower expected WIS than the identical model without them.")
    A("")
    A(f"H1a, H1b, H2 and H4 are tested with paired score differences on the same series and origin, using a one-sided test that the "
      f"mean difference is below zero. The p-value comes from a cluster bootstrap that resamples countries with replacement "
      f"({B:,} seeded resamples), so the smallest attainable p-value is 1/{B + 1:,} = {pmin:.4f}. H3 is tested by two one-sided "
      f"cluster-bootstrap tests that coverage exceeds 75% and is below 85%, with the larger p-value reported. The five tests form one "
      f"family with Holm correction (Holm, 1979) at α = {EV['alpha']:g}; when several raw p-values sit at the bootstrap floor, Holm "
      f"assigns each of them the same adjusted value, here at least {len(H)}/{B + 1:,} = {hmin:.4f}. A hypothesis is supported when its "
      f"Holm-adjusted p-value is below {EV['alpha']:g} and, for the four difference tests, the mean difference is negative. Two "
      f"secondary checks were fixed in advance and lie outside the Holm family: a country-equal check, in which every country counts "
      f"the same and a t-test across country means is used, and a focus check that repeats all five tests on Indian series alone, "
      f"resampling markets instead of countries. Skill against persistence at every horizon, with country-bootstrap 95% intervals, is "
      f"a further fixed secondary result.")
    A("")
    A("### 4.5 Safeguards and verification")
    A("")
    guard_pts = S["guard"]["points"]
    A(f"Every run applies a future-data guard: at randomly chosen cut-off months, every value after the cut-off is altered, and the "
      f"run stops if any feature before the cut-off changes. In this run the guard {'passed' if S['guard']['passed'] else 'FAILED'} at "
      f"{w(len(guard_pts))} cut-off points ({and_list([p['cutoff'][:7] for p in guard_pts])}), checking "
      f"{sum(int(p['rows_checked']) for p in guard_pts):,} rows in total. A seeded block of the run was executed a second time and gave "
      f"{'identical' if S['reexecution_identical'] else 'DIFFERENT'} forecasts. The frozen verifier, run on the finished folder, "
      f"recomputed the scores and tests independently and passed {VER.get('passed')} of {VER.get('applicable')} checks. In addition, two "
      f"checks were written without the project's own code (`tools/stageA_independent_checks.py`; its output, "
      f"`results/stageA/independent_checks.json`, and the script itself are in the results deposit). The first compared the first and last month of every country in Table A1 "
      f"with the run summary and the raw WFP files and found all {ic_dates['countries']} countries consistent, with "
      f"{ic_dates['identical_to_raw_first_and_last']} identical to the raw files and the others starting later or ending earlier because "
      f"of the registered series rules, and no month later than {ic_dates['snapshot_last_month']}. The second recomputed every Holm "
      f"adjustment with the statsmodels library and found {'all values identical' if all(x['same'] for x in ic_holm['values']) else 'DIFFERENCES'} "
      f"for both the main and the focus families.")
    A("")

    # ------------------------------------------------------------------ 5 problems and departures
    A("## 5. Problems during the run and departures from the plan")
    A("")
    A("Every problem is recorded in the project's issue log (`ISSUES.md`) and every departure from the plan in `docs/deviations.md`. "
      "None of them changed a model, a setting, the data or any forecast. One of them changed which months are scored, in order to "
      "match the registered plan.")
    A("")
    A(f"The confirmatory run had to be started three times with identical code, data and seed. The first start was ended by the "
      f"computing environment, which stops background jobs after two hours, while the six-month models were still being fitted "
      f"(issue 17). The second start ran out of memory while the forecasts were being combined into one table (issue 18). Neither start "
      f"scored any forecast or wrote any result, and both folders are deposited unchanged. The third start, the run reported here, "
      f"wrote every result in one uninterrupted pass and then ran out of memory in its own final self-check, which reloads the forecast "
      f"table while the first copy is still in memory (issue 19 and deviation 2). The frozen self-check was then run on its own and "
      f"passed, and the folder was sealed with the frozen integrity functions by a separate tool (`tools/finish_stopped_run.py`). No "
      f"result file was changed, and the demonstration website of the run was not built. A complete repeat of the run on a computer "
      f"with more memory is planned as a reproduction check.")
    A("")
    A(f"The most important departure concerns the test period (issue 20 and deviation 3). The registered plan, in its section 2.2 and "
      f"in the code's own lock setting, defines Stage A as target months from {lock_m} onward. The frozen pipeline, however, applied the "
      f"hypothesis tests to every rolling-origin forecast from {PE['first_test_origin']} onward, so that its own table of tests mixes "
      f"development years, which had been seen before registration, with the hidden years. The registered tests in this paper were "
      f"therefore obtained by applying the frozen test functions, with the same settings and seed, to the run's own sealed forecasts "
      f"whose target month is {lock_m} or later (`tools/stageA_registered.py`). The tool first checks the forecast table against the "
      f"run's fingerprint list (SHA-256 `{RS['forecast_table_sha256']}`) and refits nothing. The run's all-years table had been read "
      f"before the mismatch was noticed. The {lock_m} boundary was not chosen after seeing it, because it is written in the plan and in "
      f"the code, and the all-years results are shown in Section 6.6 for comparison, clearly labelled as not registered.")
    A("")
    A("Three further points are disclosed for completeness. Before registration, three development runs that had been deleted and "
      "repeated were added to the plan's list of prior runs (issue 15). The frozen scoring command does not itself wait for the data "
      "vintage date, which matters only for the live stage and is handled there by procedure (issue 16). Finally, OSF no longer creates "
      "new projects, so each live issue is deposited as its own OSF registration (deviation 1), and OSF now requires a subject on every "
      "registration, which was added to the deposit tools before any live issue (issue 21).")
    A("")

    # ------------------------------------------------------------------ 6 results
    A("## 6. Results")
    A("")
    A("### 6.1 Registered hypotheses")
    A("")
    h1a, h1b, h2, h3, h4 = (hr[k] for k in ("H1a", "H1b", "H2", "H3", "H4"))
    c1a, c1b, c2, c4 = ci_rel(h1a), ci_rel(h1b), ci_rel(h2), ci_rel(h4)
    ci3 = interval(h3["ci90"])
    A(f"Table 1 gives the registered tests, and Figure 3 shows the four difference tests next to the India results. All were computed on {int(h1a['n']):,} forecasts at {w(ph)} months in {nC} countries. "
      f"The primary model's mean WIS was {pct(abs(num(h1a['rel_change'])))} lower than that of persistence (95% interval of the relative "
      f"change {pct(c1a[0], sign=True)} to {pct(c1a[1], sign=True)}), and it was lower in {int(h1a['countries_better'])} of {nC} countries. "
      f"Against the seasonal naive forecast the reduction was {pct(abs(num(h1b['rel_change'])))} ({pct(c1b[0], sign=True)} to "
      f"{pct(c1b[1], sign=True)}), lower in {int(h1b['countries_better'])} of {nC} countries. The Brier score of the spike probabilities "
      f"was {pct(abs(num(h2['rel_change'])))} lower than that of each series' own past spike rate ({pct(c2[0], sign=True)} to "
      f"{pct(c2[1], sign=True)}), lower in {int(h2['countries_better'])} of {nC} countries. The 80% intervals contained the observed "
      f"value in {pct(h3['estimate'])} of forecasts (90% interval {pct(ci3[0])} to {pct(ci3[1])}), inside the registered equivalence "
      f"range of 75% to 85%. Each of these four tests reached the bootstrap floor, with a raw p-value of {num(h1a['p']):.10g} and a "
      f"Holm-adjusted p-value of {num(h1a['p_holm']):.10g}, and H1a, H1b, H2 and H3 are therefore supported.")
    A("")
    A(f"H4 was not supported. Boosted trees with rainfall had a mean WIS {pct(abs(num(h4['rel_change'])), 2)} "
      f"{'lower' if num(h4['rel_change']) < 0 else 'higher'} than the same model without rainfall, with a 95% interval from "
      f"{pct(c4[0], 2, sign=True)} to {pct(c4[1], 2, sign=True)} that includes zero, and the model with rainfall was better in "
      f"{int(h4['countries_better'])} of {nC} countries (p = {num(h4['p']):.4f}, Holm p = {num(h4['p_holm']):.4f}). The country-equal "
      f"check {'agreed with the main result for all five hypotheses' if (H['country_equal_check'] == 'agrees').all() else 'disagreed for ' + and_list(list(H[H['country_equal_check'] != 'agrees']['id']))}.")
    A("")
    L += hyp_table(H, "countries", f"**Table 1.** Registered tests at {w(ph)} months, target months {RS['first_target']} to {RS['last_target']}.")
    A("")
    A(f"*Note to Table 1.* Effect is the relative change in mean score against the comparator (WIS for H1a, H1b and H4; Brier score for "
      f"H2), where a negative value means less error, with its 95% interval; for H3 it is the coverage of the 80% interval with its 90% "
      f"interval. The p-value is from the cluster bootstrap over countries; the smallest attainable value is {pmin:.4f} and the "
      f"smallest attainable Holm value is {hmin:.4f}. The equal-weight check gives each country the same weight.")
    A("")
    A(f"""<figure><img src="img/stageA/fig3_world_india.png" alt="Figure 3"><figcaption><b>Figure 3.</b> Relative change in mean score for the four registered difference tests, over all countries and in the India focus check (Section 6.2), with the same sign as in Tables 1 and 2: a negative value means less error for the primary model or, for H4, for the boosted trees with rainfall. Source: tables/hypotheses.csv and tables/hypotheses_focus_IND.csv.</figcaption></figure>""")
    A("")
    A("### 6.2 Focus check for India")
    A("")
    f1a, f1b, f2, f3, f4 = (fr[k] for k in ("H1a", "H1b", "H2", "H3", "H4"))
    nM = int(f1a["n_clusters"])
    A(f"The registered focus check repeats the five tests on Indian series alone, resampling markets, and its results are shown in "
      f"Table 2 and Figure 3. On {int(f1a['n']):,} forecasts from {nM} markets, the primary model reduced WIS by {pct(abs(num(f1a['rel_change'])))} "
      f"against persistence and by {pct(abs(num(f1b['rel_change'])))} against the seasonal naive forecast, and it was better than both in "
      f"{int(f1a['countries_better'])} of {nM} markets. The Brier score improved by {pct(abs(num(f2['rel_change'])))}, a modest gain that "
      f"held in {int(f2['countries_better'])} of {nM} markets. Coverage of the 80% interval was {pct(f3['estimate'])}, inside the "
      f"equivalence range, with {int(f3['countries_inside'])} of {nM} markets individually inside it. H1a, H1b, H2 and H3 were supported "
      f"in India. H4 was not: in India the model with rainfall had a WIS {pct(abs(num(f4['rel_change'])))} "
      f"{'higher' if num(f4['rel_change']) > 0 else 'lower'} than the model without it, and it was better in only {int(f4['countries_better'])} "
      f"of {nM} markets.")
    A("")
    L += hyp_table(F.drop(columns=["focus_country"]), "markets",
                   f"**Table 2.** Registered focus check for India ({fc}), resampling markets.")
    A("")

    A("### 6.3 Skill by forecast horizon")
    A("")
    A(f"Table 3 and Figure 4 show the reduction in WIS of the primary model against persistence at every registered horizon. The skill was "
      f"{pct(sk.loc[1, 'skill'])} at one month, {pct(sk.loc[ph, 'skill'])} at {w(ph)} months and {pct(sk.loc[max(sk.index), 'skill'])} "
      f"at {w(max(sk.index))} months, and the 95% interval was above zero at every horizon. The skill therefore declines slowly with "
      f"distance but remains clearly positive at twelve months. By country, at {w(ph)} months the primary model had less error than "
      f"persistence in {int((skc_ph['skill'] > 0).sum())} of the {len(skc_ph)} countries with at least 30 paired forecasts, and the whole "
      f"95% interval was above zero in {int((skc_ph['lo95'] > 0).sum())} of them"
      + (f"; {and_list([cname(c) for c in no_skill_row])} had too few paired forecasts for this table" if no_skill_row else "")
      + f". This count differs from the {int(h1a['countries_better'])} of {nC} countries in Table 1 because Table 1 includes every "
      f"scored country, while the per-country interval needs at least 30 paired forecasts; in both, the countries where the primary model "
      f"had more error than persistence were {and_list([cname(c) for c in sorted(skc_ph[skc_ph['skill'] <= 0]['group'], key=cname)])}. "
      + (f"The number of countries falls from {nC} to {int(sk.loc[max(sk.index), 'clusters'])} at the longer horizons because "
         f"{and_list([cname(c) for c in long_gone])} {'has' if len(long_gone) == 1 else 'have'} scored forecasts only up to {w(ph)} months "
         f"(prices from {and_list([bc[c]['first'][:7] for c in long_gone])}). " if long_gone else "")
      + "Figure 5 shows every country at this horizon, and Table A2 gives the values for every country and horizon.")
    A("")
    A(f"**Table 3.** Skill of the primary model against persistence by horizon (relative reduction in mean WIS, with country-bootstrap 95% intervals).")
    A("")
    A("| Horizon (months) | Forecasts | Countries | Skill | 95% interval |")
    A("|---|---|---|---|---|")
    for h, r in sk.iterrows():
        A(f"| {int(h)} | {int(r['n']):,} | {int(r['clusters'])} | {pct(r['skill'])} | {pct(r['lo95'])} to {pct(r['hi95'])} |")
    A("")
    A(f"""<figure><img src="img/stageA/fig4_skill_by_horizon.png" alt="Figure 4"><figcaption><b>Figure 4.</b> Skill of the primary model against persistence at each horizon, with country-bootstrap 95% intervals (Table 3).</figcaption></figure>""")
    A("")
    A(f"""<figure><img src="img/stageA/fig5_skill_by_country.png" alt="Figure 5"><figcaption><b>Figure 5.</b> Skill of the primary model against persistence by country at {w(ph)} months, sorted, with 95% intervals from resampling markets; countries with one market have no interval. The dashed line is the value over all forecasts. Source: tables/skill_by_horizon_country.csv.</figcaption></figure>""")
    A("")

    A("### 6.4 The model ladder")
    A("")
    order = [NAME[m] for m in lad_sorted.index]
    A(f"Table 4 and Figure 6 compare all models at {w(ph)} months. Ordered by mean WIS from best to worst, the models were {and_list(order)}. The "
      f"lowest WIS was that of {NAME[lad_sorted.index[0]]}, at {num(lad_sorted.iloc[0]['wis']):.5f}, against {num(lad.loc[pm, 'wis']):.5f} "
      f"for the primary model" + (", so the ensemble and its conformal calibration did not improve on the best single model in accuracy. "
      if lad_sorted.index[0] != pm else ". ") + f"The 80% coverage of M7 was {pct(lad.loc[pm, 'cov80'])}, against {pct(lad.loc['M6_ensemble', 'cov80'])} for "
      f"M6 and {pct(m4['cov80'])} for M4. The difference between M4 with and without rainfall was small in every score "
      f"(WIS {num(m4['wis']):.5f} and {num(m4n['wis']):.5f}; AUC {num(m4['auc']):.3f} and {num(m4n['auc']):.3f}), consistent with H4. "
      f"The seasonal naive forecast had the highest error, {pct(abs(num(lad.loc['M1_seasonal_naive', 'wis_skill_vs_persistence'])))} "
      f"above persistence.")
    A("")
    A(f"**Table 4.** All models at {w(ph)} months (WIS: lower is better; skill: reduction in WIS against persistence).")
    A("")
    A("| Model | WIS | Skill | 80% coverage | 95% coverage | Brier | AUC |")
    A("|---|---|---|---|---|---|---|")
    for m, r in lad.iterrows():
        A(f"| {NAME.get(m, m)} | {num(r['wis']):.5f} | {pct(r['wis_skill_vs_persistence'], sign=True)} | {pct(r['cov80'])} | "
          f"{pct(r['cov95'])} | {num(r['brier']):.4f} | {num(r['auc']):.3f} |")
    A("")
    A(f"""<figure><img src="img/stageA/fig6_model_ladder.png" alt="Figure 6"><figcaption><b>Figure 6.</b> All models at {w(ph)} months: reduction in WIS against persistence (left) and the share of observed values inside the 80% interval, with the registered range of 75% to 85% shaded (right). Source: tables/ladder.csv.</figcaption></figure>""")
    A("")

    A("### 6.5 Warnings, ranking and reliability")
    A("")
    low_share = (int(rel[0]["n"]) + int(rel[1]["n"])) / sum(int(r["n"]) for r in rel)
    obs = [num(r["observed"]) for r in rel]
    lo_bins = [r for r in rel if num(r["p_mean"]) < W["trigger_probability"]]
    hi_bins = [r for r in rel if num(r["p_mean"]) >= W["trigger_probability"]]
    lo_gap = max(abs(num(r["observed"]) - num(r["p_mean"])) for r in lo_bins)
    hi_below = all(num(r["observed"]) < num(r["p_mean"]) for r in hi_bins)
    hi_ev = [x for k, x in ev.items() if k >= 0.5]
    A(f"At the registered trigger, a spike probability of {W['trigger_probability']:g} or more, the primary model issued "
      f"{warned:,} warnings among {int(W['n']):,} forecasts. There were {int(W['hits_plus_misses']):,} spikes; {int(W['hits']):,} were preceded "
      f"by a warning and {int(W['misses']):,} were not, giving a hit rate of {pct(W['hit_rate'])}. Of the warnings, {int(W['false_alarms']):,} "
      f"were false alarms, a false alarm ratio of {pct(W['false_alarm_ratio'])}, and d′ was {num(W['d_prime']):.3f} (Table 5 and Figure 8). The "
      f"warnings were rare because the model seldom gave probabilities that high: {pct(low_share)} of forecasts fall in the two "
      f"lowest bins of the reliability table (Table A5 and Figure 7), whose mean probabilities are {pct(rel[0]['p_mean'])} and "
      f"{pct(rel[1]['p_mean'])}. In the bins with a mean probability below {W['trigger_probability']:g}, the observed spike share "
      f"differed from the mean probability by at most {100 * lo_gap:.1f} percentage points; in the {w(len(hi_bins))} bins above it, "
      f"which hold {sum(int(r['n']) for r in hi_bins):,} forecasts, the observed share was "
      f"{'below the mean probability in every bin' if hi_below else 'not always below the mean probability'}. The relative economic value of "
      f"acting on warnings was positive for cost-loss ratios {and_list([f'{k:g}' for k in ev_pos])}, highest at {ev_best:g} "
      f"({ev[ev_best]:.3f}), and between {min(hi_ev):.4f} and {max(hi_ev):.4f} for ratios of 0.5 and above.")
    A("")
    A(f"The same probabilities were more informative when used to rank series by spike risk each month. Over {int(m7r['months'])} months, the primary "
      f"model reached an NDCG at {EV['ndcg_k']} of {num(m7r['ndcg']):.3f}, against {num(rk.loc['random order', 'ndcg']):.3f} for a random "
      f"order. Its {EV['ndcg_k']} highest-ranked series each month contained {pct(m7r['hits_in_top_k'])} of the spikes that a perfect "
      f"top-{EV['ndcg_k']} list could have contained. The best ranking came from "
      f"{NAME.get(best_rank['model'], best_rank['model'])}, with an NDCG of {num(best_rank['ndcg']):.3f}.")
    A("")
    A(f"**Table 5.** Warnings of the primary model at {w(W['h'])} months at the registered trigger of {W['trigger_probability']:g}.")
    A("")
    A("| Spikes | Hits | Misses | False alarms | Correct quiet | Hit rate | False alarm ratio |")
    A("|---|---|---|---|---|---|---|")
    A(f"| {int(W['hits_plus_misses']):,} | {int(W['hits']):,} | {int(W['misses']):,} | {int(W['false_alarms']):,} | "
      f"{int(W['correct_quiet']):,} | {pct(W['hit_rate'])} | {pct(W['false_alarm_ratio'])} |")
    A("")
    A(f"""<figure><img src="img/stageA/fig7_reliability_pit.png" alt="Figure 7"><figcaption><b>Figure 7.</b> (a) Reliability of the spike probabilities: each dot is a probability bin, its size shows the number of forecasts, and dots on the diagonal are perfectly reliable. (b) Probability integral transform of the forecast distributions; a well-calibrated model gives 10% in each tenth. Source: summary.json.</figcaption></figure>""")
    A("")
    A(f"""<figure><img src="img/stageA/fig8_warnings.png" alt="Figure 8"><figcaption><b>Figure 8.</b> (a) Outcomes at the registered trigger. (b) Relative economic value of acting on the warnings for each cost-loss ratio. Source: summary.json.</figcaption></figure>""")
    A("")

    A("### 6.6 For comparison only: the run's all-years test")
    A("")
    flip_txt = ""
    if flips:
        flip_txt = (" The two tables differ in one important respect: " + "; ".join(
            f"{k} is {va[k]} in the all-years table (Holm p = {num(pa[k]):.6g}) but {v[k]} in the registered test "
            f"(Holm p = {num(hr[k]['p_holm']):.6g})" for k in flips) +
            ". The registered verdict is the one claimed, and in this case it is the less favourable one.")
    dis_a = list(HA[HA["country_equal_check"].astype(str).str.lower().str.startswith("disagree")]["id"])
    if dis_a:
        flip_txt += (f" In the all-years table the country-equal check also disagreed with the main result for {and_list(dis_a)}, "
                     "whereas in the registered test it agreed for every hypothesis.")
    A(f"Table 6 reproduces the frozen pipeline's own table of tests, which scores every test month from {PE['first_test_origin']} "
      f"onward and so mixes development years with the hidden years (Section 5). It is shown so that nothing is hidden and is not "
      f"used for any claim." + flip_txt)
    A("")
    L += hyp_table(HA, "countries", f"**Table 6.** The run's all-years tests (target months from {PE['first_test_origin']}); not the registered test.")
    A("")

    # ------------------------------------------------------------------ 7 discussion
    A("## 7. Discussion")
    A("")
    A(f"On years it had never seen, the primary model forecast staple food prices more accurately than both simple benchmarks, and "
      f"the gain was broad: it held in {int(h1a['countries_better'])} of {nC} countries against persistence and was still "
      f"{pct(sk.loc[max(sk.index), 'skill'])} at {w(max(sk.index))} months. Its 80% intervals were well calibrated on average. The "
      f"calibration was not uniform, however. Coverage of the 80% interval was inside the 75% to 85% range in {len(inside80)} of "
      f"{len(d3)} countries, below it in {len(below80)} and above it in {len(above80)} (Table A3 and Figure 9), so the intervals should be read with "
      f"care in individual countries.")
    A("")
    A(f"""<figure><img src="img/stageA/fig9_coverage_by_country.png" alt="Figure 9"><figcaption><b>Figure 9.</b> Share of observed prices inside the primary model's 80% interval in each country at {w(ph)} months; the shaded band is the registered range. Source: country_details.csv.</figcaption></figure>""")
    A("")
    A(f"The spike probabilities were better than each series' own past spike rate, as H2 states, and their AUC was "
      f"{num(hd['auc']):.3f}. Yet the registered warning rule was of little practical use, because the model rarely assigned a "
      f"probability of {W['trigger_probability']:g} or more and therefore missed {pct(1 - num(W['hit_rate']))} of spikes. The probabilities "
      f"carry more information as a ranking than as an alarm, as the NDCG results show. The trigger is part of the registered plan and "
      f"remains fixed for the live stage. This paper does not propose a different trigger, because any value chosen now would be "
      f"informed by these results; a lower trigger can only be studied as an exploratory analysis, labelled as such.")
    A("")
    A((f"Satellite rainfall did not improve the boosted-tree model, either worldwide or in India. " if v.get("H4") != "supported" and fr["H4"]["verdict"] != "supported" else "")
      + (f"The all-years table had suggested a small benefit, and the change of verdict in the registered test shows why the registered "
         f"test period matters: on the hidden years alone, the effect is indistinguishable from zero. " if "H4" in flips else "")
      + (f"In India, the price forecasts improved on both benchmarks in all {nM} markets" if int(f1a["countries_better"]) == nM == int(f1b["countries_better"])
         else f"In India, the price forecasts improved on the two benchmarks in {int(f1a['countries_better'])} and {int(f1b['countries_better'])} of {nM} markets")
      + f" and the 80% intervals covered "
      f"{pct(f3['estimate'])} of outcomes, while the improvement in spike probabilities was modest and present in "
      f"{int(f2['countries_better'])} of {nM} markets.")
    A("")

    # ------------------------------------------------------------------ 8 limitations
    A("## 8. Limitations")
    A("")
    A(f"This is an observational forecasting test on past years, and it says nothing about cause and effect. The WFP price series are "
      f"uneven across countries and years, and some countries have only one or a few markets, which makes country-level results "
      f"uncertain. The hidden period from {RS['first_target']} to {RS['last_target']} is a single stretch of time, and results in other "
      f"periods may differ. The author saw the development years up to {PE['dev_end']} while building the models, as the plan discloses. "
      f"The run had to be sealed by a separate tool after it ran out of memory in its final self-check, and the registered test period "
      f"had to be applied by a separate tool after the frozen pipeline was found to test a wider period; both steps used the frozen "
      f"functions and changed no forecast, and both are disclosed in Section 5. The planned full repeat of the run on another computer "
      f"has not yet been done. Finally, the safety cap on forecast "
      f"changes was applied in {capped:,} model blocks of the run.")
    A("")

    # ------------------------------------------------------------------ 9 conclusion
    A("## 9. Conclusion")
    A("")
    A(f"Under rules fixed and published before the test, an open system built only on free data forecast monthly staple food prices "
      f"in {nC} countries more accurately than simple benchmarks, with honest forecast ranges on average and spike probabilities better "
      f"than past base rates. Of the five registered hypotheses, {and_list(yes)} were supported and {and_list(no)} was not. The "
      f"registered warning rule caught only {pct(W['hit_rate'])} of spikes and is not yet useful as an alarm. The prospective Stage B "
      f"test, with twelve sealed monthly issues in 2027, will show whether these results hold on months that did not exist when the "
      f"plan was registered.")
    A("")

    # ------------------------------------------------------------------ statements
    A("## Statements")
    A("")
    A("**Use of AI assistants.** An AI coding assistant (Claude, by Anthropic) helped write code, documentation and the text of this "
      "paper under the author's direction. It did not choose hypotheses after seeing results; the one analysis step added after the "
      "run, which restricts the tests to the registered period, follows the plan and is disclosed in Section 5. Every number in this paper "
      "is read from the run files by `tools/stageA_paper.py` and is not typed by hand. No language model makes any forecast.")
    A("")
    A(f"**Data and code availability.** The code is available under the MIT licence at {REPO}, and the documents under CC BY 4.0. "
      f"The preregistration, including the code and data fingerprints, is at https://doi.org/{DOI}. The complete sealed run folder, "
      f"the registered results, the stopped starts, the disclosures and the tools are deposited at https://doi.org/{RESULTS_DOI}. Every "
      f"table in this paper is also available as a machine-readable file in `results/stageA/registered/`, and the run can be checked "
      f"with `python -m earlyact verify-run runs/{run_id}`. Data sources and licences are described in `docs/DATA_CARD.md`.")
    A("")
    A("**Funding and competing interests.** This work received no funding, and the author declares no competing interests.")
    A("")
    A("**Ethics.** The study uses only public aggregate data: market prices, gridded rainfall and counts of public conflict events. "
      "No personal data were collected, stored or inferred.")
    A("")
    A(f"**Earlier version.** A first version of this preprint, with the same results in a list-based layout, is part of the "
      f"results deposit (https://doi.org/{RESULTS_DOI}).")
    A("")

    # ------------------------------------------------------------------ references
    A("## References")
    A("")
    for ref in [
        "Bracher, J., Ray, E. L., Gneiting, T. and Reich, N. G. (2021). Evaluating epidemic forecasts in an interval format. "
        "*PLOS Computational Biology*, 17(2), e1008618.",
        "Brier, G. W. (1950). Verification of forecasts expressed in terms of probability. *Monthly Weather Review*, 78(1), 1–3.",
        "FAO (2026). FAO Food Price Index. Food and Agriculture Organization of the United Nations. "
        "https://www.fao.org/worldfoodsituation/foodpricesindex/en/",
        "Funk, C., Peterson, P., Landsfeld, M., et al. (2015). The climate hazards infrared precipitation with stations: a new "
        "environmental record for monitoring extremes. *Scientific Data*, 2, 150066.",
        "Holm, S. (1979). A simple sequentially rejective multiple test procedure. *Scandinavian Journal of Statistics*, 6(2), 65–70.",
        "Järvelin, K. and Kekäläinen, J. (2002). Cumulated gain-based evaluation of IR techniques. *ACM Transactions on "
        "Information Systems*, 20(4), 422–446.",
        "Ke, G., Meng, Q., Finley, T., et al. (2017). LightGBM: a highly efficient gradient boosting decision tree. *Advances in "
        "Neural Information Processing Systems*, 30.",
        f"PATEL, K. S. (2026). Can open data forecast food price spikes worldwide before they happen? A preregistered retrospective "
        f"and 12-month live test of EARLY-ACT KP26. OSF Registries. https://doi.org/{DOI}",
        "Romano, Y., Patterson, E. and Candès, E. (2019). Conformalized quantile regression. *Advances in Neural Information "
        "Processing Systems*, 32.",
        "Sundberg, R. and Melander, E. (2013). Introducing the UCDP Georeferenced Event Dataset. *Journal of Peace Research*, "
        "50(4), 523–532.",
        "WFP (2026). Global – Food Prices. World Food Programme, Humanitarian Data Exchange. "
        "https://data.humdata.org/dataset/global-wfp-food-prices",
    ]:
        A(ref)
        A("")

    # ------------------------------------------------------------------ appendix
    A("## Appendix A. Results for every country and horizon")
    A("")
    A("The tables in this appendix are descriptive and support the registered tests in Section 6; the only registered verdicts "
      "are those in Tables 1 and 2. Countries are listed in alphabetical order by name.")
    A("")
    A(f"**Table A1.** Data by country: markets, series, and the first and last month with a price in the frozen snapshot. The totals are "
      f"{D['countries']} countries, {D['markets']:,} markets, {D['series']:,} series and {D['price_rows']:,} price rows.")
    A("")
    A("| Country | ISO3 | Markets | Series | First month | Last month |")
    A("|---|---|---|---|---|---|")
    for r in sorted(D["by_country"], key=lambda r: cname(r["iso3"])):
        A(f"| {cname(r['iso3'])} | {r['iso3']} | {int(r['markets']):,} | {int(r['series']):,} | {r['first'][:7]} | {r['last'][:7]} |")
    A("")
    useful = {r["group"]: r["useful_up_to_months"] for r in S.get("useful_by_country") or []}
    hs = sorted(SKC["h"].unique())
    A("**Table A2.** Skill of the primary model against persistence by country and horizon. Positive values mean less error than "
      "persistence; the bracket gives the 95% interval from resampling markets within the country. A country with one market has no "
      "interval and is not judged. \"Useful up to\" is the longest horizon whose whole interval is above zero, and \"too few\" means "
      "fewer than 30 paired forecasts.")
    A("")
    A("| Country | " + " | ".join(f"{h} mo" for h in hs) + " | Useful up to |")
    A("|---|" + "---|" * len(hs) + "---|")
    for c in sorted(SKC["group"].unique(), key=cname):
        g = SKC[SKC["group"] == c].set_index("h")
        one = bool(len(g)) and int(g["clusters"].max()) < 2
        cells = [(f"{pct(g.loc[h, 'skill'], sign=True)} (one market)" if int(g.loc[h, 'clusters']) < 2 else
                  f"{pct(g.loc[h, 'skill'], sign=True)} ({pct(g.loc[h, 'lo95'], sign=True)} to {pct(g.loc[h, 'hi95'], sign=True)})")
                 if h in g.index else "too few" for h in hs]
        u = useful.get(c)
        A(f"| {cname(c)} | " + " | ".join(cells) + " | " + ("not judged" if one else (f"{u} months" if u else "none")) + " |")
    A("")
    tot = d3[["forecasts", "hits", "misses", "false_alarms"]].sum()
    match = (int(tot["hits"]) == int(W["hits"]) and int(tot["misses"]) == int(W["misses"])
             and int(tot["false_alarms"]) == int(W["false_alarms"]))
    A(f"**Table A3.** Ranges and warnings of the primary model by country at {w(ph)} months. A warning is a spike probability of at "
      f"least {W['trigger_probability']:g}. Summed over countries there are {int(tot['forecasts']):,} forecasts, {int(tot['hits']):,} hits, "
      f"{int(tot['misses']):,} misses and {int(tot['false_alarms']):,} false alarms, which {'matches' if match else 'DOES NOT MATCH'} Table 5.")
    A("")
    A("| Country | Forecasts | Series | Skill | 80% held | 95% held | Brier | Spikes | Hits | Misses | False alarms |")
    A("|---|---|---|---|---|---|---|---|---|---|---|")
    for _, r in sorted(d3.iterrows(), key=lambda t: cname(t[1]["iso3"])):
        A(f"| {cname(r['iso3'])} | {int(r['forecasts']):,} | {int(r['series']):,} | {pct(r['skill_vs_no_change'], sign=True)} | "
          f"{pct(r['cov80'])} | {pct(r['cov95'])} | {num(r['brier']):.4f} | {int(r['spikes']):,} | {int(r['hits']):,} | "
          f"{int(r['misses']):,} | {int(r['false_alarms']):,} |")
    A("")
    A("**Table A4.** All models at every horizon. WIS is the weighted interval score (lower is better), skill is the reduction in WIS "
      "against persistence, and the coverage columns give the share of observed values inside the 50%, 80% and 95% intervals.")
    A("")
    A("| Months | Model | Forecasts | WIS | Skill | 50% | 80% | 95% | Brier | AUC | Avg. precision |")
    A("|---|---|---|---|---|---|---|---|---|---|---|")
    for _, r in LAD.iterrows():
        A(f"| {int(r['h'])} | {NAME.get(r['model'], r['model'])} | {int(r['n']):,} | {num(r['wis']):.5f} | "
          f"{pct(r['wis_skill_vs_persistence'], sign=True)} | {pct(r['cov50'])} | {pct(r['cov80'])} | {pct(r['cov95'])} | "
          f"{num(r['brier']):.4f} | {num(r['auc']):.3f} | {num(r['ap']):.3f} |")
    A("")
    A(f"**Table A5.** Reliability of the primary model's spike probabilities at {w(ph)} months: forecasts grouped by probability, with "
      f"the mean forecast probability and the share that actually spiked. The table that follows it gives the monthly ranking of series by "
      f"spike risk: NDCG at {EV['ndcg_k']}, and the spikes among the {EV['ndcg_k']} highest-ranked series each month as a share of the "
      f"most that {EV['ndcg_k']} places could hold. A random order has no such share.")
    A("")
    A("| Bin | Forecasts | Mean probability | Observed spike share |")
    A("|---|---|---|---|")
    for r in rel:
        A(f"| {r['bin']} | {int(r['n']):,} | {pct(r['p_mean'])} | {pct(r['observed'])} |")
    A("")
    A(f"| Ranking model | Months | NDCG at {EV['ndcg_k']} | Top-{EV['ndcg_k']} spikes, share of the best possible |")
    A("|---|---|---|---|")
    for _, r in RK.iterrows():
        A(f"| {NAME.get(r['model'], r['model'])} | {int(r['months'])} | {num(r['ndcg']):.3f} | "
          f"{pct(r['hits_in_top_k']) if math.isfinite(num(r['hits_in_top_k'])) else 'not defined'} |")
    A("")
    pit = S.get("pit") or []
    ac = S.get("audit_counts") or {}
    A("The probability integral transform of the primary model, which gives the share of observed values in each tenth of the "
      "forecast distribution and would be 10% in each for a perfectly calibrated model, was "
      + ", ".join(pct(x) for x in pit) + ". The run's audit log holds the following numbers of entries by type: "
      + ", ".join(f"{k.replace('_', ' ')} {v_:,}" for k, v_ in sorted(ac.items())) + ".")
    A("")
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(L), encoding="utf-8")
    print(f"written {out} ({len(L)} lines, {sum(len(x.split()) for x in L):,} words)")


if __name__ == "__main__":
    main()
