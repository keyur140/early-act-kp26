# EARLY-ACT KP26: open, preregistered early warning of food price spikes worldwide
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Stamp the author header onto every Python file that does not have it yet (idempotent)."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HEADER = """# EARLY-ACT KP26: open, preregistered early warning of food price spikes worldwide
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""
n = 0
# src/ is the registered code (MIT, inside the code fingerprint) and is never touched here (NOTICE.md).
for p in sorted(list((ROOT / "tests").rglob("*.py")) + list((ROOT / "tools").rglob("*.py"))):
    s = p.read_text(encoding="utf-8")
    if not s.startswith(HEADER):
        p.write_text(HEADER + s, encoding="utf-8")
        n += 1
print(f"author header added to {n} files")
