# EARLY-ACT KP26: project brief

**Author:** KEYUR SHAILESHKUMAR PATEL · ORCID https://orcid.org/0009-0008-5261-043X
**Affiliations:** 1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; 2) Independent researcher
*Conducted independently; not an official Brunel University London project.*
*Use of AI: the idea, questions and design are the author's; an AI assistant (Claude, by Anthropic) helped write code and drafts under the author's direction, and the author checked all of it.*

---

> **In easy words: the whole project in six lines**
> - Before a hunger crisis, the price of basic food (rice, maize, wheat, sorghum) usually jumps.
> - If helpers know about the jump a few months early, help is cheaper and families suffer less.
> - This project is a free computer system that reads public data every month and says, for each market, how likely a sharp price jump is in the next 1 to 12 months.
> - Every forecast is **locked with a digital fingerprint before the real prices exist**, so nobody (not even the author) can change it later.
> - Later the forecasts are checked in public. Every hit, every miss and every false alarm is counted.
> - It covers markets across the world, with a special fixed look at **India**.

![The project in eight numbers. Grey tiles are facts about the design. Blue (East Africa) and orange (India) tiles come from the two practice runs.](img/key_numbers.png)

## 1. Why this project exists

### The problem

> **In easy words:** when food suddenly costs much more, poorer families eat less, sell their animals, take children out of school and sometimes leave home. Help usually comes only after the crisis is already in the news. Earlier help would be better, but earlier help needs a forecast people can trust.

