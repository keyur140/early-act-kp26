# Introducing EARLY-ACT KP26: a guided tour in three layers

**Author:** KEYUR SHAILESHKUMAR PATEL · ORCID https://orcid.org/0009-0008-5261-043X
**Affiliations:** 1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; 2) Independent researcher
*Conducted independently; not an official Brunel University London project.*
*Use of AI: the idea, questions and design are the author's; an AI assistant (Claude, by Anthropic) helped write code and drafts under the author's direction, and the author checked all of it.*

---

This introduction has three layers. Read only as far as you need.

| Layer | For whom | Reading time |
|---|---|---|
| 1. Easy words | Anyone. No background needed | 5 minutes |
| 2. Using it | Decision-makers, journalists, students, non-specialists | 10 minutes |
| 3. Under the hood | Researchers, data scientists, reviewers | 15 minutes |

## Layer 1. For everyone (easy words)

> **In easy words: the idea**
> When basic food suddenly costs much more, the poorest families are hit first. This project tries to see that price jump **a few months before it happens**, so that help can be ready in time. It then proves, in public, how often it was right and how often it was wrong.

### A short story

Think of a mother who buys rice every week in a town market. One season the price climbs quickly. She buys less, then she sells a goat, then her children stop going to school. By the time newspapers write about it, her family has already lost a lot.

Now imagine that three months earlier a light on a map had turned from green to amber for that market. A local office could have checked, stored some grain, or prepared cash support. **That early light is what this project tries to build**, and to test honestly.

### What the computer does every month

![The whole system in one picture. Free data goes in on the top left; a public track record comes out at the end. People make the decisions, not the computer.](img/how_it_works.png)

1. **It reads free public information**: what food costs in thousands of markets, how much rain fell (measured from satellites), whether there was fighting nearby, how the local money is doing, and what grain costs on world markets.
2. **It makes a forecast for each market and each food**: how much the price may change in 1, 2, 3, 6 and 12 months, and how likely an unusually sharp rise (a "spike") is.
3. **It locks the forecast** with a digital fingerprint and publishes it before the real prices are known.
4. **Later it checks itself** against the real prices and shows every hit, miss and false alarm.

### What is a "spike"?

![A spike is a rise that is clearly bigger than what is usual for that same market. The numbers in this picture are made up to explain the idea.](img/what_is_a_spike.png)

> **In easy words:** some markets always move a lot and some hardly move. So each market is compared only with **its own past**. A jump that is normal in one market can be a real alarm in another.

### What you see: four traffic lights

![The four lights. The numbers on the right show how many markets got each light in the two example websites (forecasts made from December 2019 data).](img/traffic_lights.png)

![The Easy view for India (57 city markets). The yellow banner states that this is a practice example from December 2019 data, not a current warning. The map background in this screenshot is simplified.](img/website_india_easy.png)

![One market opened: wheat in Rourkela. One plain sentence gives the chance, the range and the signals the model saw. The chart shows the real price (orange) and the forecast range (blue).](img/website_india_market_easy.png)

### Why you can trust the score

![A forecast is sealed before the answer exists. Changing even one digit afterwards would change the fingerprint, and everybody could see it.](img/sealed_forecasts.png)

> **In easy words:** it is like sealing your exam answers in an envelope before the questions are marked. Nobody can change the answers afterwards, not even the person who wrote them.

### What it is not

- It is **not a promise**. A warning means "get ready", not "it will happen".
- It is **not an order**. People with local knowledge decide what to do.
- It does **not** know about sudden events such as a new border closure or a new law. No computer can learn those from past numbers.
- It is **not finished science yet**. Most numbers in this document come from practice runs. The first registered test (Stage A, on the hidden years from 2020) was run on 28 November 2026; the second, 12 live months, starts in January 2027.

## Layer 2. For decision-makers and non-specialists

> **In easy words:** this layer explains how to read the website, what the words and colours mean exactly, how good the practice results are, and how to use (and not use) a warning.

### How to read the website in five steps

