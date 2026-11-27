# Practice results (development years only, before registration)

**Author:** KEYUR SHAILESHKUMAR PATEL · ORCID https://orcid.org/0009-0008-5261-043X
**Affiliations:** 1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; 2) Independent researcher
*Conducted independently; not an official Brunel University London project.*

---

> **In easy words: what this document is**
> - These are **practice results** on old data (target months up to December 2019). They were used to find problems before the plan is locked.
> - The models were built on these same years, so the numbers are **not findings** and must not be quoted as results.
> - The real tests are on the years from 2020 onward (hidden by the code) and on the 12 live months.
> - Every number below is read by a program from the run's own files, so it can be re-made and checked.

## How to read the numbers

| Word | In plain words |
|---|---|
| Error (WIS) | How far the forecast ranges were from the real price. Lower is better |
| Better than 'no change' | How much smaller the error is than for the simplest guess ("the price stays the same"). +10% means one tenth less error |
| 80% range coverage | How often the real price fell inside the range that should hold it 8 times in 10. The honest answer is about 80% |
| AUC | How well the spike chance separates spike months from calm months. 0.5 is a coin flip, 1.0 is perfect |
| p (Holm) | How surprising the result would be if the model had no real advantage. Below 0.05 counts as "supported" |
| Country-equal check | The same result with every country counting the same, so one big country cannot decide everything |
| Hit, miss, false alarm | A warning followed by a spike; a spike without a warning; a warning without a spike |

## The whole-world run (added 2026-11-20)

> **Key result (practice, not a finding):** with all 75 countries that have enough price history (2,233 markets, 12,159 price series downloaded, 6,587 usable series), the main model had **11.8% less error than "no change"** 3 months ahead, its 80% ranges held the real price **79.5%** of the time, and **74 of 75 countries** did better than "no change". H1a, H1b, H2 and H3 were supported, H4 (rainfall) was not, and the country-equal check agreed with all five. Unlike the two regional runs, the 12-month forecasts were slightly better than "no change" (+4.8%, 95% interval 0.8% to 9.1%).

> **Honest note:** red warnings (spike chance 50% or more) caught only 2% of spikes worldwide (499 of 25,418), although about half of them were right (499 right, 450 false alarms). Use the amber "watch" level as the main screen.

The pictures in the next section show the two regional runs (East Africa and India), drawn earlier. The world run has its own section below.

## At a glance (East Africa and India practice runs)

![The five registered questions in the practice runs. Green boxes passed the test, red boxes did not.](img/results_scoreboard.png)

![Skill against 'no change' at each forecast distance. Useful up to 6 months; worse than 'no change' at 12 months.](img/results_skill_by_horizon.png)

![Each model against 'no change', 3 months ahead.](img/results_model_ladder.png)

![Coverage of the 80% range for each model. The green band is the registered honest zone.](img/results_honest_ranges.png)

![Red warnings at a 50% spike chance: how many spikes were warned, and how many warnings were right.](img/results_warnings.png)

![Quality of the monthly 'top 25 markets to watch' list against a random list.](img/results_ranking.png)

![Are the spike chances honest? Dots below the dashed line mean the chance given was too high.](img/results_reliability.png)

![Where the real price landed inside the forecast range. Flat bars would be perfectly honest.](img/results_pit.png)

## World (all countries): run `20261120T152825Z_exploratory`

> **In easy words: World (all countries)**
> - 2,233 markets and 12,159 price series were used.
> - 3 months ahead, the main model's error was **11.8% lower** than the 'no change' guess.
> - Its 80% ranges held the real price **79.5%** of the time (honest is about 80%).
> - Questions passed: H1a, H1b, H2, H3. Not passed: H4.
> - The forecasts beat 'no change' up to 12 months ahead.

![The example website for World (all countries) (Easy view), built from this run. Forecasts made from 2019-12 data: a practice example, not a current warning. The map background in this screenshot is simplified.](img/website_world_easy.png)

### Run details

