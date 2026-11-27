# EARLY-ACT KP26: open, preregistered early warning of food price spikes worldwide
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: MIT
"""Easy-language PDF report for every run. Every number printed comes from summary.json through `N()`,
which records where it came from (reports/number_provenance.json), so verification can re-check each one."""
from __future__ import annotations

import json
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Image, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from .config import authors

NICE = {"M0_persistence": "M0 no change", "M1_seasonal_naive": "M1 same as last year",
        "M2_drift_climatology": "M2 usual change", "M3_pooled_linear": "M3 linear",
        "M4_boosted_trees": "M4 boosted trees", "M4_boosted_trees_no_rain": "M4 without rainfall",
        "M5_neural_net": "M5 neural net", "M6_ensemble": "M6 ensemble", "M7_ensemble_conformal": "M7 ensemble + conformal",
        "random order": "random order"}


class Numbers:
    def __init__(self, summary: dict):
        self.s = summary
        self.log: list[dict] = []

    def __call__(self, path: str, kind: str = "pct", digits: int = 0) -> str:
        v = self.s
        for k in path.split("."):
            v = v[int(k)] if isinstance(v, list) else v[k]
        if v is None or (isinstance(v, float) and v != v):
            txt = "n/a"
        elif kind == "pct":
            txt = f"{100 * v:.{digits}f}%"
        elif kind == "int":
            txt = f"{int(v):,}"
        elif kind == "p":
            txt = "< 0.001" if v < 0.001 else f"{v:.3f}"
        else:
            txt = f"{v:.{digits}f}"
        self.log.append({"path": path, "value": v, "printed": txt})
        return txt


