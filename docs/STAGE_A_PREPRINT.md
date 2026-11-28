# EARLY-ACT KP26, Stage A: a preregistered test of food price spike forecasts on hidden years

**KEYUR SHAILESHKUMAR PATEL** · ORCID [0009-0008-5261-043X](https://orcid.org/0009-0008-5261-043X)  
1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; 2) Independent researcher  
*Conducted independently; not an official Brunel University London project.*  
Preregistration: https://doi.org/10.17605/OSF.IO/8EYXK · Code and data: https://github.com/keyur140/early-act-kp26  
Run `20261128T120014Z_confirmatory` · run fingerprint `70ab362a47dbda9671c46ebd80e63d925722b7bd4ff7463b66bce9601610d4ff` · code `ba004ee5ff8abcbb840b53c5f814775959ebeaffd14f19333da2ecccdf006059` · data snapshot `d299b091586bf6b94925b4a5fccaedb53af6097558d9f6a5e3ce69d27a038a63`

*Preprint of the first registered test (Stage A, hidden past years). Not peer reviewed. The second registered test (12 live monthly issues, 2027) is reported separately when it ends.*

---

> **In easy words**
> - We built a computer system that forecasts local food prices a few months ahead and gives a chance that a price spike is coming. In this test it was scored in 81 countries (87 countries are in the data).
> - **The price forecasts work; the red warnings mostly do not.** Of 73,144 real spikes, a red warning (spike chance of 50% or more) came before only 1,231 (1.7%), and 1,002 red warnings were false alarms.
> - Before looking, we wrote down and published exactly how it would be judged (OSF, 2026-11-28 00:37 UTC). Then the code unlocked the years from 2020 onward, which it had never seen, and judged itself.
> - Three months ahead, its error was 11.3% lower than simply assuming the price stays the same.
> - Its 80% ranges held the real price 80.9% of the time (the honest answer is about 80%).
> - Registered questions passed: H1a, H1b, H2, H3. Not passed: H4. Weak and failed results are reported in full.

## Abstract

