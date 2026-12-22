# EARLY-ACT KP26: open, preregistered early warning of food price spikes worldwide

**Author:** KEYUR SHAILESHKUMAR PATEL · ORCID [0009-0008-5261-043X](https://orcid.org/0009-0008-5261-043X)
**Affiliations:** 1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; 2) KP26 Research Lab, London, UK
*Conducted independently; not an official Brunel University London project.*  
**Contact:** KP26 Research Lab, kp26.research.lab@gmail.com

**Use of AI assistance:** The research idea, questions, hypotheses and every design decision are the author's. An AI assistant (Claude, by Anthropic) was used under the author's direction to help write and test code and to draft documents; the author reviewed all outputs and takes full responsibility for the work. Separately, the system can use a free local open AI model (through Ollama) only to turn computed numbers into plain-language sentences. That model never makes or changes a forecast, and a number checker rejects any sentence with a number that code did not compute.

Licence: code AGPL-3.0-only (`LICENSE`) or a paid commercial licence (`COMMERCIAL.md`), except the registered code and release v0.1.0, which stay MIT (`NOTICE.md`); documents, figures and derived data CC BY 4.0 (`LICENSE-DOCS.md`). Source data keep their own licences (`docs/DATA_CARD.md`). Version 0.1.0.

![Version](https://img.shields.io/badge/version-0.1.0-2a78d6)
![Python](https://img.shields.io/badge/python-3.11%2B-2a78d6)
![Code licence](https://img.shields.io/badge/code-AGPL--3.0%20%2B%20commercial-0ca30c)
![Registered code](https://img.shields.io/badge/registered%20code-MIT-0ca30c)
![Docs licence](https://img.shields.io/badge/docs-CC%20BY%204.0-0ca30c)
[![Preregistration](https://img.shields.io/badge/OSF%20preregistration-10.17605%2FOSF.IO%2F8EYXK-2e7d32)](https://doi.org/10.17605/OSF.IO/8EYXK)
[![live-monthly](https://github.com/keyur140/early-act-kp26/actions/workflows/live-monthly.yml/badge.svg)](https://github.com/keyur140/early-act-kp26/actions/workflows/live-monthly.yml)
![Status](https://img.shields.io/badge/results-practice%20years%20only-eb6834)
![Tests](https://img.shields.io/badge/tests-34%20passing-0ca30c)
![ORCID](https://img.shields.io/badge/ORCID-0009--0008--5261--043X-a6ce39)

```mermaid
flowchart LR
    A["Free public data<br/>prices, rainfall,<br/>conflict, world prices"] --> B["Safety checks<br/>hidden years,<br/>future-data guard"]
    B --> C["8 models<br/>from no change<br/>to calibrated ensemble"]
    C --> D["Forecast<br/>range + spike chance<br/>1 to 12 months"]
    D --> E["Sealed<br/>SHA-256, OSF,<br/>timestamp"]
    E --> F["Scored in public<br/>hits, misses,<br/>false alarms"]
    F --> G["Website<br/>Easy and Expert views"]
```

```mermaid
timeline
    title Study timeline
    Nov 2026 : Software built : Fake-world checks 11 of 11 : Practice runs (East Africa, India, world) : OSF registration (28 Nov)
             : Stage A on hidden years 2020 onward (28 Nov)
    Dec 2026 : Practice live issue
    2027 : 12 sealed monthly live issues
    2028 : Main live result (about May)
```

---

## What it does, in one paragraph

Before a famine or forced displacement, the price of staple food usually jumps: families sell animals, skip meals and finally leave. EARLY-ACT KP26 reads free public data every month (food prices in thousands of markets in about 90 countries, satellite rainfall at about 5 km, conflict events, currency changes and world cereal prices) and estimates, for each market, the chance of an unusually sharp price rise in the next 1 to 12 months, with a separate, fixed look at **India** (57 city markets for rice, wheat, wheat flour and potatoes). It then **seals those forecasts with SHA-256 fingerprints and publishes them before the real prices exist**, and later scores them in public, counting every miss and false alarm. A website shows the results in an **Easy** view (traffic lights and plain sentences) and an **Expert** view (ranges, scores and the full track record).

## In easy words

- **The problem:** help usually arrives after a food crisis is already visible. Acting a few months earlier is cheaper and protects lives and dignity, but early-warning forecasts are rarely tested honestly on the future.
- **What we do:** every month we make forecasts, lock them so nobody (including us) can change them, and check them later against what really happened.
- **What you see:** a map with green (calm), amber (watch), red (spike likely) and grey (too uncertain to call) markets, and a short sentence for each.
- **What it is not:** a promise. A warning means "get ready", not "it will happen". The track record, including mistakes, is always shown next to the warnings.

![How the system works, from free data to a public track record.](https://raw.githubusercontent.com/keyur140/early-act-kp26/main/docs/img/how_it_works.png)

![The Easy view of the example website for India (57 city markets). A practice example made from December 2019 data, not a current warning. The map background in this screenshot is simplified.](https://raw.githubusercontent.com/keyur140/early-act-kp26/main/docs/img/website_india_easy.png)


---
*This page is copied from [README.md](https://github.com/keyur140/early-act-kp26/blob/main/README.md) in the repository; the repository copy is the reference.*
