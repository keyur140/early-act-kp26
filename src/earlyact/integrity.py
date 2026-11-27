# EARLY-ACT KP26: open, preregistered early warning of food price spikes worldwide
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: MIT
"""SHA-256 fingerprints, SHA256SUMS files and a Merkle root over a folder.

Anyone can re-check a run or a live issue: if a single byte of any file changes, its fingerprint changes,
the SHA256SUMS check fails and the Merkle root changes.
"""
from __future__ import annotations

import hashlib
from pathlib import Path

from .config import ROOT

CODE_GLOBS = ["src/earlyact/**/*.py", "config/config.yaml", "config/hypotheses.yaml", "config/safety_policy.yaml",
              "config/word_scale.yaml", "config/validation_expectations.yaml", "requirements.txt", "AUTHORS.yaml"]


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_file(path: Path, chunk: int = 1 << 20) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        while True:
            block = fh.read(chunk)
            if not block:
                break
            h.update(block)
    return h.hexdigest()


def list_files(folder: Path, exclude=("SHA256SUMS", "RUN_FINGERPRINT.txt", "MERKLE_ROOT.txt")) -> list[Path]:
    return sorted(p for p in Path(folder).rglob("*") if p.is_file() and p.name not in exclude
                  and "__pycache__" not in p.parts)


def write_sha256sums(folder: Path) -> Path:
    folder = Path(folder)
    lines = [f"{sha256_file(p)}  {p.relative_to(folder).as_posix()}" for p in list_files(folder)]
    out = folder / "SHA256SUMS"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out


def verify_sha256sums(folder: Path) -> dict:
    folder = Path(folder)
    sums = folder / "SHA256SUMS"
    if not sums.exists():
        return {"passed": False, "reason": "SHA256SUMS missing", "bad": [], "missing": [], "extra": []}
    expected = {}
    for line in sums.read_text(encoding="utf-8").splitlines():
        if line.strip():
            h, rel = line.split("  ", 1)
            expected[rel] = h
    bad, missing = [], []
    for rel, h in expected.items():
        p = folder / rel
        if not p.exists():
            missing.append(rel)
        elif sha256_file(p) != h:
            bad.append(rel)
    present = {p.relative_to(folder).as_posix() for p in list_files(folder)}
    extra = sorted(present - set(expected))
    return {"passed": not bad and not missing, "n_files": len(expected), "bad": bad, "missing": missing,
            "extra_not_listed": extra}


def merkle_root(hashes: list[str]) -> str:
    """Merkle root of a sorted list of hex SHA-256 hashes (pairs hashed upward; odd one carried)."""
    level = sorted(hashes)
    if not level:
        return sha256_bytes(b"")
    while len(level) > 1:
        nxt = []
        for i in range(0, len(level), 2):
            if i + 1 < len(level):
                nxt.append(sha256_bytes(bytes.fromhex(level[i]) + bytes.fromhex(level[i + 1])))
            else:
                nxt.append(level[i])
        level = nxt
    return level[0]


def folder_merkle_root(folder: Path) -> str:
    return merkle_root([sha256_file(p) for p in list_files(folder)])


def code_fingerprint() -> dict:
    files = []
    for g in CODE_GLOBS:
        files.extend(sorted(ROOT.glob(g)))
    files = sorted({f for f in files if "__pycache__" not in f.parts})
    per_file = {f.relative_to(ROOT).as_posix(): sha256_file(f) for f in files}
    combined = sha256_bytes("\n".join(f"{h}  {k}" for k, h in sorted(per_file.items())).encode())
    return {"code_sha256": combined, "n_files": len(per_file), "files": per_file}