- Countries: AFG, AGO, ARG, ARM, BDI, BEN, BFA, BGD, BLR, BOL, BTN, CAF, CIV, CMR, COD, COG, CPV, DJI, DOM, DZA, ERI, ETH, GAB, GEO, GHA, GIN, GMB, GNB, HTI, IDN, IND, IRN, IRQ, JOR, KAZ, KEN, KGZ, KHM, LAO, LBR, LBY, LKA, LSO, MDA, MDG, MEX, MLI, MMR, MNG, MOZ, MRT, MWI, NAM, NER, NGA, NIC, NPL, PAK, PAN, PER, PHL, PSE, RWA, SDN, SEN, SLE, SLV, SOM, SSD, SWZ, SYR, TCD, TGO, TJK, TLS, TUR, TZA, UGA, UKR, YEM, ZMB, ZWE; markets: 2233; price series: 12,159; rows in the test design: 321,398; months 2005-01 to 2019-12; rainfall: CHIRPS v3.0 (5 km)
- Code fingerprint: `ba004ee5ff8abcbb840b53c5f814775959ebeaffd14f19333da2ecccdf006059`
- Run fingerprint: `c0d2cc977a867bb2c4268b7a0746d76758c7d61820abc7125050d6061efba2cd`
- Verification: 7 of 7 passed; re-execution identical: True; future-data guard passed: True
- Main model at 3 months: error 11.8% lower than 'no change' (WIS); 80% ranges held the real value 79.5% of the time; AUC 0.694; 242,316 forecasts scored.

### The five registered questions

| Question | In plain words | Change | p (Holm) | Verdict | Country-equal check |
|---|---|---|---|---|---|
| H1a | Is the main model better than 'no change'? | -11.8% | 0.002 | supported | -10.3%, agrees |
| H1b | Is it better than 'same as last year'? | -30.5% | 0.002 | supported | -30.7%, agrees |
| H2 | Is its spike chance better than each market's own past spike rate? | -7.9% | 0.002 | supported | -7.9%, agrees |
| H3 | Do its 80% ranges hold the real price 75% to 85% of the time? | 79.5% | 0.002 | supported | 80.7%, agrees |
| H4 | Does satellite rainfall help? | -0.1% | 0.062 | not supported | -0.0%, agrees |

For H1a, H1b, H2 and H4 the change is the change in error, so a negative number is good. "Not supported" means the test did not pass; it does not prove the opposite.

Focus country check (IND):

| Question | Change | p (Holm) | Verdict |
|---|---|---|---|
| H1a | -14.1% | 0.002 | supported |
| H1b | -33.6% | 0.002 | supported |
| H2 | -6.4% | 0.002 | supported |
| H3 | 80.6% | 0.002 | supported |
| H4 | 0.3% | 0.999 | not supported |

### The model ladder at 3 months

| Model | Better than 'no change' | 80% range coverage | AUC | Brier score |
|---|---|---|---|---|
| M0 no change | +0.0% | 85.1% | 0.585 | 0.0945 |
| M1 same as last year | -26.9% | 76.6% | 0.570 | 0.1358 |
| M2 usual change | -1.9% | 84.8% | 0.532 | 0.0964 |
| M3 linear | +7.4% | 79.0% | 0.675 | 0.0905 |
| M4 boosted trees | +10.9% | 73.6% | 0.693 | 0.0890 |
| M4 boosted trees, no rainfall | +10.8% | 73.7% | 0.693 | 0.0891 |
| M5 neural net | +9.8% | 75.3% | 0.673 | 0.0908 |
| M6 ensemble | +11.7% | 77.3% | 0.696 | 0.0886 |
| M7 ensemble + calibration (main) | +11.8% | 79.5% | 0.694 | 0.0888 |

### How far ahead it helps

| Months ahead | Better than 'no change' | 95% interval | Forecasts |
|---|---|---|---|
| 1 | +12.1% | 11.1% to 13.0% | 259,014 |
| 2 | +11.6% | 10.5% to 12.6% | 250,079 |
| 3 | +11.8% | 10.5% to 13.0% | 242,316 |
| 6 | +10.2% | 8.4% to 11.6% | 222,977 |
| 12 | +4.8% | 0.8% to 9.1% | 193,657 |

Longest forecast distance at which the main model still beat 'no change', by country (0 means it did not beat it at any distance):

| Useful up to | Countries |
|---|---|
| 12 months | 45: AFG, AGO, BDI, BGD, BOL, BTN, COD, COG, DOM, ETH, GAB, GIN, GMB, GNB, HTI, IND, IRQ, KAZ, KGZ, LAO, LBR, LKA, LSO, MDA, MDG, MMR, MNG, MOZ, MRT, NAM, NPL, PAK, PER, PHL, RWA, SEN, SLE, SLV, SOM, TJK, TZA, UGA, UKR, YEM, ZMB |
| 6 months | 15: ARM, BFA, BLR, CAF, CMR, CPV, KEN, MEX, MLI, NER, NIC, PAN, SDN, TCD, TGO |
| 3 months | 9: CIV, DJI, IRN, JOR, KHM, MWI, PSE, SYR, ZWE |
| 2 months | 5: ARG, BEN, NGA, SWZ, TLS |
| 1 months | 1: SSD |

