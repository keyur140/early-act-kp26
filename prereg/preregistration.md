# Preregistration: Can open data forecast food price spikes worldwide before they happen? A preregistered retrospective and 12-month live test of EARLY-ACT KP26

**Author:** KEYUR SHAILESHKUMAR PATEL · ORCID [0009-0008-5261-043X](https://orcid.org/0009-0008-5261-043X)
**Affiliations:** 1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; 2) Independent researcher
*Conducted independently; not an official Brunel University London project.*

**Template:** OSF "Preregistration in secondary data analysis" (adapted; a prospective live arm is added). Submit at https://osf.io/registries
**Version:** DRAFT v0.4, 2026-11-28 (v0.2 of 2026-11-08 plus explanatory pictures and, in section 2.3, the disclosure of the world exploratory run (v0.3) and of three runs that were deleted and repeated (v0.4); no method changed) · Licence: CC BY 4.0
**Status:** all judgement calls were confirmed by the author on 2026-11-08. All blanks are filled (2026-11-27).

> This document describes methods only. Plain-language impact and recognition information is in the README and in `docs/EARLY-ACT_Impact_and_Recognition.pdf`, not here.

**Use of AI tools.** The research idea, questions, hypotheses and design choices are the author's. The code and this draft were written with help from an AI assistant (Claude, by Anthropic) under the author's direction and reviewed by the author, who takes full responsibility. Separately, the system can use a free local open model only to re-word computed numbers into plain language (section 5.9); it never makes or changes a forecast and plays no part in any hypothesis test.

---

## In easy words (summary of this plan)

We will check, in public and with rules fixed in advance, whether free open data can warn about sudden jumps in staple food prices (maize, rice, sorghum, wheat and similar) in thousands of markets worldwide, a few months before they happen, with a separate, fixed look at India. We test this twice: once on past years that the computer has hidden from us since the start (2020 onward), and once for real, by publishing sealed forecasts every month for 12 months before the prices are known. We will count the misses and false alarms as clearly as the hits.

![The planned procedure in one picture: free data, safety checks, eight models, a sealed forecast, public scoring.](../docs/img/how_it_works.png)

---

## 1. Study information

### 1.1 Title
Can open data forecast food price spikes worldwide before they happen? A preregistered retrospective and 12-month live test of EARLY-ACT KP26.

### 1.2 Research questions
- **RQ1.** How accurately can the monthly retail price of staple foods in individual markets worldwide be forecast 1, 2, 3, 6 and 12 months ahead using only free open data (market prices, satellite rainfall, conflict events, exchange rates and world cereal prices)?
- **RQ2.** How well do the resulting probabilities warn of price spikes (unusually large rises for that market), compared with each market's own usual spike rate?
- **RQ3.** Are the forecast ranges honest (does an 80% range contain the real price about 80% of the time)?
- **RQ4.** Does satellite rainfall information add forecast accuracy beyond prices, currency, conflict and world prices?
- **RQ5 (descriptive).** How far ahead do forecasts remain useful, by country and region, and what is the economic value of acting on the warnings?

### 1.3 Hypotheses
All at the primary horizon of **3 months**, for the primary model **M7 (ensemble with conformal calibration)**. Each hypothesis is tested in two confirmatory stages (section 2.2): Stage A (retrospective locked period) and Stage B (live 12 months). Each stage is one family of five tests with Holm correction at α = 0.05. Fixed secondary results, outside the Holm families, are listed in section 5.5.

