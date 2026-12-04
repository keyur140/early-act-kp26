# EARLY-ACT KP26: open, preregistered early warning of food price spikes worldwide
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Render docs/issues_log.yaml to ISSUES.md."""
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
log = yaml.safe_load((ROOT / "docs" / "issues_log.yaml").read_text(encoding="utf-8"))["issues"]
st = [i["status"].split(" ")[0] for i in log]
lines = ["# EARLY-ACT KP26 issues log", "",
         "**Author:** KEYUR SHAILESHKUMAR PATEL · ORCID [0009-0008-5261-043X](https://orcid.org/0009-0008-5261-043X)  ",
         "*Conducted independently; not an official Brunel University London project.*", "",
         "Every problem found while building or running EARLY-ACT KP26, in easy words, with what was done. The source is",
         "`docs/issues_log.yaml`.", "",
         f"Totals: {len(log)} issues: {st.count('fixed')} fixed, {st.count('open')} open, {st.count('decided')} decided by the author, {st.count('designed')} designed in from earlier projects.", "",
         "| # | Date | Problem | How it was found | What was done | Status |", "|---|---|---|---|---|---|"]
for i in log:
    lines.append(f"| {i['id']} | {i['date']} | {i['problem']} | {i['found_by']} | {i['action']} | {i['status']} |")
lines += ["", "To add a problem: add an entry to `docs/issues_log.yaml` and run `python tools/issues_md.py`."]
(ROOT / "ISSUES.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("ISSUES.md written")
