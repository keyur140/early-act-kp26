# EARLY-ACT KP26: open, preregistered early warning of food price spikes worldwide
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: MIT
"""The monthly routine's planner and vintage rule (tools/live_cycle.py). No data is read."""
import datetime as dt
import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location("live_cycle", Path(__file__).resolve().parents[1] / "tools" / "live_cycle.py")
lc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lc)
LOCK = {"osf_url": "https://osf.io/8eyxk/", "registered_on": "2026-11-28", "code_sha256": "x"}


def _setup(tmp_path, monkeypatch, lock=LOCK, counted=(), practice=()):
    monkeypatch.setattr(lc, "LIVE", tmp_path)
    monkeypatch.setattr(lc, "_lock", lambda: dict(lock))
    for kind, months in (("issues", counted), ("practice", practice)):
        for m in months:
            (tmp_path / kind / m).mkdir(parents=True)
            (tmp_path / kind / m / "ISSUE_ROOT.txt").write_text("x")


def test_first_live_month_rule():
    assert lc.first_live_month({"registered_on": "2026-11-28"}) == "2027-01"
    assert lc.first_live_month({"registered_on": "2026-12-31"}) == "2027-01"
    assert lc.first_live_month({"registered_on": "2027-01-15"}) == "2027-02"
    assert lc.first_live_month({}) is None


def test_plan_practice_then_counted(tmp_path, monkeypatch):
    _setup(tmp_path, monkeypatch)
    assert lc.plan(dt.date(2026, 11, 28))["mode"] == "none"
    p = lc.plan(dt.date(2026, 12, 10))
    assert p["mode"] == "practice" and p["site_practice"] == "yes"
    assert lc.plan(dt.date(2027, 1, 10))["mode"] == "counted"


def test_plan_never_remakes_and_stops_at_12(tmp_path, monkeypatch):
    months = [lc._add_months("2027-01", k) for k in range(12)]
    _setup(tmp_path, monkeypatch, counted=months[:1], practice=["2026-12"])
    assert lc.plan(dt.date(2027, 1, 20))["mode"] == "none"
    assert lc.plan(dt.date(2026, 12, 20))["mode"] == "none"
    _setup(tmp_path / "b", monkeypatch, counted=months)
    p = lc.plan(dt.date(2028, 1, 10))
    assert p["mode"] == "none" and p["score"] == "yes" and p["site_issue"] == "2027-12"


def test_plan_needs_registration(tmp_path, monkeypatch):
    _setup(tmp_path, monkeypatch, lock={})
    assert lc.plan(dt.date(2027, 1, 10))["mode"] == "none"


def test_vintage_cutoff():
    # target T may be scored only with a snapshot fetched on or after the first day of T + 3 months
    cut = lambda d: lc._add_months(lc._ym(d), -3)  # noqa: E731
    assert cut(dt.date(2027, 6, 1)) == "2027-03"      # protocol example: March 2027 scored from 1 June 2027
    assert cut(dt.date(2027, 5, 31)) == "2027-02"
    assert lc.snapshot_date(Path("20270610T060000Z")) == dt.date(2027, 6, 10)
