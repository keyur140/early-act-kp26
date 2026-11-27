# EARLY-ACT KP26: open, preregistered early warning of food price spikes worldwide
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: MIT
"""Fake-world validation: run all four worlds and check the pre-stated expectations
(config/validation_expectations.yaml). Results go to runs/<time>_validation_SYNTHETIC/validation.json."""
from __future__ import annotations

import datetime as dt
import json

from .config import ROOT, load_yaml
from .pipeline import run


def _one_world(cfg: dict, w: str, spec: dict, base) -> dict:
    r = run(cfg, stage="exploratory", world=w, use_llm=False, make_site=(w == "W1_planted"), rain_map=False, base=base)
    s = r["summary"]
    hyp = {h["id"]: h["verdict"] for h in s.get("hypotheses", [])}
    checks = []
    for k, v in spec["expect"].items():
        if v is None:
            continue
        if k == "guard_passed":
            got = s["guard"]["passed"]
            ok = got == v
        elif k.endswith("_supported"):
            got = hyp.get(k.replace("_supported", ""))
            ok = (got == "supported") == v
        elif k == "coverage80_between":
            got = s["headline"]["cov80"]
            ok = v[0] <= got <= v[1]
        elif k == "coverage_drop_reported":
            got = bool(s.get("coverage_periods"))
            ok = got == v
        else:
            got, ok = None, False
        checks.append({"expectation": k, "expected": v, "got": got, "passed": bool(ok)})
    return {"description": spec["description"], "run": r["run_dir"].name, "checks": checks}


def validate(cfg: dict, worlds=None, log=print, processes: int = 1) -> dict:
    """Run the fake worlds (in parallel when processes > 1; every world is seeded, so results are the same)."""
    from concurrent.futures import ProcessPoolExecutor
    exp = load_yaml("validation_expectations.yaml")["worlds"]
    worlds = worlds or list(exp)
    ts = dt.datetime.now(dt.timezone.utc)
    base = ROOT / "runs" / f"{ts:%Y%m%dT%H%M%SZ}_validation_SYNTHETIC"
    base.mkdir(parents=True, exist_ok=True)
    if processes > 1:
        with ProcessPoolExecutor(max_workers=processes) as ex:
            futs = {w: ex.submit(_one_world, cfg, w, exp[w], base) for w in worlds}
            results = {w: f.result() for w, f in futs.items()}
    else:
        results = {}
        for w in worlds:
            log(f"=== fake world {w}")
            results[w] = _one_world(cfg, w, exp[w], base)
    n_all = sum(len(r["checks"]) for r in results.values())
    n_ok = sum(c["passed"] for r in results.values() for c in r["checks"])
    out = {"passed": n_ok, "total": n_all, "worlds": results}
    (base / "validation.json").write_text(json.dumps(out, indent=2, default=str))
    log(f"Fake-world validation: {n_ok} of {n_all} pre-stated expectations met. See {base / 'validation.json'}")
    return out