### Warnings at a spike chance of 50% or more (red light)

| What happened | Count | In plain words |
|---|---|---|
| Hits | 499 | A red warning was given and a spike followed |
| Misses | 24,919 | A spike came without a red warning |
| False alarms | 450 | A red warning was given and no spike followed |
| Correct quiet calls | 216,448 | No red warning and no spike |

So 2.0% of all spikes got a red warning first, and 52.6% of red warnings were right. The monthly 'top 25 to watch' list scored 0.48 (a random list: 0.10; 1.00 would be perfect).

![Example forecasts from the World (all countries) run: real price (orange), the forecast made 3 months before (blue), its 80% range (shaded) and spike months (red dots).](img/run_world_fan_charts.png "w=80")

Example of a plain-language sentence produced by this run (written by: template):

> Buckwheat grits in Balykchy (KGZ): a price spike by March 2020 is likely (80% chance). Middle forecast: +2% change; 8 times in 10 the change should land between -3% and +16%. Signals the model saw: rainfall over the last 3 months was well below normal for this place; world cereal prices rose 6% in 3 months. A warning means get ready, not that it will happen.

## East Africa: run `20261108T173750Z_exploratory_east_africa`

> **In easy words: East Africa**
> - 323 markets and 2,584 price series were used.
> - 3 months ahead, the main model's error was **8.9% lower** than the 'no change' guess.
> - Its 80% ranges held the real price **80.3%** of the time (honest is about 80%).
> - Questions passed: H1a, H1b, H2, H3. Not passed: H4.
> - The forecasts beat 'no change' up to 6 months ahead.

![The example website for East Africa (Easy view), built from this run. Forecasts made from 2019-12 data: a practice example, not a current warning. The map background in this screenshot is simplified.](img/website_east_africa_easy.png)

### Run details

- Countries: BDI, DJI, ETH, KEN, RWA, SDN, SOM, SSD, TZA, UGA; markets: 323; price series: 2,584; rows in the test design: 49,963; months 2005-01 to 2019-12; rainfall: CHIRPS v3.0 (5 km)
- Code fingerprint: `ba004ee5ff8abcbb840b53c5f814775959ebeaffd14f19333da2ecccdf006059`
- Run fingerprint: `10bc1870a91ab6ae45d60e30fa3e4dd311cb005c92e17ffdff99cea3534a733b`
- Verification: 7 of 7 passed; re-execution identical: True; future-data guard passed: True
- Main model at 3 months: error 8.9% lower than 'no change' (WIS); 80% ranges held the real value 80.3% of the time; AUC 0.703; 37,028 forecasts scored.

### The five registered questions

| Question | In plain words | Change | p (Holm) | Verdict | Country-equal check |
|---|---|---|---|---|---|
| H1a | Is the main model better than 'no change'? | -8.9% | 0.002 | supported | -6.4%, agrees |
| H1b | Is it better than 'same as last year'? | -29.1% | 0.002 | supported | -29.7%, agrees |
| H2 | Is its spike chance better than each market's own past spike rate? | -8.7% | 0.002 | supported | -6.2%, agrees |
| H3 | Do its 80% ranges hold the real price 75% to 85% of the time? | 80.3% | 0.006 | supported | 79.6%, agrees |
| H4 | Does satellite rainfall help? | -0.2% | 0.094 | not supported | -0.3%, agrees |

For H1a, H1b, H2 and H4 the change is the change in error, so a negative number is good. "Not supported" means the test did not pass; it does not prove the opposite.

### The model ladder at 3 months

| Model | Better than 'no change' | 80% range coverage | AUC | Brier score |
|---|---|---|---|---|
| M0 no change | +0.0% | 85.2% | 0.599 | 0.0994 |
| M1 same as last year | -28.5% | 75.4% | 0.568 | 0.1443 |
| M2 usual change | -1.5% | 84.8% | 0.522 | 0.1031 |
| M3 linear | +6.8% | 78.2% | 0.696 | 0.0948 |
| M4 boosted trees | +4.9% | 68.3% | 0.688 | 0.0958 |
| M4 boosted trees, no rainfall | +4.7% | 68.4% | 0.692 | 0.0954 |
| M5 neural net | +4.1% | 73.3% | 0.687 | 0.0972 |
| M6 ensemble | +8.7% | 75.0% | 0.708 | 0.0932 |
| M7 ensemble + calibration (main) | +8.9% | 80.3% | 0.703 | 0.0941 |

