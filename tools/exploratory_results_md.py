# EARLY-ACT KP26: open, preregistered early warning of food price spikes worldwide
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Write docs/EXPLORATORY_RESULTS.md from finished exploratory runs and the fake-world validation.

usage: python tools/exploratory_results_md.py <run_dir> [<run_dir> ...] --validation <validation_dir>
Every number is read from the runs' own summary.json, so this file can be regenerated and checked.
Pictures are linked from docs/img/ (drawn by tools/make_visuals.py and tools/make_screenshots.js) when they exist.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def pct(x, d=1):
    return "n/a" if x is None or x != x else f"{100 * x:.{d}f}%"


def p_txt(p):
    return "n/a" if p is None or p != p else ("< 0.001" if p < 0.001 else f"{p:.3f}")


IMG = ROOT / "docs" / "img"
NICE = {"M0_persistence": "M0 no change", "M1_seasonal_naive": "M1 same as last year",
        "M2_drift_climatology": "M2 usual change", "M3_pooled_linear": "M3 linear",
        "M4_boosted_trees": "M4 boosted trees", "M4_boosted_trees_no_rain": "M4 boosted trees, no rainfall",
        "M5_neural_net": "M5 neural net", "M6_ensemble": "M6 ensemble", "M7_ensemble_conformal": "M7 ensemble + calibration (main)"}
PLAIN = {"H1a": "Is the main model better than 'no change'?", "H1b": "Is it better than 'same as last year'?",
         "H2": "Is its spike chance better than each market's own past spike rate?",
         "H3": "Do its 80% ranges hold the real price 75% to 85% of the time?", "H4": "Does satellite rainfall help?"}
REGION = {"east_africa": "East Africa", "india": "India", "world": "World (all countries)"}
WORLDS = {"W1_planted": "A real signal was planted. The software must find it.",
          "W2_null": "No rainfall signal was planted. The software must not 'find' one.",
          "W3_leak_trap": "A cheat (future data) was planted. The guard must catch it.",
          "W4_shock": "A sudden shock was added. The software must keep working and report the damage."}


def pic(name, caption, size=""):
    """A picture line, only if the picture exists (so the file is still correct without docs/img)."""
    return [f'![{caption}](img/{name}{" " + chr(34) + size + chr(34) if size else ""})', ""] if (IMG / name).exists() else []


def region_of(run_dir):
    name = run_dir.name.split("_exploratory_")[-1] if "_exploratory_" in run_dir.name else "world"
    return name, REGION.get(name, name.replace("_", " ").title() or "this run")


