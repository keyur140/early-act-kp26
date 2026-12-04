# EARLY-ACT KP26: open, preregistered early warning of food price spikes worldwide
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Independent checks of the Stage A report, written without the project's own code. Outside the fingerprint.

usage: python tools/stageA_independent_checks.py <snapshot_dir> <registered_dir> <preprint.md> [--out results/stageA/independent_checks.json]

1. Appendix A.1 dates: every country row printed in the report is compared with the run summary, and with the first
   and last month of retail 'cereals and tubers' prices read directly from the raw WFP files (pandas only). A series
   may start later or end earlier than the raw prices (registered filters), never outside them.
2. Holm: the Holm-adjusted p-values in the registered tables are recomputed with statsmodels from the raw p-values.
"""
from __future__ import annotations

import glob
import json
import re
import sys
from pathlib import Path

import pandas as pd
from statsmodels.stats.multitest import multipletests


def dates(raw: Path, reg: Path, md: Path) -> dict:
    parts = []
    for f in sorted(glob.glob(str(raw / "wfp" / "wfp_food_prices_global_*.csv"))):
        d = pd.read_csv(f, usecols=["countryiso3", "date", "category", "priceflag", "pricetype"], dtype=str)
        parts.append(d[(d.category == "cereals and tubers") & (d.pricetype == "Retail")
                       & d.priceflag.isin(["actual", "aggregate", "actual,aggregate"])])
    d = pd.concat(parts)
    d["m"] = d.date.str[:7]
    g = d.groupby("countryiso3")["m"].agg(["min", "max"])
    rows = {r["iso3"]: r for r in json.loads((reg / "tables" / "summary.json").read_text())["data"]["by_country"]}
    printed = {}
    for line in md.read_text(encoding="utf-8").splitlines():
        m = re.match(r"\| (.+?) \| ([A-Z]{3}) \| ([\d,]+) \| ([\d,]+) \| (\d{4}-\d{2}) \| (\d{4}-\d{2}) \|", line)
        if m:
            printed[m[2]] = (m[5], m[6])
    problems = []
    for c, r in rows.items():
        p = printed.get(c)
        if p is None:
            problems.append(f"{c}: not printed")
        elif p != (r["first"][:7], r["last"][:7]):
            problems.append(f"{c}: printed {p} but run summary {(r['first'][:7], r['last'][:7])}")
        elif c not in g.index:
            problems.append(f"{c}: no raw rows")
        elif not (p[0] >= g.loc[c, "min"] and p[1] <= g.loc[c, "max"]):
            problems.append(f"{c}: printed {p} outside raw {(g.loc[c, 'min'], g.loc[c, 'max'])}")
        elif p[0] > p[1]:
            problems.append(f"{c}: first month after last month")
    same = sum(1 for c, p in printed.items() if c in g.index and p == (g.loc[c, "min"], g.loc[c, "max"]))
    return {"name": "Appendix A.1 dates against the run summary and the raw WFP files", "passed": not problems,
            "countries": len(printed), "identical_to_raw_first_and_last": same, "problems": problems,
            "latest_month_printed": max(v[1] for v in printed.values()), "snapshot_last_month": str(g["max"].max())}


def holm(reg: Path) -> dict:
    out, ok = [], True
    for f in sorted((reg / "tables").glob("hypotheses*.csv")):
        h = pd.read_csv(f)
        adj = multipletests(h["p"].to_numpy(), alpha=0.05, method="holm")[1]
        for (_, r), a in zip(h.iterrows(), adj):
            same = abs(a - r["p_holm"]) < 1e-12
            ok &= same
            out.append({"table": f.name, "id": r["id"], "p": float(r["p"]), "p_holm_table": float(r["p_holm"]),
                        "p_holm_statsmodels": float(a), "same": bool(same)})
    return {"name": "Holm recomputed with statsmodels", "passed": bool(ok), "values": out}


if __name__ == "__main__":
    raw, reg, md = map(Path, sys.argv[1:4])
    out = Path(sys.argv[sys.argv.index("--out") + 1]) if "--out" in sys.argv else Path("results/stageA/independent_checks.json")
    res = {"checks": [dates(raw, reg, md), holm(reg)]}
    res["passed"] = all(c["passed"] for c in res["checks"])
    out.write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(json.dumps({c["name"]: c["passed"] for c in res["checks"]}, indent=1))
