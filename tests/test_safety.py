# EARLY-ACT KP26: open, preregistered early warning of food price spikes worldwide
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Safety policy is present, versioned and applied by code (grey light when too uncertain)."""
from earlyact.config import load_config, load_yaml
from earlyact.site import light


def test_policy_rules_present():
    ids = {r["id"] for r in load_yaml("safety_policy.yaml")["rules"]}
    assert {"S1-AGGREGATE-ONLY", "S2-NO-CONFLICT-POINTS", "S4-TRACK-RECORD-ALWAYS", "S6-UNCERTAIN-IS-GREY"} <= ids


def test_grey_when_range_spans_fall_and_spike():
    cfg = load_config()
    assert light(0.6, -0.3, 0.4, 0.2, 0.1, cfg) == "grey"
    assert light(0.6, 0.05, 0.4, 0.2, 0.1, cfg) == "red"
    assert light(0.05, -0.05, 0.1, 0.2, 0.1, cfg) == "green"