1. **Read the banner first.** A yellow banner tells you what kind of forecast you are looking at: a practice example, or a sealed live issue with its month.
2. **Look at the colours on the map.** Red, amber, green and grey have fixed meanings (table below).
3. **Scan "Places to watch".** The list on the right is sorted with the highest spike chance first.
4. **Open one market.** You get a sentence, a range and a chart. In Expert view you also get a table for every forecast distance.
5. **Always check the track record.** It sits under the map and shows how often past warnings were right and wrong.

### What the colours and words mean exactly

| Light | Rule | What to do with it |
|---|---|---|
| Red, "likely spike" | Spike chance 50% or more | Look closer now; check with local sources |
| Amber, "watch" | Spike chance from 20% up to 50% | Keep watching; prepare options |
| Green, "calm" | Spike chance below 20% | No sign of a spike from these data |
| Grey, "too uncertain" | The 80% range contains both a spike and a fall | The model cannot tell. This is not the same as "safe" |

Words for chances are fixed, so "likely" always means the same number range:

| Word | Chance |
|---|---|
| very unlikely | up to 10% |
| unlikely | 10% to 33% |
| about as likely as not | 33% to 66% |
| likely | 66% to 90% |
| very likely | above 90% |

### The Expert view

![The Expert view for East Africa: the same map and watch list, then the full track record for each model and forecast distance, the count of hits, misses and false alarms, and the six safety rules.](img/website_east_africa_expert.png)

![One market in the Expert view: the chance of a spike, the 80% range and the middle forecast for each forecast distance.](img/website_india_market_expert.png)

### How reliable is it so far?

> **Honest note: practice results, not findings.** The numbers below come from the years 2012 to 2019, which were also used to build the models. The registered tests give the real answer.

> **Key result, Stage A (registered test on the hidden years, 28 November 2026):** Three months ahead the main model had 11.3% less error than "no change" over 516,400 forecasts in 81 countries, and its 80% ranges held the real price 80.9% of the time. H1a, H1b, H2 and H3 were supported; H4 (rainfall) was not. The red warnings are weak: they came before 1.7% of spikes. Full paper: [`STAGE_A_PAPER.md`](STAGE_A_PAPER.md). The 12 live months of 2027 are still to come.

![The five registered questions in the two practice runs.](img/results_scoreboard.png)

![How far ahead the forecasts help. Useful up to 6 months; at 12 months worse than the simplest guess.](img/results_skill_by_horizon.png)

![Red warnings at the 50% level are rare. The amber level catches more spikes, at the price of more false alarms.](img/results_warnings.png)

| What we looked at | East Africa | India | In plain words |
|---|---|---|---|
| Error compared with "no change", 3 months ahead | 8.9% lower | 12.0% lower | A real but modest gain |
| Real prices inside the "80% range" | 80.3% | 79.6% | The ranges are honest |
| Spikes that got a red warning first | 4.3% (180 of 4,169) | 4.5% (54 of 1,189) | Red is rare; do not wait for red |
| Red warnings that were right | 51% (180 of 354) | 29% (54 of 184) | A red light is a strong signal in East Africa, weaker in India |
| Spikes that got at least an amber light first | 46% | 40% | Amber catches far more spikes than red |
| Amber or red lights that were followed by a spike | 24% (all forecasts: 11%) | 18% (all forecasts: 10%) | An amber light roughly doubles the usual risk; most ambers still pass quietly |
| "Top 25 to watch" list quality (0 to 1) | 0.39, random list 0.12 | 0.38, random list 0.21 | The list is clearly better than chance |
| Useful how far ahead | up to 6 months | up to 6 months | 12 months is not useful yet |

### How to use a warning, and how not to

| Good use | Not a good use |
|---|---|
| A first screen: where should we look closer this month? | A final decision without local knowledge |
| A reason to check stocks, transport and cash plans early | A reason to buy up food or bet on prices |
| A shared, public reference that everybody can check | A statement about any single family or person |
| Evidence for a trigger, together with its track record | Proof that a crisis will or will not happen |

### Questions people ask

**Why forecast prices and not famine itself?** Prices are measured every month in thousands of markets, so a forecast can be checked quickly and fairly. Famine ratings are rarer and slower. Prices usually move first.

**Why is India special here?** India is the author's country and the project's focus country. Its 57 city markets get their own fixed check, written into the plan before the results are known.