**Background.** This project asks, under rules fixed in advance, whether free open data can forecast local staple food prices a few months ahead and warn of sudden price spikes (plan, section 1). Stage A answers this on past years that the code kept hidden from the author until after registration.
**Methods.** We preregistered (https://doi.org/10.17605/OSF.IO/8EYXK) a ladder of eight forecasting models, from 'no change' to an ensemble with conformal calibration (primary model M7), for 28,187 monthly price series (4,759 markets, 87 countries; WFP prices, CHIRPS rainfall, conflict events). Models were refit every year on what was known at the time (rolling origin) and scored on target months from 2020-01 onward, which the code kept hidden until this single run. Five hypotheses (H1a to H4) were tested at 3 months ahead with Holm correction and resampling by country.
**Results.** On 516,400 forecasts 3 months ahead, M7's weighted interval score was 11.3% lower than persistence; 80% interval coverage was 80.9% and 95% coverage 95.3%; spike AUC was 0.706. Supported: H1a, H1b, H2, H3; not supported: H4. At the registered trigger, warnings caught only 1.7% of spikes, with a false alarm ratio of 44.9%: as a spike alarm at this trigger the system is not yet useful, while its price forecasts are.
**Conclusions.** On years it had never seen, the main model beat 'no change' at 3 months under the registered test. H4 was not supported. The live test in 2027 will check whether this holds on months that did not exist when the plan was registered.

## 1. What was registered and what was run

- Plan: https://doi.org/10.17605/OSF.IO/8EYXK (plan draft v0.4). Hypotheses, models, horizons, spike rule, trigger (50%), seed (20261108), the hidden-years lock and the Stage A period (target months 2020-01 onward, plan section 2.2) were fixed before the run.
- **Timing:** the plan became a public OSF registration at 2026-11-28 00:37:27 UTC. The first Stage A start was 6.95 hours later (2026-11-28 07:34:35 UTC); this run started 11.38 hours after registration (2026-11-28 12:00:14 UTC). No month from 2020 onward was read by any table, model or test before the registration (plan section 2.3).
- Code fingerprint `ba004ee5ff8abcbb840b53c5f814775959ebeaffd14f19333da2ecccdf006059`: the same as the registered one. Config fingerprint `e4d74da75d873ff5ba66ce20ab12654cc89d9c07d749944f524b11da40ce71ea`.
- Data: snapshot `data/raw/20261127T185811Z`, fingerprint `d299b091586bf6b94925b4a5fccaedb53af6097558d9f6a5e3ce69d27a038a63`, fetched before registration and never analysed before this run (matches the registered fingerprint). 1,375,487 price rows, 2005-01 to 2026-11; rainfall: CHIRPS v3.0 (5 km).
- Future-data guard: passed at 3 cut-off points. Re-running one seeded block gave identical forecasts: True. Independent checks (frozen verifier): 7 of 7 passed.
- Registered Stage A results folder `results/stageA/registered` (made by `tools/stageA_registered.py` from the run's forecast table, SHA-256 `b6f294e5df49d667a7c6e7516538aeb654161f263eb4c5ed7970da03f4c9a72b`): 22,145,912 forecast rows with target months 2020-01 to 2026-11 (rows whose real value is not yet known are not scored). Every row-level score in it (WIS, coverage, Brier) is one of the rows the frozen verifier recomputed.
- Countries: Of the 87 countries in the data, 81 have scored 3-month forecasts for target months 2020-01 onward. The other 6 have none: Eritrea, Gabon, Georgia, Nicaragua have no price after 2020-01; Fiji (16 months of prices), Venezuela (34 months of prices) have fewer than the registered minimum of 36 months of prices.
- Checks written without the project's code (`tools/stageA_independent_checks.py`): Appendix A.1 dates against the run summary and the raw WFP files: passed; Holm recomputed with statsmodels: passed (all 87 countries; 80 identical to the raw first and last month, the rest start later or end earlier because of the registered series filters; no month after 2026-11).
- Command: `python -m earlyact run --stage confirmatory --snapshot data/raw/20261127T185811Z --no-llm` (the plain-language explainer was not used, as registered).

## 2. Things that went wrong, and changes from the plan

All are logged in `ISSUES.md` and `docs/deviations.md`. None changed a model, a setting, the data or any forecast; ISSUES #20 changed which months are scored, to match the plan.

- **Two earlier starts of this same run were stopped by the computer before anything was scored** (ISSUES #17: a 2-hour limit on background jobs; ISSUES #18: out of memory while joining the forecasts into one table). Each time the run was started again unchanged. Neither produced any score or result, and both folders are deposited as they are.
- **The third start (this run) wrote every result in one uninterrupted pass, then ran out of memory in its own final self-check** (ISSUES #19, deviation #2). The frozen self-check was run on its own and passed, and the folder was sealed with the frozen integrity functions by `tools/finish_stopped_run.py` (see `FINISHED_SEPARATELY.md` in the run folder). No result was changed; the demo website of the run was not built. A full repeat on a computer with more memory is planned as a reproduction check.
- ISSUES #15: three runs deleted and repeated during development (development years only) were named in plan v0.4 before registration.
- **The frozen pipeline tested the hypotheses on every test month from 2012, but the plan defines Stage A as target months from 2020-01 only** (ISSUES #20, deviation #3). The registered tests in this paper are the frozen test functions, with the same settings and seed, applied by `tools/stageA_registered.py` to this run's own sealed forecasts with target months 2020-01 to 2026-11 (22,145,912 forecast rows, all models and horizons). Nothing was refit. The run's all-years results were read before this was found; they are shown in section 3.2, labelled as not the registered test. The 2020-01 boundary was not chosen after seeing them: it is written in the registered plan (section 2.2) and in the code's own lock setting (`periods.lock_start`).
- ISSUES #16: the frozen `score` command does not itself wait for the vintage date; this only affects the live stage and is handled there by procedure.
- Deviation #1: OSF no longer creates projects, so each live issue is its own OSF registration.

## 3. Results: the registered questions (3 months ahead)

| Question | Plain question | Forecasts (countries) | Effect | p | p (Holm) | Verdict | Equal-weight check |
|---|---|---|---|---|---|---|---|
| H1a | Main model's ranges more accurate than 'no change' (M0) | 516,400 (81) | -11.3% (95% CI -13.6% to -9.1%) | 0.0005 | 0.0025 | **supported** | -10.2%; better in 79 of 81 (agrees) |
| H1b | Main model's ranges more accurate than 'same as last year' (M1) | 516,400 (81) | -31.8% (95% CI -35.2% to -28.1%) | 0.0005 | 0.0025 | **supported** | -27.8%; better in 80 of 81 (agrees) |
| H2 | Main model's spike chances better than each series' own past spike rate | 516,400 (81) | -9.3% (95% CI -11.1% to -7.7%) | 0.0005 | 0.0025 | **supported** | -7.7%; better in 70 of 81 (agrees) |
| H3 | Main model's 80% ranges hold the real value 75% to 85% of the time | 516,400 (81) | coverage 80.9% (90% CI 79.7% to 82.0%; allowed 75% to 85%) | 0.0005 | 0.0025 | **supported** | 81.1%; 56 of 81 countries inside 75% to 85% (agrees) |
| H4 | Satellite rainfall makes the boosted trees more accurate | 516,400 (81) | -0.1% (95% CI -0.2% to +0.1%) | 0.131 | 0.131 | **not supported** | +0.0%; better in 42 of 81 (agrees) |

Effect: relative change in mean error (WIS for H1a, H1b, H4; Brier score for H2) against the comparison; negative means less error. For H3 it is the coverage itself. p: resampling by country (2,000 resamples, so the smallest possible p is 1/2,001 = 0.0005); Holm: corrected for the five questions (smallest possible 0.0025). Equal-weight check: every country counts the same.

Exact values, unrounded: H1a p = 0.0004997501249, Holm p = 0.002498750625; H1b p = 0.0004997501249, Holm p = 0.002498750625; H2 p = 0.0004997501249, Holm p = 0.002498750625; H3 p = 0.0004997501249, Holm p = 0.002498750625; H4 p = 0.1314342829, Holm p = 0.1314342829. When several raw p-values sit at the resampling floor, Holm gives each of them the same adjusted value.

### 3.1 Registered focus check: IND only

| Question | Plain question | Forecasts (markets) | Effect | p | p (Holm) | Verdict | Equal-weight check |
|---|---|---|---|---|---|---|---|
| H1a | Main model's ranges more accurate than 'no change' (M0) | 9,587 (60) | -13.7% (95% CI -15.4% to -12.1%) | 0.0005 | 0.0025 | **supported** | -14.2%; better in 60 of 60 (not applicable (one country)) |
| H1b | Main model's ranges more accurate than 'same as last year' (M1) | 9,587 (60) | -34.5% (95% CI -37.6% to -31.6%) | 0.0005 | 0.0025 | **supported** | -34.2%; better in 60 of 60 (not applicable (one country)) |
| H2 | Main model's spike chances better than each series' own past spike rate | 9,587 (60) | -3.9% (95% CI -5.3% to -2.3%) | 0.0005 | 0.0025 | **supported** | -4.2%; better in 42 of 60 (not applicable (one country)) |
| H3 | Main model's 80% ranges hold the real value 75% to 85% of the time | 9,587 (60) | coverage 77.1% (90% CI 76.1% to 78.3%; allowed 75% to 85%) | 0.0020 | 0.0040 | **supported** | 78.4%; 35 of 60 markets inside 75% to 85% (not applicable (one country)) |
| H4 | Satellite rainfall makes the boosted trees more accurate | 9,587 (60) | +1.0% (95% CI +0.8% to +1.2%) | 1.000 | 1.000 | **not supported** | +1.0%; better in 6 of 60 (not applicable (one country)) |

### 3.2 For comparison only: the run's own all-years test (not the registered test)

The frozen pipeline's table `tables/hypotheses.csv`, which scores every test month from 2012 onward and so mixes development years with the hidden years (ISSUES #20). Shown so nothing is hidden; it is not used for any claim.

| Question | Plain question | Forecasts (countries) | Effect | p | p (Holm) | Verdict | Equal-weight check |
|---|---|---|---|---|---|---|---|
| H1a | Main model's ranges more accurate than 'no change' (M0) | 758,716 (83) | -11.4% (95% CI -13.2% to -9.7%) | 0.0005 | 0.0025 | **supported** | -10.9%; better in 82 of 83 (agrees) |
| H1b | Main model's ranges more accurate than 'same as last year' (M1) | 758,716 (83) | -31.4% (95% CI -34.3% to -28.4%) | 0.0005 | 0.0025 | **supported** | -30.3%; better in 83 of 83 (agrees) |
| H2 | Main model's spike chances better than each series' own past spike rate | 758,716 (83) | -8.9% (95% CI -10.4% to -7.5%) | 0.0005 | 0.0025 | **supported** | -8.3%; better in 74 of 83 (agrees) |
| H3 | Main model's 80% ranges hold the real value 75% to 85% of the time | 758,716 (83) | coverage 80.5% (90% CI 79.6% to 81.3%; allowed 75% to 85%) | 0.0005 | 0.0025 | **supported** | 81.1%; 59 of 83 countries inside 75% to 85% (agrees) |
| H4 | Satellite rainfall makes the boosted trees more accurate | 758,716 (83) | -0.1% (95% CI -0.2% to +0.0%) | 0.050 | 0.050 | **supported** | -0.0%; better in 47 of 83 (DISAGREES (see report)) |

## 4. Other registered results

### 4.1 Skill by forecast distance (main model vs 'no change')

| Months ahead | Forecasts | Countries | Error vs 'no change' | 95% CI |
|---|---|---|---|---|
| 1 | 541,308 | 81 | 12.0% less error | +10.7% to +13.5% |
| 2 | 528,015 | 81 | 11.1% less error | +9.4% to +12.6% |
| 3 | 516,400 | 81 | 11.3% less error | +8.9% to +13.3% |
| 6 | 489,400 | 80 | 9.8% less error | +6.5% to +12.3% |
| 12 | 443,807 | 80 | 7.9% less error | +5.0% to +11.0% |

### 4.2 The model ladder at 3 months

| Model | Error (WIS) | Error vs 'no change' | 80% coverage | 95% coverage | Brier | AUC |
|---|---|---|---|---|---|---|
| M0 no change | 0.06828 | +0.0% | 81.1% | 91.3% | 0.1209 | 0.566 |
| M1 same as last year | 0.08876 | -30.0% | 71.2% | 85.2% | 0.1691 | 0.555 |
| M2 usual change | 0.06929 | -1.5% | 81.1% | 91.3% | 0.1245 | 0.536 |
| M3 pooled linear | 0.06486 | +5.0% | 77.0% | 93.3% | 0.1182 | 0.642 |
| M4 boosted trees | 0.06016 | +11.9% | 75.3% | 91.9% | 0.1122 | 0.717 |
| M4 boosted trees, no rainfall | 0.06020 | +11.8% | 75.4% | 91.9% | 0.1122 | 0.716 |
| M5 neural net | 0.06099 | +10.7% | 76.3% | 92.8% | 0.1139 | 0.699 |
| M6 ensemble | 0.06047 | +11.4% | 77.3% | 93.5% | 0.1130 | 0.708 |
| M7 ensemble + conformal calibration (primary) | 0.06056 | +11.3% | 80.9% | 95.3% | 0.1130 | 0.706 |

### 4.3 Warnings at the registered trigger (50% spike chance, 3 months ahead)

| Spikes | Warned (hits) | Missed | False alarms | Quiet and correct | Hit rate | False alarm ratio |
|---|---|---|---|---|---|---|
| 73,144 | 1,231 | 71,913 | 1,002 | 442,254 | 1.7% | 44.9% |

Economic value at each cost-loss ratio: 0.05: 0.0246, 0.1: 0.1754, 0.2: 0.1681, 0.3: 0.0466, 0.4: 0.0129, 0.5: 0.0031, 0.6: 0.0003, 0.7: -0.0009, 0.8: -0.0004.

Ranking the markets most at risk each month (NDCG): main model 0.577 vs random order 0.148 over 83 months.

## 5. What this means

- The verdicts are: H1a supported; H1b supported; H2 supported; H3 supported; H4 not supported.
- The registered rules decide what counts; numbers that look good but were not registered are not claims.
- The registered test is not the friendlier one: H4 is supported in the all-years table (Holm p = 0.050) but not supported in the registered test (Holm p = 0.131). The registered verdict is the one claimed.
- The 80% ranges are honest overall (80.9%), but not everywhere: they were inside 75% to 85% in 56 of 81 countries (Appendix A.3).
- In India, H2 passed but the gain is modest (-3.9% Brier score; better in 42 of 60 markets).
- The red warnings are weak: 98.3% of spikes came without a red warning. This is reported as it is and is not a reason to change the trigger, which stays fixed for the live stage.
- H4 did not pass, so it is not claimed.

## 6. Limitations

- This is an observational forecasting test on past years; it says nothing about cause and effect.
- Prices are WFP market series, which are uneven across countries and years; some countries have few markets.
- The hidden years (2020-01 to 2026-11) are one stretch of time; results on other years may differ. The live stage tests months that did not exist at registration.
- The author saw the development years (to 2019) while building the models (disclosed in the plan).

## 7. Use of AI assistants

An AI coding assistant (Claude, by Anthropic) helped write code, documents and this text under the author's direction. It did not choose hypotheses after seeing results. Every number in this text is read by `tools/stageA_preprint_md.py` from the run files, not typed. The forecasting models are ordinary statistical and machine-learning models; no language model makes any forecast.

## 8. Data, code and how to check

- Code: https://github.com/keyur140/early-act-kp26 (MIT). Plan and data snapshot fingerprints: https://doi.org/10.17605/OSF.IO/8EYXK.
- Run folder `20261128T120014Z_confirmatory` with SHA256SUMS; re-check with `python -m earlyact verify-run runs/20261128T120014Z_confirmatory`.
- Data sources and licences: `docs/DATA_CARD.md`.
- Every table in this paper is also a machine-readable file: `results/stageA/registered/tables/*.csv`, `results/stageA/registered/country_details.csv` and `summary.json` (Appendix A.1 is `data.by_country` in it). If a PDF reader garbles a table, use those files or the Markdown version `docs/STAGE_A_PREPRINT.md`.

## Appendix A. Full results, every country

Descriptive detail behind the registered tests. Registered verdicts are only those in section 3.

### A.1 Data by country

| Country | ISO3 | Markets | Price series | First month | Last month |
|---|---|---|---|---|---|
| Afghanistan | AFG | 40 | 225 | 2005-01 | 2026-11 |
| Algeria | DZA | 7 | 42 | 2015-04 | 2026-09 |
| Angola | AGO | 2 | 7 | 2008-01 | 2020-12 |
| Argentina | ARG | 1 | 4 | 2016-04 | 2022-05 |
| Armenia | ARM | 13 | 89 | 2011-04 | 2026-10 |
| Bangladesh | BGD | 105 | 269 | 2005-01 | 2026-08 |
| Belarus | BLR | 1 | 3 | 2009-01 | 2022-05 |
| Benin | BEN | 51 | 1,163 | 2007-01 | 2026-10 |
| Bhutan | BTN | 1 | 3 | 2009-10 | 2022-06 |
| Bolivia | BOL | 9 | 94 | 2009-01 | 2026-10 |
| Burkina Faso | BFA | 64 | 259 | 2005-01 | 2026-10 |
| Burundi | BDI | 72 | 560 | 2005-01 | 2026-10 |
| Cabo Verde | CPV | 3 | 16 | 2006-01 | 2022-05 |
| Cambodia | KHM | 68 | 105 | 2013-04 | 2026-09 |
| Cameroon | CMR | 76 | 729 | 2005-01 | 2026-09 |
| Central African Republic | CAF | 41 | 167 | 2005-01 | 2026-10 |
| Chad | TCD | 72 | 640 | 2005-01 | 2026-09 |
| Congo | COG | 13 | 60 | 2011-01 | 2026-09 |
| Congo, The Democratic Republic of the | COD | 196 | 1,530 | 2007-01 | 2026-09 |
| Côte d'Ivoire | CIV | 17 | 110 | 2005-01 | 2026-10 |
| Djibouti | DJI | 7 | 47 | 2008-05 | 2026-09 |
| Dominican Republic | DOM | 1 | 7 | 2006-01 | 2025-02 |
| Ecuador | ECU | 2 | 12 | 2023-06 | 2026-08 |
| Egypt | EGY | 1 | 3 | 2021-01 | 2026-09 |
| El Salvador | SLV | 1 | 3 | 2006-01 | 2026-10 |
| Eritrea | ERI | 2 | 6 | 2007-04 | 2009-02 |
| Eswatini | SWZ | 4 | 24 | 2014-01 | 2026-09 |
| Ethiopia | ETH | 112 | 830 | 2006-07 | 2026-09 |
| Fiji | FJI | 10 | 47 | 2021-03 | 2022-06 |
| Gabon | GAB | 1 | 3 | 2007-01 | 2017-06 |
| Gambia | GMB | 28 | 414 | 2006-01 | 2026-09 |
| Georgia | GEO | 1 | 2 | 2007-03 | 2011-03 |
| Ghana | GHA | 20 | 199 | 2019-08 | 2023-07 |
| Guinea | GIN | 19 | 108 | 2008-01 | 2026-08 |
| Guinea-Bissau | GNB | 45 | 434 | 2007-06 | 2026-09 |
| Haiti | HTI | 71 | 322 | 2005-01 | 2026-08 |
| India | IND | 169 | 699 | 2005-01 | 2026-10 |
| Indonesia | IDN | 221 | 838 | 2016-07 | 2026-11 |
| Iran | IRN | 1 | 5 | 2012-04 | 2026-11 |
| Iraq | IRQ | 19 | 113 | 2012-01 | 2026-11 |
| Jordan | JOR | 12 | 72 | 2016-06 | 2026-09 |
| Kazakhstan | KAZ | 4 | 8 | 2005-11 | 2020-11 |
| Kenya | KEN | 206 | 897 | 2006-01 | 2026-10 |
| Kyrgyzstan | KGZ | 34 | 274 | 2005-01 | 2026-10 |
| Laos | LAO | 17 | 102 | 2006-01 | 2026-08 |
| Lebanon | LBN | 27 | 143 | 2021-03 | 2026-08 |
| Lesotho | LSO | 10 | 45 | 2010-01 | 2026-09 |
| Liberia | LBR | 27 | 195 | 2006-04 | 2026-08 |
| Libya | LBY | 39 | 234 | 2017-06 | 2026-10 |
| Madagascar | MDG | 476 | 2,000 | 2005-01 | 2026-08 |
| Malawi | MWI | 129 | 1,024 | 2005-01 | 2026-11 |
| Mali | MLI | 139 | 1,348 | 2005-01 | 2026-10 |
| Mauritania | MRT | 37 | 342 | 2005-01 | 2026-10 |
| Mexico | MEX | 1 | 1 | 2007-01 | 2022-06 |
| Moldova | MDA | 4 | 30 | 2008-01 | 2026-03 |
| Mongolia | MNG | 5 | 11 | 2007-01 | 2022-05 |
| Mozambique | MOZ | 98 | 620 | 2005-01 | 2026-03 |
| Myanmar | MMR | 298 | 413 | 2008-01 | 2026-10 |
| Namibia | NAM | 8 | 56 | 2010-01 | 2026-06 |
| Nepal | NPL | 42 | 134 | 2005-01 | 2026-10 |
| Nicaragua | NIC | 1 | 4 | 2013-04 | 2019-08 |
| Niger | NER | 79 | 364 | 2005-01 | 2026-10 |
| Nigeria | NGA | 66 | 471 | 2014-05 | 2026-11 |
| Pakistan | PAK | 5 | 20 | 2005-01 | 2026-10 |
| Palestine, State of | PSE | 13 | 57 | 2007-01 | 2026-10 |
| Panama | PAN | 1 | 3 | 2006-01 | 2022-06 |
| Peru | PER | 1 | 9 | 2005-01 | 2021-12 |
| Philippines | PHL | 108 | 791 | 2005-01 | 2026-10 |
| Rwanda | RWA | 108 | 1,409 | 2008-01 | 2026-08 |
| Senegal | SEN | 67 | 697 | 2005-01 | 2026-10 |
| Sierra Leone | SLE | 15 | 90 | 2012-02 | 2026-06 |
| Somalia | SOM | 30 | 194 | 2005-01 | 2021-11 |
| South Sudan | SSD | 42 | 430 | 2006-01 | 2026-11 |
| Sri Lanka | LKA | 40 | 211 | 2005-01 | 2025-09 |
| Sudan | SDN | 19 | 83 | 2005-01 | 2026-10 |
| Syria | SYR | 100 | 887 | 2011-04 | 2026-11 |
| Tajikistan | TJK | 15 | 120 | 2005-01 | 2026-09 |
| Tanzania | TZA | 26 | 156 | 2016-01 | 2022-12 |
| Timor-Leste | TLS | 22 | 141 | 2008-04 | 2026-09 |
| Togo | TGO | 119 | 538 | 2005-01 | 2026-10 |
| Türkiye | TUR | 4 | 24 | 2017-01 | 2026-10 |
| Uganda | UGA | 42 | 211 | 2008-07 | 2026-10 |
| Ukraine | UKR | 27 | 360 | 2014-03 | 2026-10 |
| Venezuela | VEN | 50 | 238 | 2022-08 | 2025-05 |
| Yemen | YEM | 24 | 106 | 2009-03 | 2026-10 |
| Zambia | ZMB | 209 | 1,353 | 2005-01 | 2025-09 |
| Zimbabwe | ZWE | 326 | 1,080 | 2010-01 | 2026-05 |

Total: 87 countries, 4,759 markets, 28,187 series, 1,375,487 price rows. Countries with too little history are in the data but have no scored forecast in the hidden years.

### A.2 Error against 'no change' by country and forecast distance (main model)

Positive = less error than 'no change'. In brackets: 95% interval from resampling markets within the country. 'Useful up to' is the longest distance whose whole interval is above zero. A country with one market has no interval (there is nothing to resample), so it is not judged. 'Too few': fewer than 30 paired forecasts.

| Country | 1 month | 2 months | 3 months | 6 months | 12 months | Useful up to |
|---|---|---|---|---|---|---|
| Afghanistan | +4.9% (+3.9% to +6.0%) | +2.8% (+2.0% to +3.7%) | +2.0% (+1.1% to +2.9%) | -0.7% (-1.8% to +0.5%) | -7.1% (-8.8% to -5.4%) | 3 months |
| Algeria | +14.5% (+12.7% to +16.2%) | +13.5% (+10.8% to +15.9%) | +12.9% (+10.2% to +14.9%) | +10.8% (+8.0% to +12.6%) | +5.1% (+3.4% to +6.6%) | 12 months |
| Angola | +18.5% (one market: no interval) | +26.4% (one market: no interval) | +27.0% (one market: no interval) | +35.0% (one market: no interval) | +41.3% (one market: no interval) | not judged (one market) |
| Argentina | +7.7% (one market: no interval) | +12.1% (one market: no interval) | +14.9% (one market: no interval) | +21.1% (one market: no interval) | +18.2% (one market: no interval) | not judged (one market) |
| Armenia | +17.3% (+13.8% to +20.7%) | +20.6% (+18.4% to +22.5%) | +20.7% (+18.5% to +22.5%) | +14.0% (+12.5% to +15.6%) | +4.7% (+2.8% to +6.6%) | 12 months |
| Bangladesh | +11.2% (+8.5% to +13.6%) | +7.3% (+4.9% to +10.0%) | +4.9% (+2.8% to +7.3%) | -1.7% (-3.5% to +0.1%) | -6.7% (-10.2% to -3.2%) | 3 months |
| Belarus | +19.7% (one market: no interval) | +27.9% (one market: no interval) | +27.0% (one market: no interval) | +15.0% (one market: no interval) | -11.0% (one market: no interval) | not judged (one market) |
| Benin | +11.4% (+10.3% to +12.6%) | +10.5% (+9.2% to +11.7%) | +9.8% (+8.4% to +11.3%) | +6.5% (+5.1% to +8.1%) | -0.6% (-2.0% to +0.8%) | 6 months |
| Bolivia | +13.5% (+10.3% to +17.0%) | +8.7% (+6.1% to +11.8%) | +8.9% (+6.2% to +11.6%) | +7.7% (+3.8% to +12.0%) | +11.5% (+8.2% to +14.6%) | 12 months |
| Burkina Faso | +9.7% (+8.9% to +10.5%) | +11.8% (+10.8% to +12.8%) | +13.0% (+11.9% to +14.2%) | +10.2% (+9.2% to +11.3%) | +8.1% (+6.5% to +9.6%) | 12 months |
| Burundi | +10.9% (+10.3% to +11.4%) | +15.7% (+15.1% to +16.2%) | +18.1% (+17.5% to +18.8%) | +16.7% (+15.9% to +17.5%) | +10.7% (+9.9% to +11.4%) | 12 months |
| Cabo Verde | +6.4% (+6.2% to +6.6%) | +5.2% (+4.7% to +5.7%) | +6.4% (+6.4% to +6.5%) | +10.8% (+7.0% to +15.3%) | +20.9% (+11.8% to +30.7%) | 12 months |
| Cambodia | +6.7% (+5.1% to +8.6%) | +6.8% (+5.1% to +8.7%) | +5.9% (+3.9% to +8.1%) | +4.3% (+1.9% to +6.9%) | +12.8% (+9.2% to +16.7%) | 12 months |
| Cameroon | +15.0% (+12.4% to +17.8%) | +9.1% (+6.9% to +11.1%) | +8.6% (+6.4% to +10.8%) | +5.4% (+2.3% to +8.6%) | -0.0% (-5.5% to +5.6%) | 6 months |
| Central African Republic | +15.9% (+14.4% to +17.4%) | +17.6% (+16.3% to +18.8%) | +20.0% (+18.2% to +21.4%) | +19.5% (+17.5% to +21.4%) | +0.8% (-2.0% to +3.8%) | 6 months |
| Chad | +12.2% (+11.3% to +13.1%) | +14.0% (+13.2% to +14.8%) | +14.5% (+13.4% to +15.5%) | +17.3% (+16.4% to +18.2%) | +16.4% (+15.3% to +17.4%) | 12 months |
| Congo | +8.5% (+7.0% to +9.8%) | +8.5% (+3.1% to +10.3%) | +10.5% (+3.7% to +13.2%) | +7.4% (+2.9% to +12.4%) | +4.3% (-0.1% to +12.3%) | 6 months |
| Congo, The Democratic Republic of the | +7.5% (+5.7% to +9.2%) | +3.8% (+1.5% to +6.0%) | +4.1% (+1.7% to +6.4%) | +8.2% (+5.4% to +10.7%) | +9.7% (+5.9% to +12.6%) | 12 months |
| Côte d'Ivoire | +9.9% (+5.9% to +13.7%) | +11.4% (+5.9% to +16.5%) | +13.7% (+9.5% to +17.7%) | +13.0% (+9.9% to +15.8%) | +8.2% (+5.0% to +10.2%) | 12 months |
| Djibouti | +17.2% (+11.9% to +24.3%) | +14.2% (+9.8% to +20.4%) | +11.2% (+7.4% to +16.9%) | +8.6% (+7.3% to +10.1%) | +6.2% (+4.2% to +7.9%) | 12 months |
| Dominican Republic | +23.7% (one market: no interval) | +21.1% (one market: no interval) | +20.9% (one market: no interval) | +13.9% (one market: no interval) | +6.3% (one market: no interval) | not judged (one market) |
| Ecuador | +45.9% (+43.1% to +49.9%) | +33.8% (+31.4% to +37.3%) | +23.4% (+21.7% to +26.0%) | too few | too few | 3 months |
| Egypt | +20.1% (one market: no interval) | +13.4% (one market: no interval) | +6.1% (one market: no interval) | -17.8% (one market: no interval) | -45.1% (one market: no interval) | not judged (one market) |
| El Salvador | +12.3% (one market: no interval) | +6.7% (one market: no interval) | +4.7% (one market: no interval) | +6.4% (one market: no interval) | +11.6% (one market: no interval) | not judged (one market) |
| Eswatini | +13.9% (+11.0% to +16.5%) | +13.5% (+8.9% to +17.3%) | +13.0% (+10.0% to +15.6%) | +12.3% (+9.8% to +14.3%) | +12.5% (+8.3% to +15.7%) | 12 months |
| Ethiopia | +10.7% (+8.8% to +12.8%) | +8.5% (+7.0% to +10.2%) | +7.7% (+6.4% to +9.2%) | +7.6% (+6.0% to +9.3%) | +9.0% (+5.6% to +12.2%) | 12 months |
| Gambia | +27.1% (+25.9% to +28.4%) | +17.9% (+16.9% to +18.9%) | +12.7% (+11.8% to +13.6%) | +5.6% (+4.0% to +6.9%) | +6.7% (+4.8% to +8.1%) | 12 months |
| Ghana | +7.3% (+5.3% to +9.3%) | -9.2% (-14.1% to -4.6%) | -7.0% (-12.4% to -1.2%) | +9.2% (+3.7% to +14.0%) | +24.9% (+20.2% to +29.3%) | 12 months |
| Guinea | +17.1% (+14.7% to +19.3%) | +12.1% (+10.0% to +14.1%) | +11.2% (+9.2% to +13.0%) | +9.1% (+6.6% to +11.2%) | +9.7% (+7.6% to +11.6%) | 12 months |
| Guinea-Bissau | +15.9% (+13.8% to +17.8%) | +12.4% (+10.9% to +14.0%) | +13.3% (+11.8% to +14.7%) | +15.3% (+12.7% to +17.8%) | +5.2% (+2.0% to +8.3%) | 12 months |
| Haiti | +8.5% (+7.4% to +9.8%) | +8.5% (+6.7% to +10.4%) | +7.5% (+5.3% to +9.9%) | +5.3% (+3.1% to +7.8%) | +12.0% (+10.7% to +13.3%) | 12 months |
| India | +8.3% (+7.1% to +9.6%) | +11.0% (+9.8% to +12.3%) | +13.7% (+12.2% to +15.2%) | +18.0% (+16.7% to +19.4%) | +15.1% (+13.7% to +16.4%) | 12 months |
| Indonesia | +12.4% (+11.7% to +13.0%) | +12.0% (+11.3% to +12.7%) | +13.8% (+12.9% to +14.6%) | +20.7% (+19.7% to +21.6%) | +34.7% (+33.6% to +35.8%) | 12 months |
| Iran | +7.9% (one market: no interval) | +9.5% (one market: no interval) | +13.4% (one market: no interval) | +22.0% (one market: no interval) | +25.8% (one market: no interval) | not judged (one market) |
| Iraq | +21.2% (+17.8% to +25.0%) | +16.7% (+14.6% to +19.0%) | +14.8% (+13.0% to +16.6%) | +7.7% (+6.0% to +9.4%) | +5.3% (+3.0% to +7.4%) | 12 months |
| Jordan | +21.8% (+20.1% to +23.7%) | +19.4% (+18.1% to +20.9%) | +17.4% (+16.4% to +18.4%) | +11.3% (+10.3% to +12.6%) | -4.5% (-8.1% to -1.3%) | 6 months |
| Kazakhstan | +20.2% (+13.2% to +25.0%) | +25.8% (+17.4% to +33.3%) | +26.1% (+20.9% to +31.6%) | +28.4% (+22.1% to +32.8%) | +7.9% (+2.9% to +13.9%) | 12 months |
| Kenya | +12.0% (+9.1% to +15.1%) | +11.0% (+8.3% to +14.5%) | +11.1% (+7.7% to +14.2%) | +5.1% (+2.3% to +8.0%) | -5.1% (-8.5% to -1.2%) | 6 months |
| Kyrgyzstan | +16.3% (+14.7% to +17.7%) | +13.8% (+12.1% to +15.5%) | +13.6% (+11.9% to +15.4%) | +12.1% (+10.9% to +13.2%) | +9.0% (+7.1% to +11.1%) | 12 months |
| Laos | +19.6% (+16.4% to +22.9%) | +15.9% (+12.8% to +18.5%) | +14.5% (+11.4% to +16.9%) | +12.2% (+9.7% to +14.3%) | +17.3% (+15.4% to +19.4%) | 12 months |
| Lebanon | +26.0% (+20.5% to +30.3%) | +22.5% (+17.2% to +26.4%) | +12.4% (+9.3% to +14.7%) | -9.0% (-11.3% to -6.5%) | -24.4% (-27.9% to -20.1%) | 3 months |
| Lesotho | +15.0% (+13.6% to +16.4%) | +12.2% (+11.3% to +13.2%) | +11.8% (+10.9% to +12.5%) | +11.2% (+10.6% to +11.8%) | +10.6% (+9.8% to +11.6%) | 12 months |
| Liberia | +22.6% (+18.4% to +26.5%) | +19.6% (+15.2% to +24.1%) | +17.0% (+12.4% to +21.8%) | +10.2% (+6.0% to +13.6%) | +9.6% (-0.0% to +17.6%) | 6 months |
| Libya | +11.6% (+10.4% to +12.7%) | +7.7% (+6.5% to +9.0%) | +6.7% (+5.5% to +7.9%) | +6.8% (+5.4% to +8.1%) | +12.2% (+10.5% to +13.8%) | 12 months |
| Madagascar | +9.6% (+7.9% to +11.5%) | +7.6% (+5.3% to +9.6%) | +10.0% (+7.5% to +12.2%) | +7.5% (+4.2% to +9.6%) | +4.5% (-0.3% to +9.1%) | 6 months |
| Malawi | +12.0% (+10.8% to +13.3%) | +14.0% (+12.7% to +15.2%) | +16.1% (+14.8% to +17.3%) | +12.4% (+10.9% to +13.9%) | +0.7% (-1.0% to +2.4%) | 6 months |
| Mali | +13.0% (+12.1% to +14.0%) | +11.0% (+10.2% to +11.7%) | +11.6% (+10.9% to +12.3%) | +9.0% (+8.1% to +10.0%) | +6.7% (+5.4% to +8.1%) | 12 months |
| Mauritania | +14.5% (+12.3% to +16.7%) | +12.7% (+10.9% to +14.4%) | +12.9% (+11.0% to +14.8%) | +12.3% (+9.5% to +14.0%) | +10.2% (+5.1% to +14.9%) | 12 months |
| Mexico | +22.4% (one market: no interval) | +15.1% (one market: no interval) | +14.1% (one market: no interval) | +13.2% (one market: no interval) | +12.3% (one market: no interval) | not judged (one market) |
| Moldova | +25.0% (one market: no interval) | +23.5% (one market: no interval) | +22.9% (one market: no interval) | +11.2% (one market: no interval) | -20.7% (one market: no interval) | not judged (one market) |
| Mongolia | +24.3% (+15.6% to +32.0%) | +24.7% (+13.1% to +33.0%) | +24.1% (+16.3% to +29.8%) | +17.9% (+13.1% to +21.2%) | +7.6% (+0.8% to +13.4%) | 12 months |
| Mozambique | +14.6% (+12.9% to +16.7%) | +12.9% (+11.3% to +14.3%) | +13.9% (+12.0% to +15.7%) | +12.8% (+10.5% to +14.5%) | +3.2% (+0.9% to +5.1%) | 12 months |
| Myanmar | +9.0% (+7.2% to +10.9%) | +8.0% (+6.4% to +9.7%) | +8.9% (+7.5% to +10.3%) | +10.5% (+8.4% to +12.3%) | +10.1% (+6.4% to +13.1%) | 12 months |
| Namibia | +16.3% (+12.4% to +20.9%) | +11.8% (+8.5% to +17.1%) | +10.2% (+7.1% to +14.5%) | +8.7% (+5.9% to +11.0%) | +6.5% (+2.5% to +9.9%) | 12 months |
| Nepal | +14.3% (+12.6% to +16.2%) | +13.7% (+11.7% to +15.6%) | +13.5% (+10.6% to +16.2%) | +11.2% (+7.1% to +14.8%) | +2.6% (-0.6% to +5.5%) | 6 months |
| Niger | +13.8% (+13.0% to +14.6%) | +17.3% (+16.4% to +18.2%) | +19.2% (+18.2% to +20.2%) | +13.3% (+12.1% to +14.4%) | +2.8% (+1.7% to +3.9%) | 12 months |
| Nigeria | +12.7% (+11.3% to +14.0%) | +11.2% (+9.4% to +13.0%) | +10.7% (+8.3% to +12.7%) | +9.8% (+7.6% to +11.8%) | +13.1% (+10.6% to +15.2%) | 12 months |
| Pakistan | +8.9% (+7.4% to +10.2%) | +8.3% (+7.4% to +9.3%) | +9.3% (+7.9% to +10.7%) | +11.7% (+9.7% to +13.6%) | +15.8% (+13.9% to +18.0%) | 12 months |
| Palestine, State of | +5.1% (+3.0% to +10.4%) | +7.1% (+5.3% to +11.5%) | +9.5% (+7.3% to +13.7%) | +10.8% (+4.2% to +12.9%) | +14.9% (-14.3% to +28.3%) | 6 months |
| Panama | +60.8% (one market: no interval) | +48.7% (one market: no interval) | +42.1% (one market: no interval) | +24.7% (one market: no interval) | +6.8% (one market: no interval) | not judged (one market) |
| Peru | +21.3% (one market: no interval) | +16.2% (one market: no interval) | +11.8% (one market: no interval) | +8.1% (one market: no interval) | +9.8% (one market: no interval) | not judged (one market) |
| Philippines | +6.7% (+6.0% to +7.4%) | +9.6% (+8.8% to +10.3%) | +12.6% (+11.6% to +13.6%) | +12.8% (+11.5% to +14.1%) | +14.0% (+12.6% to +15.3%) | 12 months |
| Rwanda | +9.3% (+8.4% to +10.2%) | +9.9% (+9.0% to +10.7%) | +11.3% (+10.2% to +12.3%) | +10.4% (+9.4% to +11.4%) | +11.3% (+10.0% to +12.3%) | 12 months |
| Senegal | +10.6% (+9.6% to +11.4%) | +8.6% (+7.8% to +9.4%) | +8.8% (+7.7% to +9.7%) | +6.7% (+4.9% to +8.2%) | -2.2% (-3.5% to -0.8%) | 6 months |
| Sierra Leone | +11.6% (+9.4% to +14.1%) | +9.3% (+7.4% to +11.2%) | +8.9% (+7.7% to +10.2%) | +7.1% (+6.1% to +8.2%) | +4.5% (+3.5% to +5.6%) | 12 months |
| Somalia | +15.0% (+9.3% to +20.4%) | +10.6% (+4.1% to +16.7%) | +10.0% (+2.1% to +17.0%) | +9.9% (+4.7% to +15.3%) | +12.9% (+3.6% to +22.4%) | 12 months |
| South Sudan | +9.4% (+8.6% to +10.2%) | +10.0% (+8.5% to +11.4%) | +10.3% (+8.9% to +11.8%) | +14.2% (+12.6% to +15.3%) | +18.5% (+16.9% to +20.0%) | 12 months |
| Sri Lanka | +19.6% (one market: no interval) | +17.4% (one market: no interval) | +18.2% (one market: no interval) | +10.7% (one market: no interval) | +10.5% (one market: no interval) | not judged (one market) |
| Sudan | +5.9% (+2.0% to +8.5%) | +8.3% (+3.0% to +12.0%) | +12.4% (+7.5% to +16.8%) | +17.1% (+13.5% to +21.1%) | +20.9% (+16.0% to +24.4%) | 12 months |
| Syria | +5.5% (+4.7% to +6.4%) | +2.3% (+1.7% to +3.0%) | -0.6% (-1.2% to +0.1%) | -5.2% (-6.4% to -4.1%) | -2.0% (-3.1% to -1.0%) | 2 months |
| Tajikistan | +12.8% (+10.6% to +14.7%) | +11.5% (+10.4% to +12.5%) | +10.7% (+9.4% to +11.7%) | +5.2% (+3.4% to +6.5%) | -5.4% (-8.0% to -3.3%) | 6 months |
| Tanzania | +4.3% (+3.1% to +5.7%) | +4.2% (+2.5% to +5.8%) | +4.6% (+2.5% to +6.5%) | +6.0% (+4.1% to +7.9%) | +12.4% (+11.2% to +13.4%) | 12 months |
| Timor-Leste | +13.8% (+10.3% to +17.2%) | +14.1% (+11.1% to +16.6%) | +14.5% (+12.0% to +16.8%) | +11.5% (+7.5% to +15.2%) | +7.6% (-0.4% to +15.4%) | 6 months |
| Togo | +13.6% (+12.7% to +14.5%) | +12.7% (+11.7% to +13.6%) | +12.6% (+11.6% to +13.6%) | +11.9% (+10.9% to +12.9%) | +9.4% (+8.3% to +10.5%) | 12 months |
| Türkiye | +15.0% (+14.0% to +15.6%) | +16.8% (+13.4% to +18.2%) | +17.6% (+14.5% to +19.8%) | +18.7% (+17.3% to +20.4%) | +28.2% (+27.0% to +32.4%) | 12 months |
| Uganda | +10.3% (+9.0% to +11.5%) | +10.6% (+9.4% to +11.9%) | +11.4% (+10.0% to +13.0%) | +10.4% (+8.8% to +11.9%) | +7.4% (+5.4% to +9.3%) | 12 months |
| Ukraine | +11.3% (+10.1% to +12.7%) | +14.3% (+13.4% to +15.4%) | +15.5% (+14.7% to +16.5%) | +14.2% (+13.2% to +15.2%) | +13.9% (+12.4% to +15.1%) | 12 months |
| Yemen | +9.7% (+6.8% to +13.1%) | +6.9% (+5.0% to +9.2%) | +5.8% (+4.1% to +7.7%) | +3.0% (+1.5% to +4.7%) | +1.3% (-0.2% to +2.7%) | 6 months |
| Zambia | +14.4% (+13.6% to +15.3%) | +14.0% (+13.0% to +15.1%) | +15.8% (+14.4% to +17.1%) | +11.3% (+9.5% to +13.1%) | -4.3% (-6.0% to -2.8%) | 6 months |
| Zimbabwe | -1.2% (-7.5% to +2.9%) | +1.7% (-3.3% to +6.9%) | +1.5% (-0.2% to +4.7%) | +5.2% (+2.7% to +6.6%) | +15.0% (+14.3% to +16.2%) | 12 months |

At 3 months the main model had less error than 'no change' in 78 of 80 countries; the whole 95% interval was above zero in 77.

### A.3 Ranges and warnings by country (3 months ahead, main model)

Warning = spike chance at or above 50%.

| Country | Forecasts | Series | Error vs 'no change' | 80% range held | 95% range held | Brier | Spikes | Hits | Missed | False alarms |
|---|---|---|---|---|---|---|---|---|---|---|
| Afghanistan | 8,834 | 218 | +2.0% | 82.7% | 95.8% | 0.0920 | 819 | 0 | 819 | 3 |
| Algeria | 976 | 36 | +12.9% | 83.3% | 96.1% | 0.1044 | 146 | 17 | 129 | 2 |
| Angola | 56 | 4 | +27.0% | 67.9% | 91.1% | 0.2232 | 14 | 0 | 14 | 0 |
| Argentina | 124 | 4 | +14.9% | 75.8% | 92.7% | 0.1454 | 20 | 0 | 20 | 0 |
| Armenia | 5,583 | 77 | +20.7% | 83.9% | 97.2% | 0.0854 | 549 | 0 | 549 | 0 |
| Bangladesh | 2,570 | 111 | +4.9% | 86.5% | 97.9% | 0.0559 | 151 | 3 | 148 | 0 |
| Belarus | 93 | 3 | +27.0% | 83.9% | 97.8% | 0.0520 | 6 | 0 | 6 | 0 |
| Benin | 35,432 | 859 | +9.8% | 82.5% | 96.0% | 0.0836 | 3,338 | 64 | 3,274 | 119 |
| Bhutan | 23 | 1 | +8.9% | 78.3% | 87.0% | 0.1448 | 4 | 0 | 4 | 0 |
| Bolivia | 4,237 | 76 | +8.9% | 81.2% | 93.6% | 0.1213 | 670 | 2 | 668 | 9 |
| Burkina Faso | 18,502 | 249 | +13.0% | 78.2% | 95.9% | 0.1365 | 3,296 | 8 | 3,288 | 12 |
| Burundi | 33,851 | 510 | +18.1% | 84.7% | 98.1% | 0.1254 | 5,616 | 105 | 5,511 | 72 |
| Cabo Verde | 238 | 8 | +6.4% | 77.3% | 92.4% | 0.1366 | 40 | 0 | 40 | 0 |
| Cambodia | 1,352 | 36 | +5.9% | 76.0% | 93.0% | 0.1288 | 228 | 0 | 228 | 0 |
| Cameroon | 5,642 | 378 | +8.6% | 78.8% | 94.3% | 0.0902 | 591 | 43 | 548 | 50 |
| Central African Republic | 6,730 | 109 | +20.0% | 86.3% | 97.8% | 0.0879 | 763 | 35 | 728 | 30 |
| Chad | 19,877 | 352 | +14.5% | 80.0% | 94.2% | 0.1219 | 3,220 | 135 | 3,085 | 74 |
| Congo | 613 | 25 | +10.5% | 79.3% | 95.8% | 0.1111 | 93 | 4 | 89 | 4 |
| Congo, The Democratic Republic of the | 5,268 | 361 | +4.1% | 73.0% | 90.0% | 0.1355 | 861 | 41 | 820 | 46 |
| Côte d'Ivoire | 1,823 | 42 | +13.7% | 81.2% | 95.6% | 0.1033 | 247 | 6 | 241 | 3 |
| Djibouti | 2,130 | 30 | +11.2% | 81.6% | 92.4% | 0.1021 | 260 | 8 | 252 | 9 |
| Dominican Republic | 86 | 3 | +20.9% | 94.2% | 100.0% | 0.0950 | 9 | 0 | 9 | 0 |
| Ecuador | 34 | 12 | +23.4% | 82.4% | 100.0% | 0.0248 | 0 | 0 | 0 | 0 |
| Egypt | 93 | 3 | +6.1% | 89.2% | 97.8% | 0.0361 | 3 | 0 | 3 | 0 |
| El Salvador | 120 | 3 | +4.7% | 80.8% | 95.0% | 0.1348 | 19 | 0 | 19 | 0 |
| Eswatini | 1,866 | 24 | +13.0% | 84.7% | 95.1% | 0.1113 | 252 | 0 | 252 | 0 |
| Ethiopia | 8,300 | 290 | +7.7% | 81.4% | 96.0% | 0.0987 | 967 | 10 | 957 | 5 |
| Gambia | 20,044 | 343 | +12.7% | 88.8% | 96.9% | 0.0739 | 1,681 | 15 | 1,666 | 14 |
| Ghana | 1,678 | 164 | -7.0% | 69.6% | 88.4% | 0.1647 | 365 | 22 | 343 | 10 |
| Guinea | 6,113 | 87 | +11.2% | 84.4% | 96.0% | 0.0909 | 697 | 24 | 673 | 12 |
| Guinea-Bissau | 7,798 | 316 | +13.3% | 80.3% | 94.3% | 0.0935 | 933 | 49 | 884 | 26 |
| Haiti | 2,681 | 55 | +7.5% | 75.6% | 91.4% | 0.1479 | 494 | 2 | 492 | 2 |
| India | 9,587 | 235 | +13.7% | 77.1% | 93.9% | 0.1168 | 1,319 | 25 | 1,294 | 40 |
| Indonesia | 23,295 | 812 | +13.8% | 73.0% | 92.4% | 0.2248 | 7,150 | 2 | 7,148 | 0 |
| Iran | 151 | 5 | +13.4% | 72.2% | 88.7% | 0.2005 | 40 | 0 | 40 | 0 |
| Iraq | 7,035 | 108 | +14.8% | 86.8% | 95.9% | 0.0805 | 648 | 31 | 617 | 19 |
| Jordan | 5,844 | 72 | +17.4% | 91.3% | 97.7% | 0.0684 | 389 | 0 | 389 | 6 |
| Kazakhstan | 104 | 8 | +26.1% | 80.8% | 98.1% | 0.1085 | 13 | 0 | 13 | 0 |
| Kenya | 1,468 | 75 | +11.1% | 88.7% | 98.2% | 0.0924 | 168 | 12 | 156 | 2 |
| Kyrgyzstan | 10,353 | 138 | +13.6% | 84.3% | 95.9% | 0.1102 | 1,397 | 26 | 1,371 | 10 |
| Laos | 7,616 | 102 | +14.5% | 84.1% | 94.7% | 0.1133 | 1,147 | 9 | 1,138 | 5 |
| Lebanon | 920 | 40 | +12.4% | 96.2% | 99.8% | 0.0201 | 15 | 0 | 15 | 0 |
| Lesotho | 2,490 | 30 | +11.8% | 85.0% | 96.8% | 0.1046 | 306 | 0 | 306 | 0 |
| Liberia | 757 | 99 | +17.0% | 87.6% | 97.1% | 0.0764 | 62 | 1 | 61 | 0 |
| Libya | 9,402 | 228 | +6.7% | 81.7% | 95.8% | 0.1071 | 1,160 | 36 | 1,124 | 89 |
| Madagascar | 2,521 | 167 | +10.0% | 75.0% | 93.7% | 0.1400 | 476 | 11 | 465 | 8 |
| Malawi | 4,424 | 249 | +16.1% | 80.5% | 96.8% | 0.0843 | 436 | 16 | 420 | 22 |
| Mali | 31,965 | 664 | +11.6% | 77.7% | 94.6% | 0.1303 | 5,194 | 49 | 5,145 | 20 |
| Mauritania | 3,283 | 79 | +12.9% | 83.3% | 93.8% | 0.1018 | 404 | 5 | 399 | 5 |
| Mexico | 32 | 1 | +14.1% | 75.0% | 78.1% | 0.2427 | 10 | 0 | 10 | 0 |
| Moldova | 155 | 8 | +22.9% | 93.5% | 97.4% | 0.0476 | 4 | 0 | 4 | 0 |
| Mongolia | 336 | 11 | +24.1% | 89.6% | 98.8% | 0.0535 | 18 | 0 | 18 | 0 |
| Mozambique | 3,925 | 212 | +13.9% | 81.2% | 96.0% | 0.0951 | 458 | 8 | 450 | 9 |
| Myanmar | 2,663 | 114 | +8.9% | 78.1% | 94.0% | 0.1255 | 416 | 2 | 414 | 0 |
| Namibia | 1,734 | 56 | +10.2% | 84.5% | 94.8% | 0.0901 | 181 | 3 | 178 | 4 |
| Nepal | 5,420 | 122 | +13.5% | 87.5% | 98.2% | 0.0808 | 490 | 1 | 489 | 9 |
| Niger | 17,896 | 275 | +19.2% | 77.1% | 94.6% | 0.1314 | 3,093 | 23 | 3,070 | 2 |
| Nigeria | 9,407 | 319 | +10.7% | 84.3% | 97.1% | 0.0948 | 1,049 | 16 | 1,033 | 38 |
| Pakistan | 1,660 | 20 | +9.3% | 75.1% | 90.2% | 0.1463 | 314 | 0 | 314 | 0 |
| Palestine, State of | 1,300 | 56 | +9.5% | 82.4% | 96.6% | 0.0990 | 148 | 1 | 147 | 5 |
| Panama | 75 | 3 | +42.1% | 100.0% | 100.0% | 0.0098 | 0 | 0 | 0 | 0 |
| Peru | 124 | 9 | +11.8% | 83.9% | 93.5% | 0.0673 | 9 | 1 | 8 | 0 |
| Philippines | 14,065 | 386 | +12.6% | 75.8% | 94.6% | 0.1363 | 2,811 | 6 | 2,805 | 6 |
| Rwanda | 13,618 | 293 | +11.3% | 80.3% | 96.8% | 0.1194 | 2,122 | 44 | 2,078 | 37 |
| Senegal | 15,945 | 335 | +8.8% | 78.3% | 95.3% | 0.1058 | 2,045 | 18 | 2,027 | 2 |
| Sierra Leone | 4,483 | 78 | +8.9% | 78.4% | 95.6% | 0.1122 | 614 | 10 | 604 | 4 |
| Somalia | 1,285 | 92 | +10.0% | 86.9% | 97.8% | 0.0833 | 125 | 0 | 125 | 0 |
| South Sudan | 5,347 | 176 | +10.3% | 79.2% | 95.1% | 0.1277 | 843 | 14 | 829 | 17 |
| Sri Lanka | 91 | 2 | +18.2% | 79.1% | 85.7% | 0.1528 | 19 | 0 | 19 | 0 |
| Sudan | 2,484 | 47 | +12.4% | 65.9% | 89.2% | 0.2214 | 743 | 2 | 741 | 2 |
| Syria | 25,082 | 602 | -0.6% | 80.9% | 93.1% | 0.0818 | 2,277 | 5 | 2,272 | 14 |
| Tajikistan | 4,899 | 111 | +10.7% | 85.9% | 98.2% | 0.0765 | 418 | 1 | 417 | 0 |
| Tanzania | 5,577 | 150 | +4.6% | 75.0% | 93.4% | 0.1479 | 1,077 | 10 | 1,067 | 19 |
| Timor-Leste | 2,016 | 76 | +14.5% | 80.5% | 94.3% | 0.1047 | 282 | 23 | 259 | 10 |
| Togo | 16,271 | 214 | +12.6% | 81.0% | 95.0% | 0.0994 | 2,041 | 95 | 1,946 | 47 |
| Türkiye | 606 | 24 | +17.6% | 76.4% | 90.3% | 0.1894 | 144 | 0 | 144 | 1 |
| Uganda | 6,479 | 195 | +11.4% | 79.7% | 95.4% | 0.1101 | 919 | 37 | 882 | 33 |
| Ukraine | 17,072 | 300 | +15.5% | 82.7% | 96.9% | 0.1168 | 2,490 | 9 | 2,481 | 2 |
| Yemen | 6,512 | 106 | +5.8% | 82.3% | 96.0% | 0.0780 | 571 | 4 | 567 | 0 |
| Zambia | 5,741 | 242 | +15.8% | 76.2% | 93.2% | 0.0966 | 722 | 82 | 640 | 11 |
| Zimbabwe | 118 | 11 | +1.5% | 56.8% | 78.8% | 0.1347 | 15 | 0 | 15 | 2 |

Sum over countries: 516,400 forecasts, 1,231 hits, 71,913 misses, 1,002 false alarms (matches the warning table in section 4.3).

80% ranges held the real price between 75% and 85% of the time in 56 of 81 countries.

### A.4 The model ladder at every forecast distance

| Months | Model | Forecasts | Error (WIS) | vs 'no change' | 50% held | 80% held | 95% held | Brier | AUC | Average precision | Direction right |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | M0 no change | 541,308 | 0.04160 | +0.0% | 71.6% | 86.0% | 93.0% | 0.0941 | 0.535 | 0.120 | n/a |
| 1 | M1 same as last year | 541,308 | 0.05648 | -35.8% | 56.9% | 76.1% | 87.3% | 0.1419 | 0.528 | 0.113 | 55.3% |
| 1 | M2 usual change | 541,308 | 0.04203 | -1.0% | 71.7% | 86.1% | 93.1% | 0.0921 | 0.563 | 0.122 | 53.5% |
| 1 | M3 pooled linear | 541,308 | 0.03993 | +4.0% | 49.2% | 79.1% | 94.4% | 0.0905 | 0.614 | 0.161 | 59.4% |
| 1 | M4 boosted trees | 541,308 | 0.03591 | +13.7% | 53.6% | 79.1% | 93.4% | 0.0864 | 0.706 | 0.228 | 62.0% |
| 1 | M5 neural net | 541,308 | 0.03619 | +13.0% | 49.5% | 79.1% | 93.9% | 0.0872 | 0.695 | 0.209 | 59.8% |
| 1 | M6 ensemble | 541,308 | 0.03657 | +12.1% | 52.2% | 80.0% | 94.5% | 0.0869 | 0.701 | 0.217 | 61.0% |
| 1 | M7 ensemble + conformal calibration (primary) | 541,308 | 0.03661 | +12.0% | 51.0% | 80.6% | 95.3% | 0.0870 | 0.700 | 0.216 | 61.0% |
| 2 | M0 no change | 528,015 | 0.05704 | +0.0% | 65.6% | 83.2% | 92.0% | 0.1093 | 0.551 | 0.154 | n/a |
| 2 | M1 same as last year | 528,015 | 0.07544 | -32.3% | 51.6% | 73.1% | 86.1% | 0.1583 | 0.544 | 0.141 | 57.0% |
| 2 | M2 usual change | 528,015 | 0.05776 | -1.3% | 65.3% | 83.3% | 92.0% | 0.1107 | 0.545 | 0.141 | 54.1% |
| 2 | M3 pooled linear | 528,015 | 0.05462 | +4.2% | 48.6% | 77.9% | 93.7% | 0.1071 | 0.629 | 0.199 | 61.9% |
| 2 | M4 boosted trees | 528,015 | 0.05007 | +12.2% | 49.6% | 77.1% | 92.6% | 0.1017 | 0.710 | 0.270 | 64.8% |
| 2 | M5 neural net | 528,015 | 0.05076 | +11.0% | 48.0% | 77.6% | 93.4% | 0.1032 | 0.694 | 0.244 | 63.5% |
| 2 | M6 ensemble | 528,015 | 0.05061 | +11.3% | 50.8% | 78.5% | 93.9% | 0.1024 | 0.702 | 0.255 | 64.2% |
| 2 | M7 ensemble + conformal calibration (primary) | 528,015 | 0.05069 | +11.1% | 50.9% | 80.8% | 95.4% | 0.1025 | 0.701 | 0.255 | 64.2% |
| 3 | M0 no change | 516,400 | 0.06828 | +0.0% | 61.3% | 81.1% | 91.3% | 0.1209 | 0.566 | 0.186 | n/a |
| 3 | M1 same as last year | 516,400 | 0.08876 | -30.0% | 48.4% | 71.2% | 85.2% | 0.1691 | 0.555 | 0.163 | 58.1% |
| 3 | M2 usual change | 516,400 | 0.06929 | -1.5% | 60.9% | 81.1% | 91.3% | 0.1245 | 0.536 | 0.159 | 54.5% |
| 3 | M3 pooled linear | 516,400 | 0.06486 | +5.0% | 47.9% | 77.0% | 93.3% | 0.1182 | 0.642 | 0.233 | 63.4% |
| 3 | M4 boosted trees | 516,400 | 0.06016 | +11.9% | 47.4% | 75.3% | 91.9% | 0.1122 | 0.717 | 0.302 | 66.1% |
| 3 | M4 boosted trees, no rainfall | 516,400 | 0.06020 | +11.8% | 47.7% | 75.4% | 91.9% | 0.1122 | 0.716 | 0.303 | 66.0% |
| 3 | M5 neural net | 516,400 | 0.06099 | +10.7% | 47.0% | 76.3% | 92.8% | 0.1139 | 0.699 | 0.279 | 64.9% |
| 3 | M6 ensemble | 516,400 | 0.06047 | +11.4% | 49.1% | 77.3% | 93.5% | 0.1130 | 0.708 | 0.289 | 65.7% |
| 3 | M7 ensemble + conformal calibration (primary) | 516,400 | 0.06056 | +11.3% | 51.1% | 80.9% | 95.3% | 0.1130 | 0.706 | 0.288 | 65.7% |
| 6 | M0 no change | 489,400 | 0.08979 | +0.0% | 54.7% | 77.1% | 89.4% | 0.1426 | 0.594 | 0.257 | n/a |
| 6 | M1 same as last year | 489,400 | 0.11801 | -31.4% | 42.9% | 66.5% | 82.5% | 0.1890 | 0.563 | 0.199 | 57.6% |
| 6 | M2 usual change | 489,400 | 0.09198 | -2.4% | 53.7% | 76.8% | 89.2% | 0.1507 | 0.511 | 0.184 | 55.2% |
| 6 | M3 pooled linear | 489,400 | 0.08542 | +4.9% | 46.1% | 74.9% | 92.5% | 0.1366 | 0.654 | 0.295 | 64.0% |
| 6 | M4 boosted trees | 489,400 | 0.08119 | +9.6% | 43.6% | 71.3% | 90.0% | 0.1309 | 0.720 | 0.354 | 65.8% |
| 6 | M5 neural net | 489,400 | 0.08362 | +6.9% | 44.0% | 72.5% | 90.9% | 0.1329 | 0.702 | 0.329 | 64.0% |
| 6 | M6 ensemble | 489,400 | 0.08087 | +9.9% | 45.9% | 74.3% | 92.4% | 0.1310 | 0.714 | 0.349 | 65.4% |
| 6 | M7 ensemble + conformal calibration (primary) | 489,400 | 0.08099 | +9.8% | 51.6% | 81.2% | 95.3% | 0.1306 | 0.708 | 0.345 | 65.4% |
| 12 | M0 no change | 443,807 | 0.11653 | +0.0% | 48.9% | 71.5% | 85.1% | 0.1679 | 0.645 | 0.359 | n/a |
| 12 | M1 same as last year | 443,807 | 0.17556 | -50.7% | 34.5% | 56.8% | 74.1% | 0.2346 | 0.517 | 0.222 | 50.6% |
| 12 | M2 usual change | 443,807 | 0.12423 | -6.6% | 45.9% | 70.0% | 84.1% | 0.1909 | 0.449 | 0.184 | 56.3% |
| 12 | M3 pooled linear | 443,807 | 0.11313 | +2.9% | 44.3% | 73.2% | 91.6% | 0.1574 | 0.653 | 0.360 | 63.2% |
| 12 | M4 boosted trees | 443,807 | 0.10856 | +6.8% | 39.8% | 67.3% | 87.7% | 0.1504 | 0.713 | 0.432 | 63.7% |
| 12 | M5 neural net | 443,807 | 0.11011 | +5.5% | 42.2% | 71.5% | 90.5% | 0.1526 | 0.701 | 0.397 | 62.0% |
| 12 | M6 ensemble | 443,807 | 0.10679 | +8.4% | 43.3% | 72.2% | 91.5% | 0.1502 | 0.707 | 0.422 | 63.8% |
| 12 | M7 ensemble + conformal calibration (primary) | 443,807 | 0.10738 | +7.9% | 52.2% | 81.3% | 95.3% | 0.1500 | 0.696 | 0.412 | 63.8% |

### A.5 Ranking markets by risk (3 months ahead)

| Model | Months | NDCG | Share of top-ranked that spiked |
|---|---|---|---|
| M7 ensemble + conformal calibration (primary) | 83 | 0.577 | 56.3% |
| M4 boosted trees | 83 | 0.603 | 59.2% |
| M2 usual change | 83 | 0.148 | 14.5% |
| M0 no change | 83 | 0.317 | 32.3% |
| random order | 83 | 0.148 | n/a |

### A.6 Are the spike chances honest? (main model, 3 months)

| Bin | Forecasts | Average spike chance given | Share that really spiked |
|---|---|---|---|
| 0 | 203,064 | 7.3% | 6.2% |
| 1 | 207,407 | 14.7% | 14.3% |
| 2 | 80,112 | 23.4% | 26.1% |
| 3 | 18,333 | 34.1% | 35.9% |
| 4 | 5,251 | 44.0% | 44.3% |
| 5 | 1,415 | 54.3% | 51.7% |
| 6 | 644 | 64.3% | 61.8% |
| 7 | 153 | 73.8% | 59.5% |
| 8 | 16 | 84.9% | 56.2% |
| 9 | 5 | 91.9% | 40.0% |

PIT histogram of the main model (share of real values in each tenth of the forecast range; 10% each is perfect): 8.7%, 7.8%, 10.5%, 9.9%, 12.7%, 12.3%, 8.7%, 10.2%, 8.7%, 10.4%.

Audit log counts: conformal_skipped 101, design 5, guard_future_data 1, safety_cap 576.

## How to cite

PATEL, KEYUR SHAILESHKUMAR (2026). EARLY-ACT KP26, Stage A: a preregistered test of food price spike forecasts on hidden years. Preprint. Preregistration https://doi.org/10.17605/OSF.IO/8EYXK.
