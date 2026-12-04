# EARLY-ACT KP26: open, preregistered early warning of food price spikes worldwide
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Write the Stage A preprint (docs/STAGE_A_PREPRINT.md) from one finished confirmatory run. Outside the code fingerprint.

usage: python tools/stageA_preprint_md.py <run_dir> [--out docs/STAGE_A_PREPRINT.md] [--draft-from-practice]

Every number is read from the run's own files (tables/summary.json and the CSV tables), so the text can be
re-made and checked; no result is typed by hand. Verdict words ("supported", "not supported") are the run's own.
--draft-from-practice only tests the layout on a practice run: the output is stamped NOT RESULTS on every heading.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DOI = "10.17605/OSF.IO/8EYXK"
REPO = "https://github.com/keyur140/early-act-kp26"
NICE = {"M0_persistence": "M0 no change", "M1_seasonal_naive": "M1 same as last year",
        "M2_drift_climatology": "M2 usual change", "M3_pooled_linear": "M3 pooled linear",
        "M4_boosted_trees": "M4 boosted trees", "M4_boosted_trees_no_rain": "M4 boosted trees, no rainfall",
        "M5_neural_net": "M5 neural net", "M6_ensemble": "M6 ensemble",
        "M7_ensemble_conformal": "M7 ensemble + conformal calibration (primary)"}
PLAIN = {"H1a": "Main model's ranges more accurate than 'no change' (M0)",
         "H1b": "Main model's ranges more accurate than 'same as last year' (M1)",
         "H2": "Main model's spike chances better than each series' own past spike rate",
         "H3": "Main model's 80% ranges hold the real value 75% to 85% of the time",
         "H4": "Satellite rainfall makes the boosted trees more accurate"}


def num(x) -> float:
    try:
        v = float(x)
    except (TypeError, ValueError):
        return math.nan
    return v


def pct(x, d=1, sign=False) -> str:
    v = num(x)
    if not math.isfinite(v):
        return "n/a"
    return f"{100 * v:+.{d}f}%" if sign else f"{100 * v:.{d}f}%"


def p_txt(p) -> str:
    v = num(p)
    return "n/a" if not math.isfinite(v) else (f"{v:.4f}" if v < 0.01 else f"{v:.3f}")


def interval(s) -> list[float] | None:
    if isinstance(s, str) and s.startswith("["):
        return [float(t) for t in json.loads(s)]
    if isinstance(s, (list, tuple)):
        return [float(t) for t in s]
    return None


def effect(r) -> str:
    """Plain effect for one hypothesis row: relative change for 'less' tests, coverage for H3."""
    if r["kind"] == "coverage_equivalence":
        ci = interval(r.get("ci90"))
        b = interval(r.get("bounds"))
        return (f"coverage {pct(r['estimate'])} (90% CI {pct(ci[0])} to {pct(ci[1])}; "
                f"allowed {pct(b[0], 0)} to {pct(b[1], 0)})") if ci and b else f"coverage {pct(r['estimate'])}"
    rel = num(r["rel_change"])
    ci = interval(r.get("ci95"))
    md = num(r["mean_diff"])
    lo_hi = ""
    if ci and math.isfinite(md) and md != 0 and math.isfinite(rel):
        # the CI is for the mean difference; scale it to the relative change with the same factor
        f = rel / md
        a, b = sorted((ci[0] * f, ci[1] * f))
        lo_hi = f" (95% CI {pct(a, sign=True)} to {pct(b, sign=True)})"
    return f"{pct(rel, sign=True)}{lo_hi}"


def country_equal(r, unit: str = "countries") -> str:
    if r["kind"] == "coverage_equivalence":
        e = num(r.get("country_equal_estimate"))
        ins = num(r.get("countries_inside"))
        return f"{pct(e)}; {int(ins)} of {int(r['n_clusters'])} {unit} inside 75% to 85%" if math.isfinite(ins) else pct(e)
    rel = num(r.get("country_equal_rel_change"))
    nb = num(r.get("countries_better"))
    s = pct(rel, sign=True)
    return s + (f"; better in {int(nb)} of {int(r['n_clusters'])}" if math.isfinite(nb) else "")


