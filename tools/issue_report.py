# EARLY-ACT KP26: open, preregistered early warning of food price spikes worldwide
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Plain-language report of one sealed issue: what the sealed forecasts say, before any outcome is known.

usage: python tools/issue_report.py <sealed-issue-folder> [--pdf] [--osf URL]

Writes live/reports/<tag>.md, live/reports/<tag>_warnings.csv (every red warning of the main model) and, with
--pdf, live/reports/<tag>.pdf. The sealed folder is only read (its SHA256SUMS is checked first) and never changed.
Every number is computed here from forecasts.csv and the manifest; nothing is typed by hand. Outside the code
fingerprint. Descriptive only: scores come later under the vintage rule (docs/LIVE_PROTOCOL.md).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "live" / "reports"
REPO = "https://github.com/keyur140/early-act-kp26"
M7 = "M7_ensemble_conformal"


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def check_seal(folder: Path) -> None:
    for line in (folder / "SHA256SUMS").read_text().splitlines():
        want, name = line.split(maxsplit=1)
        if sha256(folder / name.strip()) != want:
            raise SystemExit(f"{name} does not match SHA256SUMS: the sealed issue was changed. Stop.")


def pct(x: float) -> str:
    return f"{(np.exp(x) - 1) * 100:+.1f}%"


def n(x) -> str:
    return f"{int(x):,}"


def score_date(target: pd.Timestamp) -> str:
    first = target + pd.DateOffset(months=3)       # snapshot fetched on/after the 1st of T + 3 months
    return f"{first:%b %Y}"


