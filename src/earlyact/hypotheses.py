# EARLY-ACT KP26: open, preregistered early warning of food price spikes worldwide
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: MIT
"""Evaluate the preregistered hypotheses (config/hypotheses.yaml) on a table of scored forecasts."""
from __future__ import annotations

import numpy as np
import pandas as pd

from .config import load_yaml
from .stats_tests import holm, paired_less, tost_range


def _paired(bt: pd.DataFrame, m1: str, m2: str, h: int, col: str, cluster: str = "iso3"):
    a = bt[(bt["model"] == m1) & (bt["h"] == h)].set_index(["series_id", "origin"])
    b = bt[(bt["model"] == m2) & (bt["h"] == h)].set_index(["series_id", "origin"])
    j = a[[col, cluster]].join(b[[col]], rsuffix="_b", how="inner").dropna()
    return j[col].to_numpy(), j[f"{col}_b"].to_numpy(), j[cluster].to_numpy()


def evaluate(bt: pd.DataFrame, cfg: dict, seed: int | None = None, cluster: str = "iso3") -> pd.DataFrame:
    """One family of tests at the primary horizon. Resampling is by country (`iso3`); the single-country focus
    check (India) resamples markets instead, because one country cannot be resampled."""
    hyp = load_yaml("hypotheses.yaml")
    h = cfg["target"]["primary_horizon"]
    B = cfg["evaluation"]["bootstrap_resamples"]
    seed = cfg["project"]["master_seed"] if seed is None else seed
    rows = []
    for i, (hid, spec) in enumerate(hyp["hypotheses"].items()):
        kind = spec["kind"]
        r = {"id": hid, "text": spec["text"], "kind": kind}
        if kind in ("wis_less", "brier_less"):
            col = "wis" if kind == "wis_less" else "brier"
            if not ((bt["model"] == spec["model"]).any() and (bt["model"] == spec["comparator"]).any()):
                r.update({"testable": False, "reason": "model not run (for example no rainfall data)"})
            else:
                a, b, cl = _paired(bt, spec["model"], spec["comparator"], h, col, cluster)
                r.update(paired_less(a, b, cl, B, seed + i))
                r["comparison"] = f"{spec['model']} vs {spec['comparator']} ({col.upper()})"
        elif kind == "coverage_equivalence":
            d = bt[(bt["model"] == spec["model"]) & (bt["h"] == h)]
            m = cfg["evaluation"]["coverage_equivalence_margin"]
            lvl = spec["level"]
            r.update(tost_range(d[f"cov{int(lvl * 100)}"].to_numpy(), d[cluster].to_numpy(), lvl - m, lvl + m, B, seed + i))
            r["comparison"] = f"{spec['model']} {int(lvl * 100)}% range coverage in [{lvl - m:.2f}, {lvl + m:.2f}]"
        rows.append(r)
    df = pd.DataFrame(rows)
    adj = holm({r["id"]: r.get("p") for r in rows if r.get("testable")})
    df["p_holm"] = df["id"].map(adj)
    alpha = hyp["family_alpha"]

    def verdict(r):
        if not r.get("testable", False):
            return "not testable"
        ok = r["p_holm"] < alpha
        if r["kind"] != "coverage_equivalence":
            ok = ok and r.get("mean_diff", 0) < 0
        return "supported" if ok else "not supported"
    df["verdict"] = df.apply(verdict, axis=1)

    def ce_verdict(r):   # pre-specified country-equal check (not in the Holm family)
        p = r.get("country_equal_p")
        if not r.get("testable", False) or p is None or not np.isfinite(p):
            return "not available"
        ok = p < alpha
        if r["kind"] != "coverage_equivalence":
            ok = ok and r.get("country_equal_mean_diff", 0) < 0
        return "agrees" if (ok == (r["verdict"] == "supported")) else "DISAGREES (see report)"
    df["country_equal_check"] = df.apply(ce_verdict, axis=1) if cluster == "iso3" else "not applicable (one country)"
    df["resampled_by"] = "country" if cluster == "iso3" else "market"
    return df


def focus_check(bt: pd.DataFrame, cfg: dict) -> pd.DataFrame | None:
    """Pre-specified focus-country check (config focus_country, India): the same family on that country only,
    resampling markets. Reported next to the main results, never instead of them."""
    fc = cfg.get("focus_country")
    if not fc or not (bt["iso3"] == fc).any():
        return None
    out = evaluate(bt[bt["iso3"] == fc], cfg, cluster="market_id")
    out.insert(0, "focus_country", fc)
    return out
