# EARLY-ACT KP26: open, preregistered early warning of food price spikes worldwide
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: MIT
"""Audit trail: every fallback, failed fit, rejected AI sentence and guard result is written down.

Nothing is hidden: the manifest and every report count these entries.
"""
from __future__ import annotations

import datetime as dt
import json
from collections import Counter
from pathlib import Path

_PATH: Path | None = None
_COUNTS: Counter = Counter()


def start(path: Path) -> None:
    global _PATH
    _PATH = Path(path)
    _PATH.parent.mkdir(parents=True, exist_ok=True)
    _COUNTS.clear()


def log(kind: str, **info) -> None:
    _COUNTS[kind] += 1
    rec = {"time": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "kind": kind, **info}
    if _PATH is not None:
        with open(_PATH, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec, default=str) + "\n")


def counts() -> dict:
    return dict(_COUNTS)
