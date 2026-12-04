# EARLY-ACT KP26: open, preregistered early warning of food price spikes worldwide
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Past-only normals (MEWS issue 12) and the locked period."""
import numpy as np
import pandas as pd

from earlyact.config import load_config, lock_start
from earlyact.features import build_design
from earlyact.synthetic import apply_lock, make_world


def test_lock_removes_locked_months():
    cfg = load_config()
    w = apply_lock(make_world("W1_planted", 3, n_countries=3, markets_per_country=2), lock_start(cfg))
    for k in ("prices", "fx", "rain", "conflict", "global"):
        assert (w[k]["month"] < lock_start(cfg)).all()


def test_rain_normal_uses_earlier_years_only():
    cfg = load_config()
    w = apply_lock(make_world("W1_planted", 3, n_countries=3, markets_per_country=2), lock_start(cfg))
    d1 = build_design(w, cfg)
    # Make every rainfall value in 2015 onward absurd; anomalies for 2010 must not change.
    w2 = dict(w)
    r = w["rain"].copy()
    r.loc[r["month"] >= "2015-01-01", "rain_mm"] = 1e6
    w2["rain"] = r
    d2 = build_design(w2, cfg)
    a = d1[d1["origin"].dt.year == 2010].set_index(["series_id", "origin"])["rain_z3"]
    b = d2[d2["origin"].dt.year == 2010].set_index(["series_id", "origin"])["rain_z3"]
    assert np.allclose(a, b.reindex(a.index), equal_nan=True)


def test_spike_threshold_known_at_origin():
    cfg = load_config()
    w = apply_lock(make_world("W2_null", 5, n_countries=2, markets_per_country=2), lock_start(cfg))
    d = build_design(w, cfg)
    h = cfg["target"]["primary_horizon"]
    ok = d.dropna(subset=[f"y_{h}"])
    recon = (ok[f"y_{h}"] >= ok[f"spike_thr_{h}"]).astype(float)
    assert (recon == ok[f"spike_{h}"]).all()


def test_climatology_is_own_past_spike_rate():
    """M2's spike chance (issue log #8): the series' own past spike rate, counting only outcomes known at L.
    With no shrinkage and no minimum history, it must equal k/n computed by hand from the design rows."""
    cfg = load_config({"unit": {"min_history_months": 0}, "models": {"climatology_prior_months": 0}})
    w = apply_lock(make_world("W2_null", 5, n_countries=2, markets_per_country=2), lock_start(cfg))
    d = build_design(w, cfg).sort_values(["series_id", "origin"])
    h = cfg["target"]["primary_horizon"]
    checked = 0
    for _, s in d.groupby("series_id"):
        for L in s["origin"].iloc[[len(s) // 2, -1]]:
            past = s[s["origin"] + pd.DateOffset(months=h) <= L][f"spike_{h}"].dropna()
            if len(past) == 0:
                continue
            got = float(s.loc[s["origin"] == L, f"clim_p_{h}"].iloc[0])
            assert abs(got - past.mean()) < 1e-12
            checked += 1
    assert checked >= 4
    # with the shrinkage on, every value is a proper probability
    d2 = build_design(w, load_config())
    assert d2[f"clim_p_{h}"].dropna().between(0, 1).all()


def test_climatology_differs_between_series():
    cfg = load_config()
    w = apply_lock(make_world("W1_planted", 3, n_countries=3, markets_per_country=3), lock_start(cfg))
    d = build_design(w, cfg)
    last = d[d["origin"] == d["origin"].max()]
    assert last[f"clim_p_{cfg['target']['primary_horizon']}"].nunique() > 1
