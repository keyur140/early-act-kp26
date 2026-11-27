# EARLY-ACT KP26: open, preregistered early warning of food price spikes worldwide
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: MIT
"""Static website (no server, free to host anywhere, e.g. GitHub Pages or OSF): map, risk list, forecast
charts and the full track record, with an Easy / Expert switch.

Safety rules (config/safety_policy.yaml) are applied here in code: aggregate data only, no conflict event
locations, the track record (hits AND misses) on every page, a grey light when the range is too wide to call.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from .config import authors, load_yaml

LEAFLET_CSS = "https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"
LEAFLET_JS = "https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"


def light(p: float, q10: float, q90: float, thr: float, sd: float, cfg: dict) -> str:
    tl = cfg["site"]["traffic_light"]
    if np.isfinite(thr) and q90 >= thr and q10 <= -sd:
        return "grey"
    if p >= tl["red_from"]:
        return "red"
    if p >= tl["green_below"]:
        return "amber"
    return "green"


def rain_overlay(out_dir: Path, month_str: str, bbox, cfg: dict, log=print) -> dict | None:
    """Rainfall anomaly map (this month against the same month in up to 30 EARLIER years), PNG + raw array."""
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        from .data.sources import CHIRPS_FIRST_YEAR, chirps_window
        t = pd.Timestamp(month_str)
        area = (bbox[2] - bbox[0]) * (bbox[3] - bbox[1])
        lvl = None if area <= 1500 else 1
        cur, tr = chirps_window(f"{t:%Y-%m}", bbox, lvl)
        hist = []
        for y in range(max(CHIRPS_FIRST_YEAR, t.year - 30), t.year):
            a, _ = chirps_window(f"{y}-{t.month:02d}", bbox, lvl)
            if a.shape == cur.shape:
                hist.append(a)
        if len(hist) < cfg["features"]["rain_clim_min_years"]:
            return None
        h = np.stack(hist)
        z = (cur - np.nanmean(h, 0)) / np.where(np.nanstd(h, 0, ddof=1) > 0, np.nanstd(h, 0, ddof=1), np.nan)
        np.savez_compressed(out_dir / "rain_anomaly.npz", z=z.astype("float32"), transform=np.array(tr)[:6],
                            month=str(t.date()), bbox=np.array(bbox))
        plt.imsave(out_dir / "rain_anomaly.png", np.clip(z, -2.5, 2.5), cmap="BrBG", vmin=-2.5, vmax=2.5)
        res = 0.05 if lvl is None else 0.2
        return {"png": "data/rain_anomaly.png", "bounds": [[bbox[1], bbox[0]], [bbox[3], bbox[2]]],
                "month": f"{t:%B %Y}", "resolution_deg": res, "years_in_normal": len(hist)}
    except Exception as e:  # noqa: BLE001
        log(f"rain map skipped: {str(e)[:200]}")
        return None


def build_site(out: Path, outlook: pd.DataFrame, history: pd.DataFrame, track: dict, cfg: dict,
               rain: dict | None, banner: str, explanations: dict) -> Path:
    out = Path(out)
    (out / "data").mkdir(parents=True, exist_ok=True)
    a = authors()
    au = a["authors"][0]
    ph = cfg["target"]["primary_horizon"]
    pm = cfg["models"]["primary"]
    o = outlook[(outlook["model"] == pm)].copy()
    o = o.sort_values(["series_id", "h"])
    markets = []
    for sid, d in o.groupby("series_id"):
        r = d[d["h"] == ph]
        if r.empty:
            continue
        r = r.iloc[0]
        markets.append({
            "id": sid, "market": str(r.get("market", r["market_id"])), "country": r["iso3"], "commodity": r["commodity"],
            "lat": float(r["lat"]), "lon": float(r["lon"]), "p": round(float(r["p_spike"]), 3),
            "light": light(r["p_spike"], r["q0.1"], r["q0.9"], r["thr"], r["sd"], cfg),
            "target": pd.Timestamp(r["target_month"]).strftime("%b %Y"),
            "price": round(float(np.exp(r["lp"])), 2),
            "fc": [{"h": int(x["h"]), "target": pd.Timestamp(x["target_month"]).strftime("%Y-%m"),
                    "q": [round(float(np.exp(x["lp"] + x[f"q{t:g}"])), 3) for t in cfg["quantiles"]],
                    "p": round(float(x["p_spike"]), 3)} for _, x in d.iterrows()],
            "text": explanations.get(sid, {}).get("text", ""), "text_source": explanations.get(sid, {}).get("source", "")})
    hist = {sid: [[pd.Timestamp(m).strftime("%Y-%m"), round(float(p), 3)] for m, p in zip(g["month"], g["price"])]
            for sid, g in history.groupby("series_id")}
    data = {"markets": markets, "history": hist, "track": track, "rain": rain, "banner": banner,
            "quantiles": cfg["quantiles"], "primary_h": ph, "policy": load_yaml("safety_policy.yaml")["rules"],
            "author": {"name": au["name"], "orcid": au["orcid"], "aff": au["affiliations"], "note": a["note"],
                       "ai": a["ai_use"]}}
    (out / "data" / "site_data.json").write_text(json.dumps(data, default=str), encoding="utf-8")
    html = PAGE.replace("__TITLE__", cfg["site"]["title"]).replace("__CSS__", LEAFLET_CSS).replace("__JS__", LEAFLET_JS)
    html = html.replace("__DATA__", json.dumps(data, default=str).replace("</", "<\\/"))
    (out / "index.html").write_text(html, encoding="utf-8")
    return out / "index.html"


PAGE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>__TITLE__</title>
<link rel="stylesheet" href="__CSS__" crossorigin="">
<style>
:root{--bg:#fbfaf7;--fg:#1d2329;--muted:#5d6670;--card:#fff;--line:#e3e0d8;--accent:#2a6fbb;
--red:#c0392b;--amber:#e0a010;--green:#2e8b57;--grey:#8a8a8a}
@media (prefers-color-scheme:dark){:root{--bg:#14171a;--fg:#e8eaed;--muted:#a0a8b0;--card:#1d2125;--line:#30363c;--accent:#6aa5e8}}
*{box-sizing:border-box}body{margin:0;font:15px/1.5 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;background:var(--bg);color:var(--fg)}
header{padding:16px;border-bottom:1px solid var(--line);display:flex;flex-wrap:wrap;gap:12px;align-items:center;justify-content:space-between}
h1{font-size:20px;margin:0}h2{font-size:17px;margin:18px 0 8px}.muted{color:var(--muted);font-size:13px}
.switch{display:flex;border:1px solid var(--line);border-radius:999px;overflow:hidden}
.switch button{border:0;background:transparent;color:var(--fg);padding:8px 16px;font:inherit;cursor:pointer}
.switch button.on{background:var(--accent);color:#fff}
main{max-width:1200px;margin:0 auto;padding:0 16px 40px}
.banner{background:#fff4d6;color:#4a3b00;border:1px solid #e8d48a;padding:10px 12px;border-radius:8px;margin:12px 0;font-size:14px}
.grid{display:grid;grid-template-columns:1.3fr 1fr;gap:16px}@media(max-width:860px){.grid{grid-template-columns:1fr}}
#map{height:460px;border-radius:10px;border:1px solid var(--line)}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px}
.list{max-height:460px;overflow:auto}.item{padding:8px;border-bottom:1px solid var(--line);cursor:pointer}.item:hover{background:rgba(42,111,187,.07)}
.dot{display:inline-block;width:11px;height:11px;border-radius:50%;margin-right:6px;vertical-align:middle}
table{border-collapse:collapse;width:100%;font-size:13px}td,th{border-bottom:1px solid var(--line);padding:5px 6px;text-align:left}
.expert{display:none}body.exp .expert{display:block}body.exp .easy{display:none}
.legend span{margin-right:12px;font-size:13px}svg text{fill:var(--muted);font-size:10px}
footer{margin-top:24px;font-size:12px;color:var(--muted)}
</style></head><body>
<header><div><h1>__TITLE__</h1><div class="muted">Open, preregistered early warning of food price spikes. Every forecast is frozen and fingerprinted before the real prices exist.</div></div>
<div class="switch" role="group" aria-label="View"><button id="bEasy" class="on">Easy</button><button id="bExp">Expert</button></div></header>
<main>
<div class="banner" id="banner"></div>
<div class="easy"><p><b>What this shows:</b> places where the price of a staple food (like maize or sorghum) may jump unusually fast in the next few months. A <b style="color:var(--red)">red</b> light means a spike is more likely than not; <b style="color:var(--amber)">amber</b> means watch closely; <b style="color:var(--green)">green</b> means no sign of a spike; <b style="color:var(--grey)">grey</b> means too uncertain to call. A warning means <b>get ready</b>, not that it will happen.</p></div>
<div class="legend"><span><i class="dot" style="background:var(--red)"></i>likely spike</span><span><i class="dot" style="background:var(--amber)"></i>watch</span><span><i class="dot" style="background:var(--green)"></i>calm</span><span><i class="dot" style="background:var(--grey)"></i>too uncertain</span><span id="rainLegend"></span></div>
<div class="grid"><div id="map"></div>
<div class="card"><h2 style="margin-top:0">Places to watch</h2><div class="list" id="list"></div></div></div>
<div class="card" style="margin-top:16px" id="detail"><span class="muted">Pick a place on the map or in the list.</span></div>
<h2>Track record (always shown, misses included)</h2>
<div class="card" id="track"></div>
<div class="expert"><h2>Safety rules applied to this page</h2><div class="card" id="policy"></div></div>
<footer id="foot"></footer>
</main>
<script src="__JS__" crossorigin=""></script>
<script>
const D=__DATA__;const C={red:'#c0392b',amber:'#e0a010',green:'#2e8b57',grey:'#8a8a8a'};
const pct=x=>Math.round(x*100)+'%';
function word(p){return p<.1?'very unlikely':p<.33?'unlikely':p<.66?'about as likely as not':p<.9?'likely':'very likely'}
document.getElementById('banner').textContent=D.banner;
const bE=document.getElementById('bEasy'),bX=document.getElementById('bExp');
function mode(x){document.body.classList.toggle('exp',x);bE.classList.toggle('on',!x);bX.classList.toggle('on',x);try{localStorage.setItem('ea_mode',x?'x':'e')}catch(e){}}
bE.onclick=()=>mode(false);bX.onclick=()=>mode(true);try{if(localStorage.getItem('ea_mode')==='x')mode(true)}catch(e){}
const map=L.map('map',{worldCopyJump:true});L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:12,attribution:'&copy; OpenStreetMap'}).addTo(map);
if(D.rain){L.imageOverlay(D.rain.png,D.rain.bounds,{opacity:.55}).addTo(map);document.getElementById('rainLegend').innerHTML='Map shading: rainfall in '+D.rain.month+' vs the '+D.rain.years_in_normal+' earlier years (brown = drier, green = wetter, '+D.rain.resolution_deg+'&deg; cells)'}
const pts=[];const byId={};
D.markets.sort((a,b)=>b.p-a.p);
D.markets.forEach(m=>{byId[m.id]=m;pts.push([m.lat,m.lon]);
 L.circleMarker([m.lat,m.lon],{radius:6,color:'#222',weight:1,fillColor:C[m.light],fillOpacity:.9}).addTo(map).on('click',()=>show(m.id)).bindTooltip(m.market+' - '+m.commodity+': '+pct(m.p))});
if(pts.length)map.fitBounds(pts,{padding:[20,20]});else map.setView([5,20],3);
document.getElementById('list').innerHTML=D.markets.slice(0,60).map(m=>`<div class="item" onclick="show('${m.id.replace(/'/g,"\\'")}')"><i class="dot" style="background:${C[m.light]}"></i><b>${m.market}</b> (${m.country}) - ${m.commodity}<br><span class="muted">Spike by ${m.target}: ${word(m.p)} (${pct(m.p)})</span></div>`).join('');
function fan(m){const h=(D.history[m.id]||[]).slice(-30);const fc=m.fc;if(!h.length)return'';
 const xs=h.map(x=>x[0]).concat(fc.map(f=>f.target));const uniq=[...new Set(xs)].sort();const W=640,H=200,P=30;
 const vals=h.map(x=>x[1]).concat(...fc.map(f=>[f.q[1],f.q[7]]));const lo=Math.min(...vals),hi=Math.max(...vals);
 const X=t=>P+(uniq.indexOf(t))/(uniq.length-1)*(W-2*P),Y=v=>H-P-(v-lo)/(hi-lo||1)*(H-2*P);
 const band=fc.map(f=>`${X(f.target)},${Y(f.q[7])}`).join(' ')+' '+fc.slice().reverse().map(f=>`${X(f.target)},${Y(f.q[1])}`).join(' ');
 const line=h.map(x=>`${X(x[0])},${Y(x[1])}`).join(' ');const med=[h[h.length-1]].map(x=>`${X(x[0])},${Y(x[1])}`).concat(fc.map(f=>`${X(f.target)},${Y(f.q[4])}`)).join(' ');
 return `<svg viewBox="0 0 ${W} ${H}" width="100%" role="img" aria-label="price history and forecast range"><polygon points="${band}" fill="#2a6fbb" opacity=".18"/><polyline points="${line}" fill="none" stroke="#e07b10" stroke-width="2"/><polyline points="${med}" fill="none" stroke="#2a6fbb" stroke-width="2" stroke-dasharray="4 3"/><text x="${P}" y="${H-8}">${uniq[0]}</text><text x="${W-P-40}" y="${H-8}">${uniq[uniq.length-1]}</text><text x="4" y="${Y(hi)+4}">${hi.toFixed(1)}</text><text x="4" y="${Y(lo)}">${lo.toFixed(1)}</text></svg><div class="muted">Orange: real price (local currency). Blue dashed: middle forecast. Shaded: 90% range.</div>`}
function show(id){const m=byId[id];const rows=m.fc.map(f=>`<tr><td>${f.h}</td><td>${f.target}</td><td>${pct(f.p)}</td><td>${f.q[2].toFixed(2)} - ${f.q[6].toFixed(2)}</td><td>${f.q[4].toFixed(2)}</td></tr>`).join('');
 document.getElementById('detail').innerHTML=`<h2 style="margin-top:0"><i class="dot" style="background:${C[m.light]}"></i>${m.market} (${m.country}) - ${m.commodity}</h2>
 <div class="easy"><p>${m.text||('A price spike by '+m.target+' is '+word(m.p)+' ('+pct(m.p)+' chance).')}</p><p class="muted">${m.text_source?('Written by: '+m.text_source+'. '):''}A warning means get ready, not that it will happen.</p></div>
 <div class="expert"><p>Latest price: ${m.price}. Chance of a spike (change at least 1 SD above this market's own past average change):</p><table><tr><th>Months ahead</th><th>Target</th><th>P(spike)</th><th>80% range</th><th>Middle</th></tr>${rows}</table></div>${fan(m)}`}
const T=D.track;let th='';
if(T&&T.headline){th+=`<p class="easy">${T.easy}</p><div class="expert"><table><tr><th>Model</th><th>Months ahead</th><th>Better than 'no change'</th><th>Inside 80%</th><th>Spike AUC</th></tr>${T.ladder.map(r=>`<tr><td>${r.model}</td><td>${r.h}</td><td>${(100*r.wis_skill_vs_persistence).toFixed(1)}%</td><td>${pct(r.cov80)}</td><td>${r.auc==null?'n/a':r.auc.toFixed(2)}</td></tr>`).join('')}</table></div>
<p><b>Warnings so far:</b> ${T.warnings.hits} hits, ${T.warnings.misses} misses, ${T.warnings.false_alarms} false alarms, ${T.warnings.correct_quiet} correct quiet calls.</p><p class="muted">${T.source}</p>`}
document.getElementById('track').innerHTML=th||'No scored forecasts yet.';
document.getElementById('policy').innerHTML='<ul>'+D.policy.map(r=>`<li><b>${r.id}</b>: ${r.text}</li>`).join('')+'</ul>';
document.getElementById('foot').innerHTML=`${D.author.name} &middot; <a href="${D.author.orcid}">ORCID</a> &middot; ${D.author.aff.join('; ')}<br>${D.author.note}<br><b>Use of AI:</b> ${D.author.ai}<br>Data: WFP market prices (HDX), CHIRPS rainfall, UCDP conflict events, FAO Food Price Index. Code MIT, content CC BY 4.0.`;
</script></body></html>"""
