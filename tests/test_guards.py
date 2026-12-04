# EARLY-ACT KP26: open, preregistered early warning of food price spikes worldwide
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""The future-data guard passes on clean data and catches a planted leak (W3)."""
from earlyact.config import load_config, lock_start
from earlyact.guards import leakage_audit
from earlyact.synthetic import apply_lock, make_world


def _world():
    cfg = load_config()
    return cfg, apply_lock(make_world("W1_planted", 7, n_countries=4, markets_per_country=3), lock_start(cfg))


def test_guard_passes_on_clean_features():
    cfg, w = _world()
    assert leakage_audit(w, cfg, 1)["passed"]


def test_guard_catches_planted_leak():
    cfg, w = _world()
    r = leakage_audit(w, cfg, 1, inject_leak=True)
    assert not r["passed"]
    assert all("leak_peek" in p["leaky_features"] for p in r["points"])