def main(argv):
    runs, val = [], None
    i = 0
    while i < len(argv):
        if argv[i] == "--validation":
            val = Path(argv[i + 1]); i += 2
        else:
            runs.append(Path(argv[i])); i += 1
    L = ["# Practice results (development years only, before registration)", "",
         "**Author:** KEYUR SHAILESHKUMAR PATEL · ORCID https://orcid.org/0009-0008-5261-043X",
         "**Affiliations:** 1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; 2) Independent researcher",
         "*Conducted independently; not an official Brunel University London project.*", "", "---", "",
         "> **In easy words: what this document is**",
         "> - These are **practice results** on old data (target months up to December 2019). They were used to find problems before the plan is locked.",
         "> - The models were built on these same years, so the numbers are **not findings** and must not be quoted as results.",
         "> - The real tests are on the years from 2020 onward (hidden by the code) and on the 12 live months.",
         "> - Every number below is read by a program from the run's own files, so it can be re-made and checked.", "",
         "## How to read the numbers", "",
         "| Word | In plain words |", "|---|---|",
         "| Error (WIS) | How far the forecast ranges were from the real price. Lower is better |",
         "| Better than 'no change' | How much smaller the error is than for the simplest guess (\"the price stays the same\"). +10% means one tenth less error |",
         "| 80% range coverage | How often the real price fell inside the range that should hold it 8 times in 10. The honest answer is about 80% |",
         "| AUC | How well the spike chance separates spike months from calm months. 0.5 is a coin flip, 1.0 is perfect |",
         "| p (Holm) | How surprising the result would be if the model had no real advantage. Below 0.05 counts as \"supported\" |",
         "| Country-equal check | The same result with every country counting the same, so one big country cannot decide everything |",
         "| Hit, miss, false alarm | A warning followed by a spike; a spike without a warning; a warning without a spike |", ""]
    glance = (pic("results_scoreboard.png", "The five registered questions in the practice runs. Green boxes passed the test, red boxes did not.")
              + pic("results_skill_by_horizon.png", "Skill against 'no change' at each forecast distance. Useful up to 6 months; worse than 'no change' at 12 months.")
              + pic("results_model_ladder.png", "Each model against 'no change', 3 months ahead.")
              + pic("results_honest_ranges.png", "Coverage of the 80% range for each model. The green band is the registered honest zone.")
              + pic("results_warnings.png", "Red warnings at a 50% spike chance: how many spikes were warned, and how many warnings were right.")
              + pic("results_ranking.png", "Quality of the monthly 'top 25 markets to watch' list against a random list.")
              + pic("results_reliability.png", "Are the spike chances honest? Dots below the dashed line mean the chance given was too high.")
              + pic("results_pit.png", "Where the real price landed inside the forecast range. Flat bars would be perfectly honest."))
    if glance:
        L += ["## At a glance (both practice runs)", ""] + glance
    for rd in runs:
        s = json.loads((rd / "tables" / "summary.json").read_text())
        fp = ""
        if (rd / "RUN_FINGERPRINT.txt").exists():
            for ln in (rd / "RUN_FINGERPRINT.txt").read_text().splitlines():
                if "SHA256SUMS" in ln or "fingerprint" in ln.lower():
                    fp = ln.split(":", 1)[-1].strip()
                    break
        key, name = region_of(rd)
        d, h, w = s.get("data", {}), s["headline"], s["warnings"]
        ph, pm = s["primary_horizon"], s["primary_model"]
        hyp = {r["id"]: r for r in s["hypotheses"]}
        passed = [k for k, r in hyp.items() if r["verdict"] == "supported"]
        failed = [k for k, r in hyp.items() if r["verdict"] != "supported"]
        skills = [r for r in s["skill_all"] if r.get("group") == "all"]
        useful = max([int(r["h"]) for r in skills if r["skill"] > 0], default=0)
        L += [f"## {name}: run `{rd.name}`", "",
              f"> **In easy words: {name}**",
              f"> - {d.get('markets'):,} markets and {d.get('series'):,} price series were used.",
              f"> - {ph} months ahead, the main model's error was **{pct(h['wis_skill'])} lower** than the 'no change' guess.",
              f"> - Its 80% ranges held the real price **{pct(h['cov80'])}** of the time (honest is about 80%).",
              f"> - Questions passed: {', '.join(passed) if passed else 'none'}. Not passed: {', '.join(failed) if failed else 'none'}.",
              f"> - The forecasts beat 'no change' up to {useful} months ahead.", ""]
        L += pic(f"website_{key}_easy.png", f"The example website for {name} (Easy view), built from this run. Forecasts made from "
                 f"{str(s.get('outlook_origin'))[:7]} data: a practice example, not a current warning. The map background in this screenshot is simplified.")
        L += ["### Run details", "",
              f"- Countries: {', '.join(r['iso3'] for r in d.get('by_country', []))}; markets: {d.get('markets')}; "
              f"price series: {d.get('series'):,}; rows in the test design: {d.get('design_rows'):,}; months "
              f"{str(d.get('first_month'))[:7]} to {str(d.get('last_month'))[:7]}; rainfall: {d.get('rain_source')}",
              f"- Code fingerprint: `{s.get('code_sha256', '')}`",
              f"- Run fingerprint: `{fp}`" if fp else None,
              f"- Verification: {s.get('verification_line', 'n/a')}; re-execution identical: {s.get('reexecution_identical')}; "
              f"future-data guard passed: {s.get('guard', {}).get('passed')}",
              f"- Main model at {ph} months: error {pct(h['wis_skill'])} lower than 'no change' (WIS); "
              f"80% ranges held the real value {pct(h['cov80'])} of the time; AUC {h['auc']:.3f}; {h['n']:,} forecasts scored.", "",
              "### The five registered questions", "",
              "| Question | In plain words | Change | p (Holm) | Verdict | Country-equal check |", "|---|---|---|---|---|---|"]
        for r in s["hypotheses"]:
            cov = r.get("kind") == "coverage_equivalence"
            chg = pct(r.get("estimate")) if cov else pct(r.get("rel_change"))
            ce = pct(r.get("country_equal_estimate") if cov else r.get("country_equal_rel_change"))
            L.append(f"| {r['id']} | {PLAIN.get(r['id'], r.get('comparison', ''))} | {chg} | {p_txt(r.get('p_holm'))} | {r['verdict']} | "
                     f"{ce}, {r.get('country_equal_check', '')} |")
        L += ["", "For H1a, H1b, H2 and H4 the change is the change in error, so a negative number is good. "
                  "\"Not supported\" means the test did not pass; it does not prove the opposite.", ""]
        if s.get("focus_hypotheses"):
            L += [f"Focus country check ({s['focus_hypotheses'][0].get('focus_country')}):", "",
                  "| Question | Change | p (Holm) | Verdict |", "|---|---|---|---|"]
            for r in s["focus_hypotheses"]:
                cov = r.get("kind") == "coverage_equivalence"
                L.append(f"| {r['id']} | {pct(r.get('estimate')) if cov else pct(r.get('rel_change'))} | "
                         f"{p_txt(r.get('p_holm'))} | {r['verdict']} |")
            L.append("")
        L += [f"### The model ladder at {ph} months", "",
              "| Model | Better than 'no change' | 80% range coverage | AUC | Brier score |", "|---|---|---|---|---|"]
        for r in s["ladder_all"]:
            if int(r["h"]) == int(ph):
                L.append(f"| {NICE.get(r['model'], r['model'])} | {100 * r['wis_skill_vs_persistence']:+.1f}% | {pct(r['cov80'])} | "
                         f"{r['auc']:.3f} | {r['brier']:.4f} |")
        L += ["", "### How far ahead it helps", "",
              "| Months ahead | Better than 'no change' | 95% interval | Forecasts |", "|---|---|---|---|"]
        for r in skills:
            ci = (f"{pct(r['lo95'])} to {pct(r['hi95'])}" if r.get("clusters", 0) >= 3
                  else "n/a (one country: countries cannot be resampled)")
            L.append(f"| {r['h']} | {100 * r['skill']:+.1f}% | {ci} | {r['n']:,} |")
        ub = s.get("useful_by_country") or []
        if len(ub) > 1:
            L += ["", "Longest forecast distance at which the main model still beat 'no change', by country "
                      "(0 means it did not beat it at any distance):", "",
                  "| Useful up to | Countries |", "|---|---|"]
            by = {}
            for r in ub:
                by.setdefault(int(r["useful_up_to_months"]), []).append(r["group"])
            L += [f"| {m} months | {len(g)}: {', '.join(sorted(g))} |" for m, g in sorted(by.items(), reverse=True)]
        tot = w["hits"] + w["false_alarms"]
        L += ["", f"### Warnings at a spike chance of {pct(w['trigger_probability'], 0)} or more (red light)", "",
              "| What happened | Count | In plain words |", "|---|---|---|",
              f"| Hits | {w['hits']:,} | A red warning was given and a spike followed |",
              f"| Misses | {w['misses']:,} | A spike came without a red warning |",
              f"| False alarms | {w['false_alarms']:,} | A red warning was given and no spike followed |",
              f"| Correct quiet calls | {w['correct_quiet']:,} | No red warning and no spike |", "",
              f"So {pct(w['hit_rate'])} of all spikes got a red warning first, and {pct(w['hits'] / tot if tot else None)} of red warnings were right. "
              f"The monthly 'top 25 to watch' list scored {s['ranking_primary']['ndcg']:.2f} (a random list: {s['ranking_random']['ndcg']:.2f}; 1.00 would be perfect).", ""]
        L += pic(f"run_{key}_fan_charts.png", f"Example forecasts from the {name} run: real price (orange), the forecast made {ph} months before (blue), "
                 "its 80% range (shaded) and spike months (red dots).", "w=80")
        ex = (s.get("outlook_examples") or [])[:1]
        if ex:
            L += ["Example of a plain-language sentence produced by this run "
                  f"(written by: {ex[0].get('source', 'template')}):", "", f"> {ex[0]['text']}", ""]
    if val:
        v = json.loads((val / "validation.json").read_text())
        L += [f"## Fake-world validation `{val.name}`", "",
              "> **In easy words:** before trusting the software on real data, it was tested on four invented data sets "
              "where the true answer is known because it was built in. The expected outcome of each test was written down first.", "",
              f"**{v['passed']} of {v['total']}** pre-stated expectations met.", "",
              "| World | What was planted |", "|---|---|"]
        L += [f"| {k} | {WORLDS.get(k, '')} |" for k in v["worlds"]]
        L += ["", "| World | Expectation | Expected | Got | Passed |", "|---|---|---|---|---|"]
        for wname, r in v["worlds"].items():
            for c in r["checks"]:
                got = c["got"]
                got = f"{got:.3f}" if isinstance(got, float) else got
                L.append(f"| {wname} | {c['expectation']} | {c['expected']} | {got} | {'yes' if c['passed'] else 'NO'} |")
        L.append("")
    (ROOT / "docs" / "EXPLORATORY_RESULTS.md").write_text("\n".join(x for x in L if x is not None) + "\n", encoding="utf-8")
    print("docs/EXPLORATORY_RESULTS.md written")


if __name__ == "__main__":
    main(sys.argv[1:])
