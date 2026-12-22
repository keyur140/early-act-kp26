# EARLY-ACT KP26: open, preregistered early warning of food price spikes worldwide
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# SPDX-License-Identifier: AGPL-3.0-only
"""Temporary test: can this computer read CHIRPS with the registered reader, and how fast?"""
import random
import sys
import time

sys.path.insert(0, "src")
from earlyact.data import sources as s

s._gdal_env()
random.seed(1)
pts = [(round(random.uniform(-90, 140) / .05) * .05, round(random.uniform(-35, 38) / .05) * .05) for _ in range(3000)]
for y, m in ((1990, 1), (2015, 6), (2026, 10)):
    t = time.time()
    k, v, e = s._chirps_month(y, m, pts)
    print(k, f"{time.time() - t:.1f} s", e or f"ok sum {sum(x for x in v if x == x):.3f}", flush=True)
