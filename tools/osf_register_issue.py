# EARLY-ACT KP26: open, preregistered early warning of food price spikes worldwide
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Deposit one sealed live issue on OSF as its own public registration (OSF no longer creates projects).

usage: python tools/osf_register_issue.py <issue-folder> [--practice] [--no-submit]

Steps: make a draft (template "Open-Ended Registration", no project), upload every file of the issue folder,
check every upload by SHA-256, fill the summary (issue root, Merkle root, link to the main registration),
set CC BY 4.0 and tags, check that every answer is stored word for word, then submit it as public at once.
OSF emails the author an approval link; without a click it approves itself after 48 hours. The registration time is
the submission time. Prints the registration id and writes osf_registration.json next to the issue folder
(outside it, so the sealed folder is not changed). The token is read from OSF_TOKEN and never printed.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import osf_upload  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
API = "https://api.osf.io/v2"
SCHEMA = "6afb9b928dd335a001daa56c"          # Open-Ended Registration
CC_BY = "563c1cf88c5e4a3877f9e96a"           # CC-By Attribution 4.0 International
MAIN_DOI = "10.17605/OSF.IO/8EYXK"
# OSF refuses to register without a subject. The same subjects as the main registration (osf.io/8eyxk):
SUBJECTS = ["584240da54be81056cecac48", "584240da54be81056cecabde", "584240d954be81056ceca975",   # Social and Behavioral
            "584240d954be81056ceca9a1", "584240d954be81056ceca973", "584240da54be81056cecaad3",   # Sci. > Agri. Econ. > Food
            "584240da54be81056cecabbb", "584240da54be81056cecaca8"]                               # Security; Stats; AI
NOT_YET = ("Data does not yet exist. No part of the data that will be used for this analysis plan exists, "
           "and no part will be generated until after this plan is registered.")