def build(folder: Path, osf_arg: str | None = None) -> tuple[str, pd.DataFrame, str]:
    check_seal(folder)
    man = json.loads((folder / "issue_manifest.json").read_text())
    root = (folder / "ISSUE_ROOT.txt").read_text().splitlines()
    cfg = yaml.safe_load((ROOT / "config" / "config.yaml").read_text())
    trig = float(cfg["warning"]["trigger_probability"]) if "warning" in cfg else 0.5
    tl = next((v for v in [cfg.get("site", {}).get("traffic_light"), cfg.get("report", {}).get("traffic_light")] if v),
              {"green_below": 0.2, "red_from": 0.5})
    green, red = float(tl["green_below"]), float(tl["red_from"])
    practice = bool(man.get("practice"))
    month = man["issue_month"]
    tag = f"{'practice' if practice else 'live'}-{month}"
    src = ROOT / "live" / "snapshots" / f"{Path(man['data_snapshot']['path']).name}_sources.json"
    src = json.loads(src.read_text()) if src.exists() else {}
    if src and src["snapshot_sha256"] != man["data_snapshot"]["snapshot_sha256"]:
        raise SystemExit("The sources note belongs to another snapshot. Stop.")
    osf = folder.parent / f"{folder.name}_osf_registration.json"
    osf_url = osf_arg or (json.loads(osf.read_text()).get("url") if osf.exists() else None)

    fc = pd.read_csv(folder / "forecasts.csv", parse_dates=["origin", "target_month"])
    m = fc[fc["model"] == M7].copy()
    m["warn"] = m["p_spike"] >= trig
    m["light"] = np.where(m["p_spike"] >= red, "red", np.where(m["p_spike"] < green, "green", "amber"))
    hs = sorted(m["h"].unique())
    main_h = 3 if 3 in hs else hs[0]
    hm = m[m["h"] == main_h]

    L: list[str] = []
    a = man["authors"][0]
    kind = "PRACTICE issue (never counted)" if practice else "counted live issue"
    L += [f"# EARLY-ACT KP26 issue {month}: what the sealed forecasts say", "",
          f"**Author:** {a['name']} · ORCID {a['orcid']} · KP26 Research Lab, London, UK",
          f"**Issue:** {month}, {kind} · data up to {man['origin_month']} · sealed {man['created_utc'][:16].replace('T', ' ')} UTC",
          f"**Preregistration:** https://doi.org/{man['prereg_lock']['osf_registration_doi']}"
          + (f" · **This issue on OSF:** {osf_url}" if osf_url else ""), "",
          f"*Made by `tools/issue_report.py` from the sealed files. Every number below comes from `forecasts.csv` "
          f"of this issue; nothing is typed by hand.*", ""]
    L += ["> **In easy words:** once a month EARLY-ACT seals forecasts of food prices in thousands of markets "
          "before the real prices exist, so nobody can change them later. This report says what the sealed forecasts "
          "predict. It is **not** a result yet: each forecast is checked against the real price only once that price "
          "is final (two full months after the target month)." , ""]
    if practice:
        L += ["> **Practice note:** this is the rehearsal issue. It is never counted in the registered test. It shows "
              "that the routine works from start to end.", ""]

    L += ["## Highlights", ""]
    hl = [f"**{n(m['series_id'].nunique())}** market series sealed: **{n(m['market_id'].nunique())}** markets, "
          f"**{n(m['iso3'].nunique())}** countries, **{n(m['commodity'].nunique())}** foods, each forecast "
          f"{', '.join(str(h) for h in hs)} months ahead ({n(len(fc))} forecast rows over {fc['model'].nunique()} models)."]
    for h in hs:
        g = m[m["h"] == h]
        hl.append(f"{h} month{'s' if h > 1 else ''} ahead ({g['target_month'].iloc[0]:%b %Y}): "
                  f"**{n(g['warn'].sum())}** red warning{'s' if g['warn'].sum() != 1 else ''} "
                  f"({g['warn'].mean() * 100:.2f}% of series); average spike chance {g['p_spike'].mean() * 100:.1f}%.")
    ind = hm[hm["iso3"] == "IND"]
    if len(ind):
        hl.append(f"India: {n(ind['series_id'].nunique())} series; {n(ind['warn'].sum())} red warnings at "
                  f"{main_h} months, {n(m[(m['iso3'] == 'IND') & m['warn']].shape[0])} over all horizons.")
    L += [f"- {x}" for x in hl] + [""]

    L += ["## Seal", "", "| Item | Value |", "|---|---|",
          f"| SHA-256 of SHA256SUMS | `{root[1].split(':', 1)[1].strip()}` |",
          f"| Merkle root | `{root[2].split(':', 1)[1].strip()}` |",
          f"| Code fingerprint | `{man['code_sha256']}` |",
          f"| Data snapshot fingerprint | `{man['data_snapshot']['snapshot_sha256']}` |",
          f"| GitHub release | [{tag}]({REPO}/releases/tag/{tag}) |"]
    if osf_url:
        L.append(f"| OSF registration | {osf_url} |")
    L += ["", "Check it yourself: download the release zip, unzip it, and run `sha256sum -c SHA256SUMS` "
          "inside the folder (see `REPRODUCE.md`).", ""]

    L += [f"## Forecasts by horizon (main model M7)", "",
          "| Months ahead | Target month | Series | Red (spike chance ≥ 50%) | Amber (20% to 50%) | Green (< 20%) | "
          "Average spike chance | Typical price change (median) | Typical 80% range | Scored from |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for h in hs:
        g = m[m["h"] == h]
        t = g["target_month"].iloc[0]
        L.append(f"| {h} | {t:%b %Y} | {n(len(g))} | {n((g['light'] == 'red').sum())} | "
                 f"{n((g['light'] == 'amber').sum())} | {n((g['light'] == 'green').sum())} | "
                 f"{g['p_spike'].mean() * 100:.1f}% | {pct(g['q0.5'].median())} | "
                 f"{pct(g['q0.1'].median())} to {pct(g['q0.9'].median())} | {score_date(t)} |")
    L += ["", "Price changes are against the last known price of each series. \"Typical\" is the median over all "
          "series. A red warning is the registered trigger (spike chance at least 50%); a spike is a rise of at least "
          "one usual spread above normal. \"Scored from\" is the first monthly routine (the 10th) that may score "
          "that horizon under the vintage rule.", ""]

    w = m[m["warn"]]
    if len(w):
        L += [f"## Where the red warnings are", ""]
        by = (w.groupby(["h", "iso3"]).size().unstack(0, fill_value=0))
        by["all"] = by.sum(axis=1)
        by = by.sort_values(["all"] + [c for c in by.columns if c != "all"], ascending=False).head(15)
        L += ["| Country | " + " | ".join(f"{h} mo" for h in by.columns if h != "all") + " | All horizons |",
              "|---|" + "---|" * len(by.columns)]
        for iso, r in by.iterrows():
            L.append(f"| {iso} | " + " | ".join(n(r[h]) for h in by.columns if h != "all") + f" | {n(r['all'])} |")
        L += ["", f"Top 15 countries by number of red warnings. The full list ({n(len(w))} warnings) is in "
              f"[`{tag}_warnings.csv`]({tag}_warnings.csv).", ""]
        foods = w.groupby("commodity").size().sort_values(ascending=False).head(10)
        L += ["Foods with the most red warnings (all horizons): "
              + "; ".join(f"{c} ({n(k)})" for c, k in foods.items()) + ".", ""]
        if main_h in w["h"].values:
            top = w[w["h"] == main_h].sort_values("p_spike", ascending=False)
            L += [f"### Every red warning at {main_h} months (the main test horizon)", "",
                  "| Country | Market id | Food | Spike chance | Median change | 80% range |", "|---|---|---|---|---|---|"]
            for _, r in top.iterrows():
                L.append(f"| {r['iso3']} | {r['market_id']} | {r['commodity']} | {r['p_spike'] * 100:.0f}% | "
                         f"{pct(r['q0.5'])} | {pct(r['q0.1'])} to {pct(r['q0.9'])} |")
            L.append("")
    if len(ind):
        wi = m[(m["iso3"] == "IND") & m["warn"]]
        L += ["## India", "",
              f"{n(ind['series_id'].nunique())} Indian market series are in this issue. At {main_h} months the "
              f"average spike chance is {ind['p_spike'].mean() * 100:.1f}% and there are {n(ind['warn'].sum())} red "
              f"warnings."
              + (f" Over all horizons there are {n(len(wi))}: " + "; ".join(
                  f"{r['commodity']} (market {r['market_id']}, {r['h']} months, {r['p_spike'] * 100:.0f}%)"
                  for _, r in wi.sort_values(['h', 'p_spike'], ascending=[True, False]).iterrows()) + "."
                 if len(wi) else ""), ""]

    out_rows = fc[fc["model"] == M7]["y"].notna()
    L += ["## Honest notes", ""]
    L += ["> **Honest note:** red warnings were weak in the hidden-years test (Stage A): they came before only a "
          "small share of real spikes, and the registered results say so. Read a red warning as \"watch this "
          "market\", not as a promise. Missing a spike is likely; false alarms happen too.", ""]
    if out_rows.any():
        L += [f"- For {n(out_rows.sum())} series the sealed file already carries a value in the outcome column "
              f"(`y`, 1 month ahead only), because some {m[m['h'] == 1]['target_month'].iloc[0]:%B %Y} prices "
              "were already published when the data were fetched. The models never use it: they are trained only on "
              "outcomes known at the data month, and scoring uses a later snapshot under the vintage rule "
              "(`ISSUES.md` #26). This report does not use it either."]
    L += ["- Nothing here is a hit, a miss or a skill number. Those appear in "
          f"[`live/LIVE_RESULTS.md`]({REPO}/blob/main/live/LIVE_RESULTS.md) as each horizon becomes scorable.",
          "- Data: WFP market prices (Humanitarian Data Exchange) and the open sources listed in `docs/DATA_CARD.md`.",
          "- Rainfall source of this issue: " + (f"**{src['rain_source']}**." if src else "not recorded.")
          + (f" {src['note']}" if src.get("note") else "")
          + " The registered rule is CHIRPS, or NASA POWER for all places if any CHIRPS month cannot be read (never mixed).",
          ""]
    return "\n".join(L), w, tag


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("folder", type=Path)
    ap.add_argument("--pdf", action="store_true")
    ap.add_argument("--osf", help="URL of this issue's OSF registration (default: read <folder>_osf_registration.json)")
    a = ap.parse_args()
    md, warn, tag = build(a.folder, a.osf)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{tag}.md").write_text(md, encoding="utf-8")
    cols = ["iso3", "market_id", "commodity", "series_id", "h", "target_month", "p_spike", "q0.1", "q0.5", "q0.9"]
    warn[cols].sort_values(["h", "p_spike"], ascending=[True, False]).to_csv(OUT / f"{tag}_warnings.csv", index=False)
    print("written", OUT / f"{tag}.md", "and", f"{tag}_warnings.csv", f"({len(warn)} warnings)")
    if a.pdf:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import make_docs_pdfs as mk  # noqa: E402
        from reportlab.lib.pagesizes import A4, landscape
        from reportlab.lib.units import cm
        from reportlab.platypus import SimpleDocTemplate
        dst = OUT / f"{tag}.pdf"
        label = "ISSUE REPORT"
        doc = SimpleDocTemplate(str(dst), pagesize=A4, leftMargin=mk.MARGIN, rightMargin=mk.MARGIN,
                                topMargin=1.5 * cm, bottomMargin=1.7 * cm, title=md.splitlines()[0][2:],
                                author="KEYUR SHAILESHKUMAR PATEL", subject="EARLY-ACT KP26",
                                creator="EARLY-ACT KP26 tools/issue_report.py")
        deco = mk.decorate(label)
        doc.build(mk.render(md, OUT, label), onFirstPage=deco, onLaterPages=deco)
        print("written", dst)


if __name__ == "__main__":
    main()
