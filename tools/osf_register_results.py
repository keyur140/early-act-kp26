# EARLY-ACT KP26: open, preregistered early warning of food price spikes worldwide
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Deposit a results folder (for example the Stage A run) on OSF as its own public registration, linked to the plan.

usage: python tools/osf_register_results.py <folder> --title "..." --summary-file <txt> [--submit]

Without --submit it only makes and fills a draft (nothing public). Steps: draft ("Open-Ended Registration", no
project), upload every file of the folder with sub-folders, check every upload by SHA-256, store the summary and the
foreknowledge answer "Analyses in this plan have been conducted already" (it is a results deposit), set CC BY 4.0,
check the answers are stored word for word, and with --submit register it as public at once. Writes
osf_results_registration.json next to the folder. The token is read from OSF_TOKEN and never printed.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import osf_register_issue as ori  # noqa: E402
import osf_upload  # noqa: E402


def option(prefix: str) -> str:
    d = ori.call("GET", f"{ori.API}/schemas/registrations/{ori.SCHEMA}/schema_blocks/?page%5Bsize%5D=50")
    for b in d["data"]:
        t = b["attributes"].get("display_text") or ""
        if b["attributes"].get("block_type") == "select-input-option" and t.startswith(prefix):
            return t
    sys.exit(f"No answer option starting with {prefix!r} in the OSF template.")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    ap.add_argument("--title", required=True)
    ap.add_argument("--summary-file", required=True)
    ap.add_argument("--submit", action="store_true")
    ap.add_argument("--resume", nargs=2, metavar=("DRAFT", "NODE"),
                    help="continue an interrupted upload: files already on OSF with the same SHA-256 are kept")
    a = ap.parse_args()
    folder = Path(a.folder).resolve()
    summary = Path(a.summary_file).read_text(encoding="utf-8").strip()
    for c in "<>&":
        summary = summary.replace(c, " ")
    answers = {"432-2": summary, "432-4": option("Analyses in this plan have been conducted already")}
    if a.resume:
        draft, node = a.resume
    else:
        d = ori.call("POST", f"{ori.API}/draft_registrations/", {"data": {"type": "draft_registrations", "relationships": {
            "registration_schema": {"data": {"type": "registration-schemas", "id": ori.SCHEMA}}}}})["data"]
        draft, node = d["id"], d["relationships"]["branched_from"]["data"]["id"]
    print(f"draft {draft} (files in draft node {node})")
    ori.call("PATCH", f"{ori.API}/draft_registrations/{draft}/", {"data": {"id": draft, "type": "draft_registrations",
        "attributes": {"title": a.title, "description": summary[:1000], "category": "data",
                       "tags": ["EARLY-ACT KP26", "Stage A", "results", "food prices", "early warning"],
                       "node_license": {"year": "2026", "copyright_holders": ["KEYUR SHAILESHKUMAR PATEL"]},
                       "registration_responses": answers},
        "relationships": {"license": {"data": {"type": "licenses", "id": ori.CC_BY}}}}})
    ori.set_subjects(draft)
    done = []
    for f in sorted(p for p in folder.rglob("*") if p.is_file()):
        base = "/"
        for part in f.relative_to(folder).parts[:-1]:
            base = osf_upload.ensure_folder(f"draft:{node}", base, part)
        if a.resume:
            have = osf_upload.list_folder(f"draft:{node}", base).get(f.name)
            h = ((have or {}).get("attributes", {}).get("extra") or {}).get("hashes", {}).get("sha256")
            if h and h == osf_upload.sha256(f):
                print(f"kept {f.name} (already on OSF, SHA-256 matches)")
                done.append({"name": f.name, "osf_path": have["attributes"]["path"], "sha256": h, "bytes": f.stat().st_size})
                continue
        done.append(osf_upload.upload_file(f"draft:{node}", base, f))
    stored = ori.call("GET", f"{ori.API}/draft_registrations/{draft}/")["data"]["attributes"]["registration_responses"]
    bad = [k for k, v in answers.items() if stored.get(k) != v]
    if bad:
        sys.exit(f"answers not stored word for word: {bad}")
    print(f"{len(done)} files uploaded and checked by SHA-256; answers stored word for word")
    out = {"folder": folder.name, "draft": draft, "draft_node": node, "files": done}
    if a.submit:
        r = ori.call("POST", f"{ori.API}/registrations/", {"data": {"type": "registrations", "attributes": {
            "draft_registration": draft, "registration_choice": "immediate"}}})["data"]
        out.update(registration=r["id"], url=f"https://osf.io/{r['id']}/",
                   submitted_utc=r["attributes"].get("date_registered") or r["attributes"].get("date_created"))
        print(f"submitted: https://osf.io/{r['id']}/")
    (folder.parent / f"{folder.name}_osf_results_registration.json").write_text(json.dumps(out, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
