# EARLY-ACT KP26: open, preregistered early warning of food price spikes worldwide
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Post the Stage A preprint PDF on an OSF preprint server (for example SocArXiv). Outside the code fingerprint.

usage: python tools/osf_post_preprint.py <pdf> --provider socarxiv --meta <json> [--submit]

<json> holds title, abstract, tags, subjects (list of id paths), license id, data and prereg links. Without --submit
it only makes a private draft and prints its id. With --submit it sends the draft to the server's moderators
(pre-moderation: it becomes public after they accept it). The PDF is checked by SHA-256 after upload.
The token is read from OSF_TOKEN and never printed. Writes <pdf>.osf_preprint.json with the ids.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import osf_register_issue as ori  # noqa: E402
import osf_upload  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf")
    ap.add_argument("--provider", required=True)
    ap.add_argument("--meta", required=True)
    ap.add_argument("--submit", action="store_true")
    a = ap.parse_args()
    pdf = Path(a.pdf).resolve()
    M = json.loads(Path(a.meta).read_text(encoding="utf-8"))
    api = ori.API
    d = ori.call("POST", f"{api}/preprints/", {"data": {"type": "preprints", "attributes": {
        "title": M["title"], "description": M["abstract"], "tags": M["tags"]},
        "relationships": {"provider": {"data": {"type": "preprint-providers", "id": a.provider}}}}})["data"]
    pid = d["id"]
    print(f"draft preprint {pid}")
    url = f"https://files.osf.io/v1/resources/{pid}/providers/osfstorage/?kind=file&name={urllib.parse.quote(pdf.name)}"
    up = osf_upload._req("PUT", url, data=pdf.read_bytes(), ctype="application/pdf")
    remote = ((up.get("data", {}).get("attributes", {}).get("extra") or {}).get("hashes") or {}).get("sha256")
    local = hashlib.sha256(pdf.read_bytes()).hexdigest()
    if remote != local:
        sys.exit(f"SHA-256 mismatch after upload: OSF {remote}, local {local}")
    files = ori.call("GET", f"{api}/preprints/{pid}/files/osfstorage/")["data"]
    fid = next(f["id"] for f in files if f["attributes"]["name"] == pdf.name)
    print(f"uploaded {pdf.name}, sha256 {local[:16]}... checked")
    ori.call("PATCH", f"{api}/preprints/{pid}/", {"data": {"id": pid, "type": "preprints",
        "attributes": {"subjects": M["subjects"],
                       "license_record": {"year": M["year"], "copyright_holders": [M["holder"]]},
                       "has_coi": False, "conflict_of_interest_statement": None,
                       "has_data_links": "available", "data_links": M["data_links"],
                       "has_prereg_links": "available", "prereg_links": M["prereg_links"],
                       "prereg_link_info": "prereg_both"},
        "relationships": {"primary_file": {"data": {"type": "files", "id": fid}},
                          "license": {"data": {"type": "licenses", "id": M["license"]}}}}})
    got = ori.call("GET", f"{api}/preprints/{pid}/")["data"]["attributes"]
    for k in ("title", "description"):
        if got.get(k) != {"title": M["title"], "description": M["abstract"]}[k]:
            sys.exit(f"{k} not stored word for word")
    out = {"preprint": pid, "provider": a.provider, "file": pdf.name, "sha256": local, "submitted": False}
    if a.submit:
        r = ori.call("POST", f"{api}/preprints/{pid}/review_actions/", {"data": {"type": "review_actions",
            "attributes": {"trigger": "submit"},
            "relationships": {"target": {"data": {"type": "preprints", "id": pid}}}}})
        out.update(submitted=True, state=(r.get("data") or {}).get("attributes", {}).get("to_state"))
        print(f"submitted to {a.provider} moderators: https://osf.io/preprints/{a.provider}/{pid}/ (state {out['state']})")
    Path(str(pdf) + ".osf_preprint.json").write_text(json.dumps(out, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