- **H1a.** M7 has a lower expected weighted interval score (WIS) than persistence ("no change", M0).
- **H1b.** M7 has a lower expected WIS than the seasonal naive forecast ("the same change as the same months last year", M1).
- **H2.** M7's spike probabilities have a lower expected Brier score than each series' own past spike rate (M2: the share of that series' past h-month changes, with outcomes known at the origin, that were spikes, shrunk toward the all-series rate known at the origin as if 10 extra months at that rate had been seen).
- **H3.** The share of real values inside M7's central 80% range lies within [0.75, 0.85] (equivalence, two one-sided tests).
- **H4.** Boosted trees (M4) with rainfall features have a lower expected WIS than the identical model without rainfall features.

The exact test of each hypothesis is in `config/hypotheses.yaml`, whose SHA-256 is part of the code fingerprint (section 3.2).

## 2. Design plan

### 2.1 Study type
Observational, secondary analysis of public aggregate statistics, with a prospective (live) forecasting arm. Fully computational: no human participants, no personal data.

### 2.2 Stages and blinding
| Stage | Origins and targets | Status at registration |
|---|---|---|
| Development (exploratory) | target months up to 2019-12 | used to build and check the system; never confirmatory |
| **A: retrospective locked period** | target months 2020-01 to the last month in the frozen snapshot | hidden by code; run once after registration |
| **B: live, prospective** | 12 monthly issues, first issue **2027-01** (rule below); targets 1 to 12 months after each issue's data month | forecasts do not exist yet |

**First live issue rule.** The first counted issue is 2027-01. If this registration is not public on OSF by 31 December 2026, the first counted issue is instead the first calendar month that starts after the registration became public (for example 2027-02); this is not a deviation. A practice issue for 2026-12 (`issue --practice`, stored apart in `live/practice/`) rehearses the routine and is never counted or tested.

During development every value from **2020-01** onward is removed by the data loader (`load_snapshot`, stage `exploratory`) before any other code runs, and the run fails if any such month reaches a table (an assertion in code). Stage A runs only with `--stage confirmatory`, which refuses to start unless `config/prereg_lock.yaml` records this registration.

Stage B issues are created by `python -m earlyact issue --month YYYY-MM`. Each issue folder (forecasts, manifest, data snapshot fingerprint, code fingerprint) is fingerprinted with SHA-256 (`SHA256SUMS`), summarised by a Merkle root (`ISSUE_ROOT.txt`), uploaded to this OSF project before the end of the issue month, and timestamped independently with OpenTimestamps. Scoring (`python -m earlyact score`) refuses to run if any byte of an issue has changed.

![Timeline of the two confirmatory stages and the scoring that follows.](../docs/img/timeline.png)

### 2.3 Prior knowledge of the data
The data are public. The author has seen headline food-price news and WFP/FAO price bulletins for recent years. No model, test or descriptive comparison has been run on any month from 2020-01 onward. Before registration the following were run and are deposited with their fingerprints:
1. Fake-world validation (`python -m earlyact validate`): four synthetic worlds with planted truths (section 5.10).
2. Small exploratory runs on real data, development years only (target months up to 2019-12), to find data problems before registration:
   - East Africa (10 countries), first run `20261108T164944Z_exploratory` (fingerprint `e9abca5c3bb6b671fbb8d309187792cb48fe39687c9ecc1be131955ebc7dab73`), made before the fixes in `ISSUES.md` #8, #9 and #12;
   - East Africa, final run with the deposited code: `20261108T173750Z_exploratory_east_africa` (fingerprint `10bc1870a91ab6ae45d60e30fa3e4dd311cb005c92e17ffdff99cea3534a733b`);
   - India, final run with the deposited code: `20261108T173750Z_exploratory_india` (fingerprint `fef36d0bb4ff1deb604204d0a3be4bfdb238c254aa8bec5e8e05a2aff6d7e26a`);
   - all countries, with the deposited code and a world data snapshot limited to years up to 2019 (snapshot fingerprint `a10cac23b5a9a307f2a532cb04e0fb5f9b7bb188a1a585d66323814119bb27a2`): `20261120T152825Z_exploratory` (fingerprint `c0d2cc977a867bb2c4268b7a0746d76758c7d61820abc7125050d6061efba2cd`), run on 2026-11-20 to check that the pipeline works at world scale. No code or setting was changed after it.

   - runs that were deleted and repeated, listed here so that every run is disclosed (all on development years only; their rows remain in `runs/index.csv`): `20261108T172332Z_exploratory` (fingerprint `9746b61fc27614e04f9611ca942fb64a168242d6f5f88916e025b803687382ca`, with an earlier code version `56be5029bd69b3c5a867ff66a800baa71be89743667a452976a362880434b2d2`): an India run that was started in the same second as an East Africa run, so both wrote into one folder (`ISSUES.md` #12); both were deleted and repeated as the two final runs above; and two fake-world W1 runs made while the validation was being built (`20261108T164211Z_exploratory_SYNTHETIC_W1_planted`, fingerprint `4a8e0bd480c656cee357a964add94799deae15a19615ba3922869592916064f8`; `20261108T170755Z_exploratory_SYNTHETIC_W1_planted`, fingerprint `b76e1898f32b14d2b58ae1d1aa8cf56c90d931217ff052fa39b34495b44dbc05`).

   Problems found and what was changed are listed in `ISSUES.md`. After the first East Africa run the author also chose to add the 12-month horizon (for longer preparation time) and the India focus check (the author's country); neither choice was based on that run's results. No 2020 or later month was used in any of these runs.

## 3. Data

### 3.1 Sources (all free)
| Source | Used for | Resolution |
|---|---|---|
| WFP market prices (HDX "Global - Food Prices") | target and price features; implied exchange rates | market × commodity × month |
| CHIRPS v3.0 monthly rainfall (UCSB Climate Hazards Center) | rainfall anomalies at each market's 0.05° (about 5 km) cell | 0.05° × month |
| NASA POWER monthly precipitation | backup only: if CHIRPS fails for any month, all points use POWER (never mixed) | 0.5° × month |
| UCDP Georeferenced Event Dataset (final) and UCDP Candidate (monthly) | conflict events within 50 km of each market | event |
| FAO Food Price Index (cereals) | world cereal prices | month |

Details, licences and limits: `docs/DATA_CARD.md`.

### 3.2 Data freeze and integrity
`python -m earlyact fetch` downloads all sources into a dated snapshot and writes `SHA256SUMS`; the snapshot fingerprint is the SHA-256 of that file. Every run records the snapshot fingerprint, the code fingerprint (SHA-256 over all code and configuration files), all package versions and the seed in its `manifest.json`, writes `SHA256SUMS` and a Merkle root for all outputs, and is re-checkable with `python -m earlyact verify-run`.

- **Stage A data snapshot fingerprint:** `d299b091586bf6b94925b4a5fccaedb53af6097558d9f6a5e3ce69d27a038a63` (snapshot `20261127T185811Z`, fetched 2026-11-27 for all countries and years 2005 to 2026; downloaded and fingerprinted only: no table, feature, model or test has read any month from 2020-01 onward)
- **Code and configuration fingerprint (deposited version):** `ba004ee5ff8abcbb840b53c5f814775959ebeaffd14f19333da2ecccdf006059` (re-check with `python -m earlyact hash-code`)
- **Explainer model digest (not used in any test):** not applicable. The optional local AI explainer is not used in any test and was not installed for the registered runs; every plain-language sentence so far was written by the code template. If the explainer is used for the live website, its digest (`python -m earlyact llm-check`) will be recorded in `docs/deviations.md` before the first issue that uses it.
- **Master seed:** 20261108

![How each live issue is sealed before the outcome exists.](../docs/img/sealed_forecasts.png)

### 3.3 Unit of analysis
One series = one market × one staple commodity (WFP category "cereals and tubers") × retail price in local currency × unit. Monthly values are the median of WFP observations in that month. Gaps of up to 2 months are filled by carrying the last value forward (never backward); longer gaps stay missing. A series enters forecasting once it has at least 36 observed months and at least 24 past 3-month changes. At a live issue, a series is forecast if its latest price is at most 2 months older than the issue's data month (the same carry-forward rule, so the live forecasts are made exactly as in the past test).

### 3.4 Sample size and power
Stage A: all qualifying series worldwide (expected several thousand series in about 70 to 90 countries) over about 70 target months. Stage B: 12 issues × all qualifying series with a price in the issue's data month. Inference resamples whole countries (section 5.4), so the effective sample is the number of countries (the India focus check resamples markets). The fake-world validation (section 5.10) shows the pipeline detects planted effects with 12 countries. Power analysis on the real Stage B design cannot be completed before the forecasts exist; the minimum detectable relative WIS difference will be reported with the results.

### 3.5 Stopping rule
Stage A: one run on the snapshot fingerprinted above. Stage B: exactly 12 issues. If an issue cannot be produced in a month (for example a source is down for the whole month), that month is skipped and recorded as a deviation; the 12-issue count is then completed with the following month(s), up to 3 extra months.

## 4. Variables

### 4.1 Outcome
For origin month L (the latest month with a known price) and horizon h, the outcome is the change in log price, y = log p(L+h) − log p(L).

### 4.2 Spike definition
Spike(L, h) = 1 if (y − m) / s ≥ **1.0**, where m and s are the mean and standard deviation of that series' own h-month log changes observed up to month L only (at least 24 changes; if fewer, s is the 3-month spread scaled by √(h/3); s is never below 0.01). Inspired by FAO GIEWS's Indicator of Price Anomalies, but strictly past-only so it is known when the forecast is made. A "severe" spike uses 2.0 (descriptive only).

![The spike definition as a picture. The numbers in it are made up to explain the idea; they are not data.](../docs/img/what_is_a_spike.png)

### 4.3 Predictors (all known at the origin month L)
Price changes over 1, 3, 6 and 12 months; 12-month volatility; distance from the 12-month average; country and commodity medians of the 3-month change; implied exchange-rate changes over 1 and 3 months; FAO cereal index 3-month change; UCDP events and fatalities within 50 km over the last 3 months and their change; CHIRPS rainfall anomaly (last month and last 3 months) against the same calendar months in **earlier years only** (at least 10 years); seasonal expected change (past-only mean monthly change by calendar month); the seasonal naive change; the series' own mean and spread of h-month changes; calendar month; months of history. Publication delays are applied (each source known one month after the month it describes).

## 5. Analysis plan

### 5.1 Forecasting design
Rolling origin. Models are refitted once a year (each January) on all rows whose target month is already known at that time, and forecast every origin in that year. For Stage B, models are refitted at each issue on all data known at the issue.

### 5.2 Models (the ladder)
Each model gives 9 quantiles (2.5, 5, 10, 25, 50, 75, 90, 95, 97.5%) of y.
- M0 persistence: median 0, normal spread with the series' past h-month SD.
- M1 seasonal naive: the change over the same months last year, same spread.
- M2 drift climatology: the series' past mean h-month change, same spread. Its spike probability is the series' own past spike rate as defined in H2 (the H2 comparator), not a value read from its quantiles.
- M3 pooled ridge regression with empirical residual quantiles (target scaled by the series' past SD).
- M4 LightGBM quantile regression (one model per quantile; 300 trees, learning rate 0.05, 31 leaves, deterministic).
- M5 multi-quantile neural network (NumPy; two hidden layers of 64 and 32; pinball loss; Adam; early stopping on the most recent 10% of training rows).
- M6 equal-weight average of M3, M4 and M5 quantiles (sorted).
- **M7 (primary):** M6 with conformalised quantile regression: for each central interval, the past-only conformity scores of M6's own out-of-sample forecasts from the previous 24 months (targets known at the origin, at least 200 points) widen or narrow the interval; the median is unchanged.
- M4 without rainfall: identical to M4 with the two rainfall features removed (H4 comparator).
- Safety cap: no forecast change may exceed log(5) in either direction; every capped value is counted and reported.

### 5.3 Scores
WIS (Bracher et al. 2021) on y; coverage of the 50, 80, 90 and 95% ranges; Brier score of the spike probability, with P(spike) read from the forecast quantiles (linear between quantiles, normal-shaped tails; M2 as in section 5.2), rounded to 10 decimals so that equal forecasts are exact ties; AUC and average precision; hit rate, false-alarm ratio and d′ at a warning probability of **0.5**; relative economic value for cost/loss ratios 0.05 to 0.8; NDCG@25 for the monthly ranking of markets.

### 5.4 Statistical tests
H1a, H1b, H2, H4: paired differences in score on the same (series, origin) forecasts; one-sided test that the mean difference is below zero; p-value from a cluster bootstrap resampling countries with replacement (2,000 resamples, seeded). A t-test on country-level mean differences is reported as a robustness check. H3: two one-sided tests that the mean coverage exceeds 0.75 and is below 0.85, each by cluster bootstrap; p = the larger of the two.

Main estimates count every forecast equally. **Country-equal check (fixed in advance):** each test is repeated with every country counting the same (the mean of country means, tested with a t-test across countries; for H3 two one-sided t-tests). **India focus check (fixed in advance):** the same five tests on Indian series only, resampling markets instead of countries (one country cannot be resampled), with Holm correction within that family.

### 5.5 Multiplicity and inference criteria
Holm correction within each stage (5 tests). A hypothesis is supported in a stage if its Holm-adjusted p < 0.05 and (for H1a, H1b, H2, H4) the mean difference is negative. Stage B is the primary test of real-world foresight; Stage A is the primary test of retrospective skill. Both are reported in full whatever their result.

Fixed secondary results, reported in full but outside the two Holm families: (a) the country-equal check, flagged as "agrees" or "disagrees" with each main result; (b) the India focus check in each stage; (c) skill against persistence at every horizon, including 6 and 12 months, with country-bootstrap 95% intervals. For Stage B, the confirmatory tests run once all 12 issues are scored at 3 months; 6- and 12-month results are reported when their vintage dates have passed (the last 12-month targets in early 2029).

### 5.6 Data exclusion
Series failing the unit rules (section 3.3) are excluded. Rows with a missing outcome are not scored. No outlier removal beyond the safety cap. Price observations flagged by WFP as forecasts are not used (only "actual" and "aggregate").

### 5.7 Missing data
Missing predictors are standardised to zero for M3 and M5 and left missing for M4. Missing rainfall (for example a market outside CHIRPS coverage above 60° latitude) is handled the same way. If rainfall is unavailable for a whole stage, H4 is "not testable".

### 5.8 Exploratory and robustness analyses (not confirmatory)
All horizons (1, 2, 3, 6 and 12 months); the full model ladder; skill by country and region with the longest useful horizon; spike severity 2.0; economic value; reliability and PIT diagrams; ranking quality; a looser safety cap (log 10).

### 5.9 Guardrails and verification (every run)
Future-data guard: three random cut-off months; every value after each cut-off is changed (×50 + 7, rainfall made negative) and the run stops if any feature before the cut-off moves. Triple verification: number provenance of every printed number; independent recomputation of WIS, coverage, Brier, AUC and Holm; re-execution of a seeded block. Plain-language explanations: code computes all numbers; an optional local model (Qwen2.5 7B via Ollama, temperature 0) may only re-word them; any sentence with a number not in the computed facts is rejected and a code template is used. These explanations are not part of any test.

### 5.10 Software validation on fake worlds (done before registration)
Four synthetic worlds with pre-stated expectations (`config/validation_expectations.yaml`): W1 planted effects (H1a and H4 must be supported, coverage 70 to 90%); W2 no effects (H4 must not be supported); W3 a planted future-data leak (the guard must stop the run); W4 a mid-test currency shock in half the countries (coverage during the shock must be reported separately). Results: **11 of 11** expectations met (`20261108T173750Z_validation_SYNTHETIC`).

## 6. Other

### 6.1 Ethics
Aggregate public data only (market prices, gridded rainfall, counts of public conflict events). No personal data are collected, stored or inferred. Conflict event locations are never displayed. A public safety policy (`config/safety_policy.yaml`) governs what is shown. Ethics approval is not required for secondary analysis of public aggregate data; the author will confirm with Brunel's guidance if the work is later submitted for credit.

### 6.2 Deviations
Any change after registration is recorded in `docs/deviations.md` with date, reason and expected effect, and reported with the results.

### 6.3 Conflicts of interest and funding
None. No funding.

### 6.4 Materials
Code (MIT) and documents (CC BY 4.0) are deposited with this registration on OSF as a zip with its SHA-256. The OSF copy is the official one.

### 6.5 Use of AI tools
See the statement at the top of this document.