- **Help that comes early works better.** Aid agencies (the World Food Programme, the UN's OCHA, the Red Cross and Red Crescent, the Start Network) now run "anticipatory action" plans: money is released when a forecast crosses a trigger, before the damage is done.
- **The forecast is the weak link.** Most early-warning forecasts are judged afterwards, on data their makers had already seen. Very few are tested on months that were truly in the future when the forecast was made.
- **Almost none are fully open.** It is rare to find one model that joins market prices, satellite rainfall, conflict and currency signals, and that anyone can download, re-run and check.

### The goal

**Stop famine and forced migration before they start**, by giving the people who can act a free, honest, tested warning of food price spikes.

## 2. The idea in one picture

![How the system works. Follow the arrows: free data goes in, safety checks stop any cheating, eight models compete, the forecast is sealed, scored in public and shown on a website. People, not the computer, make the decisions.](img/how_it_works.png)

The project makes four promises:

1. **A fair ladder of models.** Eight models, from the simplest guess ("the price will not change") up to modern machine learning and an ensemble. A complex model is only trusted if it beats the simple ones on the same forecasts.
2. **A double test, fixed in advance.** The plan is registered on the Open Science Framework (OSF) before the real test. Test one uses past years that the code has kept hidden since the first day (2020 onward). Test two is **live for 12 months**.
3. **Honesty built in.** Misses and false alarms are always shown. When the model cannot tell, the light is grey ("too uncertain"), not green.
4. **Useful for everyone.** A website with an **Easy** view (traffic lights and plain sentences) and an **Expert** view (ranges, scores and the full track record).

## 3. What exactly is forecast

> **In easy words:** for one food in one market (for example "rice in Rourkela"), the system answers two questions. First: how much will the price change in 1, 2, 3, 6 and 12 months, as a range and not a single number? Second: what is the chance that the rise is a **spike**, meaning unusually sharp for that market?

![What counts as a spike. Each market is compared with its own past. A rise is a spike when it is clearly larger than what is usual for that market. The numbers in this picture are made up to explain the idea.](img/what_is_a_spike.png)

| Word | Meaning in this project |
|---|---|
| Price series | One food in one market, for example "wheat flour in Jabalpur". The forecast is made for each series |
| Months ahead | Counted from the latest month with a known price. The main test is **3 months ahead**; 1, 2, 6 and 12 months are also reported |
| Range | "8 times in 10 the change should land between −1% and +9%". The system always gives a range, never one number alone |
| Spike | A rise at least one "usual spread" above the market's own usual change. Only past data are used to decide what is usual |
| Chance of a spike | A number from 0% to 100%, always shown with a fixed word ("unlikely", "likely" and so on) |

## 4. What people see

![The four traffic lights and what each one means. Grey is an honest answer too: it means the model cannot tell.](img/traffic_lights.png)

![The Easy view of the website for the East Africa practice run. The yellow banner says clearly that these are practice forecasts made from December 2019 data, not current warnings. The map background in this screenshot is simplified.](img/website_east_africa_easy.png)

![One market opened in the Easy view: a plain sentence with the chance, the range and the signals the model saw, plus a chart of the past price (orange) and the forecast range (blue).](img/website_east_africa_market_easy.png)

> **Honest note:** the sentence in the box is written by a fixed template or by a free local AI model that is only allowed to re-word numbers the code has already computed. A number checker throws away any sentence with a number the code did not produce. The AI never makes or changes a forecast.

## 5. Why anyone should trust it

![How a forecast is sealed. The forecast file gets a SHA-256 fingerprint, the fingerprint is published and time-stamped, and only then do the real prices arrive. Changing even one digit later would change the fingerprint.](img/sealed_forecasts.png)

> **In easy words:** imagine writing your guess for a cricket score on paper, sealing it in an envelope and giving it to a referee before the match. After the match, everybody can open the envelope. That is what "sealed" means here, done with mathematics instead of paper.

| Protection | What it does, in plain words |
|---|---|
| Hidden years | Every month from January 2020 onward is removed by the code before anything else can read it, until the registered test |
| Future-data guard | The code changes "future" numbers on purpose and checks that no forecast moves. If one moves, the run stops |
| Fake worlds | Four invented data sets where the true answer is known. The software must find a planted signal, find nothing where nothing was planted, and catch a planted cheat. Result so far: **11 of 11** checks passed |
| Triple verification | Every reported number is traced to its source, recomputed with independent software, and the run is repeated to check it gives the same result |
| Sealed live issues | SHA-256 fingerprints, a Merkle root, an OSF upload and an OpenTimestamps stamp, all before the real prices exist |
| Preregistration | The questions, the tests and the pass marks are written down and published before the real test |

## 6. The eight models (the ladder)

| Step | Name | What it does, in easy words |
|---|---|---|
| M0 | No change | "The price in 3 months will be the same as today." The simplest guess, and surprisingly hard to beat |
| M1 | Same as last year | "The price will move the way it did in the same season last year" |
| M2 | Usual change | "The price will move by its usual amount; a spike is as likely as it has been in the past in this market" |
| M3 | Linear | A straight-line model using prices, rain, conflict, currency and world prices |
| M4 | Boosted trees | Many small decision trees that learn from each other's mistakes (LightGBM) |
| M5 | Neural net | A small neural network written in plain NumPy |
| M6 | Ensemble | The average of M3, M4 and M5 |
| M7 | Ensemble + calibration | M6 with its ranges re-sized from its own past mistakes so that an "80% range" is right about 80% of the time. **This is the main model** |

![The ladder in the practice years, 3 months ahead. Bars to the right of zero beat the "no change" guess. The ensembles (M6, M7) are best in both regions.](img/results_model_ladder.png)

## 7. Practice results so far

> **Honest note: these are practice results, not findings.** They come from the years 2012 to 2019, which were also used to build the models. They show that the software works and where it is weak. The real answers come from the registered tests.

> **Key result, Stage A (registered test on the hidden years, 28 November 2026):** Three months ahead the main model had 11.3% less error than "no change" over 516,400 forecasts in 81 countries, and its 80% ranges held the real price 80.9% of the time. H1a, H1b, H2 and H3 were supported; H4 (rainfall) was not. The red warnings are weak: they came before 1.7% of spikes. Full paper: [`STAGE_A_PAPER.md`](STAGE_A_PAPER.md). The 12 live months of 2027 are still to come.

![The five preregistered questions in the two practice runs. Green boxes passed the test; red boxes did not. "Not shown" means the test did not pass; it does not prove the opposite.](img/results_scoreboard.png)

![Skill against "no change" at each forecast distance. Useful up to 6 months. At 12 months the model is worse than "no change" in both regions, and the project says so openly.](img/results_skill_by_horizon.png)

![Are the ranges honest? The main model (M7) lands very close to the 80% target in both regions. Boosted trees alone are too confident.](img/results_honest_ranges.png)

### What the practice runs say, in plain words

| Question | East Africa (10 countries, 323 markets) | India (57 city markets) |
|---|---|---|
| Is the 3-month forecast better than "no change"? | Yes: error 8.9% lower | Yes: error 12.0% lower |
| Is it better than "same as last year"? | Yes: error 29.1% lower | Yes: error 31.9% lower |
| Is the spike chance better than each market's own past spike rate? | Yes: 8.7% better | Not shown: 1.5% better, too small to be sure |
| Do the 80% ranges hold the real price about 80% of the time? | Yes: 80.3% | Yes: 79.6% |
| Does satellite rainfall help? | Not shown: 0.2% better | Yes, a little: 0.6% better |
| How far ahead is it useful? | Up to 6 months | Up to 6 months |

### Where it is still weak (said openly)

![What happens when a red warning is given at a 50% chance. Red warnings are rare: when one is given in East Africa it is right about half the time, but most spikes come without a red warning.](img/results_warnings.png)

- **Red warnings are rare.** At the 50% level the system caught only about 4 in 100 spikes in both regions. When it did warn, it was right about 1 time in 2 in East Africa and about 3 times in 10 in India. The amber "watch" level catches more: 46% of spikes in East Africa and 40% in India got at least an amber light, and an amber or red light was followed by a spike about twice as often as usual (24% against 11% in East Africa, 18% against 10% in India).
- **12 months ahead does not work yet.** It is reported anyway, because hiding a weak result would be dishonest.
- **The gains are modest.** 9% to 12% better than the simplest guess is real but not dramatic. The live year will show whether it holds.

![Does the monthly "top 25 markets to watch" list find real spikes? Yes, clearly better than a random list in both regions, though far from perfect.](img/results_ranking.png)

## 8. India focus

> **India:** the author is Indian, and India is the project's focus country. India has **57 city markets** in the World Food Programme data, with rice, wheat, wheat flour and potatoes (226 price series, 2005 onward). The plan fixes an India-only check of all five questions in advance, reported next to the world results, so India cannot be "cherry-picked" afterwards.

![The Easy view of the India practice website (57 city markets). In December 2019 no Indian market was red; 11 were amber and the rest green.](img/website_india_easy.png)

## 9. Scope and data

- **Where:** about 90 countries and several thousand markets monitored by the World Food Programme. The practice runs cover the world, East Africa and India.
- **How detailed:** one forecast per market and food; rainfall on a grid of about 5 km. No forecasts for single villages: there are no data to check them, and very detailed maps of vulnerable people could be misused.
- **Which data (all free):** food prices (WFP), rainfall at about 5 km (CHIRPS v3), conflict events within 50 km of a market (UCDP), currency changes (worked out from WFP's own local and US-dollar prices), world cereal prices (FAO).
- **No personal data.** Only totals and averages for markets and areas.

![How many price series each country has in the two practice runs. Rwanda has about half of the East Africa series, which is why every result is also reported with each country counting the same.](img/data_by_country.png)

## 10. Plan and timeline

![Timeline of the study, from registration to the last scored forecast.](img/timeline.png)

| When | What | Status |
|---|---|---|
| Nov 2026 | Software built; fake-world validation; practice runs for East Africa and India; all design choices confirmed by the author | done |
| Nov 2026 | World data downloaded once and frozen; plan registered on OSF (https://osf.io/8eyxk/); Stage A (hidden years) run, results registered (https://osf.io/q3my5/) | done |
| Dec 2026 | One practice issue that is not counted (https://osf.io/avkrm/) | done |
| Jan to Dec 2027 | Stage B: 12 sealed monthly issues; the first is due on 10 January 2027 | next |
| From Jun 2027 | Scoring starts as real prices arrive (each forecast waits 2 full months after its target month, so late price uploads are included) | planned |
| About May 2028 | Main live result: the 3-month forecasts of all 12 issues are scored; final registered test; paper and data release | planned |
| Early 2029 | The last 12-month forecasts are scored and added | planned |

## 11. Safety and responsible use

| Rule | In plain words |
|---|---|
| S1 Totals only | Only market prices, gridded rainfall and area conflict counts are stored. Nothing about individual people |
| S2 No conflict points | Conflict events are counted near markets but never shown on the map |
| S3 Warning, not prediction | Every warning carries the line "A warning means get ready, not that it will happen" |
| S4 Track record always | The website always shows misses and false alarms next to the hits |
| S5 No speculation | The outputs are for preparedness and research, not for hoarding or betting on food prices |
| S6 Uncertain is grey | When the range is too wide to call, the light is grey, not green |

## 12. Risks and how they are handled

| Risk | Handling |
|---|---|
| A data source changes or goes down | Retries, a backup rainfall source, a manual drop folder, and every problem logged in `ISSUES.md` |
| A hidden peek at the future | The guard runs on every run; a test plants a cheat and checks that it is caught |
| Ranges that are too confident | Calibration step in M7; honest ranges are one of the five registered questions (H3) |
| The live results are weak | They are reported in full. A fair "it does not work" is still useful knowledge |
| Misuse (speculation, targeting) | Responsible-use statement, safety rules in code, no conflict locations shown |

## 13. Cost, outputs and what is new

- **Cost:** zero for data and software. It runs on an ordinary laptop; a world run takes several hours.
- **Outputs:** open code (AGPL-3.0; the registered core stays MIT, see `NOTICE.md`), an OSF preregistration, 12 sealed monthly issues, a public website, easy-language and technical reports, a paper and an open data release (CC BY 4.0).
- **What is new (to be confirmed by a full literature review):** the combination of open code and data, preregistration, sealed live forecasts, public scoring with false alarms, world coverage at market level, a model ladder, and an AI that is fenced in by a number checker.
- **Who it is for:** humanitarian and government planners, researchers in forecasting and food security, and the open-science community.

## 14. Word list

| Word | Meaning |
|---|---|
| Preregistration | Publishing the plan (questions, tests, pass marks) before seeing the results, so the plan cannot be bent to fit them |
| OSF | Open Science Framework, a free website where researchers register plans and share files |
| SHA-256 fingerprint | A short code computed from a file. If the file changes by even one character, the code changes completely |
| Ensemble | Several models averaged together. Usually steadier than any single one |
| Calibration | Adjusting the ranges so that they are right as often as they claim |
| WIS | "Weighted interval score", the error measure used for ranges. Lower is better |
| Hit, miss, false alarm | A warning followed by a spike; a spike without a warning; a warning without a spike |
| Practice (exploratory) run | A rehearsal on old data to find problems. Its numbers are not findings |

## 15. How to cite

> PATEL, KEYUR SHAILESHKUMAR (2026). *EARLY-ACT KP26: open, preregistered early warning of food price spikes worldwide* (Version 0.1.0) [Computer software]. ORCID: https://orcid.org/0009-0008-5261-043X. Conducted independently; not an official Brunel University London project.

More detail: `docs/INTRODUCTION.md` (a guided tour in three layers), `docs/EXPLORATORY_RESULTS.md` (all practice numbers), `prereg/preregistration.md` (the plan), `docs/IMPACT.md` (impact and recognition).
