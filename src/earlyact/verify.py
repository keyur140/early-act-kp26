# EARLY-ACT KP26: open, preregistered early warning of food price spikes worldwide
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: MIT
"""Triple verification of a finished run (MEWS design).

Layer 1  number provenance: every number printed in the PDF report is re-read from summary.json.
Layer 2  independent recomputation: WIS a second way (pinball form), AUC with scikit-learn, Brier from
         scratch, Holm with statsmodels, coverage from scratch.
Layer 3  re-execution: one seeded block of the backtest is re-run and must give identical forecasts
         (done inside the run, result stored in tables/reexecution.json).
Plus     SHA-256 of every file against SHA256SUMS.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from .integrity import verify_sha256sums
from .metrics import wis_from_pinball


def layer1(run: Path) -> dict:
    prov = json.loads((run / "reports" / "number_provenance.json").read_text())
    summ = json.loads((run / "tables" / "summary.json").read_text())
    bad = []
    for e in prov:
        v = summ
        try:
            for k in e["path"].split("."):
                v = v[int(k)] if isinstance(v, list) else v[k]
        except Exception:  # noqa: BLE001
            bad.append(e["path"])
            continue
        a, b = e["value"], v
        if isinstance(a, (int, float)) and isinstance(b, (int, float)):
            if not (np.isclose(a, b, equal_nan=True)):
                bad.append(e["path"])
        elif a != b and not (a is None and b is None):
            bad.append(e["path"])
    return {"name": "number provenance", "passed": not bad, "checked": len(prov), "mismatches": bad[:20]}


def layer2(run: Path, cfg: dict) -> list[dict]:
    from sklearn.metrics import roc_auc_score
    from statsmodels.stats.multitest import multipletests
    qs = np.asarray(cfg["quantiles"])
    bt = pd.read_csv(run / "tables" / "forecasts_backtest.csv.gz")
    out = []
    ok = bt["y"].notna()
    Q = bt.loc[ok, [f"q{t:g}" for t in qs]].to_numpy()
    w2 = wis_from_pinball(Q, bt.loc[ok, "y"].to_numpy(), qs)
    out.append({"name": "WIS recomputed (pinball form)", "passed": bool(np.allclose(w2, bt.loc[ok, "wis"], rtol=1e-4, atol=1e-7)),
                "checked": int(ok.sum())})
    y = bt.loc[ok, "y"].to_numpy()
    c80 = ((y >= bt.loc[ok, "q0.1"]) & (y <= bt.loc[ok, "q0.9"])).astype(float)
    mism = int((c80 != bt.loc[ok, "cov80"].to_numpy()).sum())
    out.append({"name": "80% coverage recomputed", "passed": mism <= max(1, int(1e-5 * ok.sum())),
                "checked": int(ok.sum()), "boundary_rounding_mismatches": mism})
    sp = bt.dropna(subset=["spike"])
    out.append({"name": "Brier recomputed", "passed": bool(np.allclose((sp["p_spike"] - sp["spike"]) ** 2, sp["brier"], atol=1e-9, rtol=1e-6)),
                "checked": len(sp)})
    lad = pd.read_csv(run / "tables" / "ladder.csv")
    bad = []
    for _, r in lad.iterrows():
        d = sp[(sp["model"] == r["model"]) & (sp["h"] == r["h"])]
        if d["spike"].nunique() == 2 and np.isfinite(r["auc"]):
            if not np.isclose(roc_auc_score(d["spike"], d["p_spike"]), r["auc"], atol=1e-4):
                bad.append(f"{r['model']} h{r['h']}")
    out.append({"name": "AUC recomputed (scikit-learn)", "passed": not bad, "mismatches": bad, "checked": len(lad)})
    hyp = pd.read_csv(run / "tables" / "hypotheses.csv")
    t = hyp.dropna(subset=["p"])
    if len(t):
        adj = multipletests(t["p"].to_numpy(), method="holm")[1]
        out.append({"name": "Holm recomputed (statsmodels)", "passed": bool(np.allclose(adj, t["p_holm"].to_numpy())),
                    "checked": len(t)})
    return out


def verify_run(run: Path, cfg: dict) -> dict:
    run = Path(run)
    checks = []
    try:
        checks.append(layer1(run))
    except FileNotFoundError:
        checks.append({"name": "number provenance", "passed": None, "note": "no report in this run"})
    try:
        checks.extend(layer2(run, cfg))
    except FileNotFoundError:
        checks.append({"name": "recomputation", "passed": None, "note": "no backtest table in this run"})
    rx = run / "tables" / "reexecution.json"
    if rx.exists():
        checks.append(json.loads(rx.read_text()))
    applicable = [c for c in checks if c.get("passed") is not None]
    res = {"checks": checks, "passed": sum(bool(c["passed"]) for c in applicable), "applicable": len(applicable),
           "not_applicable": len(checks) - len(applicable)}
    if (run / "SHA256SUMS").exists():
        res["sha256"] = verify_sha256sums(run)
    return res