**What does "3 months ahead" mean exactly?** Prices are published with a delay. An issue made in January uses prices up to December. "3 months ahead" then means the March price.

**Can it be wrong?** Yes, often. That is why every miss and false alarm is counted and shown.

**What does it cost?** Nothing. Data and software are free and it runs on an ordinary laptop.

**Who can change a forecast after it is published?** Nobody. The scoring program refuses to score an issue whose fingerprint no longer matches.

### Limits you should know

- Only markets that the World Food Programme monitors are covered.
- Prices arrive weeks or months late and have gaps.
- Sudden political or currency shocks cannot be foreseen from past data.
- A forecast helps only if someone acts on it.

## Layer 3. For specialists (under the hood)

> **In easy words:** this layer gives the exact definitions for people who want to check or re-use the method. Everything here is also fixed in the preregistration.

### Target and spike definition

- **Unit:** one series = market × commodity × retail price × unit, monthly (median of WFP observations in the month; gaps of up to 2 months carried forward, never backward).
- **Target:** y = log p(L+h) − log p(L), with origin L the latest observed month and h ∈ {1, 2, 3, 6, 12}. The primary horizon is h = 3.
- **Spike:** (y − m) / s ≥ 1, where m and s are the series' own mean and standard deviation of past h-month changes, using only data available at L (s has a floor of 0.01). The idea follows FAO's price-anomaly indicator, but strictly past-only.

### Predictors (all known at L, with publication lags)

| Group | Features |
|---|---|
| Price history | Momentum over 1, 3, 6 and 12 months; volatility; distance from the 12-month mean; past-only seasonal expectation; seasonal naive change; the series' own distribution of changes |
| Context | Country and commodity medians of recent changes |
| Currency | Change in the exchange rate implied by WFP's local and US-dollar prices |
| World prices | Change in the FAO cereal price index |
| Conflict | UCDP events and fatalities within 50 km of the market |
| Rainfall | CHIRPS v3 anomalies at the market's 0.05° cell, against earlier years only |

### The model ladder

| Model | Method | Skill vs M0, East Africa | Skill vs M0, India | 80% coverage, East Africa | 80% coverage, India |
|---|---|---|---|---|---|
| M0 | Persistence ("no change") | 0.0% | 0.0% | 85.2% | 86.9% |
| M1 | Seasonal naive | −28.5% | −29.2% | 75.4% | 76.6% |
| M2 | Drift climatology; spike chance = the series' own past spike rate, shrunk toward the all-series rate | −1.5% | −2.3% | 84.8% | 86.7% |
| M3 | Pooled ridge regression with residual quantiles | +6.8% | +4.3% | 78.2% | 79.9% |
| M4 | LightGBM quantile regression | +4.9% | +8.3% | 68.3% | 69.4% |
| M5 | NumPy multi-quantile MLP (pinball loss) | +4.1% | +5.4% | 73.3% | 79.3% |
| M6 | Quantile average of M3, M4, M5 | +8.7% | +12.6% | 75.0% | 78.9% |
| M7 | M6 + conformalised quantile regression from past-only out-of-sample residuals (primary) | +8.9% | +12.0% | 80.3% | 79.6% |

Skill is the relative reduction in weighted interval score (WIS) at h = 3 in the practice years 2012 to 2019. Targets are scaled by each series' past standard deviation, so one pooled model serves all markets.

![The same ladder as a chart. Single machine-learning models do not all beat the linear model; the ensemble does, and calibration fixes its ranges.](img/results_model_ladder.png)

![Coverage of the nominal 80% range for every model. The green band is the registered "honest zone" of 75% to 85%.](img/results_honest_ranges.png)

> **Honest note:** in East Africa the linear model (M3) beats boosted trees (M4) and the neural net (M5) on their own. Complexity alone did not win; averaging did. In India the uncalibrated ensemble (M6) has slightly lower error than M7, but M7's ranges are closer to honest. M7 was fixed as the primary model before these runs were compared.

### Evaluation and tests

