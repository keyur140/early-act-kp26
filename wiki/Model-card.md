# Model card: the main model of EARLY-ACT KP26 (M7)

**Author:** KEYUR SHAILESHKUMAR PATEL · ORCID https://orcid.org/0009-0008-5261-043X
**Affiliations:** 1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; 2) Independent researcher
*Conducted independently; not an official Brunel University London project.*

---

> **In easy words**
> - The main model is the **average of three different forecasting methods**: a straight-line method, a decision-tree method and a small neural network.
> - Its ranges are then made wider or narrower so that they are right as often as they claim.
> - It forecasts how much the price of a staple food in one market will change, and how likely an unusually sharp rise (a "spike") is.
> - It is a tool for early warning and research. It is not for trading, and it says nothing about any single person.

## What goes in and what comes out

![The model sits in the middle of this picture (steps 3 and 4). Free data goes in; a range and a spike chance come out for every market.](https://raw.githubusercontent.com/keyur140/early-act-kp26/main/docs/img/how_it_works.png)

| | In plain words | Technical detail |
|---|---|---|
| Goes in | Recent prices, rainfall, nearby conflict, currency and world prices, all as known on the forecast day | Price momentum and volatility, country and commodity context, implied exchange rate, FAO cereal index, UCDP events within 50 km, CHIRPS rainfall anomaly against earlier years, seasonal expectations |
| Comes out | A price range for 1, 2, 3, 6 and 12 months ahead, and the chance of a spike | 9 quantiles (2.5% to 97.5%) of the change in log price, and P(spike) |

## Model details

| Item | Value |
|---|---|
| Task | Probabilistic forecast of the change in log retail price of a staple food in one market, 1, 2, 3, 6 and 12 months after the latest known month; probability of a spike |
| Members | M3 pooled ridge regression with residual quantiles; M4 LightGBM quantile regression; M5 NumPy multi-quantile MLP |
| Combination | M6 = quantile average of M3, M4 and M5 |
| Calibration | M7 = M6 + conformalised quantile regression on the previous 24 months of the ensemble's own out-of-sample errors (past-only) |
| Baselines it must beat | M0 "no change"; M1 "same as last year"; M2 "usual change", whose spike chance is the series' own past spike rate (shrunk toward the all-series rate) |
| Training | Rolling origin with annual refits; live issues refit monthly; fixed seeds; deterministic |
| Explanations | Plain-language sentences re-worded by a local model from computed facts only; number-checked; template fallback |

## How it did in the practice years

> **Honest note: practice results, not findings.** These numbers come from the years 2012 to 2019, which were also used to build the model. The registered tests give the real answer.

> **Key result, Stage A (registered test on the hidden years, 28 November 2026):** Three months ahead the main model had 11.3% less error than "no change" over 516,400 forecasts in 81 countries, and its 80% ranges held the real price 80.9% of the time. H1a, H1b, H2 and H3 were supported; H4 (rainfall) was not. The red warnings are weak: they came before 1.7% of spikes. Full paper: [`STAGE_A_PAPER.md`](https://github.com/keyur140/early-act-kp26/blob/main/docs/STAGE_A_PAPER.md). The 12 live months of 2027 are still to come.

![Each model against the "no change" guess, 3 months ahead. The main model is the coloured bar.](https://raw.githubusercontent.com/keyur140/early-act-kp26/main/docs/img/results_model_ladder.png)

![Coverage of the 80% range. The main model (M7) is within half a point of 80% in both regions; boosted trees alone are far too confident.](https://raw.githubusercontent.com/keyur140/early-act-kp26/main/docs/img/results_honest_ranges.png)

![How far ahead the main model helps.](https://raw.githubusercontent.com/keyur140/early-act-kp26/main/docs/img/results_skill_by_horizon.png)

![Are the spike chances honest? High chances are too high, clearly so in India.](https://raw.githubusercontent.com/keyur140/early-act-kp26/main/docs/img/results_reliability.png)

| Measure (3 months ahead) | East Africa | India |
|---|---|---|
| Error compared with "no change" (WIS) | 8.9% lower | 12.0% lower |
| Real prices inside the 80% range | 80.3% | 79.6% |
| AUC for spikes (0.5 = coin flip) | 0.703 | 0.641 |
| Spikes that got a red warning (chance 50% or more) | 4.3% | 4.5% |
| Red warnings that were right | 51% | 29% |
| Useful up to | 6 months | 6 months |

## Intended use, and what it is not for

| Intended use | Not intended for |
|---|---|
| Early warning and preparedness screening by humanitarian and public bodies | Trading or speculation on food prices |
| A research benchmark with sealed live forecasts | Decisions about individual people or households |
| A first screen that is then checked with local knowledge | Replacing local assessment |

## Known weaknesses

- **Sudden shocks.** Policy changes, border closures and currency collapses cannot be learned from past numbers.
- **Short or gappy histories.** Markets with little data get wider ranges or a grey light.
- **Rare red warnings.** At the 50% level most spikes are not flagged red.
- **Overconfident high chances.** When the model gives a high spike chance, spikes happen less often than stated, most clearly in India.
- **Long horizons.** 12 months ahead it does not beat "no change" in the practice years.
- **Rainfall coverage.** CHIRPS covers 60°S to 60°N only.

## How it is evaluated

WIS, coverage, Brier score, AUC, average precision, hit and false-alarm rates, d′, economic value and NDCG@25, with preregistered tests in two stages (hidden past years, then 12 live months). See `prereg/preregistration.md` for the tests and `docs/EXPLORATORY_RESULTS.md` for every practice number.


---
*This page is copied from [docs/MODEL_CARD.md](https://github.com/keyur140/early-act-kp26/blob/main/docs/MODEL_CARD.md) in the repository; the repository copy is the reference.*
