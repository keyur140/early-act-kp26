# EARLY-ACT KP26: open, preregistered early warning of food price spikes worldwide
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: MIT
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
    return "n/a" if not math.isfinite(v) else ("< 0.001" if v < 0.001 else f"{v:.3f}")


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


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("run")
    ap.add_argument("--out", default=str(ROOT / "docs" / "STAGE_A_PREPRINT.md"))
    ap.add_argument("--draft-from-practice", action="store_true")
    a = ap.parse_args()
    run = Path(a.run)
    T = run / "tables"
    S = json.loads((T / "summary.json").read_text())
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
         f"> - We built a computer system that forecasts local food prices in {D['countries']} countries and warns when a price spike is coming.",
         "> - Before looking, we wrote down and published exactly how it would be judged. Then the code unlocked the years from 2020 onward, which it had never seen, and judged itself.",
         f"> - Three months ahead, its error was {pct(abs(hd['wis_skill']))} {'lower' if hd['wis_skill'] > 0 else 'higher'} than simply assuming the price stays the same.",
         f"> - Its 80% ranges held the real price {pct(hd['cov80'])} of the time (the honest answer is about 80%).",
         f"> - Of {int(W['hits_plus_misses']):,} real spikes, a red warning (spike chance of {pct(W['trigger_probability'], 0)} or more) came before {int(W['hits']):,} "
         f"({pct(W['hit_rate'])}). {int(W['false_alarms']):,} red warnings were false alarms.",
         f"> - Registered questions passed: {', '.join(yes) or 'none'}. Not passed: {', '.join(no) or 'none'}. Weak and failed results are reported in full.",
         "", "## Abstract", "",
         f"**Background.** Local food price spikes can push households into hunger long before a crisis is declared. "
         f"Forecasts that are tested honestly, on years the builders could not see, are rare.",
         f"**Methods.** We preregistered (https://doi.org/{DOI}) a ladder of eight forecasting models, from 'no change' "
         f"to an ensemble with conformal calibration (primary model M7), for {D['series']:,} monthly price series "
         f"({D['markets']:,} markets, {D['countries']} countries; WFP prices, CHIRPS rainfall, conflict events). Models were refit every "
         f"year on what was known at the time (rolling origin) and scored on target months from {S['data']['lock']['hidden_from'][:7]} "
         f"onward, which the code kept hidden until this single run. Five hypotheses (H1a to H4) were tested at "
         f"{ph} months ahead with Holm correction and resampling by country.",
         f"**Results.** On {int(hd['n']):,} forecasts {ph} months ahead, M7's weighted interval score was "
         f"{pct(abs(hd['wis_skill']))} {'lower' if hd['wis_skill'] > 0 else 'higher'} than persistence; 80% interval coverage was "
         f"{pct(hd['cov80'])} and 95% coverage {pct(hd['cov95'])}; spike AUC was {num(hd['auc']):.3f}. "
         f"Supported: {', '.join(yes) or 'none'}; not supported: {', '.join(no) or 'none'}. "
         f"At the registered trigger, warnings caught {pct(W['hit_rate'])} of spikes with a false alarm ratio of {pct(W['false_alarm_ratio'])}.",
         ("**Conclusions.** " + (f"On years it had never seen, the main model {'beat' if v.get('H1a') == 'supported' else 'did not beat'} "
          f"'no change' at {ph} months under the registered test. ") +
          (f"{', '.join(no)} {'was' if len(no) == 1 else 'were'} not supported. " if no else "All registered questions were supported. ") +
          "The live test in 2027 will check whether this holds on months that did not exist when the plan was registered."), ""]

    L += ["## 1. What was registered and what was run", "",
          f"- Plan: https://doi.org/{DOI} (registered 2026-11-28, plan draft v0.4). Hypotheses, models, horizons, spike rule, "
          f"trigger ({pct(W['trigger_probability'], 0)}), seed ({S['seed']}) and the hidden-years lock were fixed before the run.",
          f"- Code fingerprint `{S['code_sha256']}`: {'the same as' if S['code_sha256'] == LOCK.get('code_sha256') else 'DIFFERENT FROM'} the registered one. Config fingerprint `{S['config_sha256']}`.",
          f"- Data: snapshot `{S['data_snapshot']['path']}`, fingerprint `{S['data_snapshot']['snapshot_sha256']}`, fetched before "
          f"registration and never analysed before this run ({'matches' if S['data_snapshot']['snapshot_sha256'] == LOCK.get('data_snapshot_sha256') else 'DOES NOT MATCH'} the registered fingerprint). "
          f"{D['price_rows']:,} price rows, {D['first_month'][:7]} to {D['last_month'][:7]}; rainfall: {D['rain_source']}.",
          f"- Future-data guard: {'passed' if S['guard']['passed'] else 'FAILED'} at {len(S['guard']['points'])} cut-off points. "
          f"Re-running one seeded block gave identical forecasts: {S['reexecution_identical']}. "
          f"Independent checks: {S.get('verification_line') or ver.get('line', 'n/a')}.",
          "- Command: `python -m earlyact run --stage confirmatory --snapshot data/raw/20261127T185811Z --no-llm` "
          "(the plain-language explainer was not used, as registered).", ""]

    L += ["## 2. Things that went wrong, and changes from the plan", "",
          "All are logged in `ISSUES.md` and `docs/deviations.md`; none changed a method, setting or number.", "",
          "- **Two earlier starts of this same run were stopped by the computer before anything was scored** "
          "(ISSUES #17: a 2-hour limit on background jobs; ISSUES #18: out of memory while joining the forecasts into one "
          "table). Each time the run was started again unchanged. Neither produced any score or result, and both "
          "folders are deposited as they are.",
          "- ISSUES #15: three runs deleted and repeated during development (development years only) were named in plan v0.4 before registration.",
          "- ISSUES #16: the frozen `score` command does not itself wait for the vintage date; this only affects the live stage and is handled there by procedure.",
          "- Deviation #1: OSF no longer creates projects, so each live issue is its own OSF registration.", ""]

    L += [f"## 3. Results: the registered questions ({ph} months ahead)", ""] + hyp_rows(H, "countries") + [
          "", "Effect: relative change in mean error (WIS for H1a, H1b, H4; Brier score for H2) against the comparison; "
          "negative means less error. For H3 it is the coverage itself. "
          "p: resampling by country; Holm: corrected for the five questions. Equal-weight check: every country counts the same.", ""]
    if F is not None:
        fc = F["focus_country"].iloc[0]
        L += [f"### 3.1 Registered focus check: {fc} only", ""] + hyp_rows(F.drop(columns=["focus_country"]), "markets") + [""]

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
          *([f"- The red warnings are weak: {pct(1 - num(W['hit_rate']))} of spikes came without a red warning. "
             "This is reported as it is and is not a reason to change the trigger, which stays fixed for the live stage."]
            if num(W["hit_rate"]) < 0.25 else []),
          *([f"- {', '.join(no)} did not pass, so {'it is' if len(no) == 1 else 'they are'} not claimed."] if no else []), "",
          "## 6. Limitations", "",
          "- This is an observational forecasting test on past years; it says nothing about cause and effect.",
          "- Prices are WFP market series, which are uneven across countries and years; some countries have few markets.",
          "- The hidden years include the COVID-19 period and the 2022 price shock, which may not be typical.",
          "- The author saw the development years (to 2019) while building the models (disclosed in the plan).", "",
          "## 7. Use of AI assistants", "",
          "An AI coding assistant (Claude, by Anthropic) helped write code, documents and this text under the author's direction. "
          "It did not choose hypotheses after seeing results. Every number in this text is read by `tools/stageA_preprint_md.py` "
          "from the run files, not typed. The forecasting models are ordinary statistical and machine-learning models; no language "
          "model makes any forecast.", "",
          "## 8. Data, code and how to check", "",
          f"- Code: {REPO} (MIT). Plan and data snapshot fingerprints: https://doi.org/{DOI}.",
          f"- Run folder `{S['run_id']}` with SHA256SUMS; re-check with `python -m earlyact verify-run runs/{S['run_id']}`.",
          "- Data sources and licences: `docs/DATA_CARD.md`.", "",
          "## How to cite", "",
          f"PATEL, KEYUR SHAILESHKUMAR (2026). EARLY-ACT KP26, Stage A: a preregistered test of food price spike forecasts on hidden years. "
          f"Preprint. Preregistration https://doi.org/{DOI}.", ""]
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(L), encoding="utf-8")
    print(f"written {out} ({len(L)} lines)")


if __name__ == "__main__":
    main()
