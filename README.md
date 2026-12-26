<p align="center">
  <img src="https://raw.githubusercontent.com/keyur140/keyur140/main/assets/kp26-banner.png" alt="KP26 Research Lab — Keyur Patel" width="720"></p> <p align="center"><img src="https://capsule-render.vercel.app/api?type=waving&color=0:008A17,50:F2A600,100:D55E00&height=150&section=header&text=EARLY-ACT%20KP26&fontColor=ffffff&fontSize=44&desc=Open%2C%20preregistered%20early%20warning%20of%20food%20price%20spikes%20worldwide&descSize=15&descAlignY=72" alt="EARLY-ACT KP26" width="100%"/>
</p>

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
[![Zenodo DOI](https://zenodo.org/badge/1474823343.svg)](https://zenodo.org/badge/latestdoi/1474823343)
[![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/keyur140/early-act-kp26/badge)](https://scorecard.dev/viewer/?uri=github.com/keyur140/early-act-kp26)
[![OpenSSF Best Practices](https://www.bestpractices.dev/projects/18015/badge)](https://www.bestpractices.dev/projects/18015)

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

![How the system works, from free data to a public track record.](docs/img/how_it_works.png)

![The Easy view of the example website for India (57 city markets). A practice example made from December 2019 data, not a current warning. The map background in this screenshot is simplified.](docs/img/website_india_easy.png)

## Stage A result (registered test on the hidden years, 28 Nov 2026)

> **Key result (from `results/stageA/registered`, target months 2020-01 to 2026-11):** three months ahead the main model had 11.3% less error than "no change" over 516,400 forecasts in 81 countries, and its 80% ranges held the real price 80.9% of the time. Supported: H1a, H1b, H2, H3. Not supported: H4 (rainfall). The red warnings are weak: they came before 1.7% of spikes.

Full paper, in formal prose with nine figures: [`docs/STAGE_A_PAPER.md`](docs/STAGE_A_PAPER.md) ([PDF](docs/Stage_A_Paper.pdf)); the first, list-based version is [`docs/STAGE_A_PREPRINT.md`](docs/STAGE_A_PREPRINT.md) ([PDF](docs/Stage_A_Preprint.pdf)), with the same results. Every number in both is read from the run files. Problems and changes are disclosed in [`ISSUES.md`](ISSUES.md) (#17 to #27) and [`docs/deviations.md`](docs/deviations.md) (#2, #3). All Stage A files, including the full sealed run: OSF registration https://osf.io/q3my5/ (DOI [10.17605/OSF.IO/Q3MY5](https://doi.org/10.17605/OSF.IO/Q3MY5)). Preprint: SocArXiv did not accept the first, list-based version on 2026-11-28 because its moderators accept only papers in continuous formal prose (ISSUES #22); the prose version above was resubmitted to the same preprint on 2026-12-03. SocArXiv did not accept it either, on 2026-12-04; the moderator's reason was its AI policy (https://socopen.org/ai-policy/), not the results (ISSUES #22). The paper and every result stay public in the OSF results registration. The author decided on 2026-12-11 not to seek a preprint for now; OSF is the public record.

## Live stage (sealed monthly issues)

> **Practice issue 2026-12 (never counted):** sealed on 2026-12-10 at 20:13 UTC with the registered code (`ba004ee5...`), 6,653 market series, forecasts 1, 2, 3, 6 and 12 months ahead. SHA-256 of `SHA256SUMS` `9aea2bad8c514c4d5b664fcb99c4a5716aed23c45eda4e456fafed9a62ed76f9`, Merkle root `8524f84bd6fa7e81ebd9bd3567cbdcad6de3f0ef157ea776d1a156cfd150bd9f`. Kept as release [practice-2026-12](https://github.com/keyur140/early-act-kp26/releases/tag/practice-2026-12) and registered on OSF at https://osf.io/avkrm/. Public record: [`live/practice/2026-12/`](live/practice/2026-12/). No forecast can be scored before its target month is two full months past.

**What the practice issue says** (main model M7; from the issue report [`live/reports/practice-2026-12.md`](live/reports/practice-2026-12.md), [PDF](live/reports/practice-2026-12.pdf)): 1,487 markets in 51 countries, 107 foods. Red warnings (spike chance at least 50%): **0** at 1 month, **6** at 2 months, **8** at 3 months (the main horizon), **49** at 6 months and **135** at 12 months, out of 6,653 series each. Most are in Benin (86 over all horizons), Cameroon (21) and India (16, all at 6 or 12 months). These are forecasts, not results: the first 1-month scores come in March 2027 and the 3-month ones in May 2027. Red warnings were weak in Stage A, so read them as "watch this market".

> **Honest note:** the practice issue was registered on OSF three times by a bug in the routine (identical files; [`ISSUES.md`](ISSUES.md) #25, now fixed). https://osf.io/avkrm/ is the official record; the two copies (unz3q, pkefd) were withdrawn on OSF as duplicates. Every new issue now gets its own report in [`live/reports/`](live/reports/), also attached to its release and its OSF registration.

> **Honest note:** the practice issue very likely used the backup rainfall data (NASA POWER, about 50 km) instead of the main source (CHIRPS, 5 km), because CHIRPS could not be read on GitHub's computers. The registered plan allows this, but it was not noticed or stated at the time ([`ISSUES.md`](ISSUES.md) #27). The download is fixed for the counted issues, and every issue report now names its rainfall source.

The 12 counted issues start in 2027-01. Scores appear in [`live/LIVE_RESULTS.md`](live/LIVE_RESULTS.md), rebuilt by the monthly routine. To check or repeat any of this, see [`REPRODUCE.md`](REPRODUCE.md).

## Results so far (practice runs, not findings)

> **Honest note:** these numbers come from the years 2012 to 2019, which were also used to build the models. They are a rehearsal. The registered tests give the real answer: Stage A on the hidden years (result above), then 12 live months in 2027.

![The five registered questions in the two practice runs.](docs/img/results_scoreboard.png)

![How far ahead the forecasts help.](docs/img/results_skill_by_horizon.png)

| 3 months ahead | World (75 countries tested, 6,587 series) | East Africa (10 countries, 323 markets) | India (57 city markets) |
|---|---|---|---|
| Error compared with "no change" | 11.8% lower (95% interval 10.5% to 13.0%) | 8.9% lower | 12.0% lower |
| Real prices inside the 80% range | 79.5% | 80.3% | 79.6% |
| Spikes that got a red warning first | 2.0% | 4.3% | 4.5% |
| Red warnings that were right | 53% | 51% | 29% |
| Useful up to | 12 months (+4.8% at 12) | 6 months | 6 months |
| Registered questions passed | H1a, H1b, H2, H3 (not H4) | H1a, H1b, H2, H3 (not H4) | H1a, H1b, H3, H4 (not H2) |
| Fake-world validation | 11 of 11 checks passed (same software) | | |

Every number, with tables and charts: [`docs/Exploratory_Results.pdf`](docs/Exploratory_Results.pdf).

## Documents (each has an easy-language part)

| Document | For | Colour PDF (and its source) |
|---|---|---|
| Project brief | Everyone: what, why, plan, results so far | `docs/Project_Brief.pdf` (`docs/PROJECT_BRIEF.md`) |
| Introduction in three layers | Everyone, then decision-makers, then specialists | `docs/Introduction.pdf` (`docs/INTRODUCTION.md`) |
| Impact and recognition | Everyone | `docs/EARLY-ACT_Impact_and_Recognition.pdf` (`docs/IMPACT.md`) |
| Practice results | Everyone who wants the numbers | `docs/Exploratory_Results.pdf` (`docs/EXPLORATORY_RESULTS.md`) |
| Preregistration (registered on OSF, https://osf.io/8eyxk/; the file name still says DRAFT) | Reviewers: the plan fixed in advance, methods only | `prereg/preregistration_DRAFT.pdf` (`prereg/preregistration.md`) |
| Registration guide | The author: how to register on OSF | `prereg/OSF_Submission_Guide.pdf` (`prereg/OSF_SUBMISSION_GUIDE.md`) |
| Live protocol | Whoever runs the 12 live months | `docs/Live_Protocol.pdf` (`docs/LIVE_PROTOCOL.md`) |
| Data card | Specialists and data users | `docs/Data_Card.pdf` (`docs/DATA_CARD.md`) |
| Model card | Specialists and model users | `docs/Model_Card.pdf` (`docs/MODEL_CARD.md`) |
| This page | New users | `docs/Read_Me_First.pdf` (`README.md`) |

The PDFs are built from the Markdown sources with `python tools/make_docs_pdfs.py`. The pictures in `docs/img/` are drawn from the runs' own result files with `python tools/make_visuals.py <east_africa_run> <india_run>`, and the website screenshots are taken with `node tools/make_screenshots.js`.

## What this project can change (impact, in plain words)

| Who | What they get | How big the effect could be (honest) |
|---|---|---|
| Humanitarian agencies with "anticipatory action" plans (cash released when a forecast crosses a trigger) | A free, open forecast they can tie triggers to, with a public track record of how reliable it is | **Medium to high**, if the live year shows skill: the forecast is the weak link in these plans today |
| Governments and local planners in food-insecure countries | A monthly, market-by-market watch list with plain explanations | **Medium**: a first screen to start preparing stock, transport and cash, not a final decision |
| Researchers | An open, preregistered benchmark: fixed data, fixed scoring, eight models to beat, and a live record nobody can edit afterwards | **High**: very few early-warning claims are tested on truly unseen months |
| People living in the markets covered | Earlier help if agencies act on the warnings | **Large but indirect**: it depends on agencies using it; the system itself delivers no aid |
| AI and open-science practice | A worked example of AI that is fenced in by code: it can explain numbers but never invent them | **Medium**: the pattern transfers to any AI that gives advice with numbers |

**How far the impact reaches:** the data cover about 90 countries and several thousand markets; the study is global. The forecasts are as detailed as honest data allow: per market and district, with rainfall shown on a 5 km grid. We do not forecast individual villages, because no data exist to check such forecasts and very detailed maps of vulnerable people could be misused.

**Honest limits:** markets that WFP does not monitor are not covered; prices are recorded with gaps and delays; sudden political shocks (a border closure, a currency collapse) cannot be foreseen from past data; and a forecast only helps if someone acts on it.

**Recognition, honestly:** as far as the author knows, no published system issues frozen, fingerprinted, preregistered monthly food-price-spike forecasts for thousands of markets worldwide and scores them in public including false alarms. That claim will be checked by a full literature review before the paper. Recognition here comes from rigour and openness, not from a single clever trick: preregistering, publishing the misses and letting anyone re-run every number is what earns respect from scientists and agencies. The full plain-language explainer, including what recognition this work can realistically bring, is in [`docs/EARLY-ACT_Impact_and_Recognition.pdf`](docs/EARLY-ACT_Impact_and_Recognition.pdf).

---

## Quick start

You need Python 3.11 or newer (tested on 3.13). No API key is needed for the study.

```bash
# macOS / Linux
./run_all.sh            # installs, runs the tests and the fake-world validation, downloads data, runs the exploratory stage

# Windows
run_all.bat
```

Or step by step:

```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
export PYTHONPATH=src                                    # Windows: set PYTHONPATH=src
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1        # one maths thread per run: much faster for parallel runs, identical reruns
python -m pytest -q                                      # 34 tests, including the leak trap
python -m earlyact validate --processes 2                # fake worlds with planted truths (about 30 to 60 minutes)
python -m earlyact fetch --region east_africa --last-year 2019   # small download (about 250 MB, 10 minutes)
python -m earlyact run --region east_africa              # exploratory run, development years only
```

Open `runs/<run>/reports/report.pdf` (easy-language report) and `runs/<run>/site/index.html` (website).

**Optional, free local AI explainer:** install [Ollama](https://ollama.com), then `ollama pull qwen2.5:7b` and `python -m earlyact llm-check`. Without it, explanations use a code template (the forecasts are identical either way).

**Global runs:** `python -m earlyact fetch` (all countries; about 1.2 GB and 1 to 2 hours, mostly reading rainfall at every market) then `python -m earlyact run`. A full global run takes several hours on a laptop; `--fast` gives a quick check (not results).

## Commands

| Command | What it does |
| --- | --- |
| `python -m earlyact fetch [--region R] [--countries A,B] [--last-year Y]` | Download all sources into `data/raw/<UTC time>/` and freeze them with SHA-256 |
| `python -m earlyact verify` | Check the latest snapshot against its `SHA256SUMS` |
| `python -m earlyact hash-code` | Print the code and configuration fingerprint for the preregistration |
| `python -m earlyact run` | Exploratory run (2020 onward stays hidden) |
| `python -m earlyact run --stage confirmatory` | Stage A, allowed only after OSF registration |
| `python -m earlyact run --synthetic W1_planted --fast` | Pipeline test on SYNTHETIC data (never results) |
| `python -m earlyact validate` | All four fake worlds against the pre-stated expectations |
| `python -m earlyact issue --month 2027-01` | Live: seal the forecasts for one month (Stage B) |
| `python -m earlyact issue --month 2026-12 --practice` | Practice issue: rehearse the routine; stored apart and never counted |
| `python -m earlyact run --region india` | Small run for India only (the author's focus country) |
| `python -m earlyact score --month 2027-01` | Live: score a sealed issue once real prices exist (refuses if the issue changed) |
| `python -m earlyact live-final` | Live: the confirmatory test after all 12 issues are scored |
| `python -m earlyact verify-run [runs/<run>]` | Re-verify a finished run (3 layers + SHA-256 of every file) |
| `python -m earlyact llm-check` | Check the local explainer model and print its digest |

## The research workflow (keep this order)

1. `python -m earlyact validate`: fake worlds must meet their pre-stated expectations.
2. `python -m earlyact fetch` and `python -m earlyact run`: exploratory, development years only.
3. Judgement calls: confirmed by the author on 2026-11-08 (marked [CONFIRMED] in `config/`). Results of steps 1 and 2 so far: `docs/EXPLORATORY_RESULTS.md` and `examples/`.
4. `python -m earlyact hash-code` must print `ba004ee5ff8abcbb840b53c5f814775959ebeaffd14f19333da2ecccdf006059` (the registered code). Fetch the global snapshot, fill its fingerprint into the preregistration, submit on OSF (`prereg/OSF_SUBMISSION_GUIDE.md`).
5. Put the OSF link and fingerprints into `config/prereg_lock.yaml`.
6. Stage A: `python -m earlyact run --stage confirmatory` once.
7. Stage B: a practice issue in December 2026, then 12 monthly issues from 2027-01 following `docs/LIVE_PROTOCOL.md`; score each; then `live-final`. The GitHub workflow `.github/workflows/live-monthly.yml` does the monthly steps automatically on the 10th of each month (setup in `docs/LIVE_PROTOCOL.md`, "Automated routine on GitHub"). Running live results: [`live/LIVE_RESULTS.md`](live/LIVE_RESULTS.md); website: https://keyur140.github.io/early-act-kp26/
8. Record any change after registration in `docs/deviations.md`.

## What every run saves

`runs/<UTC time>_<stage>/` contains `manifest.json` (authors, seed, code, configuration and data fingerprints, package versions, steps, audit counts), `logs/run.log`, `logs/audit.jsonl` (every fallback, capped value, rejected AI sentence and guard result), `logs/llm_calls.jsonl`, all tables (`tables/`), figures, `reports/report.pdf`, `reports/number_provenance.json`, the outlook forecasts, the website (`site/`), `verification.json`, `SHA256SUMS`, and `RUN_FINGERPRINT.txt` (SHA-256 of `SHA256SUMS` and a Merkle root of all files). `runs/index.csv` lists every run.

## Guardrails (enforced in code, each checked by a test)

| Guardrail | How it works |
| --- | --- |
| Locked period | The loader removes every month from 2020-01 before anything else runs; an assertion stops the run if one slips through |
| No future data | Values after three random cut-off months are changed (×50 + 7); if any feature before the cut-off moves, the run stops. A test plants a leaky feature and checks it is caught |
| Past-only normals | Rainfall "normal", seasonal patterns and each market's usual change use earlier data only (MEWS issue 12) |
| Model ladder | Each model must beat the simpler ones on the same forecasts: no change, seasonal, usual change, linear, boosted trees, neural net, ensemble, ensemble + conformal |
| Honest ranges | Conformal calibration re-sizes ranges from the model's own past-only mistakes |
| AI fenced in | The AI only re-words computed facts; invented numbers are rejected; a code template is the fallback |
| Safety cap | No forecast may exceed a 5× rise or fall; every use is logged (MEWS issue 3) |
| Deterministic | Fixed seeds, deterministic LightGBM, NumPy neural net, pinned packages, Dockerfile; a seeded block is re-run and must match exactly |
| Triple verification | Number provenance, independent recomputation (scikit-learn, statsmodels, pinball-form WIS), re-execution |
| Sealed live issues | SHA-256 + Merkle root + OSF upload + OpenTimestamps; scoring refuses a changed issue |

## Lessons carried over from the author's earlier projects

MEWS (future-data guard, safety cap, triple verification, issue log, retries with a backup source, past-only normals), Regional Opportunity Finder (three-level safety policy, known-answer checks for every scorer, AI restricted to checked numbers), Replication Oracle (prospective live arm, pinned model digests), Discovery Horizon (how far ahead forecasts stay useful), Meaning Translator (one fixed word scale for probabilities), AI Audit Pipeline (every AI number inserted by code and re-checked; "too uncertain" instead of a forced verdict), Logic-XAI (hit and false-alarm scoring with d′), and the fake-world validation used across the portfolio.

## Project layout

```
config/     settings, hypotheses, safety policy, word scale, fake-world expectations (part of the code fingerprint)
src/earlyact/  the package: data, features, guards, models, backtest, live issues, statistics, explainer, report, website
prereg/     OSF preregistration (methods only) and submission guide
docs/       project brief, introduction, impact, practice results, live protocol, data and model cards (Markdown + colour PDF), pictures in docs/img/
tests/      unit tests, including the leak trap and tamper checks
tools/      authorship stamp, issue list, picture, screenshot and PDF builders
data/       raw snapshots (frozen, hashed), manual drops, processed tables
runs/       one folder per run
live/       sealed monthly issues and their scores
examples/   example outputs (synthetic run and the small real exploratory run)
```

Known problems and what was done about each are listed in [ISSUES.md](ISSUES.md). Responsible use: [RESPONSIBLE_USE.md](RESPONSIBLE_USE.md).

## Licence

- **Code added or changed after release v0.1.0** (tools, tests, workflows, website code): GNU AGPL-3.0-only. It is free for research, teaching, humanitarian and other open work. If you run a changed version as an online service, you must share your changed source code with its users.
- **Paid option:** a commercial licence for closed products or paid services, from the author ([`COMMERCIAL.md`](COMMERCIAL.md)).
- **Registered code stays MIT:** `src/earlyact/`, `config/*.yaml`, `requirements.txt` and `AUTHORS.yaml` are inside the code fingerprint registered on OSF, so they keep their MIT headers ([`LICENSE-MIT-registered.txt`](LICENSE-MIT-registered.txt)). Release v0.1.0 and every OSF copy are MIT forever.
- **Documents, figures and derived data:** CC BY 4.0. Source data keep their own licences.

Details: [`NOTICE.md`](NOTICE.md).

## How to cite

If you use this software, data outputs or method, please cite:

> PATEL, KEYUR SHAILESHKUMAR (2026). *EARLY-ACT KP26: open, preregistered early warning of food price spikes worldwide* (Version 0.1.0) [Computer software]. ORCID: https://orcid.org/0009-0008-5261-043X. Conducted independently; not an official Brunel University London project.

BibTeX:

```bibtex
@software{patel_2026_earlyact_kp26,
  author  = {PATEL, KEYUR SHAILESHKUMAR},
  title   = {{EARLY-ACT KP26}: open, preregistered early warning of food price spikes worldwide},
  year    = {2026},
  version = {0.1.0},
  note    = {ORCID 0009-0008-5261-043X. Independent research; not an official Brunel University London project.}
}
```

Please also cite the OSF preregistration (KEYUR SHAILESHKUMAR PATEL, 2026, https://doi.org/10.17605/OSF.IO/8EYXK, registered 2026-11-28) and the data sources listed in `docs/DATA_CARD.md`. Machine-readable citation: [`CITATION.cff`](CITATION.cff).
