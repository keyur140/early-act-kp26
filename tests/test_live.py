# EARLY-ACT KP26: open, preregistered early warning of food price spikes worldwide
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""A published live issue refuses to be scored after any change (tamper evidence)."""
import pytest

from earlyact import live
from earlyact.integrity import write_sha256sums


def test_tampered_issue_refused(tmp_path, monkeypatch):
    monkeypatch.setattr(live, "LIVE", tmp_path)
    f = tmp_path / "issues" / "2027-01"
    f.mkdir(parents=True)
    (f / "forecasts_all_models.csv").write_text("series_id\nx\n")
    write_sha256sums(f)
    (f / "forecasts_all_models.csv").write_text("series_id\ny\n")
    with pytest.raises(SystemExit):
        live.score("2027-01", None, {}, {})


def test_practice_issues_are_kept_apart(tmp_path, monkeypatch):
    monkeypatch.setattr(live, "LIVE", tmp_path)
    assert live._issues_dir(True) == tmp_path / "practice"
    assert live._issues_dir(False) == tmp_path / "issues"
    assert live._scores_dir(True) != live._scores_dir(False)


def test_country_equal_check_reported():
    import numpy as np
    from earlyact.stats_tests import paired_less, tost_range
    rng = np.random.default_rng(0)
    c = np.repeat(list("ABCDE"), 40)
    a, b = rng.normal(0.9, 0.1, 200), rng.normal(1.0, 0.1, 200)
    r = paired_less(a, b, c, 199, 1)
    assert r["country_equal_mean_diff"] < 0 and r["countries_better"] >= 4
    t = tost_range(rng.binomial(1, 0.8, 200).astype(float), c, 0.75, 0.85, 199, 1)
    assert "country_equal_estimate" in t and t["n_clusters"] == 5
