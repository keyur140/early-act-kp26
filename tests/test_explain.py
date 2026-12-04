# EARLY-ACT KP26: open, preregistered early warning of food price spikes worldwide
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""The number checker rejects invented numbers; the template always passes; the word scale is fixed."""
from earlyact.explain import check_numbers, prob_word, template

F = {"commodity": "Maize", "market": "Baidoa", "country": "SOM", "target_month": "March 2020", "months_ahead": 3,
     "spike_chance_pct": 72, "spike_word": "likely", "middle_change_pct": 19, "range80_low_pct": 8,
     "range80_high_pct": 32, "signals": ["rainfall over the last 3 months was well below normal for this place"]}


def test_template_passes_number_check():
    assert check_numbers(template(F), F) == []


def test_invented_number_rejected():
    assert check_numbers("Prices may rise 45% because 2 million people moved.", F) == ["45", "2"] or \
        "45" in check_numbers("Prices may rise 45% because 2 million people moved.", F)


def test_word_scale():
    assert prob_word(0.05) == "very unlikely"
    assert prob_word(0.5) == "about as likely as not"
    assert prob_word(0.95) == "very likely"
