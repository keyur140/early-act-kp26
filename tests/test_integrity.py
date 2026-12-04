# EARLY-ACT KP26: open, preregistered early warning of food price spikes worldwide
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Fingerprints: SHA256SUMS detect any change; the Merkle root is order-independent and deterministic."""
from earlyact.integrity import folder_merkle_root, merkle_root, verify_sha256sums, write_sha256sums


def test_sha256sums_detect_tampering(tmp_path):
    (tmp_path / "a.csv").write_text("x,1\n")
    (tmp_path / "b.json").write_text("{}")
    write_sha256sums(tmp_path)
    assert verify_sha256sums(tmp_path)["passed"]
    (tmp_path / "a.csv").write_text("x,2\n")
    r = verify_sha256sums(tmp_path)
    assert not r["passed"] and r["bad"] == ["a.csv"]


def test_merkle_root_stable(tmp_path):
    hs = ["00" * 32, "11" * 32, "22" * 32]
    assert merkle_root(hs) == merkle_root(list(reversed(hs)))
    (tmp_path / "f").write_text("1")
    r1 = folder_merkle_root(tmp_path)
    (tmp_path / "f").write_text("2")
    assert folder_merkle_root(tmp_path) != r1


def test_two_runs_never_share_a_folder(tmp_path):
    """Issue log #12: two runs started in the same second must get separate folders."""
    from earlyact.config import load_config
    from earlyact.manifest import Run
    cfg = load_config()
    a = Run("exploratory", cfg, base=tmp_path)
    b = Run("exploratory", cfg, base=tmp_path)
    assert a.dir != b.dir and a.dir.exists() and b.dir.exists()
