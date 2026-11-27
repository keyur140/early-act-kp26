# EARLY-ACT KP26: open, preregistered early warning of food price spikes worldwide
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: MIT
"""HTTP with retries, growing waits and resumable downloads.

Lesson from MEWS issue 4: a public service can be overloaded for 20+ minutes. Every download retries with
growing waits, keeps finished files so a re-run resumes, and records what happened in fetch_log.json.
"""
from __future__ import annotations

import os
import time
from pathlib import Path

import requests

UA = "EARLY-ACT-KP26/0.1 (open research software; aggregate public data only)"


def session() -> requests.Session:
    s = requests.Session()
    s.headers["User-Agent"] = UA
    ca = os.environ.get("REQUESTS_CA_BUNDLE") or os.environ.get("SSL_CERT_FILE")
    if ca and Path(ca).exists():
        s.verify = ca
    return s


def get(url: str, *, params=None, retries: int = 8, timeout: int = 120, stream: bool = False,
        sess: requests.Session | None = None) -> requests.Response:
    sess = sess or session()
    last = None
    for attempt in range(retries):
        try:
            r = sess.get(url, params=params, timeout=timeout, stream=stream)
            if r.status_code in (429, 500, 502, 503, 504):
                raise requests.HTTPError(f"HTTP {r.status_code}")
            r.raise_for_status()
            return r
        except Exception as e:  # noqa: BLE001
            last = e
            time.sleep(min(2 ** attempt, 60))
    raise RuntimeError(f"download failed after {retries} tries: {url}: {last}")


def download(url: str, dest: Path, *, retries: int = 8, expected_size: int | None = None) -> dict:
    """Download to dest (resumes by skipping complete files). Returns a log record."""
    dest = Path(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 0 and (expected_size is None or dest.stat().st_size == expected_size):
        return {"url": url, "file": dest.name, "status": "kept (already complete)", "bytes": dest.stat().st_size}
    tmp = dest.with_suffix(dest.suffix + ".part")
    r = get(url, retries=retries, stream=True)
    with open(tmp, "wb") as fh:
        for chunk in r.iter_content(1 << 20):
            fh.write(chunk)
    tmp.replace(dest)
    return {"url": url, "file": dest.name, "status": "downloaded", "bytes": dest.stat().st_size,
            "last_modified": r.headers.get("Last-Modified"), "etag": r.headers.get("ETag")}