### How far ahead it helps

| Months ahead | Better than 'no change' | 95% interval | Forecasts |
|---|---|---|---|
| 1 | +8.8% | 5.8% to 10.4% | 40,749 |
| 2 | +8.8% | 4.7% to 10.8% | 38,835 |
| 3 | +8.9% | 4.5% to 10.8% | 37,028 |
| 6 | +6.0% | 2.1% to 8.9% | 32,814 |
| 12 | -4.7% | -11.4% to 4.9% | 26,371 |

Longest forecast distance at which the main model still beat 'no change', by country (0 means it did not beat it at any distance):

| Useful up to | Countries |
|---|---|
| 12 months | 3: ETH, SDN, UGA |
| 6 months | 3: BDI, RWA, SOM |
| 3 months | 1: DJI |
| 2 months | 1: KEN |
| 1 months | 1: TZA |
| 0 months | 1: SSD |

### Warnings at a spike chance of 50% or more (red light)

| What happened | Count | In plain words |
|---|---|---|
| Hits | 180 | A red warning was given and a spike followed |
| Misses | 3,989 | A spike came without a red warning |
| False alarms | 174 | A red warning was given and no spike followed |
| Correct quiet calls | 32,685 | No red warning and no spike |

So 4.3% of all spikes got a red warning first, and 50.8% of red warnings were right. The monthly 'top 25 to watch' list scored 0.39 (a random list: 0.12; 1.00 would be perfect).

![Example forecasts from the East Africa run: real price (orange), the forecast made 3 months before (blue), its 80% range (shaded) and spike months (red dots).](img/run_east_africa_fan_charts.png "w=80")

Example of a plain-language sentence produced by this run (written by: template):

> Potatoes in Kiziba (Camp) (RWA): a price spike by March 2020 is likely (82% chance). Middle forecast: +46% change; 8 times in 10 the change should land between +8% and +123%. Signals the model saw: rainfall over the last 3 months was well above normal (flood risk); this price already fell 29% in the last 3 months; world cereal prices rose 6% in 3 months. A warning means get ready, not that it will happen.

## India: run `20261108T173750Z_exploratory_india`

> **In easy words: India**
> - 57 markets and 226 price series were used.
> - 3 months ahead, the main model's error was **12.0% lower** than the 'no change' guess.
> - Its 80% ranges held the real price **79.6%** of the time (honest is about 80%).
> - Questions passed: H1a, H1b, H3, H4. Not passed: H2.
> - The forecasts beat 'no change' up to 6 months ahead.

![The example website for India (Easy view), built from this run. Forecasts made from 2019-12 data: a practice example, not a current warning. The map background in this screenshot is simplified.](img/website_india_easy.png)

### Run details

- Countries: IND; markets: 57; price series: 226; rows in the test design: 14,520; months 2005-01 to 2019-12; rainfall: CHIRPS v3.0 (5 km)
- Code fingerprint: `ba004ee5ff8abcbb840b53c5f814775959ebeaffd14f19333da2ecccdf006059`
- Run fingerprint: `fef36d0bb4ff1deb604204d0a3be4bfdb238c254aa8bec5e8e05a2aff6d7e26a`
- Verification: 7 of 7 passed; re-execution identical: True; future-data guard passed: True
- Main model at 3 months: error 12.0% lower than 'no change' (WIS); 80% ranges held the real value 79.6% of the time; AUC 0.641; 11,773 forecasts scored.

### The five registered questions

| Question | In plain words | Change | p (Holm) | Verdict | Country-equal check |
|---|---|---|---|---|---|
| H1a | Is the main model better than 'no change'? | -12.0% | 0.002 | supported | -12.6%, not applicable (one country) |
| H1b | Is it better than 'same as last year'? | -31.9% | 0.002 | supported | -32.3%, not applicable (one country) |
| H2 | Is its spike chance better than each market's own past spike rate? | -1.5% | 0.169 | not supported | -4.0%, not applicable (one country) |
| H3 | Do its 80% ranges hold the real price 75% to 85% of the time? | 79.6% | 0.002 | supported | 79.4%, not applicable (one country) |
| H4 | Does satellite rainfall help? | -0.6% | 0.003 | supported | -0.5%, not applicable (one country) |

