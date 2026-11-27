# EARLY-ACT KP26: open, preregistered early warning of food price spikes worldwide
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: MIT
"""The model ladder. Every model returns forecast quantiles of the h-month change in log price.

M0 persistence            'no change', with each series' own past spread (the main bar to beat)
M1 seasonal naive         'the same change as the same months last year'
M2 drift climatology      each series' own past average change and spread (its usual spike rate)
M3 pooled linear          one ridge regression for all series, with residual quantiles
M4 boosted trees          LightGBM quantile regression, one model per quantile
M5 neural net             a small multi-quantile neural network trained with the pinball loss
M6 ensemble               the average of M3, M4 and M5 quantiles
M7 ensemble + conformal   M6 with its ranges re-sized from its own recent, past-only mistakes

A model must beat the one below it on the same forecasts before its extra complexity counts.
"""
from .core import LADDER, fit_predict_block, spike_probability  # noqa: F401
