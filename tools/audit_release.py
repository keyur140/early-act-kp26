# EARLY-ACT KP26: open, preregistered early warning of food price spikes worldwide
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Pre-registration audit: does the plan say exactly what the code and configuration do?

usage: python tools/audit_release.py [--zips <folder with zips and SHA256SUMS_zips.txt>] [--json out.json]

Read-only. It never runs a model, never loads price data and never touches the hidden years (2020 onward).
Checks:
  A. every setting in config/*.yaml that the plan states is stated with the same value in prereg/preregistration.md
  B. the five hypotheses (model, comparator, kind) match config/hypotheses.yaml
  C. the code fingerprint printed in the plan equals the fingerprint of the code as it is now
  D. every exploratory or validation run named in the plan exists, and every exploratory run that exists is disclosed
  E. open blanks ([FILL]) in the plan
  F. author name, ORCID and the Brunel note in every document, header and citation file; no e-mail address anywhere
  G. every delivered zip matches its SHA-256 line
Exit code 0 = no failures (warnings allowed), 1 = at least one failure.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

NAME, ORCID = "KEYUR SHAILESHKUMAR PATEL", "0009-0008-5261-043X"
BRUNEL_NOTE = "not an official Brunel University London project"
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\.[A-Za-z0-9.-]*[A-Za-z]{2,}")
EMAIL_OK = {"noreply@anthropic.com",         # not used in the project; listed so a future commit trailer is not a false alarm
            "kp26.research.lab@gmail.com"}  # the lab contact address, added at the author's request (2026-12-03)

results: list[dict] = []


def check(group: str, label: str, ok: bool, detail: str = "", level: str = "FAIL") -> None:
    results.append({"group": group, "check": label, "status": "ok" if ok else level, "detail": detail})


def has(text: str, pattern: str) -> bool:
    return re.search(pattern, text, flags=re.S) is not None


def main(argv: list[str]) -> int:
    zips = Path(argv[argv.index("--zips") + 1]) if "--zips" in argv else None
    out_json = Path(argv[argv.index("--json") + 1]) if "--json" in argv else None
    cfg = yaml.safe_load((ROOT / "config/config.yaml").read_text())
    hyp = yaml.safe_load((ROOT / "config/hypotheses.yaml").read_text())
    pre = (ROOT / "prereg/preregistration.md").read_text(encoding="utf-8")
    t, m, e, u = cfg["target"], cfg["models"], cfg["evaluation"], cfg["unit"]

    # ---------------------------------------------------------------- A. settings stated in the plan
    hs = ", ".join(str(h) for h in t["horizons"][:-1]) + " and " + str(t["horizons"][-1])
    qs = ", ".join(f"{100 * q:g}" for q in cfg["quantiles"])
    lo, hi = 0.8 - e["coverage_equivalence_margin"], 0.8 + e["coverage_equivalence_margin"]
    A = [
        ("horizons", t["horizons"], rf"{re.escape(hs)} months"),
        ("primary horizon", t["primary_horizon"], rf"primary horizon of \*\*{t['primary_horizon']} months\*\*"),
        ("spike threshold z", t["spike_z"], rf"\(y − m\) / s ≥ \*\*{t['spike_z']}\*\*"),
        ("severe spike z", t["severe_z"], rf"\"severe\" spike uses {t['severe_z']}"),
        ("min past changes for the threshold", t["min_changes_for_threshold"], rf"at least {t['min_changes_for_threshold']} changes"),
        ("min spread", t["min_sd"], rf"never below {t['min_sd']}"),
        ("hidden years start", cfg["periods"]["lock_start"], rf"\*\*{cfg['periods']['lock_start']}\*\* onward"),
        ("stage A targets start", cfg["periods"]["lock_start"], rf"target months {cfg['periods']['lock_start']} to"),
        ("first live issue", cfg["periods"]["live_first_issue"], rf"first issue \*\*{cfg['periods']['live_first_issue']}\*\*"),
        ("number of live issues", cfg["periods"]["live_n_issues"], rf"{cfg['periods']['live_n_issues']} monthly issues"),
        ("min history months", u["min_history_months"], rf"at least {u['min_history_months']} observed months"),
        ("gap fill months", u["max_gap_fill_months"], rf"Gaps of up to {u['max_gap_fill_months']} months"),
        ("commodity category", u["categories"][0], rf"\"{u['categories'][0]}\""),
        ("price flags", u["price_flags"][:2], r"only \"actual\" and \"aggregate\""),
        ("price type retail", u["price_types"][0], r"retail price"),
        ("quantiles", cfg["quantiles"], rf"9 quantiles \({re.escape(qs)}%\)"),
        ("publication lag (prices etc.)", cfg["publication_lag_months"]["prices"], r"known one month after the month it describes"),
        ("rainfall normal: earlier years only, min years", cfg["features"]["rain_clim_min_years"], rf"\*\*earlier years only\*\* \(at least {cfg['features']['rain_clim_min_years']} years\)"),
        ("rainfall window", cfg["features"]["rain_window_months"], r"last month and last 3 months"),
        ("conflict radius km", cfg["features"]["conflict_radius_km"], rf"within {cfg['features']['conflict_radius_km']} km"),
        ("conflict window months", cfg["features"]["conflict_window_months"], rf"over the last {cfg['features']['conflict_window_months']} months"),
        ("primary model", m["primary"], r"\*\*M7 \(primary\):\*\*"),
        ("M2 shrinkage months", m["climatology_prior_months"], rf"as if {m['climatology_prior_months']} extra months"),
        ("refit every months", m["refit_every_months"], r"refitted once a year"),
        ("safety cap", m["safety_cap_log"], r"exceed log\(5\)"),
        ("GBM trees", m["gbm"]["n_estimators"], rf"{m['gbm']['n_estimators']} trees"),
        ("GBM learning rate", m["gbm"]["learning_rate"], rf"learning rate {m['gbm']['learning_rate']}"),
        ("GBM leaves", m["gbm"]["num_leaves"], rf"{m['gbm']['num_leaves']} leaves"),
        ("NN hidden layers", m["nn"]["hidden"], rf"two hidden layers of {m['nn']['hidden'][0]} and {m['nn']['hidden'][1]}"),
        ("conformal calibration months", m["conformal"]["calibration_months"], rf"previous {m['conformal']['calibration_months']} months"),
        ("conformal min points", m["conformal"]["min_calibration_points"], rf"at least {m['conformal']['min_calibration_points']} points"),
        ("ensemble members", m["ensemble_members"], r"equal-weight average of M3, M4 and M5"),
        ("warning probability", e["trigger_probability"], rf"warning probability of \*\*{e['trigger_probability']}\*\*"),
        ("ranking depth NDCG@k", e["ndcg_k"], rf"NDCG@{e['ndcg_k']}"),
        ("bootstrap resamples", e["bootstrap_resamples"], rf"{e['bootstrap_resamples']:,} resamples"),
        ("resampling unit", e["cluster"], r"cluster bootstrap resampling countries"),
        ("alpha", e["alpha"], rf"α = {e['alpha']}"),
        ("H3 range", [lo, hi], rf"\[{lo:.2f}, {hi:.2f}\]"),
        ("cost/loss ratios", [e["cost_loss_ratios"][0], e["cost_loss_ratios"][-1]],
         rf"cost/loss ratios {e['cost_loss_ratios'][0]} to {e['cost_loss_ratios'][-1]}"),
        ("focus country", cfg["focus_country"], r"India focus check"),
        ("master seed", cfg["project"]["master_seed"], rf"\*\*Master seed:\*\* {cfg['project']['master_seed']}"),
    ]
    for label, val, pat in A:
        check("A plan = config", f"{label} = {val}", has(pre, pat), "" if has(pre, pat) else f"pattern not found: {pat}")
    for name in m["ladder"]:
        short = name.split("_")[0]
        check("A plan = config", f"model {name} described", has(pre, rf"\b{short}\b"))
    # a few settings the plan states that live in the code, not the configuration
    nn = (ROOT / "src/earlyact/models/nn.py").read_text()
    check("A plan = code", "NN early stopping on the most recent 10% of rows",
          "int(0.1 * n)" in nn and has(pre, r"most recent 10% of training rows"))
    core = (ROOT / "src/earlyact/models/core.py").read_text()
    check("A plan = code", "spike probabilities rounded to 10 decimals", "np.round(" in core and ", 10)" in core and has(pre, r"rounded to 10 decimals"))
    check("A plan = code", "M0 = median 0 with normal spread", '_normal_quantiles(np.zeros(n)' in core and has(pre, r"M0 persistence: median 0, normal spread"))

    # ---------------------------------------------------------------- B. hypotheses
    kinds = {"wis_less": r"WIS", "brier_less": r"Brier", "coverage_equivalence": r"80% range"}
    for hid, h in hyp["hypotheses"].items():
        line = re.search(rf"\*\*{hid}\.\*\*(.+?)\n", pre)
        text = line.group(1) if line else ""
        ok = bool(line) and has(text, kinds[h["kind"]])
        mm = h["model"].split("_")[0]
        ok = ok and (mm in text or (mm == "M4" and "Boosted trees (M4)" in text))
        comp = h.get("comparator")
        if comp:
            c = comp.split("_")[0]
            ok = ok and (c in text or (comp.endswith("no_rain") and "without rainfall" in text))
        check("B hypotheses", f"{hid}: {h['kind']} {h['model']} vs {comp or 'level ' + str(h.get('level'))}", ok, text.strip()[:120])
    check("B hypotheses", "family alpha and Holm stated", hyp["family_alpha"] == e["alpha"] and has(pre, r"Holm correction at α = 0\.05"))
    check("B hypotheses", "five hypotheses in the plan and in the config",
          len(hyp["hypotheses"]) == 5 and len(re.findall(r"\*\*H[1-4][ab]?\.\*\*", pre)) == 5)

    # ---------------------------------------------------------------- C. code fingerprint
    from earlyact.manifest import code_fingerprint  # noqa: E402
    fp = code_fingerprint()
    fp = fp if isinstance(fp, str) else fp.get("code_sha256") or fp.get("sha256", str(fp))
    stated = re.search(r"fingerprint \(deposited version\):\*\* `([0-9a-f]{64})`", pre)
    check("C code fingerprint", "plan fingerprint = code now", bool(stated) and stated.group(1) == fp,
          f"plan {stated.group(1)[:16] if stated else 'missing'}..., code {fp[:16]}...")
    for doc in ("README.md", "prereg/OSF_SUBMISSION_GUIDE.md", "docs/INTRODUCTION.md", "CHANGELOG.md"):
        txt = (ROOT / doc).read_text(encoding="utf-8")
        found = set(re.findall(r"\b[0-9a-f]{64}\b", txt))
        if found:
            check("C code fingerprint", f"{doc} names the current fingerprint", fp in found)

    # ---------------------------------------------------------------- D. runs disclosed
    named = set(re.findall(r"`(\d{8}T\d{6}Z_[A-Za-z0-9_]+)`", pre))
    runs = {p.name for p in (ROOT / "runs").iterdir() if p.is_dir() and re.match(r"\d{8}T\d{6}Z_", p.name)}
    idx = ROOT / "runs" / "index.csv"
    if idx.exists():  # runs that were deleted and repeated still have a row here and must be disclosed too
        import csv
        with open(idx, newline="") as fh:
            runs |= {row["run_id"] for row in csv.DictReader(fh) if row.get("run_id")}
    for r in sorted(named):
        check("D runs", f"run named in the plan exists on disk or in runs/index.csv: {r}", r in runs)
    for r in sorted(runs - named):
        check("D runs", f"run on disk is disclosed in the plan: {r}", False, "add it to section 2.3")
    for r in sorted(runs & named):
        fpf = ROOT / "runs" / r / "RUN_FINGERPRINT.txt"
        if fpf.exists():
            v = re.search(r"SHA256SUMS: ([0-9a-f]{64})", fpf.read_text())
            if v and v.group(1)[:8] in pre:
                check("D runs", f"fingerprint of {r} matches the plan", v.group(1) in pre)
    for r in sorted(runs):
        man = ROOT / "runs" / r / "manifest.json"
        if man.exists():
            j = json.loads(man.read_text())
            last = str(j.get("data_last_month") or j.get("summary", {}).get("data", {}).get("last_month") or "")
            summ = ROOT / "runs" / r / "tables" / "summary.json"
            if summ.exists():
                last = json.loads(summ.read_text()).get("data", {}).get("last_month", last)
            if last:
                check("D runs", f"{r}: no month from 2020 on", str(last)[:7] <= "2019-12", f"last month {str(last)[:7]}")

    # ---------------------------------------------------------------- E. blanks
    for b in re.findall(r"\[FILL[^\]]*\]", pre):
        check("E blanks", f"open blank in the plan: {b}", False, level="TODO")
    lock = yaml.safe_load((ROOT / "config/prereg_lock.yaml").read_text())
    empty = [k for k, v in lock.items() if not v]
    check("E blanks", "config/prereg_lock.yaml filled (only after OSF submission)", not empty, ", ".join(empty), level="TODO")

    # ---------------------------------------------------------------- F. authorship and no e-mail
    docs = [p for p in ROOT.rglob("*") if p.is_file() and p.suffix in {".md", ".py", ".yaml", ".yml", ".cff", ".txt", ".js", ".toml", ".bat", ".sh", ".html", ".json"}
            and not any(part in {"data", "runs", "live", "node_modules", ".pytest_cache", "__pycache__"} for part in p.relative_to(ROOT).parts)]
    docs += [ROOT / "LICENSE", ROOT / "Dockerfile"]
    mails = {}
    for p in docs:
        try:
            txt = p.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue
        hits = set(EMAIL.findall(txt)) - EMAIL_OK
        if hits:
            mails[str(p.relative_to(ROOT))] = sorted(hits)
    check("F authorship", "no e-mail address in any project file", not mails, json.dumps(mails)[:300])
    must = ["README.md", "CITATION.cff", "LICENSE", "AUTHORS.yaml", "prereg/preregistration.md", "docs/PROJECT_BRIEF.md",
            "docs/INTRODUCTION.md", "docs/IMPACT.md", "docs/DATA_CARD.md", "docs/MODEL_CARD.md", "docs/LIVE_PROTOCOL.md",
            "docs/EXPLORATORY_RESULTS.md", "prereg/OSF_SUBMISSION_GUIDE.md", "paper/draft.md"]
    for f in must:
        txt = (ROOT / f).read_text(encoding="utf-8")
        ok = ORCID in txt and (NAME in txt or ("KEYUR SHAILESHKUMAR" in txt and "PATEL" in txt))
        note = BRUNEL_NOTE in txt or f in ("CITATION.cff", "AUTHORS.yaml", "LICENSE")
        check("F authorship", f"{f}: name, ORCID and Brunel note", ok and note)
    code = [p for p in (ROOT / "src").rglob("*.py")] + [p for p in (ROOT / "tools").glob("*.py")] + [p for p in (ROOT / "tests").glob("*.py")]
    bad = [str(p.relative_to(ROOT)) for p in code if NAME not in p.read_text(encoding="utf-8")[:600]]
    check("F authorship", f"author header in all {len(code)} code files", not bad, ", ".join(bad[:5]))
    cff = yaml.safe_load((ROOT / "CITATION.cff").read_text())
    a0 = (cff.get("authors") or [{}])[0]
    check("F authorship", "CITATION.cff author fields", a0.get("given-names") == "KEYUR SHAILESHKUMAR" and a0.get("family-names") == "PATEL"
          and ORCID in str(a0.get("orcid", "")) and len(cff.get("authors", [])) == 1)
    check("F authorship", "AI-use statement in README and plan", "AI assistant" in (ROOT / "README.md").read_text() and "Use of AI tools" in pre)

    # ---------------------------------------------------------------- G. zips
    if zips:
        sums = zips / "SHA256SUMS_zips.txt"
        lines = [ln.split() for ln in sums.read_text().splitlines() if ln.strip()] if sums.exists() else []
        for h, name in lines:
            p = zips / name
            if not p.exists():
                check("G zips", f"{name} present", False, "listed in SHA256SUMS_zips.txt but missing", level="WARN")
                continue
            d = hashlib.sha256()
            with open(p, "rb") as fh:
                for chunk in iter(lambda: fh.read(1 << 20), b""):
                    d.update(chunk)
            check("G zips", f"{name} matches its SHA-256", d.hexdigest() == h, f"{d.hexdigest()[:16]}...")

    # ---------------------------------------------------------------- report
    fails = [r for r in results if r["status"] == "FAIL"]
    for r in results:
        mark = {"ok": "ok  ", "FAIL": "FAIL", "TODO": "TODO", "WARN": "WARN"}[r["status"]]
        print(f"[{mark}] {r['group']}: {r['check']}" + (f"  ({r['detail']})" if r["detail"] and r["status"] != "ok" else ""))
    print(f"\n{sum(r['status'] == 'ok' for r in results)} ok, {len(fails)} failed, "
          f"{sum(r['status'] == 'TODO' for r in results)} to do, {sum(r['status'] == 'WARN' for r in results)} warnings")
    if out_json:
        out_json.write_text(json.dumps({"results": results}, indent=1), encoding="utf-8")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
