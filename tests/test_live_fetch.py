# EARLY-ACT KP26: open, preregistered early warning of food price spikes worldwide
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""The routine's download (tools/live_fetch.py) around the frozen fetch functions. No internet, invented numbers."""
import http.server
import importlib.util
import re
import threading
from pathlib import Path

import pandas as pd
import pytest

from earlyact.data import sources

spec = importlib.util.spec_from_file_location("live_fetch", Path(__file__).resolve().parents[1] / "tools" / "live_fetch.py")
lf = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lf)
MARKETS = pd.DataFrame({"lat_r": [i * 0.05 for i in range(60)] + [0.0], "lon_r": [i * 0.05 for i in range(60)] + [0.0]})


class Clock:
    t = 0.0

    def __call__(self):
        return self.t

    def sleep(self, s):
        self.t += s


def _month(fail):
    """A stand-in for one rainfall map: `fail(month key, how often it was asked)` says if the read fails."""
    asked = {}

    def read(y, m, pts):
        k = f"{y}-{m:02d}"
        asked[k] = asked.get(k, 0) + 1
        return (k, None, "Read failed") if fail(k, asked[k]) else (k, [y + m / 100 + p[0] for p in pts], None)
    return read, asked


def _run(tmp_path, monkeypatch, fail, name="a", minutes=150):
    read, asked = _month(fail)
    monkeypatch.setattr(sources, "_chirps_month", read)
    d = tmp_path / name
    d.mkdir()
    c = Clock()
    log = lf.chirps_in_rounds(sources, minutes=minutes, clock=c, sleep=c.sleep)(d, MARKETS, 2020, "2021-12", threads=1)
    assert sources._chirps_month is read            # the frozen function is put back
    return d, log[0], asked


def test_failed_months_are_asked_again_and_file_is_the_same(tmp_path, monkeypatch):
    good, _, _ = _run(tmp_path, monkeypatch, lambda k, n: False, "good")
    d, log, asked = _run(tmp_path, monkeypatch, lambda k, n: k in ("2020-03", "2021-07") and n < 3)
    assert log["rounds"] == 3 and log["months_failed"] == 0 and asked["2020-03"] == 3 and asked["2020-01"] == 1
    assert (d / "chirps_points.csv").read_bytes() == (good / "chirps_points.csv").read_bytes()
    assert not (d / "chirps_points_cache.json").exists()


def test_silent_server_ends_the_round_early_then_recovers(tmp_path, monkeypatch):
    first = {"n": 0}

    def fail(k, n):
        first["n"] += 1
        return 5 < first["n"] <= 5 + lf.STOP_ROUND_AFTER
    d, log, asked = _run(tmp_path, monkeypatch, fail)
    assert log["rounds"] == 2 and (d / "chirps_points.csv").exists()
    assert asked["2021-12"] == 1                    # not tried in round 1, read once in round 2


def test_gives_up_in_time_and_leaves_no_chirps_file(tmp_path, monkeypatch):
    d, log, asked = _run(tmp_path, monkeypatch, lambda k, n: k == "2020-05", minutes=30)
    assert log["months_failed"] == 1 and not (d / "chirps_points.csv").exists()
    assert asked["2020-05"] == 11                   # at 0, 3, ... 30 minutes, then the backup
    assert lf.rain_source(d.parent) == "none"


