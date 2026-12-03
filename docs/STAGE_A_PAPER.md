# EARLY-ACT KP26, Stage A: a preregistered test of food price spike forecasts on hidden years

**KEYUR SHAILESHKUMAR PATEL**  
ORCID [0009-0008-5261-043X](https://orcid.org/0009-0008-5261-043X)  
MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; KP26 Research Lab, London, UK  
Contact: kp26.research.lab@gmail.com  
*This work was conducted independently and is not an official Brunel University London project.*

Preregistration: [https://doi.org/10.17605/OSF.IO/8EYXK](https://doi.org/10.17605/OSF.IO/8EYXK). Results deposit: [https://doi.org/10.17605/OSF.IO/Q3MY5](https://doi.org/10.17605/OSF.IO/Q3MY5). Code and data: [https://github.com/keyur140/early-act-kp26](https://github.com/keyur140/early-act-kp26). Preprint, not peer reviewed.

## Abstract

This paper reports the first of two confirmatory tests of EARLY-ACT KP26, an open forecasting system that predicts the monthly retail price of staple foods in individual markets and estimates the probability that a price spike will occur. A spike was defined in advance as a change in the logarithm of price at least 1 standard deviation above the mean of the same series' own past changes, using only information available when the forecast is made. The hypotheses, models, horizons, scores, statistical tests, random seed and the test period were registered on the Open Science Framework before any data from 2020 onward had been analysed. The code then removed this lock once and forecast 28,187 price series from 4,759 markets in 87 countries, using World Food Programme prices, satellite rainfall, conflict events, implied exchange rates and world cereal prices. Five hypotheses were tested on target months from 2020-01 to 2026-11 at a horizon of three months, with a cluster bootstrap over countries and Holm correction. On 516,400 forecasts in 81 countries, the primary model, an ensemble with conformal calibration, had a weighted interval score 11.3% lower than a no-change forecast and 31.8% lower than a seasonal naive forecast, a Brier score 9.3% lower than each series' own past spike rate, and 80% intervals that contained the observed value in 80.9% of cases. These four hypotheses were supported (Holm-adjusted p = 0.0025, the smallest value the registered bootstrap can produce). The fifth hypothesis, that satellite rainfall improves the boosted-tree model, was not supported (relative change -0.07%, p = 0.1314). The registered warning rule performed poorly: a warning at a spike probability of 50% or more preceded 1,231 of 73,144 spikes (1.7%), and 44.9% of warnings were false alarms. The system therefore forecasts prices better than simple benchmarks on years it had not seen, but in its registered form it is not yet a useful spike alarm. A second, prospective test on twelve live monthly forecast issues in 2027 is under way.

## Plain-language summary

Food prices in local markets sometimes jump suddenly, and a warning a few months ahead could give people time to prepare. This project built a computer system that uses only free public data to forecast the price of staple foods, such as maize, rice and wheat flour, in 4,759 markets around the world, and to say how likely a sudden price jump is. Before testing it, the author wrote down exactly how the system would be judged and published those rules online. The system had been built using prices up to the end of 2019; prices from 2020 onward were locked away by the code. After the rules were published, the lock was opened once and the system was scored on those hidden years (Figure 1).

Three months ahead, the system's forecasts were 11.3% more accurate than simply assuming that the price stays the same, and they did better than that simple guess in 79 of the 81 countries tested. When the system said that the price would fall within a certain range eight times out of ten, it did so 80.9% of the time, which is close to the promised 80%. Its estimates of the chance of a jump were also better than a simple average from the past. Adding satellite rainfall data did not make the forecasts better. The weakest part was the alarm: the rule fixed in advance was to raise an alarm when the chance of a jump reached 50%, but the system seldom gave such high chances, so only 1,231 of 73,144 real jumps (1.7%) were warned about. All of these results, including the weak ones, are reported in full, and the same test is now being repeated on new months in 2027 that did not exist when the rules were written.

## 1. Introduction

EARLY-ACT KP26 asks whether free and open data can forecast the retail price of staple foods in individual markets a few months ahead, and whether such forecasts can warn of sudden price spikes before they occur. The system forecasts each market and commodity separately, gives a full range of possible outcomes rather than a single number, and turns that range into a probability of a spike. Its forecasts are made with ordinary statistical and machine-learning models; no language model produces any forecast.

A forecasting claim of this kind can easily be overstated. A system tuned on the same years on which it is evaluated will usually look better than it is, and when many models, horizons and thresholds are available, a favourable comparison can almost always be found after the fact. To guard against both problems, the evaluation of EARLY-ACT KP26 was preregistered on the Open Science Framework (OSF) before any confirmatory data were analysed (https://doi.org/10.17605/OSF.IO/8EYXK). The plan fixes five hypotheses, the primary model, the primary horizon of three months, the spike definition, the warning threshold, the scores, the statistical tests and the random seed, and it defines two confirmatory stages. Stage A, reported here, is a retrospective test on target months from 2020-01 to the last month of a frozen data snapshot. Data from these months were removed by the code during development and were released only once, by a single run made after registration. Stage B is a prospective test on twelve monthly forecast issues in 2027, each sealed with cryptographic fingerprints before its outcomes exist.

The contribution of this paper is a complete and unselected report of Stage A. Section 2 describes the registration and the timeline of the run. Section 3 describes the data and Section 4 the methods. Section 5 reports every problem met during the run and every departure from the plan. Section 6 gives the registered results, followed by the fixed secondary and descriptive results. Section 7 discusses what the results mean, Section 8 sets out the limitations and Section 9 concludes. Appendix A gives the results for every country and every forecast horizon.

## 2. Preregistration and timeline

The plan was registered on OSF at 00:37 UTC on 2026-11-28 and is public under https://doi.org/10.17605/OSF.IO/8EYXK. The registration records the SHA-256 fingerprint of the complete code and configuration (`ba004ee5ff8abcbb840b53c5f814775959ebeaffd14f19333da2ecccdf006059`) and the fingerprint of the Stage A data snapshot (`d299b091586bf6b94925b4a5fccaedb53af6097558d9f6a5e3ce69d27a038a63`). The snapshot, `data/raw/20261127T185811Z`, was downloaded before registration for all countries and years and was fingerprinted without being analysed. The code fingerprint used by the run was `ba004ee5ff8abcbb840b53c5f814775959ebeaffd14f19333da2ecccdf006059`, which is identical to the registered value, and the snapshot fingerprint used by the run was `d299b091586bf6b94925b4a5fccaedb53af6097558d9f6a5e3ce69d27a038a63`, which matches the registered value.

Stage A was started with the command `python -m earlyact run --stage confirmatory --snapshot data/raw/20261127T185811Z --no-llm`. The first start was 6.95 hours after registration, at 2026-11-28 07:34 UTC. Two starts were stopped by the computer before any forecast was scored, as described in Section 5, and the run reported here, `20261128T120014Z_confirmatory`, began 11.38 hours after registration, at 2026-11-28 12:00 UTC. No month from 2020-01 onward was read by any table, model or test before the registration. The run used the master seed 20261108. The optional language-model explainer, which only rewords results for the public website, was switched off as registered.

<figure><img src="img/stageA/fig1_timeline.png" alt="Figure 1"><figcaption><b>Figure 1.</b> The development years were used to build the system; the Stage A target months 2020-01 to 2026-11 were hidden by the code until the single run made on the day of registration; Stage B covers twelve live monthly issues from 2027-01.</figcaption></figure>

The sealed run folder carries a list of SHA-256 fingerprints of all its files; the fingerprint of that list is `70ab362a47dbda9671c46ebd80e63d925722b7bd4ff7463b66bce9601610d4ff` and the Merkle root of all files is `f39fae7c4ff641cdc5a04cc113ab55eb1e73a779d979fcc0ad9750359ab55895`. The complete folder, including the forecast table, is deposited on OSF (https://doi.org/10.17605/OSF.IO/Q3MY5).

## 3. Data

Prices come from the World Food Programme market price database published on the Humanitarian Data Exchange (WFP, 2026). The registered unit of analysis is one series: one market, one staple commodity in the WFP category "cereals and tubers", one retail price in local currency and one unit of measure. Monthly values are the median of the WFP observations in the month; gaps of up to two months are filled by carrying the last value forward, never backward, and longer gaps remain missing. Observations that WFP flags as forecasts are not used. A series enters forecasting once it has at least 36 observed months and at least 24 past changes.

Rainfall comes from CHIRPS v3.0 (5 km) monthly estimates of the Climate Hazards Center (Funk et al., 2015), read at the grid cell of each market and expressed as an anomaly against the same calendar months in earlier years only, with at least 10 years of history. NASA POWER precipitation was registered as a backup and was not needed. Conflict events and fatalities within 50 km of each market over the previous three months come from the UCDP Georeferenced Event Dataset and its monthly candidate release (Sundberg and Melander, 2013). World cereal prices come from the cereals sub-index of the FAO Food Price Index (FAO, 2026), and exchange rates are implied by WFP prices recorded in both local currency and US dollars, as the median ratio per country and month. Every source is treated as known one month after the month it describes.

The frozen snapshot holds 1,375,487 price rows from 2005-01 to 2026-11, forming 28,187 series in 4,759 markets and 87 countries. The registered Stage A analysis scores 22,145,912 forecast rows, covering all models and horizons, whose target months run from 2020-01 to 2026-11; they come from 13,280 series. At the primary horizon of three months the primary model made 516,400 scored forecasts in 81 countries. The remaining six countries in the data have no scored forecast at this horizon. Eritrea, Gabon, Georgia and Nicaragua have no price after 2020-01. Fiji (16 months) and Venezuela (34 months) have fewer than the registered minimum of 36 months of prices. Table A1 in the appendix lists every country with its number of markets and series and its first and last month.

## 4. Methods

### 4.1 Outcome and spike definition

For an origin month L, the latest month with a known price, and a horizon h, the outcome is the change in log price y = log p(L+h) − log p(L). The registered horizons are 1, 2, 3, 6 and 12 months, and three months is the primary horizon. A spike occurs (Figure 2) when (y − m)/s ≥ 1, where m and s are the mean and standard deviation of the same series' h-month log changes observed up to month L only. At least 24 past changes are required; with fewer, s is the three-month spread scaled by the square root of h/3, and s is never below 0.01. The rule is inspired by the Indicator of Price Anomalies of FAO's Global Information and Early Warning System, but it uses past data only, so that it is known at the time of the forecast.

<figure><img src="img/stageA/fig2_spike_rule.png" alt="Figure 2"><figcaption><b>Figure 2.</b> Schematic of the registered spike rule. For each series and horizon, m and s are the mean and standard deviation of that series' own past changes, and a change at least 1 s above m is a spike. The curve is illustrative and shows no data.</figcaption></figure>

### 4.2 Forecasting design and models

Forecasts are made by rolling origin. Models are refitted once every 12 months, each January, on all rows whose target month is already known at that time, and they then forecast every origin in that year. Predictors are known at the origin and include past price changes over one to twelve months, twelve-month volatility, the distance from the twelve-month average, country and commodity median changes, implied exchange-rate changes, the change in the FAO cereal index, conflict events and fatalities and their change, rainfall anomalies, past-only seasonal changes, the series' own mean and spread of changes, the calendar month and the length of the history. Every model gives nine quantiles of y (2.5, 5, 10, 25, 50, 75, 90, 95, 97.5%).

The models form a ladder of increasing complexity. Persistence (M0) forecasts no change, with a normal spread equal to the series' past standard deviation of h-month changes. The seasonal naive model (M1) forecasts the change over the same months a year earlier with the same spread. Drift climatology (M2) forecasts the series' past mean change; its spike probability is the series' own past spike rate, shrunk toward the rate across all series as if 10 extra months at that rate had been seen, and it is the comparator for the second hypothesis. M3 is a pooled ridge regression with empirical residual quantiles. M4 is LightGBM quantile regression (Ke et al., 2017) with 300 trees, a learning rate of 0.05 and 31 leaves, and an identical M4 without the rainfall features serves as the comparator for the fourth hypothesis. M5 is a multi-quantile neural network with hidden layers of 64 and 32 units trained on the pinball loss. M6 is the equal-weight average of the quantiles of M3, M4 and M5. The primary model, M7, is M6 with conformalised quantile regression (Romano et al., 2019): for each central interval, the conformity scores of M6's own out-of-sample forecasts from the previous 24 months, with at least 200 points, widen or narrow the interval while the median is left unchanged. When fewer than 200 calibration points are available for a horizon and origin month, M7 is left equal to M6; the run's audit log records 101 such horizon and origin combinations over the whole run, including the development years. As a safety rule, no forecast change may exceed log(5) in either direction; the run's audit log records 576 model blocks in which this cap was applied.

### 4.3 Scores

Forecast ranges are scored with the weighted interval score (WIS; Bracher et al., 2021) on y, where lower is better, and by the coverage of the 50%, 80% and 95% central intervals. Spike probabilities are read from the forecast quantiles and scored with the Brier score (Brier, 1950), the area under the ROC curve (AUC) and average precision. A warning is issued when the spike probability is at least 0.5; at that trigger the analysis reports the hit rate, the false alarm ratio, d′ and the relative economic value for cost-loss ratios from 0.05 to 0.8. The monthly ranking of markets by spike risk is scored with NDCG at 25 (Järvelin and Kekäläinen, 2002).

### 4.4 Hypotheses and statistical tests

All five hypotheses concern the primary horizon of three months. H1a states that M7 has a lower expected WIS than persistence (M0), and H1b that it has a lower expected WIS than the seasonal naive forecast (M1). H2 states that M7's spike probabilities have a lower expected Brier score than each series' own past spike rate (M2). H3 states that the share of observed values inside M7's central 80% interval lies between 75% and 85%. H4 states that boosted trees with rainfall features have a lower expected WIS than the identical model without them.

H1a, H1b, H2 and H4 are tested with paired score differences on the same series and origin, using a one-sided test that the mean difference is below zero. The p-value comes from a cluster bootstrap that resamples countries with replacement (2,000 seeded resamples), so the smallest attainable p-value is 1/2,001 = 0.0005. H3 is tested by two one-sided cluster-bootstrap tests that coverage exceeds 75% and is below 85%, with the larger p-value reported. The five tests form one family with Holm correction (Holm, 1979) at α = 0.05; when several raw p-values sit at the bootstrap floor, Holm assigns each of them the same adjusted value, here at least 5/2,001 = 0.0025. A hypothesis is supported when its Holm-adjusted p-value is below 0.05 and, for the four difference tests, the mean difference is negative. Two secondary checks were fixed in advance and lie outside the Holm family: a country-equal check, in which every country counts the same and a t-test across country means is used, and a focus check that repeats all five tests on Indian series alone, resampling markets instead of countries. Skill against persistence at every horizon, with country-bootstrap 95% intervals, is a further fixed secondary result.

### 4.5 Safeguards and verification

Every run applies a future-data guard: at randomly chosen cut-off months, every value after the cut-off is altered, and the run stops if any feature before the cut-off changes. In this run the guard passed at three cut-off points (2013-11, 2016-10 and 2021-03), checking 679,058 rows in total. A seeded block of the run was executed a second time and gave identical forecasts. The frozen verifier, run on the finished folder, recomputed the scores and tests independently and passed 7 of 7 checks. In addition, two checks were written without the project's own code (`tools/stageA_independent_checks.py`; its output, `results/stageA/independent_checks.json`, and the script itself are in the results deposit). The first compared the first and last month of every country in Table A1 with the run summary and the raw WFP files and found all 87 countries consistent, with 80 identical to the raw files and the others starting later or ending earlier because of the registered series rules, and no month later than 2026-11. The second recomputed every Holm adjustment with the statsmodels library and found all values identical for both the main and the focus families.

## 5. Problems during the run and departures from the plan

Every problem is recorded in the project's issue log (`ISSUES.md`) and every departure from the plan in `docs/deviations.md`. None of them changed a model, a setting, the data or any forecast. One of them changed which months are scored, in order to match the registered plan.

The confirmatory run had to be started three times with identical code, data and seed. The first start was ended by the computing environment, which stops background jobs after two hours, while the six-month models were still being fitted (issue 17). The second start ran out of memory while the forecasts were being combined into one table (issue 18). Neither start scored any forecast or wrote any result, and both folders are deposited unchanged. The third start, the run reported here, wrote every result in one uninterrupted pass and then ran out of memory in its own final self-check, which reloads the forecast table while the first copy is still in memory (issue 19 and deviation 2). The frozen self-check was then run on its own and passed, and the folder was sealed with the frozen integrity functions by a separate tool (`tools/finish_stopped_run.py`). No result file was changed, and the demonstration website of the run was not built. A complete repeat of the run on a computer with more memory is planned as a reproduction check.

The most important departure concerns the test period (issue 20 and deviation 3). The registered plan, in its section 2.2 and in the code's own lock setting, defines Stage A as target months from 2020-01 onward. The frozen pipeline, however, applied the hypothesis tests to every rolling-origin forecast from 2012-01 onward, so that its own table of tests mixes development years, which had been seen before registration, with the hidden years. The registered tests in this paper were therefore obtained by applying the frozen test functions, with the same settings and seed, to the run's own sealed forecasts whose target month is 2020-01 or later (`tools/stageA_registered.py`). The tool first checks the forecast table against the run's fingerprint list (SHA-256 `b6f294e5df49d667a7c6e7516538aeb654161f263eb4c5ed7970da03f4c9a72b`) and refits nothing. The run's all-years table had been read before the mismatch was noticed. The 2020-01 boundary was not chosen after seeing it, because it is written in the plan and in the code, and the all-years results are shown in Section 6.6 for comparison, clearly labelled as not registered.

Three further points are disclosed for completeness. Before registration, three development runs that had been deleted and repeated were added to the plan's list of prior runs (issue 15). The frozen scoring command does not itself wait for the data vintage date, which matters only for the live stage and is handled there by procedure (issue 16). Finally, OSF no longer creates new projects, so each live issue is deposited as its own OSF registration (deviation 1), and OSF now requires a subject on every registration, which was added to the deposit tools before any live issue (issue 21).

## 6. Results

### 6.1 Registered hypotheses

Table 1 gives the registered tests, and Figure 3 shows the four difference tests next to the India results. All were computed on 516,400 forecasts at three months in 81 countries. The primary model's mean WIS was 11.3% lower than that of persistence (95% interval of the relative change -13.6% to -9.1%), and it was lower in 79 of 81 countries. Against the seasonal naive forecast the reduction was 31.8% (-35.2% to -28.1%), lower in 80 of 81 countries. The Brier score of the spike probabilities was 9.3% lower than that of each series' own past spike rate (-11.1% to -7.7%), lower in 70 of 81 countries. The 80% intervals contained the observed value in 80.9% of forecasts (90% interval 79.7% to 82.0%), inside the registered equivalence range of 75% to 85%. Each of these four tests reached the bootstrap floor, with a raw p-value of 0.0004997501249 and a Holm-adjusted p-value of 0.002498750625, and H1a, H1b, H2 and H3 are therefore supported.

H4 was not supported. Boosted trees with rainfall had a mean WIS 0.07% lower than the same model without rainfall, with a 95% interval from -0.17% to +0.06% that includes zero, and the model with rainfall was better in 42 of 81 countries (p = 0.1314, Holm p = 0.1314). The country-equal check agreed with the main result for all five hypotheses.

**Table 1.** Registered tests at three months, target months 2020-01 to 2026-11.

| Hypothesis | Forecasts (countries) | Effect (interval) | p | Holm p | Verdict | Equal-weight check |
|---|---|---|---|---|---|---|
| H1a | 516,400 (81) | -11.3% (-13.6% to -9.1%) | 0.0005 | 0.0025 | supported | -10.2%; better in 79 of 81 (agrees) |
| H1b | 516,400 (81) | -31.8% (-35.2% to -28.1%) | 0.0005 | 0.0025 | supported | -27.8%; better in 80 of 81 (agrees) |
| H2 | 516,400 (81) | -9.3% (-11.1% to -7.7%) | 0.0005 | 0.0025 | supported | -7.7%; better in 70 of 81 (agrees) |
| H3 | 516,400 (81) | 80.9% (79.7% to 82.0%) | 0.0005 | 0.0025 | supported | 81.1%; 56 of 81 countries in range (agrees) |
| H4 | 516,400 (81) | -0.07% (-0.17% to +0.06%) | 0.1314 | 0.1314 | not supported | +0.02%; better in 42 of 81 (agrees) |

*Note to Table 1.* Effect is the relative change in mean score against the comparator (WIS for H1a, H1b and H4; Brier score for H2), where a negative value means less error, with its 95% interval; for H3 it is the coverage of the 80% interval with its 90% interval. The p-value is from the cluster bootstrap over countries; the smallest attainable value is 0.0005 and the smallest attainable Holm value is 0.0025. The equal-weight check gives each country the same weight.

<figure><img src="img/stageA/fig3_world_india.png" alt="Figure 3"><figcaption><b>Figure 3.</b> Relative change in mean score for the four registered difference tests, over all countries and in the India focus check (Section 6.2), with the same sign as in Tables 1 and 2: a negative value means less error for the primary model or, for H4, for the boosted trees with rainfall. Source: tables/hypotheses.csv and tables/hypotheses_focus_IND.csv.</figcaption></figure>

### 6.2 Focus check for India

The registered focus check repeats the five tests on Indian series alone, resampling markets, and its results are shown in Table 2 and Figure 3. On 9,587 forecasts from 60 markets, the primary model reduced WIS by 13.7% against persistence and by 34.5% against the seasonal naive forecast, and it was better than both in 60 of 60 markets. The Brier score improved by 3.9%, a modest gain that held in 42 of 60 markets. Coverage of the 80% interval was 77.1%, inside the equivalence range, with 35 of 60 markets individually inside it. H1a, H1b, H2 and H3 were supported in India. H4 was not: in India the model with rainfall had a WIS 1.0% higher than the model without it, and it was better in only 6 of 60 markets.

**Table 2.** Registered focus check for India (IND), resampling markets.

| Hypothesis | Forecasts (markets) | Effect (interval) | p | Holm p | Verdict | Equal-weight check |
|---|---|---|---|---|---|---|
| H1a | 9,587 (60) | -13.7% (-15.4% to -12.1%) | 0.0005 | 0.0025 | supported | -14.2%; better in 60 of 60 |
| H1b | 9,587 (60) | -34.5% (-37.6% to -31.6%) | 0.0005 | 0.0025 | supported | -34.2%; better in 60 of 60 |
| H2 | 9,587 (60) | -3.9% (-5.3% to -2.3%) | 0.0005 | 0.0025 | supported | -4.2%; better in 42 of 60 |
| H3 | 9,587 (60) | 77.1% (76.1% to 78.3%) | 0.0020 | 0.0040 | supported | 78.4%; 35 of 60 markets in range |
| H4 | 9,587 (60) | +1.0% (+0.8% to +1.2%) | 1 | 1 | not supported | +1.0%; better in 6 of 60 |

### 6.3 Skill by forecast horizon

Table 3 and Figure 4 show the reduction in WIS of the primary model against persistence at every registered horizon. The skill was 12.0% at one month, 11.3% at three months and 7.9% at twelve months, and the 95% interval was above zero at every horizon. The skill therefore declines slowly with distance but remains clearly positive at twelve months. By country, at three months the primary model had less error than persistence in 78 of the 80 countries with at least 30 paired forecasts, and the whole 95% interval was above zero in 77 of them; Bhutan had too few paired forecasts for this table. This count differs from the 79 of 81 countries in Table 1 because Table 1 includes every scored country, while the per-country interval needs at least 30 paired forecasts; in both, the countries where the primary model had more error than persistence were Ghana and Syria. The number of countries falls from 81 to 80 at the longer horizons because Ecuador has scored forecasts only up to three months (prices from 2023-06). Figure 5 shows every country at this horizon, and Table A2 gives the values for every country and horizon.

**Table 3.** Skill of the primary model against persistence by horizon (relative reduction in mean WIS, with country-bootstrap 95% intervals).

| Horizon (months) | Forecasts | Countries | Skill | 95% interval |
|---|---|---|---|---|
| 1 | 541,308 | 81 | 12.0% | 10.7% to 13.5% |
| 2 | 528,015 | 81 | 11.1% | 9.4% to 12.6% |
| 3 | 516,400 | 81 | 11.3% | 8.9% to 13.3% |
| 6 | 489,400 | 80 | 9.8% | 6.5% to 12.3% |
| 12 | 443,807 | 80 | 7.9% | 5.0% to 11.0% |

<figure><img src="img/stageA/fig4_skill_by_horizon.png" alt="Figure 4"><figcaption><b>Figure 4.</b> Skill of the primary model against persistence at each horizon, with country-bootstrap 95% intervals (Table 3).</figcaption></figure>

<figure><img src="img/stageA/fig5_skill_by_country.png" alt="Figure 5"><figcaption><b>Figure 5.</b> Skill of the primary model against persistence by country at three months, sorted, with 95% intervals from resampling markets; countries with one market have no interval. The dashed line is the value over all forecasts. Source: tables/skill_by_horizon_country.csv.</figcaption></figure>

### 6.4 The model ladder

Table 4 and Figure 6 compare all models at three months. Ordered by mean WIS from best to worst, the models were boosted trees (M4), boosted trees without rainfall (M4, no rain), ensemble (M6), conformal ensemble (M7, primary), neural network (M5), pooled ridge regression (M3), persistence (M0), drift climatology (M2) and seasonal naive (M1). The lowest WIS was that of boosted trees (M4), at 0.06016, against 0.06056 for the primary model, so the ensemble and its conformal calibration did not improve on the best single model in accuracy. The 80% coverage of M7 was 80.9%, against 77.3% for M6 and 75.3% for M4. The difference between M4 with and without rainfall was small in every score (WIS 0.06016 and 0.06020; AUC 0.717 and 0.716), consistent with H4. The seasonal naive forecast had the highest error, 30.0% above persistence.

**Table 4.** All models at three months (WIS: lower is better; skill: reduction in WIS against persistence).

| Model | WIS | Skill | 80% coverage | 95% coverage | Brier | AUC |
|---|---|---|---|---|---|---|
| persistence (M0) | 0.06828 | +0.0% | 81.1% | 91.3% | 0.1209 | 0.566 |
| seasonal naive (M1) | 0.08876 | -30.0% | 71.2% | 85.2% | 0.1691 | 0.555 |
| drift climatology (M2) | 0.06929 | -1.5% | 81.1% | 91.3% | 0.1245 | 0.536 |
| pooled ridge regression (M3) | 0.06486 | +5.0% | 77.0% | 93.3% | 0.1182 | 0.642 |
| boosted trees (M4) | 0.06016 | +11.9% | 75.3% | 91.9% | 0.1122 | 0.717 |
| boosted trees without rainfall (M4, no rain) | 0.06020 | +11.8% | 75.4% | 91.9% | 0.1122 | 0.716 |
| neural network (M5) | 0.06099 | +10.7% | 76.3% | 92.8% | 0.1139 | 0.699 |
| ensemble (M6) | 0.06047 | +11.4% | 77.3% | 93.5% | 0.1130 | 0.708 |
| conformal ensemble (M7, primary) | 0.06056 | +11.3% | 80.9% | 95.3% | 0.1130 | 0.706 |

<figure><img src="img/stageA/fig6_model_ladder.png" alt="Figure 6"><figcaption><b>Figure 6.</b> All models at three months: reduction in WIS against persistence (left) and the share of observed values inside the 80% interval, with the registered range of 75% to 85% shaded (right). Source: tables/ladder.csv.</figcaption></figure>

### 6.5 Warnings, ranking and reliability

At the registered trigger, a spike probability of 0.5 or more, the primary model issued 2,233 warnings among 516,400 forecasts. There were 73,144 spikes; 1,231 were preceded by a warning and 71,913 were not, giving a hit rate of 1.7%. Of the warnings, 1,002 were false alarms, a false alarm ratio of 44.9%, and d′ was 0.715 (Table 5 and Figure 8). The warnings were rare because the model seldom gave probabilities that high: 79.5% of forecasts fall in the two lowest bins of the reliability table (Table A5 and Figure 7), whose mean probabilities are 7.3% and 14.7%. In the bins with a mean probability below 0.5, the observed spike share differed from the mean probability by at most 2.7 percentage points; in the five bins above it, which hold 2,233 forecasts, the observed share was below the mean probability in every bin. The relative economic value of acting on warnings was positive for cost-loss ratios 0.05, 0.1, 0.2, 0.3, 0.4, 0.5 and 0.6, highest at 0.1 (0.175), and between -0.0009 and 0.0031 for ratios of 0.5 and above.

The same probabilities were more informative when used to rank series by spike risk each month. Over 83 months, the primary model reached an NDCG at 25 of 0.577, against 0.148 for a random order. Its 25 highest-ranked series each month contained 56.3% of the spikes that a perfect top-25 list could have contained. The best ranking came from boosted trees (M4), with an NDCG of 0.603.

**Table 5.** Warnings of the primary model at three months at the registered trigger of 0.5.

| Spikes | Hits | Misses | False alarms | Correct quiet | Hit rate | False alarm ratio |
|---|---|---|---|---|---|---|
| 73,144 | 1,231 | 71,913 | 1,002 | 442,254 | 1.7% | 44.9% |

<figure><img src="img/stageA/fig7_reliability_pit.png" alt="Figure 7"><figcaption><b>Figure 7.</b> (a) Reliability of the spike probabilities: each dot is a probability bin, its size shows the number of forecasts, and dots on the diagonal are perfectly reliable. (b) Probability integral transform of the forecast distributions; a well-calibrated model gives 10% in each tenth. Source: summary.json.</figcaption></figure>

<figure><img src="img/stageA/fig8_warnings.png" alt="Figure 8"><figcaption><b>Figure 8.</b> (a) Outcomes at the registered trigger. (b) Relative economic value of acting on the warnings for each cost-loss ratio. Source: summary.json.</figcaption></figure>

### 6.6 For comparison only: the run's all-years test

Table 6 reproduces the frozen pipeline's own table of tests, which scores every test month from 2012-01 onward and so mixes development years with the hidden years (Section 5). It is shown so that nothing is hidden and is not used for any claim. The two tables differ in one important respect: H4 is supported in the all-years table (Holm p = 0.049975) but not supported in the registered test (Holm p = 0.131434). The registered verdict is the one claimed, and in this case it is the less favourable one. In the all-years table the country-equal check also disagreed with the main result for H4, whereas in the registered test it agreed for every hypothesis.

**Table 6.** The run's all-years tests (target months from 2012-01); not the registered test.

| Hypothesis | Forecasts (countries) | Effect (interval) | p | Holm p | Verdict | Equal-weight check |
|---|---|---|---|---|---|---|
| H1a | 758,716 (83) | -11.4% (-13.2% to -9.7%) | 0.0005 | 0.0025 | supported | -10.9%; better in 82 of 83 (agrees) |
| H1b | 758,716 (83) | -31.4% (-34.3% to -28.4%) | 0.0005 | 0.0025 | supported | -30.3%; better in 83 of 83 (agrees) |
| H2 | 758,716 (83) | -8.9% (-10.4% to -7.5%) | 0.0005 | 0.0025 | supported | -8.3%; better in 74 of 83 (agrees) |
| H3 | 758,716 (83) | 80.5% (79.6% to 81.3%) | 0.0005 | 0.0025 | supported | 81.1%; 59 of 83 countries in range (agrees) |
| H4 | 758,716 (83) | -0.08% (-0.18% to +0.02%) | 0.04998 | 0.04998 | supported | -0.02%; better in 47 of 83 (DISAGREES (see report)) |

## 7. Discussion

On years it had never seen, the primary model forecast staple food prices more accurately than both simple benchmarks, and the gain was broad: it held in 79 of 81 countries against persistence and was still 7.9% at twelve months. Its 80% intervals were well calibrated on average. The calibration was not uniform, however. Coverage of the 80% interval was inside the 75% to 85% range in 56 of 81 countries, below it in 9 and above it in 16 (Table A3 and Figure 9), so the intervals should be read with care in individual countries.

<figure><img src="img/stageA/fig9_coverage_by_country.png" alt="Figure 9"><figcaption><b>Figure 9.</b> Share of observed prices inside the primary model's 80% interval in each country at three months; the shaded band is the registered range. Source: country_details.csv.</figcaption></figure>

The spike probabilities were better than each series' own past spike rate, as H2 states, and their AUC was 0.706. Yet the registered warning rule was of little practical use, because the model rarely assigned a probability of 0.5 or more and therefore missed 98.3% of spikes. The probabilities carry more information as a ranking than as an alarm, as the NDCG results show. The trigger is part of the registered plan and remains fixed for the live stage. This paper does not propose a different trigger, because any value chosen now would be informed by these results; a lower trigger can only be studied as an exploratory analysis, labelled as such.

Satellite rainfall did not improve the boosted-tree model, either worldwide or in India. The all-years table had suggested a small benefit, and the change of verdict in the registered test shows why the registered test period matters: on the hidden years alone, the effect is indistinguishable from zero. In India, the price forecasts improved on both benchmarks in all 60 markets and the 80% intervals covered 77.1% of outcomes, while the improvement in spike probabilities was modest and present in 42 of 60 markets.

## 8. Limitations

This is an observational forecasting test on past years, and it says nothing about cause and effect. The WFP price series are uneven across countries and years, and some countries have only one or a few markets, which makes country-level results uncertain. The hidden period from 2020-01 to 2026-11 is a single stretch of time, and results in other periods may differ. The author saw the development years up to 2019-12 while building the models, as the plan discloses. The run had to be sealed by a separate tool after it ran out of memory in its final self-check, and the registered test period had to be applied by a separate tool after the frozen pipeline was found to test a wider period; both steps used the frozen functions and changed no forecast, and both are disclosed in Section 5. The planned full repeat of the run on another computer has not yet been done. Finally, the safety cap on forecast changes was applied in 576 model blocks of the run.

## 9. Conclusion

Under rules fixed and published before the test, an open system built only on free data forecast monthly staple food prices in 81 countries more accurately than simple benchmarks, with honest forecast ranges on average and spike probabilities better than past base rates. Of the five registered hypotheses, H1a, H1b, H2 and H3 were supported and H4 was not. The registered warning rule caught only 1.7% of spikes and is not yet useful as an alarm. The prospective Stage B test, with twelve sealed monthly issues in 2027, will show whether these results hold on months that did not exist when the plan was registered.

## Statements

**Use of AI assistants.** An AI coding assistant (Claude, by Anthropic) helped write code, documentation and the text of this paper under the author's direction. It did not choose hypotheses after seeing results; the one analysis step added after the run, which restricts the tests to the registered period, follows the plan and is disclosed in Section 5. Every number in this paper is read from the run files by `tools/stageA_paper.py` and is not typed by hand. No language model makes any forecast.

**Data and code availability.** The code is available under the MIT licence at https://github.com/keyur140/early-act-kp26, and the documents under CC BY 4.0. The preregistration, including the code and data fingerprints, is at https://doi.org/10.17605/OSF.IO/8EYXK. The complete sealed run folder, the registered results, the stopped starts, the disclosures and the tools are deposited at https://doi.org/10.17605/OSF.IO/Q3MY5. Every table in this paper is also available as a machine-readable file in `results/stageA/registered/`, and the run can be checked with `python -m earlyact verify-run runs/20261128T120014Z_confirmatory`. Data sources and licences are described in `docs/DATA_CARD.md`.

**Funding and competing interests.** This work received no funding, and the author declares no competing interests.

**Ethics.** The study uses only public aggregate data: market prices, gridded rainfall and counts of public conflict events. No personal data were collected, stored or inferred.

**Earlier version.** A first version of this preprint, with the same results in a list-based layout, is part of the results deposit (https://doi.org/10.17605/OSF.IO/Q3MY5).

## References

Bracher, J., Ray, E. L., Gneiting, T. and Reich, N. G. (2021). Evaluating epidemic forecasts in an interval format. *PLOS Computational Biology*, 17(2), e1008618.

Brier, G. W. (1950). Verification of forecasts expressed in terms of probability. *Monthly Weather Review*, 78(1), 1–3.

FAO (2026). FAO Food Price Index. Food and Agriculture Organization of the United Nations. https://www.fao.org/worldfoodsituation/foodpricesindex/en/

Funk, C., Peterson, P., Landsfeld, M., et al. (2015). The climate hazards infrared precipitation with stations: a new environmental record for monitoring extremes. *Scientific Data*, 2, 150066.

Holm, S. (1979). A simple sequentially rejective multiple test procedure. *Scandinavian Journal of Statistics*, 6(2), 65–70.

Järvelin, K. and Kekäläinen, J. (2002). Cumulated gain-based evaluation of IR techniques. *ACM Transactions on Information Systems*, 20(4), 422–446.

Ke, G., Meng, Q., Finley, T., et al. (2017). LightGBM: a highly efficient gradient boosting decision tree. *Advances in Neural Information Processing Systems*, 30.

PATEL, K. S. (2026). Can open data forecast food price spikes worldwide before they happen? A preregistered retrospective and 12-month live test of EARLY-ACT KP26. OSF Registries. https://doi.org/10.17605/OSF.IO/8EYXK

Romano, Y., Patterson, E. and Candès, E. (2019). Conformalized quantile regression. *Advances in Neural Information Processing Systems*, 32.

Sundberg, R. and Melander, E. (2013). Introducing the UCDP Georeferenced Event Dataset. *Journal of Peace Research*, 50(4), 523–532.

WFP (2026). Global – Food Prices. World Food Programme, Humanitarian Data Exchange. https://data.humdata.org/dataset/global-wfp-food-prices

## Appendix A. Results for every country and horizon

The tables in this appendix are descriptive and support the registered tests in Section 6; the only registered verdicts are those in Tables 1 and 2. Countries are listed in alphabetical order by name.

**Table A1.** Data by country: markets, series, and the first and last month with a price in the frozen snapshot. The totals are 87 countries, 4,759 markets, 28,187 series and 1,375,487 price rows.

| Country | ISO3 | Markets | Series | First month | Last month |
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

**Table A2.** Skill of the primary model against persistence by country and horizon. Positive values mean less error than persistence; the bracket gives the 95% interval from resampling markets within the country. A country with one market has no interval and is not judged. "Useful up to" is the longest horizon whose whole interval is above zero, and "too few" means fewer than 30 paired forecasts.

| Country | 1 mo | 2 mo | 3 mo | 6 mo | 12 mo | Useful up to |
|---|---|---|---|---|---|---|
| Afghanistan | +4.9% (+3.9% to +6.0%) | +2.8% (+2.0% to +3.7%) | +2.0% (+1.1% to +2.9%) | -0.7% (-1.8% to +0.5%) | -7.1% (-8.8% to -5.4%) | 3 months |
| Algeria | +14.5% (+12.7% to +16.2%) | +13.5% (+10.8% to +15.9%) | +12.9% (+10.2% to +14.9%) | +10.8% (+8.0% to +12.6%) | +5.1% (+3.4% to +6.6%) | 12 months |
| Angola | +18.5% (one market) | +26.4% (one market) | +27.0% (one market) | +35.0% (one market) | +41.3% (one market) | not judged |
| Argentina | +7.7% (one market) | +12.1% (one market) | +14.9% (one market) | +21.1% (one market) | +18.2% (one market) | not judged |
| Armenia | +17.3% (+13.8% to +20.7%) | +20.6% (+18.4% to +22.5%) | +20.7% (+18.5% to +22.5%) | +14.0% (+12.5% to +15.6%) | +4.7% (+2.8% to +6.6%) | 12 months |
| Bangladesh | +11.2% (+8.5% to +13.6%) | +7.3% (+4.9% to +10.0%) | +4.9% (+2.8% to +7.3%) | -1.7% (-3.5% to +0.1%) | -6.7% (-10.2% to -3.2%) | 3 months |
| Belarus | +19.7% (one market) | +27.9% (one market) | +27.0% (one market) | +15.0% (one market) | -11.0% (one market) | not judged |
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
| Dominican Republic | +23.7% (one market) | +21.1% (one market) | +20.9% (one market) | +13.9% (one market) | +6.3% (one market) | not judged |
| Ecuador | +45.9% (+43.1% to +49.9%) | +33.8% (+31.4% to +37.3%) | +23.4% (+21.7% to +26.0%) | too few | too few | 3 months |
| Egypt | +20.1% (one market) | +13.4% (one market) | +6.1% (one market) | -17.8% (one market) | -45.1% (one market) | not judged |
| El Salvador | +12.3% (one market) | +6.7% (one market) | +4.7% (one market) | +6.4% (one market) | +11.6% (one market) | not judged |
| Eswatini | +13.9% (+11.0% to +16.5%) | +13.5% (+8.9% to +17.3%) | +13.0% (+10.0% to +15.6%) | +12.3% (+9.8% to +14.3%) | +12.5% (+8.3% to +15.7%) | 12 months |
| Ethiopia | +10.7% (+8.8% to +12.8%) | +8.5% (+7.0% to +10.2%) | +7.7% (+6.4% to +9.2%) | +7.6% (+6.0% to +9.3%) | +9.0% (+5.6% to +12.2%) | 12 months |
| Gambia | +27.1% (+25.9% to +28.4%) | +17.9% (+16.9% to +18.9%) | +12.7% (+11.8% to +13.6%) | +5.6% (+4.0% to +6.9%) | +6.7% (+4.8% to +8.1%) | 12 months |
| Ghana | +7.3% (+5.3% to +9.3%) | -9.2% (-14.1% to -4.6%) | -7.0% (-12.4% to -1.2%) | +9.2% (+3.7% to +14.0%) | +24.9% (+20.2% to +29.3%) | 12 months |
| Guinea | +17.1% (+14.7% to +19.3%) | +12.1% (+10.0% to +14.1%) | +11.2% (+9.2% to +13.0%) | +9.1% (+6.6% to +11.2%) | +9.7% (+7.6% to +11.6%) | 12 months |
| Guinea-Bissau | +15.9% (+13.8% to +17.8%) | +12.4% (+10.9% to +14.0%) | +13.3% (+11.8% to +14.7%) | +15.3% (+12.7% to +17.8%) | +5.2% (+2.0% to +8.3%) | 12 months |
| Haiti | +8.5% (+7.4% to +9.8%) | +8.5% (+6.7% to +10.4%) | +7.5% (+5.3% to +9.9%) | +5.3% (+3.1% to +7.8%) | +12.0% (+10.7% to +13.3%) | 12 months |
| India | +8.3% (+7.1% to +9.6%) | +11.0% (+9.8% to +12.3%) | +13.7% (+12.2% to +15.2%) | +18.0% (+16.7% to +19.4%) | +15.1% (+13.7% to +16.4%) | 12 months |
| Indonesia | +12.4% (+11.7% to +13.0%) | +12.0% (+11.3% to +12.7%) | +13.8% (+12.9% to +14.6%) | +20.7% (+19.7% to +21.6%) | +34.7% (+33.6% to +35.8%) | 12 months |
| Iran | +7.9% (one market) | +9.5% (one market) | +13.4% (one market) | +22.0% (one market) | +25.8% (one market) | not judged |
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
| Mexico | +22.4% (one market) | +15.1% (one market) | +14.1% (one market) | +13.2% (one market) | +12.3% (one market) | not judged |
| Moldova | +25.0% (one market) | +23.5% (one market) | +22.9% (one market) | +11.2% (one market) | -20.7% (one market) | not judged |
| Mongolia | +24.3% (+15.6% to +32.0%) | +24.7% (+13.1% to +33.0%) | +24.1% (+16.3% to +29.8%) | +17.9% (+13.1% to +21.2%) | +7.6% (+0.8% to +13.4%) | 12 months |
| Mozambique | +14.6% (+12.9% to +16.7%) | +12.9% (+11.3% to +14.3%) | +13.9% (+12.0% to +15.7%) | +12.8% (+10.5% to +14.5%) | +3.2% (+0.9% to +5.1%) | 12 months |
| Myanmar | +9.0% (+7.2% to +10.9%) | +8.0% (+6.4% to +9.7%) | +8.9% (+7.5% to +10.3%) | +10.5% (+8.4% to +12.3%) | +10.1% (+6.4% to +13.1%) | 12 months |
| Namibia | +16.3% (+12.4% to +20.9%) | +11.8% (+8.5% to +17.1%) | +10.2% (+7.1% to +14.5%) | +8.7% (+5.9% to +11.0%) | +6.5% (+2.5% to +9.9%) | 12 months |
| Nepal | +14.3% (+12.6% to +16.2%) | +13.7% (+11.7% to +15.6%) | +13.5% (+10.6% to +16.2%) | +11.2% (+7.1% to +14.8%) | +2.6% (-0.6% to +5.5%) | 6 months |
| Niger | +13.8% (+13.0% to +14.6%) | +17.3% (+16.4% to +18.2%) | +19.2% (+18.2% to +20.2%) | +13.3% (+12.1% to +14.4%) | +2.8% (+1.7% to +3.9%) | 12 months |
| Nigeria | +12.7% (+11.3% to +14.0%) | +11.2% (+9.4% to +13.0%) | +10.7% (+8.3% to +12.7%) | +9.8% (+7.6% to +11.8%) | +13.1% (+10.6% to +15.2%) | 12 months |
| Pakistan | +8.9% (+7.4% to +10.2%) | +8.3% (+7.4% to +9.3%) | +9.3% (+7.9% to +10.7%) | +11.7% (+9.7% to +13.6%) | +15.8% (+13.9% to +18.0%) | 12 months |
| Palestine, State of | +5.1% (+3.0% to +10.4%) | +7.1% (+5.3% to +11.5%) | +9.5% (+7.3% to +13.7%) | +10.8% (+4.2% to +12.9%) | +14.9% (-14.3% to +28.3%) | 6 months |
| Panama | +60.8% (one market) | +48.7% (one market) | +42.1% (one market) | +24.7% (one market) | +6.8% (one market) | not judged |
| Peru | +21.3% (one market) | +16.2% (one market) | +11.8% (one market) | +8.1% (one market) | +9.8% (one market) | not judged |
| Philippines | +6.7% (+6.0% to +7.4%) | +9.6% (+8.8% to +10.3%) | +12.6% (+11.6% to +13.6%) | +12.8% (+11.5% to +14.1%) | +14.0% (+12.6% to +15.3%) | 12 months |
| Rwanda | +9.3% (+8.4% to +10.2%) | +9.9% (+9.0% to +10.7%) | +11.3% (+10.2% to +12.3%) | +10.4% (+9.4% to +11.4%) | +11.3% (+10.0% to +12.3%) | 12 months |
| Senegal | +10.6% (+9.6% to +11.4%) | +8.6% (+7.8% to +9.4%) | +8.8% (+7.7% to +9.7%) | +6.7% (+4.9% to +8.2%) | -2.2% (-3.5% to -0.8%) | 6 months |
| Sierra Leone | +11.6% (+9.4% to +14.1%) | +9.3% (+7.4% to +11.2%) | +8.9% (+7.7% to +10.2%) | +7.1% (+6.1% to +8.2%) | +4.5% (+3.5% to +5.6%) | 12 months |
| Somalia | +15.0% (+9.3% to +20.4%) | +10.6% (+4.1% to +16.7%) | +10.0% (+2.1% to +17.0%) | +9.9% (+4.7% to +15.3%) | +12.9% (+3.6% to +22.4%) | 12 months |
| South Sudan | +9.4% (+8.6% to +10.2%) | +10.0% (+8.5% to +11.4%) | +10.3% (+8.9% to +11.8%) | +14.2% (+12.6% to +15.3%) | +18.5% (+16.9% to +20.0%) | 12 months |
| Sri Lanka | +19.6% (one market) | +17.4% (one market) | +18.2% (one market) | +10.7% (one market) | +10.5% (one market) | not judged |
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

**Table A3.** Ranges and warnings of the primary model by country at three months. A warning is a spike probability of at least 0.5. Summed over countries there are 516,400 forecasts, 1,231 hits, 71,913 misses and 1,002 false alarms, which matches Table 5.

| Country | Forecasts | Series | Skill | 80% held | 95% held | Brier | Spikes | Hits | Misses | False alarms |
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

**Table A4.** All models at every horizon. WIS is the weighted interval score (lower is better), skill is the reduction in WIS against persistence, and the coverage columns give the share of observed values inside the 50%, 80% and 95% intervals.

| Months | Model | Forecasts | WIS | Skill | 50% | 80% | 95% | Brier | AUC | Avg. precision |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | persistence (M0) | 541,308 | 0.04160 | +0.0% | 71.6% | 86.0% | 93.0% | 0.0941 | 0.535 | 0.120 |
| 1 | seasonal naive (M1) | 541,308 | 0.05648 | -35.8% | 56.9% | 76.1% | 87.3% | 0.1419 | 0.528 | 0.113 |
| 1 | drift climatology (M2) | 541,308 | 0.04203 | -1.0% | 71.7% | 86.1% | 93.1% | 0.0921 | 0.563 | 0.122 |
| 1 | pooled ridge regression (M3) | 541,308 | 0.03993 | +4.0% | 49.2% | 79.1% | 94.4% | 0.0905 | 0.614 | 0.161 |
| 1 | boosted trees (M4) | 541,308 | 0.03591 | +13.7% | 53.6% | 79.1% | 93.4% | 0.0864 | 0.706 | 0.228 |
| 1 | neural network (M5) | 541,308 | 0.03619 | +13.0% | 49.5% | 79.1% | 93.9% | 0.0872 | 0.695 | 0.209 |
| 1 | ensemble (M6) | 541,308 | 0.03657 | +12.1% | 52.2% | 80.0% | 94.5% | 0.0869 | 0.701 | 0.217 |
| 1 | conformal ensemble (M7, primary) | 541,308 | 0.03661 | +12.0% | 51.0% | 80.6% | 95.3% | 0.0870 | 0.700 | 0.216 |
| 2 | persistence (M0) | 528,015 | 0.05704 | +0.0% | 65.6% | 83.2% | 92.0% | 0.1093 | 0.551 | 0.154 |
| 2 | seasonal naive (M1) | 528,015 | 0.07544 | -32.3% | 51.6% | 73.1% | 86.1% | 0.1583 | 0.544 | 0.141 |
| 2 | drift climatology (M2) | 528,015 | 0.05776 | -1.3% | 65.3% | 83.3% | 92.0% | 0.1107 | 0.545 | 0.141 |
| 2 | pooled ridge regression (M3) | 528,015 | 0.05462 | +4.2% | 48.6% | 77.9% | 93.7% | 0.1071 | 0.629 | 0.199 |
| 2 | boosted trees (M4) | 528,015 | 0.05007 | +12.2% | 49.6% | 77.1% | 92.6% | 0.1017 | 0.710 | 0.270 |
| 2 | neural network (M5) | 528,015 | 0.05076 | +11.0% | 48.0% | 77.6% | 93.4% | 0.1032 | 0.694 | 0.244 |
| 2 | ensemble (M6) | 528,015 | 0.05061 | +11.3% | 50.8% | 78.5% | 93.9% | 0.1024 | 0.702 | 0.255 |
| 2 | conformal ensemble (M7, primary) | 528,015 | 0.05069 | +11.1% | 50.9% | 80.8% | 95.4% | 0.1025 | 0.701 | 0.255 |
| 3 | persistence (M0) | 516,400 | 0.06828 | +0.0% | 61.3% | 81.1% | 91.3% | 0.1209 | 0.566 | 0.186 |
| 3 | seasonal naive (M1) | 516,400 | 0.08876 | -30.0% | 48.4% | 71.2% | 85.2% | 0.1691 | 0.555 | 0.163 |
| 3 | drift climatology (M2) | 516,400 | 0.06929 | -1.5% | 60.9% | 81.1% | 91.3% | 0.1245 | 0.536 | 0.159 |
| 3 | pooled ridge regression (M3) | 516,400 | 0.06486 | +5.0% | 47.9% | 77.0% | 93.3% | 0.1182 | 0.642 | 0.233 |
| 3 | boosted trees (M4) | 516,400 | 0.06016 | +11.9% | 47.4% | 75.3% | 91.9% | 0.1122 | 0.717 | 0.302 |
| 3 | boosted trees without rainfall (M4, no rain) | 516,400 | 0.06020 | +11.8% | 47.7% | 75.4% | 91.9% | 0.1122 | 0.716 | 0.303 |
| 3 | neural network (M5) | 516,400 | 0.06099 | +10.7% | 47.0% | 76.3% | 92.8% | 0.1139 | 0.699 | 0.279 |
| 3 | ensemble (M6) | 516,400 | 0.06047 | +11.4% | 49.1% | 77.3% | 93.5% | 0.1130 | 0.708 | 0.289 |
| 3 | conformal ensemble (M7, primary) | 516,400 | 0.06056 | +11.3% | 51.1% | 80.9% | 95.3% | 0.1130 | 0.706 | 0.288 |
| 6 | persistence (M0) | 489,400 | 0.08979 | +0.0% | 54.7% | 77.1% | 89.4% | 0.1426 | 0.594 | 0.257 |
| 6 | seasonal naive (M1) | 489,400 | 0.11801 | -31.4% | 42.9% | 66.5% | 82.5% | 0.1890 | 0.563 | 0.199 |
| 6 | drift climatology (M2) | 489,400 | 0.09198 | -2.4% | 53.7% | 76.8% | 89.2% | 0.1507 | 0.511 | 0.184 |
| 6 | pooled ridge regression (M3) | 489,400 | 0.08542 | +4.9% | 46.1% | 74.9% | 92.5% | 0.1366 | 0.654 | 0.295 |
| 6 | boosted trees (M4) | 489,400 | 0.08119 | +9.6% | 43.6% | 71.3% | 90.0% | 0.1309 | 0.720 | 0.354 |
| 6 | neural network (M5) | 489,400 | 0.08362 | +6.9% | 44.0% | 72.5% | 90.9% | 0.1329 | 0.702 | 0.329 |
| 6 | ensemble (M6) | 489,400 | 0.08087 | +9.9% | 45.9% | 74.3% | 92.4% | 0.1310 | 0.714 | 0.349 |
| 6 | conformal ensemble (M7, primary) | 489,400 | 0.08099 | +9.8% | 51.6% | 81.2% | 95.3% | 0.1306 | 0.708 | 0.345 |
| 12 | persistence (M0) | 443,807 | 0.11653 | +0.0% | 48.9% | 71.5% | 85.1% | 0.1679 | 0.645 | 0.359 |
| 12 | seasonal naive (M1) | 443,807 | 0.17556 | -50.7% | 34.5% | 56.8% | 74.1% | 0.2346 | 0.517 | 0.222 |
| 12 | drift climatology (M2) | 443,807 | 0.12423 | -6.6% | 45.9% | 70.0% | 84.1% | 0.1909 | 0.449 | 0.184 |
| 12 | pooled ridge regression (M3) | 443,807 | 0.11313 | +2.9% | 44.3% | 73.2% | 91.6% | 0.1574 | 0.653 | 0.360 |
| 12 | boosted trees (M4) | 443,807 | 0.10856 | +6.8% | 39.8% | 67.3% | 87.7% | 0.1504 | 0.713 | 0.432 |
| 12 | neural network (M5) | 443,807 | 0.11011 | +5.5% | 42.2% | 71.5% | 90.5% | 0.1526 | 0.701 | 0.397 |
| 12 | ensemble (M6) | 443,807 | 0.10679 | +8.4% | 43.3% | 72.2% | 91.5% | 0.1502 | 0.707 | 0.422 |
| 12 | conformal ensemble (M7, primary) | 443,807 | 0.10738 | +7.9% | 52.2% | 81.3% | 95.3% | 0.1500 | 0.696 | 0.412 |

**Table A5.** Reliability of the primary model's spike probabilities at three months: forecasts grouped by probability, with the mean forecast probability and the share that actually spiked. The table that follows it gives the monthly ranking of series by spike risk: NDCG at 25, and the spikes among the 25 highest-ranked series each month as a share of the most that 25 places could hold. A random order has no such share.

| Bin | Forecasts | Mean probability | Observed spike share |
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

| Ranking model | Months | NDCG at 25 | Top-25 spikes, share of the best possible |
|---|---|---|---|
| conformal ensemble (M7, primary) | 83 | 0.577 | 56.3% |
| boosted trees (M4) | 83 | 0.603 | 59.2% |
| drift climatology (M2) | 83 | 0.148 | 14.5% |
| persistence (M0) | 83 | 0.317 | 32.3% |
| random order | 83 | 0.148 | not defined |

The probability integral transform of the primary model, which gives the share of observed values in each tenth of the forecast distribution and would be 10% in each for a perfectly calibrated model, was 8.7%, 7.8%, 10.5%, 9.9%, 12.7%, 12.3%, 8.7%, 10.2%, 8.7%, 10.4%. The run's audit log holds the following numbers of entries by type: conformal skipped 101, design 5, guard future data 1, safety cap 576.