- **Design:** rolling origin with annual refits; live issues refit monthly; fixed seed 20261108; deterministic.
- **Scores:** WIS, interval coverage, Brier score, AUC, average precision, hit and false-alarm rates with d′, relative economic value, NDCG@25, PIT histograms.
- **Hypotheses (h = 3):** H1a and H1b: M7 has lower WIS than M0 and M1. H2: M7 has a lower Brier score than M2. H3: coverage of the 80% range lies in [0.75, 0.85] (TOST). H4: M4 with rainfall has lower WIS than M4 without it.
- **Inference:** paired cluster bootstrap by country (by market when fewer than 3 countries), Holm correction within each stage, α = 0.05.
- **Fixed secondary results:** a country-equal check (mean of country means), the India focus check with its own Holm family, and skill by horizon for h = 1, 2, 6, 12.

![Example forecasts from the East Africa practice run: real price (orange), forecast made 3 months before (blue), 80% range (shaded) and spike months (red dots).](img/run_east_africa_fan_charts.png "w=78")

![Are the spike chances honest? In East Africa the dots lie a little below the line: chances are slightly too high. In India, chances above about 30% are clearly too high: when the model said 54%, a spike followed 23% of the time.](img/results_reliability.png)

![Where the real price landed inside the forecast range, in ten equal slices. Flat bars would be perfectly honest; both regions are close, with slightly too many values in the lower half.](img/results_pit.png)

> **Honest note:** the reliability charts show that high spike chances are overconfident, slightly in East Africa and clearly in India. The ranges (H3) are calibrated by the conformal step; the spike chance is read from those ranges and is not recalibrated a second time. Reliability diagrams are part of the planned reporting, so this will stay visible in the live record.

### Confirmatory design

![Timeline: registration, Stage A on the hidden years, a practice issue, 12 sealed live issues and scoring.](img/timeline.png)

- **Stage A (retrospective):** target months from January 2020 onward. The loader removes them in the exploratory stage, and an assertion stops the run if one slips through. Run once after registration.
- **Stage B (live):** 12 sealed monthly issues from January 2027 (or from the month after registration if that is later). Each issue: forecasts, manifest, `SHA256SUMS`, a Merkle root, an OSF upload and an OpenTimestamps stamp.
- **Vintage rule:** a forecast for target month T is scored with the first data snapshot fetched at least 2 full months after the end of T.

### Integrity checks on every run

| Check | What it does |
|---|---|
| Future-data guard | Perturbs values after three random cut-off months (×50 + 7) and stops the run if any feature before the cut-off moves |
| Fake worlds | W1 planted signal, W2 null, W3 leak trap, W4 shock; 11 pre-stated expectations, all met |
| Triple verification | Number provenance; independent recomputation with scikit-learn and statsmodels; re-execution of a seeded block that must match exactly |
| Manifests | Every run stores its seed, code, configuration and data fingerprints, package versions and an audit log |
| Code fingerprint | `ba004ee5ff8abcbb840b53c5f814775959ebeaffd14f19333da2ecccdf006059` (printed by `python -m earlyact hash-code`) |

### The role of AI

A local open model (Qwen2.5 7B through Ollama, temperature 0) may only re-word facts that the code has computed. A number checker rejects any sentence containing a number the code did not produce, and a code template is the fallback. In the practice runs the explanations were written by the template. No AI is used in any forecast or statistical test.

### Reproduce it

```bash
pip install -r requirements.txt
export PYTHONPATH=src OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python -m pytest -q                                   # 34 tests
python -m earlyact validate --processes 2             # the four fake worlds
python -m earlyact fetch --region india --last-year 2019
python -m earlyact run --region india                 # practice run, development years only
```

## Where to go next

| You want to | Read |
|---|---|
| Run it yourself | `README.md` (Quick start) |
| See the plan fixed in advance | `prereg/preregistration.md` |
| See every practice number | `docs/EXPLORATORY_RESULTS.md` |
| Follow the monthly live routine | `docs/LIVE_PROTOCOL.md` |
| Understand the data and the model | `docs/DATA_CARD.md`, `docs/MODEL_CARD.md` |
| Read about impact and recognition | `docs/IMPACT.md` |
| See every problem found so far | `ISSUES.md` |