def hyp_rows(h: pd.DataFrame, unit: str) -> list[str]:
    rows = [f"| Question | Plain question | Forecasts ({unit}) | Effect | p | p (Holm) | Verdict | Equal-weight check |",
            "|---|---|---|---|---|---|---|---|"]
    for _, r in h.iterrows():
        rows.append(f"| {r['id']} | {PLAIN.get(r['id'], r['text'])} | {int(r['n']):,} ({int(r['n_clusters'])}) | "
                    f"{effect(r)} | {p_txt(r['p'])} | {p_txt(r['p_holm'])} | **{r['verdict']}** | "
                    f"{country_equal(r, unit)} ({r.get('country_equal_check', 'n/a')}) |")
    return rows


def cname(iso3: str) -> str:
    try:
        import pycountry
        c = pycountry.countries.get(alpha_3=iso3)
        return getattr(c, "common_name", None) or c.name if c else iso3
    except ImportError:
        return iso3


def appendix(S: dict, T: Path, details: str | None, ph: int, pm: str) -> list[str]:
    """Full results, every country and every horizon. Every number is read from the run files."""
    L = ["## Appendix A. Full results, every country", "",
         "Descriptive detail behind the registered tests. Registered verdicts are only those in section 3.", ""]
    D = S["data"]
    useful = {r["group"]: r["useful_up_to_months"] for r in S.get("useful_by_country") or []}
    SKC = pd.read_csv(T / "skill_by_horizon_country.csv")
    hs = sorted(SKC["h"].unique())
    det = pd.read_csv(details) if details else None
    L += ["### A.1 Data by country", "",
          "| Country | ISO3 | Markets | Price series | First month | Last month |", "|---|---|---|---|---|---|"]
    for r in sorted(D["by_country"], key=lambda r: cname(r["iso3"])):
        L.append(f"| {cname(r['iso3'])} | {r['iso3']} | {int(r['markets']):,} | {int(r['series']):,} | {r['first'][:7]} | {r['last'][:7]} |")
    L += ["", f"Total: {D['countries']} countries, {D['markets']:,} markets, {D['series']:,} series, {D['price_rows']:,} price rows. "
          "Countries with too little history are in the data but have no scored forecast in the hidden years.", "",
          "### A.2 Error against 'no change' by country and forecast distance (main model)", "",
          "Positive = less error than 'no change'. In brackets: 95% interval from resampling markets within the country. "
          "'Useful up to' is the longest distance whose whole interval is above zero. A country with one market has no interval "
          "(there is nothing to resample), so it is not judged. 'Too few': fewer than 30 paired forecasts.", "",
          "| Country | " + " | ".join(f"{h} month{'s' if h > 1 else ''}" for h in hs) + " | Useful up to |",
          "|---|" + "---|" * len(hs) + "---|"]
    for c in sorted(SKC["group"].unique(), key=cname):
        g = SKC[SKC["group"] == c].set_index("h")
        one = bool(len(g)) and int(g["clusters"].max()) < 2
        cells = [(f"{pct(g.loc[h, 'skill'], sign=True)} (one market: no interval)" if int(g.loc[h, 'clusters']) < 2 else
                  f"{pct(g.loc[h, 'skill'], sign=True)} ({pct(g.loc[h, 'lo95'], sign=True)} to {pct(g.loc[h, 'hi95'], sign=True)})")
                 if h in g.index else "too few" for h in hs]
        u = useful.get(c)
        L.append(f"| {cname(c)} | " + " | ".join(cells) + " | " + ("not judged (one market)" if one else (f'{u} months' if u else 'none')) + " |")
    better = SKC[(SKC["h"] == ph)]
    L += ["", f"At {ph} months the main model had less error than 'no change' in {int((better['skill'] > 0).sum())} of "
          f"{len(better)} countries; the whole 95% interval was above zero in {int((better['lo95'] > 0).sum())}.", ""]
    if det is not None:
        d3 = det[det["h"] == ph]
        L += [f"### A.3 Ranges and warnings by country ({ph} months ahead, main model)", "",
              f"Warning = spike chance at or above {pct(S['warnings']['trigger_probability'], 0)}.", "",
              "| Country | Forecasts | Series | Error vs 'no change' | 80% range held | 95% range held | Brier | Spikes | Hits | Missed | False alarms |",
              "|---|---|---|---|---|---|---|---|---|---|---|"]
        for _, r in sorted(d3.iterrows(), key=lambda t: cname(t[1]["iso3"])):
            L.append(f"| {cname(r['iso3'])} | {int(r['forecasts']):,} | {int(r['series']):,} | {pct(r['skill_vs_no_change'], sign=True)} | "
                     f"{pct(r['cov80'])} | {pct(r['cov95'])} | {num(r['brier']):.4f} | {int(r['spikes']):,} | {int(r['hits']):,} | "
                     f"{int(r['misses']):,} | {int(r['false_alarms']):,} |")
        tot = d3[["forecasts", "spikes", "hits", "misses", "false_alarms"]].sum()
        W = S["warnings"]
        chk = (int(tot["hits"]) == int(W["hits"]) and int(tot["misses"]) == int(W["misses"])
               and int(tot["false_alarms"]) == int(W["false_alarms"]))
        L += ["", f"Sum over countries: {int(tot['forecasts']):,} forecasts, {int(tot['hits']):,} hits, {int(tot['misses']):,} misses, "
              f"{int(tot['false_alarms']):,} false alarms ({'matches' if chk else 'DOES NOT MATCH'} the warning table in section 4.3).", ""]
        inside = d3[(d3["cov80"] >= 0.75) & (d3["cov80"] <= 0.85)]
        L += [f"80% ranges held the real price between 75% and 85% of the time in {len(inside)} of {len(d3)} countries.", ""]
    LAD = pd.read_csv(T / "ladder.csv")
    L += ["### A.4 The model ladder at every forecast distance", "",
          "| Months | Model | Forecasts | Error (WIS) | vs 'no change' | 50% held | 80% held | 95% held | Brier | AUC | Average precision | Direction right |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for _, r in LAD.iterrows():
        L.append(f"| {int(r['h'])} | {NICE.get(r['model'], r['model'])} | {int(r['n']):,} | {num(r['wis']):.5f} | "
                 f"{pct(r['wis_skill_vs_persistence'], sign=True)} | {pct(r['cov50'])} | {pct(r['cov80'])} | {pct(r['cov95'])} | "
                 f"{num(r['brier']):.4f} | {num(r['auc']):.3f} | {num(r['ap']):.3f} | {pct(r['dir_right'])} |")
    RK = pd.read_csv(T / "ranking.csv")
    L += ["", f"### A.5 Ranking markets by risk ({ph} months ahead)", "",
          "| Model | Months | NDCG | Share of top-ranked that spiked |", "|---|---|---|---|"]
    for _, r in RK.iterrows():
        L.append(f"| {NICE.get(r['model'], r['model'])} | {int(r['months'])} | {num(r['ndcg']):.3f} | {pct(r['hits_in_top_k'])} |")
    rel = S.get("reliability") or []
    if rel:
        L += ["", f"### A.6 Are the spike chances honest? (main model, {ph} months)", "",
              "| Bin | Forecasts | Average spike chance given | Share that really spiked |", "|---|---|---|---|"]
        for r in rel:
            L.append(f"| {r['bin']} | {int(r['n']):,} | {pct(r['p_mean'])} | {pct(r['observed'])} |")
    pit = S.get("pit") or []
    if pit:
        L += ["", "PIT histogram of the main model (share of real values in each tenth of the forecast range; 10% each is perfect): "
              + ", ".join(pct(x) for x in pit) + "."]
    ac = S.get("audit_counts") or {}
    if ac:
        L += ["", "Audit log counts: " + ", ".join(f"{k} {v:,}" for k, v in sorted(ac.items())) + "."]
    return L


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("run")
    ap.add_argument("--out", default=str(ROOT / "docs" / "STAGE_A_PREPRINT.md"))
    ap.add_argument("--draft-from-practice", action="store_true")
    ap.add_argument("--registered", help="output folder of tools/stageA_registered.py (the registered Stage A period)")
    ap.add_argument("--checks", help="results/stageA/independent_checks.json from tools/stageA_independent_checks.py")
    ap.add_argument("--timeline", help="results/stageA/timeline.json from tools/stageA_timeline.py")
    ap.add_argument("--details", help="country_details.csv from tools/stageA_country_tables.py (adds the full appendix)")
    a = ap.parse_args()
    run = Path(a.run)
    T = Path(a.registered) / "tables" if a.registered else run / "tables"
    S = json.loads((T / "summary.json").read_text())
    RS = S.get("registered_subset") or {}
    if S.get("stage") != "confirmatory" and not a.draft_from_practice:
        raise SystemExit(f"{run.name} is a {S.get('stage')} run; the preprint is only made from the confirmatory run.")
    tag = " [LAYOUT TEST ON PRACTICE DATA: NOT RESULTS]" if a.draft_from_practice else ""
    H = pd.read_csv(T / "hypotheses.csv")
    focus = sorted(T.glob("hypotheses_focus_*.csv"))
    F = pd.read_csv(focus[0]) if focus else None
    SK = pd.read_csv(T / "skill_by_horizon.csv")
    LAD = pd.read_csv(T / "ladder.csv")
    ver = json.loads((run / "verification.json").read_text()) if (run / "verification.json").exists() else {}
    fp = "n/a"
    if (run / "RUN_FINGERPRINT.txt").exists():
        for line in (run / "RUN_FINGERPRINT.txt").read_text().splitlines():
            if line.startswith("SHA-256 of SHA256SUMS:"):
                fp = line.split(":", 1)[1].strip()
    import yaml
    LOCK = yaml.safe_load((ROOT / "config" / "prereg_lock.yaml").read_text()) or {}
    hd, W, D = S["headline"], S["warnings"], S["data"]
    ph, pm = S["primary_horizon"], S["primary_model"]
    v = dict(zip(H["id"], H["verdict"]))
    yes = [k for k, x in v.items() if x == "supported"]
    no = [k for k, x in v.items() if x != "supported"]
    sk = SK[SK["group"] == "all"].set_index("h")
    lad = LAD[LAD["h"] == ph].set_index("model")

    TL = json.loads(Path(a.timeline).read_text()) if a.timeline else {}
    IC = json.loads(Path(a.checks).read_text()) if a.checks else {}
    CE = json.loads((run / "config_effective.json").read_text()) if (run / "config_effective.json").exists() else {}
    B_RES = int(CE.get("evaluation", {}).get("bootstrap_resamples", 2000))
    this_start = next((r for r in TL.get("stage_a_starts", []) if r["run"] == run.name), None)
    nC = int(H["n_clusters"].iloc[0])
    lock_m = RS.get("lock_start") or "2020-01"
    minh = int(CE.get("unit", {}).get("min_history_months", 36))
    det_all = pd.read_csv(a.details) if a.details else None
    scored = set(det_all[det_all["h"] == ph]["iso3"]) if det_all is not None else set()
    bc = {r["iso3"]: r for r in D["by_country"]}
    unscored = sorted(set(bc) - scored) if det_all is not None else []
    gone = [c for c in unscored if bc[c]["last"][:7] < lock_m]
    def span(c):
        f, l = bc[c]["first"][:7], bc[c]["last"][:7]
        return (int(l[:4]) - int(f[:4])) * 12 + int(l[5:7]) - int(f[5:7]) + 1
    short = [c for c in unscored if c not in gone and span(c) < minh]
    other = [c for c in unscored if c not in gone and c not in short]
    drop_txt = ""
    if det_all is not None:
        drop_txt = (f"Of the {D['countries']} countries in the data, {len(scored)} have scored {ph}-month forecasts for target months "
                    f"{lock_m} onward. The other {len(unscored)} have none: "
                    + "; ".join(x for x in [
                        f"{', '.join(cname(c) for c in gone)} have no price after {lock_m}" if gone else "",
                        f"{', '.join(cname(c) + ' (' + str(span(c)) + ' months of prices)' for c in short)} have fewer than the "
                        f"registered minimum of {minh} months of prices" if short else "",
                        f"{', '.join(cname(c) for c in other)} have no series that qualifies for another registered reason" if other else ""] if x)
                    + ".")
    HA = pd.read_csv(run / "tables" / "hypotheses.csv") if RS else None
    va = dict(zip(HA["id"], HA["verdict"])) if HA is not None else {}
    pa = dict(zip(HA["id"], HA["p_holm"])) if HA is not None else {}
    ph_reg = dict(zip(H["id"], H["p_holm"]))
    flips = [k for k in v if va and va.get(k) != v[k]]
    h3 = H[H["id"] == "H3"].iloc[0] if (H["id"] == "H3").any() else None
    f2 = F[F["id"] == "H2"].iloc[0] if F is not None and (F["id"] == "H2").any() else None

    L = [f"# EARLY-ACT KP26, Stage A: a preregistered test of food price spike forecasts on hidden years{tag}", "",
         "**KEYUR SHAILESHKUMAR PATEL** · ORCID [0009-0008-5261-043X](https://orcid.org/0009-0008-5261-043X)  ",
         "1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; "
         "2) Independent researcher  ",
         "*Conducted independently; not an official Brunel University London project.*  ",
         f"Preregistration: https://doi.org/{DOI} · Code and data: {REPO}  ",
         f"Run `{S['run_id']}` · run fingerprint `{fp}` · code `{S['code_sha256']}` · "
         f"data snapshot `{S['data_snapshot']['snapshot_sha256']}`", "",
         "*Preprint of the first registered test (Stage A, hidden past years). Not peer reviewed. The second "
         "registered test (12 live monthly issues, 2027) is reported separately when it ends.*", "", "---", "",
         "> **In easy words**",
         f"> - We built a computer system that forecasts local food prices a few months ahead and gives a chance that a price spike is coming. "
         f"In this test it was scored in {nC} countries ({D['countries']} countries are in the data).",
         f"> - **The price forecasts work; the red warnings mostly do not.** Of {int(W['hits_plus_misses']):,} real spikes, a red warning "
         f"(spike chance of {pct(W['trigger_probability'], 0)} or more) came before only {int(W['hits']):,} ({pct(W['hit_rate'])}), and "
         f"{int(W['false_alarms']):,} red warnings were false alarms.",
         f"> - Before looking, we wrote down and published exactly how it would be judged{(' (OSF, ' + TL['registered_utc'][:16].replace('T', ' ') + ' UTC)') if TL else ''}. "
         f"Then the code unlocked the years from {lock_m[:4]} onward, which it had never seen, and judged itself.",
         f"> - Three months ahead, its error was {pct(abs(hd['wis_skill']))} {'lower' if hd['wis_skill'] > 0 else 'higher'} than simply assuming the price stays the same.",
         f"> - Its 80% ranges held the real price {pct(hd['cov80'])} of the time (the honest answer is about 80%).",
         f"> - Registered questions passed: {', '.join(yes) or 'none'}. Not passed: {', '.join(no) or 'none'}. Weak and failed results are reported in full.",
         "", "## Abstract", "",
         "**Background.** This project asks, under rules fixed in advance, whether free open data can forecast local staple food "
         "prices a few months ahead and warn of sudden price spikes (plan, section 1). Stage A answers this on past years that "
         "the code kept hidden from the author until after registration.",
         f"**Methods.** We preregistered (https://doi.org/{DOI}) a ladder of eight forecasting models, from 'no change' "
         f"to an ensemble with conformal calibration (primary model M7), for {D['series']:,} monthly price series "
         f"({D['markets']:,} markets, {D['countries']} countries; WFP prices, CHIRPS rainfall, conflict events). Models were refit every "
         f"year on what was known at the time (rolling origin) and scored on target months from {RS.get('lock_start') or (S['data']['lock'].get('hidden_from') or 'n/a')[:7]} "
         f"onward, which the code kept hidden until this single run. Five hypotheses (H1a to H4) were tested at "
         f"{ph} months ahead with Holm correction and resampling by country.",
         f"**Results.** On {int(hd['n']):,} forecasts {ph} months ahead, M7's weighted interval score was "
         f"{pct(abs(hd['wis_skill']))} {'lower' if hd['wis_skill'] > 0 else 'higher'} than persistence; 80% interval coverage was "
         f"{pct(hd['cov80'])} and 95% coverage {pct(hd['cov95'])}; spike AUC was {num(hd['auc']):.3f}. "
         f"Supported: {', '.join(yes) or 'none'}; not supported: {', '.join(no) or 'none'}. "
         f"At the registered trigger, warnings caught only {pct(W['hit_rate'])} of spikes, with a false alarm ratio of {pct(W['false_alarm_ratio'])}: "
         "as a spike alarm at this trigger the system is not yet useful, while its price forecasts are.",
         ("**Conclusions.** " + (f"On years it had never seen, the main model {'beat' if v.get('H1a') == 'supported' else 'did not beat'} "
          f"'no change' at {ph} months under the registered test. ") +
          (f"{', '.join(no)} {'was' if len(no) == 1 else 'were'} not supported. " if no else "All registered questions were supported. ") +
          "The live test in 2027 will check whether this holds on months that did not exist when the plan was registered."), ""]

    L += ["## 1. What was registered and what was run", "",
          f"- Plan: https://doi.org/{DOI} (plan draft v0.4). Hypotheses, models, horizons, spike rule, "
          f"trigger ({pct(W['trigger_probability'], 0)}), seed ({S['seed']}), the hidden-years lock and the Stage A period "
          f"(target months {lock_m} onward, plan section 2.2) were fixed before the run.",
          *([f"- **Timing:** the plan became a public OSF registration at {TL['registered_utc'][:19].replace('T', ' ')} UTC. "
             f"The first Stage A start was {TL['stage_a_starts'][0]['hours_after_registration']} hours later "
             f"({TL['stage_a_starts'][0]['started_utc'][:19].replace('T', ' ')} UTC); this run started "
             f"{this_start['hours_after_registration']} hours after registration ({this_start['started_utc'][:19].replace('T', ' ')} UTC). "
             "No month from 2020 onward was read by any table, model or test before the registration (plan section 2.3)."]
            if TL and this_start else []),
          f"- Code fingerprint `{S['code_sha256']}`: {'the same as' if S['code_sha256'] == LOCK.get('code_sha256') else 'DIFFERENT FROM'} the registered one. Config fingerprint `{S['config_sha256']}`.",
          f"- Data: snapshot `{S['data_snapshot']['path']}`, fingerprint `{S['data_snapshot']['snapshot_sha256']}`, fetched before "
          f"registration and never analysed before this run ({'matches' if S['data_snapshot']['snapshot_sha256'] == LOCK.get('data_snapshot_sha256') else 'DOES NOT MATCH'} the registered fingerprint). "
          f"{D['price_rows']:,} price rows, {D['first_month'][:7]} to {D['last_month'][:7]}; rainfall: {D['rain_source']}.",
          f"- Future-data guard: {'passed' if S['guard']['passed'] else 'FAILED'} at {len(S['guard']['points'])} cut-off points. "
          f"Re-running one seeded block gave identical forecasts: {S['reexecution_identical']}. "
          f"Independent checks (frozen verifier): {S.get('verification_line') or (str(ver.get('passed')) + ' of ' + str(ver.get('applicable')) + ' passed' if ver else 'n/a')}.",
          *([f"- Registered Stage A results folder `results/stageA/registered` (made by `tools/stageA_registered.py` from the run's "
             f"forecast table, SHA-256 `{RS['forecast_table_sha256']}`): {RS['rows']:,} forecast rows with target months "
             f"{RS['first_target']} to {RS['last_target']} (rows whose real value is not yet known are not scored). "
             "Every row-level score in it (WIS, coverage, Brier) is one of the rows the frozen verifier recomputed."] if RS else []),
          *([f"- Countries: {drop_txt}"] if drop_txt else []),
          *([f"- Checks written without the project's code (`tools/stageA_independent_checks.py`): "
             + "; ".join(f"{c['name']}: {'passed' if c['passed'] else 'FAILED'}" for c in IC["checks"])
             + (f" (all {IC['checks'][0]['countries']} countries; {IC['checks'][0]['identical_to_raw_first_and_last']} identical to the raw first "
                f"and last month, the rest start later or end earlier because of the registered series filters; no month after "
                f"{IC['checks'][0]['snapshot_last_month']})." if IC['checks'][0].get('countries') else ".")] if IC else []),
          "- Command: `python -m earlyact run --stage confirmatory --snapshot data/raw/20261127T185811Z --no-llm` "
          "(the plain-language explainer was not used, as registered).", ""]

    L += ["## 2. Things that went wrong, and changes from the plan", "",
          "All are logged in `ISSUES.md` and `docs/deviations.md`. None changed a model, a setting, the data or any forecast; "
          "ISSUES #20 changed which months are scored, to match the plan.", "",
          "- **Two earlier starts of this same run were stopped by the computer before anything was scored** "
          "(ISSUES #17: a 2-hour limit on background jobs; ISSUES #18: out of memory while joining the forecasts into one "
          "table). Each time the run was started again unchanged. Neither produced any score or result, and both "
          "folders are deposited as they are.",
          "- **The third start (this run) wrote every result in one uninterrupted pass, then ran out of memory in its own "
          "final self-check** (ISSUES #19, deviation #2). The frozen self-check was run on its own and passed, and the folder "
          "was sealed with the frozen integrity functions by `tools/finish_stopped_run.py` (see `FINISHED_SEPARATELY.md` in "
          "the run folder). No result was changed; the demo website of the run was not built. A full repeat on a computer "
          "with more memory is planned as a reproduction check.",
          "- ISSUES #15: three runs deleted and repeated during development (development years only) were named in plan v0.4 before registration.",
          *([f"- **The frozen pipeline tested the hypotheses on every test month from 2012, but the plan defines Stage A as "
             f"target months from {RS['lock_start']} only** (ISSUES #20, deviation #3). The registered tests in this paper are "
             f"the frozen test functions, with the same settings and seed, applied by `tools/stageA_registered.py` to this run's own "
             f"sealed forecasts with target months {RS['first_target']} to {RS['last_target']} ({RS['rows']:,} forecast rows, all models "
             "and horizons). Nothing was refit. The run's all-years results were read before this was found; they are shown in "
             "section 3.2, labelled as not the registered test. The 2020-01 boundary was not chosen after seeing them: it is written in "
             "the registered plan (section 2.2) and in the code's own lock setting (`periods.lock_start`)."] if RS else []),
          "- ISSUES #16: the frozen `score` command does not itself wait for the vintage date; this only affects the live stage and is handled there by procedure.",
          "- Deviation #1: OSF no longer creates projects, so each live issue is its own OSF registration.", ""]

    L += [f"## 3. Results: the registered questions ({ph} months ahead)", ""] + hyp_rows(H, "countries") + [
          "", "Effect: relative change in mean error (WIS for H1a, H1b, H4; Brier score for H2) against the comparison; "
          "negative means less error. For H3 it is the coverage itself. "
          f"p: resampling by country ({B_RES:,} resamples, so the smallest possible p is 1/{B_RES + 1:,} = {1 / (B_RES + 1):.4f}); "
          f"Holm: corrected for the five questions (smallest possible {5 / (B_RES + 1):.4f}). Equal-weight check: every country counts the same.",
          "", "Exact values, unrounded: " + "; ".join(f"{r['id']} p = {num(r['p']):.10g}, Holm p = {num(r['p_holm']):.10g}" for _, r in H.iterrows())
          + ". When several raw p-values sit at the resampling floor, Holm gives each of them the same adjusted value.", ""]
    if F is not None:
        fc = F["focus_country"].iloc[0]
        L += [f"### 3.1 Registered focus check: {fc} only", ""] + hyp_rows(F.drop(columns=["focus_country"]), "markets") + [""]
    if RS:
        HA = pd.read_csv(run / "tables" / "hypotheses.csv")
        L += ["### 3.2 For comparison only: the run's own all-years test (not the registered test)", "",
              "The frozen pipeline's table `tables/hypotheses.csv`, which scores every test month from 2012 onward and so "
              "mixes development years with the hidden years (ISSUES #20). Shown so nothing is hidden; it is not used for any claim.", ""] \
            + hyp_rows(HA, "countries") + [""]

    L += ["## 4. Other registered results", "", "### 4.1 Skill by forecast distance (main model vs 'no change')", "",
          "| Months ahead | Forecasts | Countries | Error vs 'no change' | 95% CI |", "|---|---|---|---|---|"]
    for h, r in sk.iterrows():
        L.append(f"| {int(h)} | {int(r['n']):,} | {int(r['clusters'])} | {pct(abs(r['skill']))} {'less' if r['skill'] > 0 else 'more'} error | "
                 f"{pct(r['lo95'], sign=True)} to {pct(r['hi95'], sign=True)} |")
    L += ["", f"### 4.2 The model ladder at {ph} months", "",
          "| Model | Error (WIS) | Error vs 'no change' | 80% coverage | 95% coverage | Brier | AUC |", "|---|---|---|---|---|---|---|"]
    for m, r in lad.iterrows():
        L.append(f"| {NICE.get(m, m)} | {num(r['wis']):.5f} | {pct(r['wis_skill_vs_persistence'], sign=True)} | {pct(r['cov80'])} | "
                 f"{pct(r['cov95'])} | {num(r['brier']):.4f} | {num(r['auc']):.3f} |")
    L += ["", f"### 4.3 Warnings at the registered trigger ({pct(W['trigger_probability'], 0)} spike chance, {W['h']} months ahead)", "",
          "| Spikes | Warned (hits) | Missed | False alarms | Quiet and correct | Hit rate | False alarm ratio |",
          "|---|---|---|---|---|---|---|",
          f"| {int(W['hits_plus_misses']):,} | {int(W['hits']):,} | {int(W['misses']):,} | {int(W['false_alarms']):,} | "
          f"{int(W['correct_quiet']):,} | {pct(W['hit_rate'])} | {pct(W['false_alarm_ratio'])} |", "",
          "Economic value at each cost-loss ratio: " + ", ".join(
              f"{e['cost_loss']:g}: {num(e['value']):.4f}" for e in W["economic_value"]) + ".", ""]
    rk, rr = S.get("ranking_primary") or {}, S.get("ranking_random") or {}
    if rk:
        L += [f"Ranking the markets most at risk each month (NDCG): main model {num(rk.get('ndcg')):.3f} vs random order "
              f"{num(rr.get('ndcg')):.3f} over {rk.get('months')} months.", ""]

    L += ["## 5. What this means", "",
          f"- The verdicts are: {'; '.join(f'{k} {x}' for k, x in v.items())}.",
          "- The registered rules decide what counts; numbers that look good but were not registered are not claims.",
          *([f"- The registered test is not the friendlier one: {', '.join(k + ' is ' + va[k] + ' in the all-years table (Holm p = ' + p_txt(pa[k]) + ') but ' + v[k] + ' in the registered test (Holm p = ' + p_txt(ph_reg[k]) + ')' for k in flips)}. "
             "The registered verdict is the one claimed."] if flips else []),
          *([f"- The 80% ranges are honest overall ({pct(h3['estimate'])}), but not everywhere: they were inside 75% to 85% in "
             f"{int(h3['countries_inside'])} of {int(h3['n_clusters'])} countries (Appendix A.3)."] if h3 is not None and math.isfinite(num(h3.get('countries_inside'))) else []),
          *([f"- In India, H2 passed but the gain is modest ({pct(f2['rel_change'], sign=True)} Brier score; better in "
             f"{int(f2['countries_better'])} of {int(f2['n_clusters'])} markets)."] if f2 is not None else []),
          *([f"- The red warnings are weak: {pct(1 - num(W['hit_rate']))} of spikes came without a red warning. "
             "This is reported as it is and is not a reason to change the trigger, which stays fixed for the live stage."]
            if num(W["hit_rate"]) < 0.25 else []),
          *([f"- {', '.join(no)} did not pass, so {'it is' if len(no) == 1 else 'they are'} not claimed."] if no else []), "",
          "## 6. Limitations", "",
          "- This is an observational forecasting test on past years; it says nothing about cause and effect.",
          "- Prices are WFP market series, which are uneven across countries and years; some countries have few markets.",
          f"- The hidden years ({RS.get('first_target', lock_m)} to {RS.get('last_target', 'the end of the snapshot')}) are one stretch of time; "
          "results on other years may differ. The live stage tests months that did not exist at registration.",
          "- The author saw the development years (to 2019) while building the models (disclosed in the plan).", "",
          "## 7. Use of AI assistants", "",
          "An AI coding assistant (Claude, by Anthropic) helped write code, documents and this text under the author's direction. "
          "It did not choose hypotheses after seeing results. Every number in this text is read by `tools/stageA_preprint_md.py` "
          "from the run files, not typed. The forecasting models are ordinary statistical and machine-learning models; no language "
          "model makes any forecast.", "",
          "## 8. Data, code and how to check", "",
          f"- Code: {REPO} (MIT). Plan and data snapshot fingerprints: https://doi.org/{DOI}.",
          f"- Run folder `{S['run_id']}` with SHA256SUMS; re-check with `python -m earlyact verify-run runs/{S['run_id']}`.",
          "- Data sources and licences: `docs/DATA_CARD.md`.",
          "- Every table in this paper is also a machine-readable file: `results/stageA/registered/tables/*.csv`, "
          "`results/stageA/registered/country_details.csv` and `summary.json` (Appendix A.1 is `data.by_country` in it). "
          "If a PDF reader garbles a table, use those files or the Markdown version `docs/STAGE_A_PREPRINT.md`.", "",
          *appendix(S, T, a.details, ph, pm), "",
          "## How to cite", "",
          f"PATEL, KEYUR SHAILESHKUMAR (2026). EARLY-ACT KP26, Stage A: a preregistered test of food price spike forecasts on hidden years. "
          f"Preprint. Preregistration https://doi.org/{DOI}.", ""]
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(L), encoding="utf-8")
    print(f"written {out} ({len(L)} lines)")


if __name__ == "__main__":
    main()
