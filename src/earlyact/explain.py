# EARLY-ACT KP26: open, preregistered early warning of food price spikes worldwide
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: MIT
"""Plain-language explanations of forecasts, for Easy mode and reports.

The AI never makes or changes a forecast. Code computes every number into a FACTS list; a free local model
(through Ollama) may only re-word those facts. A number checker rejects any sentence containing a number
that is not in the facts (lesson from MEWS and the AI Audit Pipeline); after one retry, a fixed template
written by code is used instead. Probability words come from one fixed scale (config/word_scale.yaml).
Every prompt and answer is logged with SHA-256 fingerprints.
"""
from __future__ import annotations

import json
import os
import re
from pathlib import Path

import numpy as np
import pandas as pd

from . import audit
from .config import load_yaml
from .integrity import sha256_bytes

NUM = re.compile(r"(?<![A-Za-z])[-+−]?\d+(?:[.,]\d+)?")


def prob_word(p: float) -> str:
    for s in load_yaml("word_scale.yaml")["scale"]:
        if p < s["max"]:
            return s["word"]
    return "very likely"


def pct(x: float) -> int:
    return int(round(100 * x))


def facts_for(row: pd.Series, feat: pd.Series | None, qs) -> dict:
    q = {t: row[f"q{t:g}"] for t in qs}
    f = {"commodity": str(row["commodity"]), "market": str(row.get("market", row["market_id"])),
         "country": str(row["iso3"]), "target_month": pd.Timestamp(row["target_month"]).strftime("%B %Y"),
         "months_ahead": int(row["h"]), "spike_chance_pct": pct(row["p_spike"]), "spike_word": prob_word(row["p_spike"]),
         "middle_change_pct": pct(np.expm1(q[0.5])), "range80_low_pct": pct(np.expm1(q[0.1])),
         "range80_high_pct": pct(np.expm1(q[0.9])), "signals": []}
    if feat is not None:
        if np.isfinite(feat.get("rain_z3", np.nan)) and feat["rain_z3"] <= -1:
            f["signals"].append("rainfall over the last 3 months was well below normal for this place")
        if np.isfinite(feat.get("rain_z3", np.nan)) and feat["rain_z3"] >= 1.5:
            f["signals"].append("rainfall over the last 3 months was well above normal (flood risk)")
        if np.isfinite(feat.get("fx_d3", np.nan)) and feat["fx_d3"] >= 0.05:
            f["signals"].append(f"the local currency lost {pct(1 - np.exp(-feat['fx_d3']))}% of its value against the US dollar in 3 months")
        if np.isfinite(feat.get("d3", np.nan)) and abs(feat["d3"]) >= 0.1:
            f["signals"].append(f"this price already {'rose' if feat['d3'] > 0 else 'fell'} {abs(pct(np.expm1(feat['d3'])))}% in the last 3 months")
        if np.isfinite(feat.get("conflict_chg", np.nan)) and feat["conflict_chg"] >= 0.7 and feat.get("conflict_ev3", 0) > 0:
            f["signals"].append("conflict events near this market increased recently")
        if np.isfinite(feat.get("global_d3", np.nan)) and feat["global_d3"] >= 0.05:
            f["signals"].append(f"world cereal prices rose {pct(np.expm1(feat['global_d3']))}% in 3 months")
    return f


def template(f: dict) -> str:
    s = (f"{f['commodity']} in {f['market']} ({f['country']}): a price spike by {f['target_month']} is "
         f"{f['spike_word']} ({f['spike_chance_pct']}% chance). Middle forecast: {f['middle_change_pct']:+d}% change; "
         f"8 times in 10 the change should land between {f['range80_low_pct']:+d}% and {f['range80_high_pct']:+d}%.")
    if f["signals"]:
        s += " Signals the model saw: " + "; ".join(f["signals"]) + "."
    s += " A warning means get ready, not that it will happen."
    return s


def allowed_numbers(f: dict) -> set[str]:
    nums = set()
    for v in json.dumps(f).replace("+", " ").split():
        for m in NUM.findall(v):
            nums.add(m.lstrip("+-−").replace(",", ""))
    nums |= {"3", "8", "10", "1", "2", "6"}   # fixed words in the template ("3 months", "8 times in 10")
    return nums


def check_numbers(text: str, f: dict) -> list[str]:
    ok = allowed_numbers(f)
    return [m for m in NUM.findall(text) if m.lstrip("+-−").replace(",", "") not in ok]


def _ollama(prompt: str, cfg: dict) -> str | None:
    import requests
    host = os.environ.get("OLLAMA_HOST", "http://localhost:11434")
    try:
        r = requests.post(f"{host}/api/generate", json={"model": cfg["explainer"]["model"], "prompt": prompt,
                                                        "stream": False, "options": {"temperature": 0, "seed": 0}},
                          timeout=cfg["explainer"]["timeout_s"])
        r.raise_for_status()
        return r.json().get("response", "").strip()
    except Exception:  # noqa: BLE001
        return None


def explain(f: dict, cfg: dict, log_path: Path | None, use_llm: bool) -> dict:
    tpl = template(f)
    if not use_llm or not cfg["explainer"]["enabled"]:
        return {"text": tpl, "source": "template"}
    prompt = ("Rewrite these facts as 2 or 3 short, plain sentences for a non-expert. Use ONLY the facts. Do not add "
              "numbers, places, causes or advice that are not in the facts. Keep every number exactly as given and "
              "end with: A warning means get ready, not that it will happen.\nFACTS:\n" + json.dumps(f, ensure_ascii=False))
    for attempt in range(cfg["explainer"]["max_retries"] + 1):
        ans = _ollama(prompt, cfg)
        rec = {"attempt": attempt, "prompt_sha256": sha256_bytes(prompt.encode()), "answer": ans,
               "answer_sha256": sha256_bytes((ans or "").encode()), "model": cfg["explainer"]["model"]}
        if ans is None:
            rec["result"] = "model not available"
            _log(log_path, rec)
            audit.log("explainer_unavailable")
            return {"text": tpl, "source": "template (local AI not available)"}
        bad = check_numbers(ans, f)
        rec["unsupported_numbers"] = bad
        rec["result"] = "accepted" if not bad else "rejected"
        _log(log_path, rec)
        if not bad:
            return {"text": ans, "source": f"local AI ({cfg['explainer']['model']}), number-checked",
                    "first_try": attempt == 0}
        audit.log("explainer_rejected", numbers=bad)
    return {"text": tpl, "source": "template (AI answer failed the number check)", "first_try": False}


def _log(path: Path | None, rec: dict) -> None:
    if path is None:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(rec, ensure_ascii=False) + "\n")


def llm_available(cfg: dict) -> bool:
    import requests
    host = os.environ.get("OLLAMA_HOST", "http://localhost:11434")
    try:
        r = requests.get(f"{host}/api/tags", timeout=3)
        names = [m["name"] for m in r.json().get("models", [])]
        return any(n.startswith(cfg["explainer"]["model"]) for n in names)
    except Exception:  # noqa: BLE001
        return False


def llm_digest(cfg: dict) -> str | None:
    import requests
    host = os.environ.get("OLLAMA_HOST", "http://localhost:11434")
    try:
        r = requests.get(f"{host}/api/tags", timeout=3)
        for m in r.json().get("models", []):
            if m["name"].startswith(cfg["explainer"]["model"]):
                return m.get("digest")
    except Exception:  # noqa: BLE001
        return None
    return None
