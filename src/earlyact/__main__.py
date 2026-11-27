# EARLY-ACT KP26: open, preregistered early warning of food price spikes worldwide
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: MIT
"""Command line: python -m earlyact <command>. Run `python -m earlyact -h` for the list."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .config import ROOT, load_config


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="earlyact", description="EARLY-ACT KP26 command line")
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("fetch", help="download all sources into a new frozen snapshot (SHA-256)")
    f.add_argument("--region", help="only countries of one region in config.yaml (smaller download)")
    f.add_argument("--countries", help="comma-separated ISO3 codes")
    f.add_argument("--last-year", type=int, help="last year of price files to download")
    sub.add_parser("verify", help="check the latest snapshot against its SHA256SUMS")
    sub.add_parser("hash-code", help="print the code fingerprint for the preregistration")
    r = sub.add_parser("run", help="exploratory (default) or confirmatory run on the latest snapshot")
    r.add_argument("--stage", default="exploratory", choices=["exploratory", "confirmatory"])
    r.add_argument("--snapshot", help="snapshot folder (default: latest)")
    r.add_argument("--region")
    r.add_argument("--countries")
    r.add_argument("--fast", action="store_true", help="smaller models and fewer resamples (for checks, not results)")
    r.add_argument("--synthetic", choices=["W1_planted", "W2_null", "W3_leak_trap", "W4_shock"])
    r.add_argument("--no-llm", action="store_true")
    r.add_argument("--no-site", action="store_true")
    v = sub.add_parser("validate", help="fake-world validation against the pre-stated expectations")
    v.add_argument("--fast", action="store_true")
    v.add_argument("--processes", type=int, default=1, help="run the fake worlds in parallel")
    i = sub.add_parser("issue", help="live: freeze and fingerprint the forecasts for one issue month")
    i.add_argument("--month", required=True)
    i.add_argument("--snapshot")
    i.add_argument("--practice", action="store_true", help="rehearsal issue in live/practice/, never counted")
    s = sub.add_parser("score", help="live: score a published issue once real prices are available")
    s.add_argument("--month", required=True)
    s.add_argument("--snapshot")
    s.add_argument("--practice", action="store_true")
    sub.add_parser("live-final", help="live: confirmatory test on all scored issues (stage B)")
    si = sub.add_parser("site", help="live: build the website from a sealed issue")
    si.add_argument("--issue", required=True)
    si.add_argument("--snapshot")
    si.add_argument("--no-llm", action="store_true")
    si.add_argument("--practice", action="store_true")
    vr = sub.add_parser("verify-run", help="re-verify a finished run (3 layers + SHA-256)")
    vr.add_argument("run_dir", nargs="?")
    sub.add_parser("llm-check", help="check the local AI explainer model and print its digest")
    a = ap.parse_args(argv)
    cfg = load_config()

    def countries():
        if getattr(a, "countries", None):
            return a.countries.split(",")
        if getattr(a, "region", None):
            return cfg["regions"][a.region]
        return None

    if getattr(a, "fast", False):
        from .pipeline import FAST
        cfg = load_config(FAST)
    if a.cmd == "fetch":
        from .data.sources import fetch_all, snapshot_info
        snap = fetch_all(cfg, countries(), a.last_year)
        print(json.dumps(snapshot_info(snap), indent=2))
    elif a.cmd == "verify":
        from .data.sources import latest_snapshot
        from .integrity import verify_sha256sums
        print(json.dumps(verify_sha256sums(latest_snapshot()), indent=2))
    elif a.cmd == "hash-code":
        from .integrity import code_fingerprint
        print(code_fingerprint()["code_sha256"])
    elif a.cmd == "run":
        from .data.sources import latest_snapshot
        from .pipeline import run
        snap = None if a.synthetic else Path(a.snapshot) if a.snapshot else latest_snapshot()
        if not a.synthetic and snap is None:
            print("No snapshot found. Run `python -m earlyact fetch` first.")
            return 1
        res = run(cfg, a.stage, snap, a.synthetic, countries(), use_llm=False if a.no_llm else None,
                  make_site=not a.no_site, label=a.region or ("countries" if a.countries else ""))
        print(f"Run folder: {res['run_dir']}\nRun fingerprint: {res['run_fingerprint']}")
    elif a.cmd == "validate":
        from .validate import validate
        validate(cfg, processes=a.processes)
    elif a.cmd in ("issue", "score"):
        from .data.harmonise import load_snapshot
        from .data.sources import latest_snapshot, snapshot_info
        from .features import build_design
        from . import live
        snap = Path(a.snapshot) if a.snapshot else latest_snapshot()
        tables = load_snapshot(snap, cfg, "live")
        if a.cmd == "issue":
            design = build_design(tables, cfg, through=live.issue_origin(a.month, cfg))
            live.issue(design, tables, cfg, a.month, snapshot_info(snap), practice=a.practice)
        else:
            design = build_design(tables, cfg)
            live.score(a.month, design, cfg, snapshot_info(snap), practice=a.practice)
    elif a.cmd == "site":
        from .data.harmonise import load_snapshot
        from .data.sources import latest_snapshot
        from .explain import llm_available
        from . import live
        snap = Path(a.snapshot) if a.snapshot else latest_snapshot()
        tables = load_snapshot(snap, cfg, "live")
        out = live.build_issue_site(a.issue, tables, cfg, (not a.no_llm) and llm_available(cfg), practice=a.practice)
        print(f"Website: {out}")
    elif a.cmd == "live-final":
        from . import live
        from .hypotheses import evaluate
        sb = live.scoreboard()
        if sb.empty:
            print("No scored issues yet.")
            return 1
        n = sb["origin"].nunique()
        if n < cfg["periods"]["live_n_issues"]:
            print(f"Only {n} of {cfg['periods']['live_n_issues']} issues scored; the final test waits for all of them.")
            return 1
        res = evaluate(sb, cfg)
        out = ROOT / "live" / "live_final_hypotheses.csv"
        res.to_csv(out, index=False)
        from .hypotheses import focus_check
        foc = focus_check(sb, cfg)
        if foc is not None:
            foc.to_csv(ROOT / "live" / f"live_final_focus_{cfg['focus_country']}.csv", index=False)
        print(res[["id", "verdict", "p_holm"]].to_string(index=False))
    elif a.cmd == "verify-run":
        from .verify import verify_run
        runs = sorted((ROOT / "runs").glob("*T*Z_*"))
        target = Path(a.run_dir) if a.run_dir else runs[-1]
        print(json.dumps(verify_run(target, cfg), indent=2, default=str))
    elif a.cmd == "llm-check":
        from .explain import llm_available, llm_digest
        print(json.dumps({"model": cfg["explainer"]["model"], "available": llm_available(cfg),
                          "digest": llm_digest(cfg)}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
