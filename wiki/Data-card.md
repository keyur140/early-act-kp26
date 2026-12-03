# Data card: the five free data sources

**Author:** KEYUR SHAILESHKUMAR PATEL · ORCID https://orcid.org/0009-0008-5261-043X
**Affiliations:** 1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; 2) Independent researcher
*Conducted independently; not an official Brunel University London project.*

---

> **In easy words**
> - The project uses five free public data sources: food prices, rainfall, a backup for rainfall, conflict events and world cereal prices.
> - None of them contains information about individual people.
> - Every downloaded file gets a digital fingerprint (SHA-256), so anyone can check later that it was not changed.
> - The project does not re-publish the raw files. The code downloads them from the original publishers.

## The sources at a glance

| Source | What it tells us | Detail | Cost |
|---|---|---|---|
| WFP global food prices | What staple foods cost in each market, every month | Market level, about 90 countries | Free |
| CHIRPS v3.0 rainfall | How much rain fell near each market | About 5 km grid | Free |
| NASA POWER (backup only) | Rainfall, if CHIRPS cannot be reached | About 50 km grid | Free |
| UCDP conflict events | Fighting near a market | Counts within 50 km | Free |
| FAO Food Price Index (cereals) | World cereal prices | One number per month | Free |

![How many price series (one food in one market) each country has in the two practice runs. Blue is East Africa, orange is India.](https://raw.githubusercontent.com/keyur140/early-act-kp26/main/docs/img/data_by_country.png)

## 1. Global food prices (World Food Programme)

| Item | Detail |
|---|---|
| Publisher and link | World Food Programme, via HDX: https://data.humdata.org/dataset/global-wfp-food-prices |
| What we use | Monthly retail prices of staples (category "cereals and tubers"), in local currency; implied exchange rate = local price / USD price (median per country-month) |
| Coverage | About 90 countries, thousands of markets, 1990s to now. India: 57 city markets (rice, wheat, wheat flour, potatoes), 2005 onward |
| Licence and terms | CC BY-IGO (licence shown on HDX, checked 2026-11-08); cite WFP |
| Known limits | Markets are added and dropped over time; gaps; some prices are aggregates; delays of weeks to months |

## 2. CHIRPS v3.0 monthly rainfall

| Item | Detail |
|---|---|
| Publisher and link | UCSB Climate Hazards Center: https://data.chc.ucsb.edu/products/CHIRPS/v3.0/monthly/global/cogs/ |
| What we use | Rainfall (mm) at each market's 0.05° (about 5 km) cell, read from cloud-optimised files; 1990 onward for the "normal" |
| Coverage | 60°S to 60°N, 1981 to about 2 months ago |
| Licence and terms | Public domain (CC0); cite Funk et al. |
| Known limits | A satellite estimate blended with stations; less reliable where stations are sparse; revised releases are possible |

## 3. NASA POWER (backup only)

| Item | Detail |
|---|---|
| Publisher and link | NASA LaRC: https://power.larc.nasa.gov |
| What we use | Monthly precipitation at the same points if CHIRPS fails (then used for ALL points, never mixed) |
| Coverage | Global, 1981 onward, 0.5° |
| Licence and terms | Free, no restrictions; cite NASA POWER |
| Known limits | Coarser (about 50 km); model-based |

## 4. UCDP GED and Candidate events

| Item | Detail |
|---|---|
| Publisher and link | Uppsala Conflict Data Program: https://ucdp.uu.se/downloads/ |
| What we use | Events and best-estimate fatalities within 50 km of each market, by month |
| Coverage | Global, 1989 to the last full year (GED) plus monthly candidate events |
| Licence and terms | CC BY 4.0; cite Sundberg and Melander (2013), Davies et al. |
| Known limits | Organised violence with at least one death only; candidate events are preliminary; locations are approximate. Locations are never shown on the website |

## 5. FAO Food Price Index (cereals)

| Item | Detail |
|---|---|
| Publisher and link | FAO: https://www.fao.org/worldfoodsituation/foodpricesindex/en/ |
| What we use | World cereal price index, monthly |
| Coverage | Global, 1990 onward |
| Licence and terms | CC BY 4.0 under FAO's Statistical Database Terms of Use (https://www.fao.org/contact-us/terms/db-terms-of-use/en/, checked 2026-11-08; the index page itself names no other licence). The raw file is not redistributed: the code downloads it |
| How to cite | FAO. 2026. FAO Food Price Index. Accessed DD Month YYYY. https://www.fao.org/worldfoodsituation/foodpricesindex/en/ Licence: CC-BY-4.0 |
| Known limits | International export prices, not local retail prices |

## What the two practice downloads contained

| | East Africa | India |
|---|---|---|
| Snapshot folder | `data/raw/20261108T163013Z` | `data/raw/20261108T171453Z` |
| Countries | 10 (BDI, DJI, ETH, KEN, RWA, SDN, SOM, SSD, TZA, UGA) | 1 (IND) |
| Markets | 323 | 57 |
| Price series (one food in one market) | 2,584 | 226 |
| Months | 2005-01 to 2019-12 | 2005-01 to 2019-12 |
| Rainfall source | CHIRPS v3.0 (5 km) | CHIRPS v3.0 (5 km) |

## How the data are prepared

> **In easy words:** the code reads each file by looking at what is inside it, takes one price per market and month, fills only very short gaps, and hides the test years before anything else can see them.

- Every reader recognises files by their **content**, not their name (see `src/earlyact/data/harmonise.py`).
- Monthly value of a series = median of WFP observations in that month. Gaps of up to 2 months are carried forward (never backward).
- The exploratory loader removes every month from 2020-01 onward **before** anything else reads the data.
- Every snapshot folder holds a `SHA256SUMS` file and a `fetch_log.json`; `python -m earlyact verify` re-checks them.

## Ethics

> **Important:** aggregate public data only. No personal data. Conflict event coordinates are used only as counts near markets and are never displayed. See `RESPONSIBLE_USE.md`.


---
*This page is copied from [docs/DATA_CARD.md](https://github.com/keyur140/early-act-kp26/blob/main/docs/DATA_CARD.md) in the repository; the repository copy is the reference.*