def call(method: str, url: str, body: dict | None = None) -> dict:
    tok = os.environ.get("OSF_TOKEN") or sys.exit("OSF_TOKEN is not set.")
    rq = urllib.request.Request(url, data=json.dumps(body).encode() if body else None, method=method,
                                headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/vnd.api+json"})
    try:
        with urllib.request.urlopen(rq, timeout=300) as r:
            b = r.read()
            return json.loads(b) if b else {}
    except urllib.error.HTTPError as e:
        sys.exit(f"OSF {method} {url.split('?')[0]} failed ({e.code}): {e.read().decode('utf-8', 'ignore')[:400]}")


def already_registered(title: str, root_txt: str) -> list[str]:
    """Ids of the author's OSF registrations (oldest first) with this title and this seal, not withdrawn."""
    url, hits = f"{API}/users/me/registrations/?page[size]=100", []
    while url:
        d = call("GET", url)
        for r in d["data"]:
            at = r["attributes"]
            seal = root_txt.split()[-1]                       # the Merkle root
            if at.get("title") == title and not at.get("withdrawn") and \
                    seal in json.dumps(at.get("registration_responses") or {}):
                hits.append((at.get("date_registered") or "", r["id"]))
        url = d["links"].get("next")
    return [i for _, i in sorted(hits)]


def set_subjects(draft: str) -> None:
    """Attach SUBJECTS to a draft registration and check they are stored."""
    call("PUT", f"{API}/draft_registrations/{draft}/relationships/subjects/",
         {"data": [{"type": "subjects", "id": i} for i in SUBJECTS]})
    got = {x["id"] for x in call("GET", f"{API}/draft_registrations/{draft}/subjects/?page%5Bsize%5D=50")["data"]}
    if got != set(SUBJECTS):
        sys.exit(f"subjects not stored: {sorted(set(SUBJECTS) - got)}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    ap.add_argument("--practice", action="store_true")
    ap.add_argument("--no-submit", action="store_true")
    a = ap.parse_args()
    folder = Path(a.folder).resolve()
    month = folder.name
    root_txt = (folder / "ISSUE_ROOT.txt").read_text(encoding="utf-8").strip()
    man = json.loads((folder / "issue_manifest.json").read_text(encoding="utf-8"))
    kind = "practice issue (never counted)" if a.practice else "live issue"
    title = f"EARLY-ACT KP26 {kind} {month}: sealed forecasts of food price spikes"
    record = folder.parent / f"{month}_osf_registration.json"
    # Never register the same issue twice (ISSUES.md #25): ask OSF first, not only the local record.
    old = already_registered(title, root_txt)
    if old and not a.no_submit:
        rid = old[0]
        print(f"already registered on OSF: https://osf.io/{rid}/ ({len(old)} found); nothing submitted")
        record.write_text(json.dumps({"issue": month, "practice": a.practice, "registration": rid,
                                      "url": f"https://osf.io/{rid}/", "found_on_osf": old}, indent=1),
                          encoding="utf-8")
        return
    tag = f"{'practice' if a.practice else 'live'}-{month}"
    reports = sorted((ROOT / "live" / "reports").glob(f"{tag}*")) if (ROOT / "live" / "reports").exists() else []
    summary = (
        f"Sealed forecasts of the EARLY-ACT KP26 {kind} for {month}, made from data up to {man.get('origin_month')} "
        f"before the outcome prices exist. Preregistered study: https://doi.org/{MAIN_DOI}. "
        f"Author: KEYUR SHAILESHKUMAR PATEL, ORCID 0009-0008-5261-043X. "
        f"Seal: {' '.join(root_txt.split())}. Code fingerprint {man.get('code_sha256')}; "
        f"data snapshot fingerprint {(man.get('data_snapshot') or {}).get('snapshot_sha256')}. "
        "Every file is listed with its SHA-256 in SHA256SUMS; ISSUE_ROOT.txt is also time-stamped with OpenTimestamps. "
        "These files are never changed. They are scored later under the registered vintage rule "
        "(https://github.com/keyur140/early-act-kp26, docs/LIVE_PROTOCOL.md)."
        + (" The folder report/ holds a plain-language report made from these sealed files by tools/issue_report.py; "
           "it is not part of the seal." if reports else ""))
    for c in "<>&":
        summary = summary.replace(c, " ")
    answers = {"432-2": summary, "432-4": NOT_YET}

    d = call("POST", f"{API}/draft_registrations/", {"data": {"type": "draft_registrations", "relationships": {
        "registration_schema": {"data": {"type": "registration-schemas", "id": SCHEMA}}}}})["data"]
    draft, node = d["id"], d["relationships"]["branched_from"]["data"]["id"]
    print(f"draft {draft} (files in draft node {node})")
    call("PATCH", f"{API}/draft_registrations/{draft}/", {"data": {"id": draft, "type": "draft_registrations",
        "attributes": {"title": title, "description": summary[:1000], "category": "data",
                       "tags": ["EARLY-ACT KP26", "sealed forecast", "live issue", month, "food prices", "early warning"],
                       "node_license": {"year": month[:4], "copyright_holders": ["KEYUR SHAILESHKUMAR PATEL"]},
                       "registration_responses": answers},
        "relationships": {"license": {"data": {"type": "licenses", "id": CC_BY}}}}})
    set_subjects(draft)
    done = []
    for f in sorted(p for p in folder.rglob("*") if p.is_file()):
        rel = f.relative_to(folder)
        base = "/"
        for part in rel.parts[:-1]:
            base = osf_upload.ensure_folder(f"draft:{node}", base, part)
        done.append(osf_upload.upload_file(f"draft:{node}", base, f))
    if reports:
        rbase = osf_upload.ensure_folder(f"draft:{node}", "/", "report")
        for f in reports:
            done.append(osf_upload.upload_file(f"draft:{node}", rbase, f))
    stored = call("GET", f"{API}/draft_registrations/{draft}/")["data"]["attributes"]["registration_responses"]
    bad = [k for k, v in answers.items() if stored.get(k) != v]
    if bad:
        sys.exit(f"answers not stored word for word: {bad}")
    print(f"{len(done)} files uploaded and checked by SHA-256; answers stored word for word")
    out = {"issue": month, "practice": a.practice, "draft": draft, "files": done}
    if not a.no_submit:
        r = call("POST", f"{API}/registrations/", {"data": {"type": "registrations", "attributes": {
            "draft_registration": draft, "registration_choice": "immediate"}}})["data"]
        out.update(registration=r["id"], url=f"https://osf.io/{r['id']}/",
                   submitted_utc=r["attributes"].get("date_registered") or r["attributes"].get("date_created"))
        print(f"submitted: https://osf.io/{r['id']}/ (public after approval; self-approves within 48 hours)")
    record.write_text(json.dumps(out, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
