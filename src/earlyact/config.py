# EARLY-ACT KP26: open, preregistered early warning of food price spikes worldwide
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: MIT
"""Settings, paths and the locked period."""
from __future__ import annotations

import copy
from pathlib import Path

import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[2]
CONFIG_DIR = ROOT / "config"


def load_yaml(name: str) -> dict:
    with open(CONFIG_DIR / name, encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def load_config(overrides: dict | None = None) -> dict:
    cfg = load_yaml("config.yaml")
    if overrides:
        cfg = deep_update(copy.deepcopy(cfg), overrides)
    return cfg


def deep_update(base: dict, upd: dict) -> dict:
    for k, v in upd.items():
        if isinstance(v, dict) and isinstance(base.get(k), dict):
            deep_update(base[k], v)
        else:
            base[k] = v
    return base


def month(s) -> pd.Timestamp:
    """Normalise anything date-like to the first day of its month."""
    return pd.Timestamp(s).to_period("M").to_timestamp()


def lock_start(cfg: dict) -> pd.Timestamp:
    return month(cfg["periods"]["lock_start"])


def authors() -> dict:
    with open(ROOT / "AUTHORS.yaml", encoding="utf-8") as fh:
        return yaml.safe_load(fh)
