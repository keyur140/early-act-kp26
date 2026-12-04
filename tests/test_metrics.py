# EARLY-ACT KP26: open, preregistered early warning of food price spikes worldwide
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Known-answer checks for every scorer (lesson from ROF: each scorer must reproduce a hand-computed value)."""
import numpy as np
import pandas as pd

from earlyact.metrics import (auc, average_precision, coverage, ndcg_at_k, pinball, relative_economic_value,
                              warning_table, wis, wis_from_pinball)

QS = [0.025, 0.05, 0.1, 0.25, 0.5, 0.75, 0.9, 0.95, 0.975]


def test_pinball_known_answer():
    assert np.isclose(pinball(np.array([1.0]), np.array([3.0]), 0.9)[0], 1.8)
    assert np.isclose(pinball(np.array([3.0]), np.array([1.0]), 0.9)[0], 0.2)


def test_wis_two_forms_agree_and_known_answer():
    rng = np.random.default_rng(0)
    q = np.sort(rng.normal(size=(500, 9)), axis=1)
    y = rng.normal(size=500)
    assert np.allclose(wis(q, y, QS), wis_from_pinball(q, y, QS))
    # A perfect point forecast (all quantiles equal to y) has WIS 0.
    assert np.allclose(wis(np.tile(y[:, None], 9), y, QS), 0)


def test_coverage():
    q = np.tile(np.array(QS) - 0.5, (2, 1))
    assert coverage(q, np.array([0.0, 1.0]), QS, 0.8).tolist() == [1.0, 0.0]


def test_auc_ap_known_answers():
    p = np.array([0.9, 0.8, 0.3, 0.1])
    o = np.array([1, 0, 1, 0])
    assert np.isclose(auc(p, o), 0.75)
    assert np.isclose(average_precision(p, o), (1 + 2 / 3) / 2)


def test_warning_table_and_value():
    p = np.array([0.9, 0.6, 0.2, 0.1])
    o = np.array([1, 0, 1, 0])
    w = warning_table(p, o, 0.5)
    assert (w["hits"], w["false_alarms"], w["misses"], w["correct_quiet"]) == (1, 1, 1, 1)
    perfect = relative_economic_value(o.astype(float), o, [0.3])[0]["value"]
    assert np.isclose(perfect, 1.0)


def test_ndcg_perfect_and_worst():
    df = pd.DataFrame({"origin": [1] * 4, "s": [4, 3, 2, 1], "o": [1, 1, 0, 0]})
    assert np.isclose(ndcg_at_k(df, "s", "o", 2)["ndcg"].iloc[0], 1.0)
    df["s"] = [1, 2, 3, 4]
    assert ndcg_at_k(df, "s", "o", 2)["ndcg"].iloc[0] == 0.0
