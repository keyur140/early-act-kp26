# EARLY-ACT KP26: impact and recognition, in easy words

**Author:** KEYUR SHAILESHKUMAR PATEL · ORCID https://orcid.org/0009-0008-5261-043X
**Affiliations:** 1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; 2) Independent researcher
*Conducted independently; not an official Brunel University London project.*
*Use of AI: the idea, questions and design are the author's. An AI assistant (Claude, by Anthropic) helped write code and drafts under the author's direction, and the author checked everything. A free local AI model may only re-word computed numbers on the website; it never makes a forecast.*

---

This document is not part of the preregistration. The preregistration describes methods only.

> **In easy words: why this could matter**
> - Hunger crises usually show up in food prices first.
> - A warning a few months early lets helpers act before families lose everything.
> - Most warnings today are never tested fairly. This one is locked in advance and scored in public.
> - If it works, agencies get a free forecast they can trust. If it does not, everybody learns that honestly.

![The project in eight numbers.](img/key_numbers.png)

## 1. The idea in one breath

Food prices usually jump **before** a hunger crisis becomes visible. This project watches thousands of markets worldwide, warns where a sharp jump is coming, and proves how good those warnings are by locking them before anyone knows the answer.

![From free data to a public track record, in eight steps.](img/how_it_works.png)

## 2. Why it matters

- **Earlier is cheaper and kinder.** Studies of anticipatory action (for example by WFP and the Red Cross and Red Crescent) report that helping before a shock costs less than emergency response and protects dignity: families keep their animals, children stay in school, nobody has to leave home in a hurry.
- **The forecast is the weak link.** Agencies have built programmes that release cash when a forecast crosses a trigger. But most forecasts are only checked afterwards, on data their makers had already seen.
- **Trust needs proof.** A forecast that is sealed in advance and scored in public, misses included, is something an agency can actually tie money to.

![What makes the score trustworthy: the forecast is sealed before the answer exists.](img/sealed_forecasts.png)

## 3. Who could benefit, and how much (honest estimates)

| Who | What changes for them | Size of effect |
|---|---|---|
| Families in markets covered | Help may arrive before prices peak, if agencies act on the warnings | Large but indirect: the system itself delivers no aid |
| Humanitarian agencies | A free, open, tested forecast to attach triggers to, with a public reliability record | Medium to high, if the live year shows skill |
| Governments and local planners | A monthly watch list with plain explanations | Medium: a first screen, not a final decision |
| Researchers | An open benchmark with sealed live forecasts that cannot be edited later | High: rare in this field |
| The AI and open-science community | A worked example of AI fenced in by code (it explains numbers, it cannot invent them) | Medium: the pattern transfers to other advice tools |

## 4. How far it reaches

- **Geography:** about 90 countries and several thousand markets that the World Food Programme monitors, across Africa, Asia, the Middle East and Latin America.
- **Detail:** one forecast per market and food, with rainfall shown on a grid of about 5 km. Not individual villages: there is no data to check village forecasts, and very detailed maps of vulnerable people could be misused.
- **Time:** 1, 2, 3, 6 and 12 months ahead, updated monthly. 3 months is the main test; 12 months gives the longest preparation time but is the least certain.
- **India focus:** 57 city markets in India (rice, wheat, wheat flour, potatoes) get their own fixed check, reported next to the world results.
- **Cost:** zero. All data and software are free; it runs on a laptop.

![What a user sees for India: 57 city markets with a traffic light each and a list of places to watch. This is a practice example made from December 2019 data, not a current warning. The map background in this screenshot is simplified.](img/website_india_easy.png)

## 5. What the practice runs show so far

> **Honest note: practice results, not findings.** These numbers come from the years 2012 to 2019, which were also used to build the models. They show that the system works and where it is weak. The registered tests give the real answer.

> **Key result, Stage A (registered test on the hidden years, 28 November 2026):** Three months ahead the main model had 11.3% less error than "no change" over 516,400 forecasts in 81 countries, and its 80% ranges held the real price 80.9% of the time. H1a, H1b, H2 and H3 were supported; H4 (rainfall) was not. The red warnings are weak: they came before 1.7% of spikes. Full paper: [`STAGE_A_PAPER.md`](STAGE_A_PAPER.md). The 12 live months of 2027 are still to come.

![The five registered questions in the two practice runs.](img/results_scoreboard.png)

![How far ahead the forecasts help.](img/results_skill_by_horizon.png)

- **Good signs:** 3 months ahead, the forecasts beat the simplest guess by about 9% in East Africa and 12% in India, and the ranges are honest (an "80% range" held the real price 80% of the time).
- **Weak spots:** red warnings are rare (about 4 in 100 spikes got one), the 12-month forecasts do not beat the simplest guess, and in India the spike chance was not clearly better than each market's own past spike rate.
- **What this means for impact:** the system is most promising as a monthly watch list 1 to 6 months ahead. It is not a crystal ball, and the documents say so.

## 6. What could limit the impact

- It only covers markets that WFP monitors.
- Prices arrive late and with gaps.
- Sudden political shocks (a border closure, a currency collapse) cannot be foreseen from past numbers.
- A forecast helps only if someone acts on it. Building links with agencies is a separate job.
- The live test might show weak skill. That would still be valuable: an honest negative result stops people trusting forecasts that do not work.

## 7. Recognition: will you be first, and what can you be proud of?

**First?** As far as the author knows, no published system does all of this together: open code and data, an OSF preregistration, a global market-by-market forecast of food price spikes, **sealed monthly live forecasts** with SHA-256 fingerprints and timestamps, and public scoring that counts false alarms as clearly as hits. Parts exist separately: WFP and FAO publish price alerts, FEWS NET publishes outlooks, ViEWS publishes live conflict forecasts, and research papers forecast prices. So the honest claim is **"first, to our knowledge, to combine these"**, and it must be checked with a full literature review before the paper says it.

**Genius?** That is not the right word, and it is not what earns respect in science. What earns respect here is:
1. **Courage:** fixing the rules in advance and publishing forecasts before knowing whether they will be right.
2. **Honesty:** showing every miss and false alarm, and reporting a weak result if that is what happens.
3. **Craft:** a system anyone can re-run byte for byte, with every number traceable.
4. **Usefulness:** a free tool built for people who need it most.

These are things you can be genuinely proud of, whatever the final numbers say.

**Realistic recognition paths:**
- An OSF registration with a DOI (citable from the day it is registered).
- A preprint, then a peer-reviewed paper (for example in a forecasting, food-policy or open-science journal).
- Workshop talks (for example AI for social good, or climate and humanitarian data meetings).
- An open dataset of sealed forecasts that others can test new methods against.
- Conversations with anticipatory-action teams, using the live track record as evidence.
- A strong portfolio piece alongside MEWS and the other Civic AI systems: together they show a consistent, rigorous style of open, verifiable AI research.

## 8. In one sentence

> **In one sentence:** if it works, aid agencies get an honest, free forecast they can act on months earlier; if it does not, the world learns that without anyone being misled.