def build_pdf(run_dir: Path, summary: dict, figs: dict, synthetic: bool) -> Path:
    a = authors()
    st = getSampleStyleSheet()
    body = ParagraphStyle("b", parent=st["BodyText"], fontSize=9.5, leading=13)
    small = ParagraphStyle("s", parent=body, fontSize=8, leading=10, textColor=colors.HexColor("#444444"))
    h1 = ParagraphStyle("h1", parent=st["Heading1"], fontSize=17, leading=21)
    h2 = ParagraphStyle("h2", parent=st["Heading2"], fontSize=12.5, leading=16, spaceBefore=8)
    N = Numbers(summary)
    stage = summary["stage"]
    tag = "SYNTHETIC (fake data, never results)" if synthetic else f"{stage} stage"
    out = run_dir / "reports" / "report.pdf"
    doc = SimpleDocTemplate(str(out), pagesize=A4, leftMargin=1.8 * cm, rightMargin=1.8 * cm, topMargin=1.6 * cm,
                            bottomMargin=1.6 * cm, title=f"{a['project']} run report", author=a["authors"][0]["name"])
    au = a["authors"][0]

    def footer(c, d):
        c.saveState()
        c.setFont("Helvetica", 7)
        c.drawCentredString(A4[0] / 2, 1 * cm, f"{a['project']} run {summary['run_id']} - {au['name']} - ORCID "
                            f"{au['orcid'].rsplit('/', 1)[1]} - page {d.page}")
        c.restoreState()

    def table(rows, widths=None, header=True):
        t = Table(rows, colWidths=widths, repeatRows=1 if header else 0)
        t.setStyle(TableStyle([("FONT", (0, 0), (-1, -1), "Helvetica", 7.5),
                               ("FONT", (0, 0), (-1, 0), "Helvetica-Bold", 7.5) if header else ("FONT", (0, 0), (0, 0), "Helvetica", 7.5),
                               ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#bbbbbb")),
                               ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#eef3fa")) if header else ("FONT", (0, 0), (0, 0), "Helvetica", 7.5),
                               ("VALIGN", (0, 0), (-1, -1), "TOP")]))
        return t

    S = []
    S += [Paragraph(f"{a['project']}: what this run shows", h1),
          Paragraph(f"{a['title']}. Run type: <b>{tag}</b>. An easy-language report.", body), Spacer(1, 8),
          Paragraph(f"<b>{au['name']}</b><br/>ORCID: {au['orcid']}<br/>" + "<br/>".join(au["affiliations"])
                    + f"<br/><i>{a['note']}</i>", body), Spacer(1, 6),
          Paragraph(f"Run: {summary['run_id']}. Seed: {summary['seed']}. Data: {summary['data']['first_month']} to "
                    f"{summary['data']['last_month']}.", small),
          Paragraph(f"<b>Use of AI tools.</b> {a['ai_use']}", small),
          Paragraph(f"Licence: {a['licence']}", small), Spacer(1, 8)]
    if synthetic:
        S.append(Paragraph(f"<b>This run uses a FAKE world ({summary.get('world')}) with a known, planted truth. It "
                           "tests the software, not the real world. Never quote its numbers as findings.</b>", body))
    elif stage == "exploratory":
        S.append(Paragraph(f"<b>Exploratory run on the development years only.</b> Everything from "
                           f"{summary['data']['lock']['hidden_from']} onward is locked by the code and was not read. "
                           "The models were built on these same years, so these numbers are a health check, not proof. "
                           "The real tests are the preregistered ones.", body))

    pm, ph = summary["primary_model"], summary["primary_horizon"]
    S += [Paragraph("1. The short answer", h2)]
    bl = [f"Data: {N('data.series', 'int')} price series in {N('data.markets', 'int')} markets in "
          f"{N('data.countries', 'int')} countries.",
          f"The main model ({NICE[pm]}) made {N('headline.n', 'int')} forecasts {ph} months ahead. Its forecast ranges "
          f"were {N('headline.wis_skill')} more accurate than 'no change' (weighted interval score).",
          f"Its 80% ranges held the real value {N('headline.cov80')} of the time (target 80%).",
          f"Spike warnings (chance at least {N('warnings.trigger_probability')}): caught {N('warnings.hit_rate')} of "
          f"{N('warnings.hits_plus_misses', 'int')} real spikes; {N('warnings.false_alarm_ratio')} of warnings were false alarms.",
          f"Ranking which markets spike next: {N('ranking_primary.ndcg', 'num', 2)} against {N('ranking_random.ndcg', 'num', 2)} "
          "for a random order (1.00 = perfect)."]
    S += [Paragraph("• " + b, body) for b in bl]
    S += [Paragraph("<b>In plain words:</b> a warning means 'get ready', not 'it will happen'. The track record, "
                    "including every miss and false alarm, is part of every output.", body)]

    S += [Paragraph("2. Can we trust the run? (checks)", h2)]
    g = summary["guard"]
    rows = [["Check", "Result", "What it means"],
            ["No future data", "passed" if g["passed"] else "FAILED (run stopped)",
             Paragraph("Values after 3 random cut-off months were changed; no feature before the cut-off moved.", small)],
            ["Verification", summary.get("verification_line", "see verification.json"),
             Paragraph("Scores recomputed a second way; every printed number re-checked; files fingerprinted.", small)],
            ["Data notes", str(summary["audit_counts"].get("data_quality", 0)),
             Paragraph("; ".join(summary.get("data_notes", [])[:4]) or "none", small)],
            ["Safety cap used", str(summary["audit_counts"].get("safety_cap", 0)) + " model blocks",
             Paragraph("No forecast may exceed a 5x rise or fall (MEWS lesson). Each use is logged.", small)]]
    S.append(table(rows, [3.2 * cm, 3.5 * cm, 10.5 * cm]))

    S += [Paragraph("3. The model ladder", h2),
          Paragraph("Each step must beat the one below it on the same forecasts. 'Better than no change' is the drop in "
                    "weighted interval score (WIS) compared with M0. Above 0% the model helps.", body)]
    rows = [["Model", "Months ahead", "Forecasts", "Better than no change", "Inside 80%", "Inside 95%", "Spike AUC", "Brier"]]
    for i, r in enumerate(summary["ladder_primary"]):
        rows.append([NICE.get(r["model"], r["model"]), str(r["h"]), N(f"ladder_primary.{i}.n", "int"),
                     N(f"ladder_primary.{i}.wis_skill_vs_persistence", "pct", 1), N(f"ladder_primary.{i}.cov80"),
                     N(f"ladder_primary.{i}.cov95"), N(f"ladder_primary.{i}.auc", "num", 2), N(f"ladder_primary.{i}.brier", "num", 3)])
    S.append(table(rows))
    if figs.get("ladder"):
        S.append(Image(str(figs["ladder"]), width=15 * cm, height=7.7 * cm))

    S += [PageBreak(), Paragraph("4. How far ahead can it see?", h2)]
    if figs.get("skill"):
        S.append(Image(str(figs["skill"]), width=12 * cm, height=6.8 * cm))
    rows = [["Months ahead", "Better than no change", "95% range"]]
    for i, r in enumerate(summary["skill_all"]):
        rows.append([str(r["h"]), N(f"skill_all.{i}.skill", "pct", 1),
                     f"{N(f'skill_all.{i}.lo95', 'pct', 1)} to {N(f'skill_all.{i}.hi95', 'pct', 1)}"])
    S.append(table(rows))
    if summary.get("useful_by_country"):
        rows = [["Country", "Useful up to (months ahead)"]] + [[r["group"], str(r["useful_up_to_months"])]
                                                               for r in summary["useful_by_country"]]
        S += [Spacer(1, 6), Paragraph("By country ('useful' = better than no change with 95% confidence):", body), table(rows)]

    S += [Paragraph("5. Honest chances and ranges", h2)]
    imgs = [Image(str(figs[k]), width=7.5 * cm, height=7.5 * cm if k == "reliability" else 5 * cm)
            for k in ("reliability", "pit") if figs.get(k)]
    if imgs:
        S.append(Table([imgs]))
    S += [Paragraph("6. Spike warnings and their value", h2)]
    w = summary["warnings"]
    rows = [["Hits", "Misses", "False alarms", "Quiet and right", "Hit rate", "False-alarm share", "d-prime"],
            [N("warnings.hits", "int"), N("warnings.misses", "int"), N("warnings.false_alarms", "int"),
             N("warnings.correct_quiet", "int"), N("warnings.hit_rate"), N("warnings.false_alarm_ratio"),
             N("warnings.d_prime", "num", 2)]]
    S.append(table(rows))
    rows = [["Cost of acting / loss if unprepared"] + [f"{e['cost_loss']:.2f}" for e in w["economic_value"]],
            ["Value of the warnings (0 = none, 1 = perfect)"] + [N(f"warnings.economic_value.{i}.value", "num", 2)
                                                                for i in range(len(w["economic_value"]))]]
    S += [Spacer(1, 4), table(rows, header=False),
          Paragraph("Economic value: if getting ready costs C and being caught unprepared costs L, the row shows how much "
                    "of the possible saving the warnings deliver at each C/L. Negative = worse than a fixed rule.", small)]
    S += [Paragraph("7. Which markets will spike next? (ranking)", h2)]
    rows = [["Method", "Months", "NDCG@25", "Share of spikes in the top 25"]]
    for i, r in enumerate(summary["ranking"]):
        rows.append([NICE.get(r["model"], r["model"]), str(r["months"]), N(f"ranking.{i}.ndcg", "num", 2),
                     N(f"ranking.{i}.hits_in_top_k")])
    S.append(table(rows))

    S += [PageBreak(), Paragraph("8. Preview of the preregistered questions", h2)]
    if stage == "exploratory" or synthetic:
        S.append(Paragraph("<b>Dry run only.</b> These use the development years, where the models were built. They are "
                           "not findings and must not be quoted as such.", body))
    def has(v):
        return v is not None and not (isinstance(v, float) and v != v)
    rows = [["Question", "Comparison", "Change", "p (Holm)", "Verdict", "Country-equal check"]]
    for i, r in enumerate(summary["hypotheses"]):
        cov = r.get("kind") == "coverage_equivalence"
        chg = (N(f"hypotheses.{i}.estimate", "pct", 1) if cov and has(r.get("estimate")) else
               N(f"hypotheses.{i}.rel_change", "pct", 1) if has(r.get("rel_change")) else "-")
        ce_key = "country_equal_estimate" if cov else "country_equal_rel_change"
        ce = (N(f"hypotheses.{i}.{ce_key}", "pct", 1) + ", " if has(r.get(ce_key)) else "") + str(
            r.get("country_equal_check", "-"))
        rows.append([Paragraph(f"<b>{r['id']}</b> {r['text']}", small), Paragraph(str(r.get("comparison", "")), small),
                     chg, N(f"hypotheses.{i}.p_holm", "p") if has(r.get("p_holm")) else "-", r["verdict"],
                     Paragraph(ce, small)])
    S.append(table(rows, [5.2 * cm, 3.6 * cm, 1.6 * cm, 1.5 * cm, 2.3 * cm, 2.7 * cm]))
    S.append(Paragraph("Change: for accuracy questions, how much lower the error is than the comparison (negative is "
                       "better); for H3, the share of real values inside the 80% range. Country-equal check: the same "
                       "comparison with every country counting the same. It is fixed in advance but not part of the "
                       "Holm family; 'DISAGREES' would mean the main result rests on a few countries with many markets.",
                       small))
    if summary.get("focus_hypotheses"):
        fcn = summary["focus_hypotheses"][0].get("focus_country", "")
        rows = [["Question", "Change", "p (Holm)", "Verdict"]]
        for i, r in enumerate(summary["focus_hypotheses"]):
            cov = r.get("kind") == "coverage_equivalence"
            chg = (N(f"focus_hypotheses.{i}.estimate", "pct", 1) if cov and has(r.get("estimate")) else
                   N(f"focus_hypotheses.{i}.rel_change", "pct", 1) if has(r.get("rel_change")) else "-")
            rows.append([Paragraph(f"<b>{r['id']}</b> {r.get('comparison', '')}", small), chg,
                         N(f"focus_hypotheses.{i}.p_holm", "p") if has(r.get("p_holm")) else "-", r["verdict"]])
        S += [Spacer(1, 6), Paragraph(f"Focus country check ({fcn}): the same questions on that country only, "
                                      "resampling markets. Fixed in advance; reported next to the main results.", body),
              table(rows, [9.6 * cm, 2.0 * cm, 2.0 * cm, 3.0 * cm])]
    if summary.get("coverage_periods"):
        rows = [["Period", "Forecasts", "Inside 80%", "WIS"]] + [
            [r["period"], N(f"coverage_periods.{i}.n", "int"), N(f"coverage_periods.{i}.cov80"),
             N(f"coverage_periods.{i}.wis", "num", 4)] for i, r in enumerate(summary["coverage_periods"])]
        S += [Spacer(1, 6), Paragraph("Shock months reported separately:", body), table(rows)]
    if figs.get("fans"):
        S += [Paragraph("9. Model against real prices (examples)", h2),
              Image(str(figs["fans"]), width=15 * cm, height=min(22, 4.4 * summary.get("n_fans", 3)) * cm)]
    S += [PageBreak(), Paragraph("10. Example plain-language outlook", h2)]
    for e in summary.get("outlook_examples", [])[:6]:
        S.append(Paragraph("• " + e["text"] + f" <font size=7 color='#666666'>[{e['source']}]</font>", body))
    S += [Paragraph("11. Data used", h2)]
    rows = [["Country", "Series", "Markets", "First month", "Last month"]] + [
        [r["iso3"], r["series"], r["markets"], r["first"][:7], r["last"][:7]] for r in summary["data"]["by_country"][:40]]
    S.append(table(rows))
    S += [Paragraph(f"Rainfall: {summary['data']['rain_source']}. Conflict rows near markets: "
                    f"{N('data.conflict_rows', 'int')}.", small)]
    S += [Paragraph("12. Words used, and how to check this report", h2)]
    gl = [["Word", "Meaning"],
          ["Spike", "The price change over the next months is unusually large for that market: at least 1 standard "
                    "deviation above its own past average change, judged from earlier data only."],
          ["80% range", "The model says the real value should land here 8 times out of 10."],
          ["No change (M0)", "The simplest guess: the price stays where it is. The main bar to beat."],
          ["WIS", "Weighted interval score: one number for how good the whole forecast range was (lower is better)."],
          ["Locked period", "Months hidden by the code until the preregistered confirmatory test."],
          ["SHA-256", "A file fingerprint. If one byte changes, the fingerprint changes."]]
    S.append(table([[Paragraph(x, small) for x in r] for r in gl], [3 * cm, 14 * cm]))
    fp = [["Item", "Value"], ["Run", summary["run_id"]], ["Code SHA-256", summary["code_sha256"]],
          ["Config SHA-256", summary["config_sha256"]],
          ["Data snapshot SHA-256", str(summary.get("data_snapshot", {}).get("snapshot_sha256"))],
          ["Seed", str(summary["seed"])]]
    S += [Spacer(1, 6), table([[Paragraph(x, small) for x in r] for r in fp], [4 * cm, 13 * cm]),
          Paragraph("The SHA-256 of this PDF is in SHA256SUMS next to it. Re-check any run with "
                    "<font face='Courier'>python -m earlyact verify-run runs/&lt;run&gt;</font>.", small)]
    doc.build(S, onFirstPage=footer, onLaterPages=footer)
    (run_dir / "reports" / "number_provenance.json").write_text(json.dumps(N.log, indent=1, default=str), encoding="utf-8")
    return out