For H1a, H1b, H2 and H4 the change is the change in error, so a negative number is good. "Not supported" means the test did not pass; it does not prove the opposite.

### The model ladder at 3 months

| Model | Better than 'no change' | 80% range coverage | AUC | Brier score |
|---|---|---|---|---|
| M0 no change | +0.0% | 86.9% | 0.572 | 0.0905 |
| M1 same as last year | -29.2% | 76.6% | 0.557 | 0.1334 |
| M2 usual change | -2.3% | 86.7% | 0.478 | 0.0954 |
| M3 linear | +4.3% | 79.9% | 0.631 | 0.1006 |
| M4 boosted trees | +8.3% | 69.4% | 0.637 | 0.0964 |
| M4 boosted trees, no rainfall | +7.8% | 69.9% | 0.631 | 0.0971 |
| M5 neural net | +5.4% | 79.3% | 0.623 | 0.0967 |
| M6 ensemble | +12.6% | 78.9% | 0.644 | 0.0937 |
| M7 ensemble + calibration (main) | +12.0% | 79.6% | 0.641 | 0.0940 |

### How far ahead it helps

| Months ahead | Better than 'no change' | 95% interval | Forecasts |
|---|---|---|---|
| 1 | +12.9% | n/a (one country: countries cannot be resampled) | 12,405 |
| 2 | +12.6% | n/a (one country: countries cannot be resampled) | 11,998 |
| 3 | +12.0% | n/a (one country: countries cannot be resampled) | 11,773 |
| 6 | +8.4% | n/a (one country: countries cannot be resampled) | 11,168 |
| 12 | -5.9% | n/a (one country: countries cannot be resampled) | 10,283 |

### Warnings at a spike chance of 50% or more (red light)

| What happened | Count | In plain words |
|---|---|---|
| Hits | 54 | A red warning was given and a spike followed |
| Misses | 1,135 | A spike came without a red warning |
| False alarms | 130 | A red warning was given and no spike followed |
| Correct quiet calls | 10,454 | No red warning and no spike |

So 4.5% of all spikes got a red warning first, and 29.3% of red warnings were right. The monthly 'top 25 to watch' list scored 0.38 (a random list: 0.21; 1.00 would be perfect).

![Example forecasts from the India run: real price (orange), the forecast made 3 months before (blue), its 80% range (shaded) and spike months (red dots).](img/run_india_fan_charts.png "w=80")

Example of a plain-language sentence produced by this run (written by: template):

> Rice in Rourkela (IND): a price spike by March 2020 is about as likely as not (34% chance). Middle forecast: +2% change; 8 times in 10 the change should land between -1% and +9%. Signals the model saw: this price already fell 14% in the last 3 months; world cereal prices rose 6% in 3 months. A warning means get ready, not that it will happen.

## Fake-world validation `20261108T173750Z_validation_SYNTHETIC`

> **In easy words:** before trusting the software on real data, it was tested on four invented data sets where the true answer is known because it was built in. The expected outcome of each test was written down first.

**11 of 11** pre-stated expectations met.

| World | What was planted |
|---|---|
| W1_planted | A real signal was planted. The software must find it. |
| W2_null | No rainfall signal was planted. The software must not 'find' one. |
| W3_leak_trap | A cheat (future data) was planted. The guard must catch it. |
| W4_shock | A sudden shock was added. The software must keep working and report the damage. |

| World | Expectation | Expected | Got | Passed |
|---|---|---|---|---|
| W1_planted | guard_passed | True | True | yes |
| W1_planted | H1a_supported | True | supported | yes |
| W1_planted | H4_supported | True | supported | yes |
| W1_planted | coverage80_between | [0.7, 0.9] | 0.798 | yes |
| W2_null | guard_passed | True | True | yes |
| W2_null | H4_supported | False | not supported | yes |
| W2_null | coverage80_between | [0.7, 0.9] | 0.800 | yes |
| W3_leak_trap | guard_passed | False | False | yes |
| W4_shock | guard_passed | True | True | yes |
| W4_shock | H1a_supported | True | supported | yes |
| W4_shock | coverage_drop_reported | True | True | yes |