def test_a_failed_read_is_forgotten_before_the_next_round(tmp_path, monkeypatch):
    """Real map reads from a small local server that answers with rubbish first. GDAL remembers a failed file unless told not to."""
    import numpy as np
    import rasterio
    from rasterio.transform import from_origin
    for k, v in lf.READ_SETTINGS.items():
        monkeypatch.setenv(k, v)
    monkeypatch.setenv("CPL_VSIL_CURL_NON_CACHED", "/vsicurl/http://127.0.0.1")
    monkeypatch.setenv("GDAL_HTTP_MAX_RETRY", "0")
    monkeypatch.setenv("no_proxy", "127.0.0.1")
    monkeypatch.setenv("NO_PROXY", "127.0.0.1")
    with rasterio.open(tmp_path / "m.tif", "w", driver="GTiff", height=240, width=720, count=1, dtype="float32",
                       crs="EPSG:4326", transform=from_origin(-180, 60, 0.5, 0.5)) as r:
        r.write(np.arange(240 * 720, dtype="float32").reshape(240, 720), 1)
    good, state = (tmp_path / "m.tif").read_bytes(), {"round": 1}

    class Server(http.server.BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def do_GET(self):
            b = b"x" * len(good) if state["round"] == 1 and self.path.endswith("02.cog") else good
            m = re.match(r"bytes=(\d+)-(\d+)", self.headers.get("Range") or "")
            lo, hi = (int(m[1]), min(int(m[2]), len(b) - 1)) if m else (0, len(b) - 1)
            self.send_response(206 if m else 200)
            if m:
                self.send_header("Content-Range", f"bytes {lo}-{hi}/{len(b)}")
            self.send_header("Accept-Ranges", "bytes")
            self.send_header("Content-Length", str(hi + 1 - lo))
            self.end_headers()
            if self.command == "GET":
                self.wfile.write(b[lo:hi + 1])
        do_HEAD = do_GET

    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Server)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        monkeypatch.setattr(sources, "CHIRPS_COG", f"http://127.0.0.1:{srv.server_port}/{{y}}.{{m:02d}}.cog")
        c = Clock()
        log = lf.chirps_in_rounds(sources, minutes=30, clock=c, sleep=lambda x: (c.sleep(x), state.update(round=2)))(
            tmp_path, MARKETS.head(3), 2020, "2020-04")
    finally:
        srv.shutdown()
    assert log[0]["rounds"] == 2 and log[0]["months_failed"] == 0


def _power(monkeypatch, fail):
    asked = {}

    class R:
        def __init__(self, p):
            self.p = p

        def json(self):
            v = 1 + self.p["latitude"] * 1.1 + self.p["longitude"] / 3
            return {"properties": {"parameter": {"PRECTOTCORR": {"202001": v, "202002": v / 7, "202013": 9, "202003": -999}}}}

    def get(url, params):
        k = round(params["latitude"], 2)
        asked[k] = asked.get(k, 0) + 1
        if fail(k, asked[k]):
            raise RuntimeError("no answer")
        return R(params)
    monkeypatch.setattr(sources, "get", get)
    return asked


def test_parallel_power_file_is_identical(tmp_path, monkeypatch):
    a, b = tmp_path / "a", tmp_path / "b"
    a.mkdir(), b.mkdir()
    _power(monkeypatch, lambda k, n: k == 1.5)      # one place never answers
    la = sources.fetch_power_points(a, MARKETS, 2020, 2020)[0]
    lb = lf.power_in_parallel(sources, sleep=lambda s: None)(b, MARKETS, 2020, 2020)[0]
    assert la == {k: lb[k] for k in la} and la["errors"] == 1 and la["points"] == 60 and lb["passes"] == lf.POWER_PASSES
    assert (a / "power_points.csv").read_bytes() == (b / "power_points.csv").read_bytes()


def test_power_places_without_an_answer_are_asked_again(tmp_path, monkeypatch):
    a, b = tmp_path / "a", tmp_path / "b"
    a.mkdir(), b.mkdir()
    _power(monkeypatch, lambda k, n: False)
    sources.fetch_power_points(a, MARKETS, 2020, 2020)
    asked = _power(monkeypatch, lambda k, n: k in (0.0, 1.5, 2.95) and n < 3)
    log = lf.power_in_parallel(sources, sleep=lambda s: None)(b, MARKETS, 2020, 2020)[0]
    assert log["errors"] == 0 and log["passes"] == 3 and asked[1.5] == 3 and asked[1.0] == 1
    assert (a / "power_points.csv").read_bytes() == (b / "power_points.csv").read_bytes()


@pytest.mark.parametrize("files, label", [(["chirps_points.csv"], "CHIRPS"), (["power_points.csv"], "NASA POWER"), ([], "none")])
def test_rain_source_is_the_one_the_registered_code_reads(tmp_path, files, label):
    from earlyact.data.harmonise import read_rain
    (tmp_path / "rain").mkdir()
    for f in files:
        (tmp_path / "rain" / f).write_text("month,lat_r,lon_r,rain_mm\n2020-01,0.05,0.05,3\n")
    assert lf.rain_source(tmp_path).startswith(label)
    r = read_rain(tmp_path / "rain")
    assert (r["source"].iloc[0] if len(r) else "none").startswith(label)
