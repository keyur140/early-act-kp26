# EARLY-ACT KP26: open, preregistered early warning of food price spikes worldwide
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Model ladder sanity on a fake world: quantiles ordered, conformal keeps the median, spike probability monotone."""
import numpy as np

from earlyact.config import load_config, lock_start
from earlyact.features import build_design
from earlyact.models.core import conformal_adjust, fit_predict_block, spike_probability
from earlyact.synthetic import apply_lock, make_world

QS = np.array([0.025, 0.05, 0.1, 0.25, 0.5, 0.75, 0.9, 0.95, 0.975])


def test_quantiles_sorted_and_deterministic():
    cfg = load_config({"models": {"gbm": {"n_estimators": 20}, "nn": {"epochs": 3}}})
    w = apply_lock(make_world("W1_planted", 11, n_countries=4, markets_per_country=3), lock_start(cfg))
    d = build_design(w, cfg)
    tr, te = d[d["origin"] < "2014-01-01"], d[d["origin"].dt.year == 2015]
    a = fit_predict_block(tr, te, 3, cfg, seed=1)
    b = fit_predict_block(tr, te, 3, cfg, seed=1)
    for k in a:
        assert np.all(np.diff(a[k], axis=1) >= -1e-12), k
        assert np.array_equal(a[k], b[k]), f"{k} not byte-identical on re-run"


def test_conformal_keeps_median():
    rng = np.random.default_rng(0)
    pred = np.sort(rng.normal(size=(50, 9)), axis=1)
    cal = np.sort(rng.normal(size=(300, 9)), axis=1)
    out = conformal_adjust(pred, cal, rng.normal(size=300), np.ones(300), np.ones(50), QS, 100)
    assert np.allclose(out[:, 4], pred[:, 4])


def test_spike_probability_monotone_in_threshold():
    q = np.tile(np.linspace(-1, 1, 9), (3, 1))
    p = spike_probability(q, np.array([-0.5, 0.0, 0.5]), QS)
    assert p[0] > p[1] > p[2]


def test_m2_spike_chance_uses_climatology_and_ties_are_exact():
    import numpy as np
    import pandas as pd
    from earlyact.backtest import model_spike_probability, qcols
    from earlyact.config import load_config
    qs = load_config()["quantiles"]
    q = np.tile(np.linspace(-0.2, 0.2, len(qs)), (3, 1))
    df = pd.DataFrame(q, columns=qcols(qs))
    df["thr"] = 0.1
    df["model"] = ["M2_drift_climatology", "M3_pooled_linear", "M2_drift_climatology"]
    df["clim_p"] = [0.07, 0.5, np.nan]
    p = model_spike_probability(df, qs)
    assert p[0] == 0.07                       # M2 uses its own past spike rate
    assert p[1] == p[2]                       # others (and M2 without a rate) read it from the quantiles
    assert np.all(p == np.round(p, 10))       # rounded, so equal forecasts are exact ties
