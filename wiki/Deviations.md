# Deviations from the preregistration

**Author:** KEYUR SHAILESHKUMAR PATEL · ORCID 0009-0008-5261-043X

Every change made after the OSF registration is recorded here with its date, reason and expected effect,
and reported with the results. Published live issues are never edited.

| # | Date | Stage | Change | Reason | Expected effect on results |
|---|---|---|---|---|---|
| 1 | 2026-11-28 | B (live) | Each sealed live issue is deposited on OSF as its own public registration (template Open-Ended Registration, linked to https://doi.org/10.17605/OSF.IO/8EYXK) instead of being uploaded to "this OSF project" (plan section 2.2). Done by `tools/osf_register_issue.py` in the monthly GitHub routine. | OSF no longer allows new projects ("Project creation is no longer available", seen 2026-11-28), and the main registration was made without a project and cannot take new files. Chosen by the author on 2026-11-28 before any live issue existed. | None on any forecast or test. The seal is at least as strong: each issue gets a fixed, dated, public OSF record before its month ends, plus the OpenTimestamps proof and a GitHub release. |
| 2 | 2026-11-28 | A (hidden years) | The Stage A run `runs/20261128T120014Z_confirmatory` was sealed by `tools/finish_stopped_run.py` instead of by the run itself, after the frozen self-check was run on its own (`python -m earlyact verify-run`, 7 of 7 passed). The run's demo website was not built. It was the third start of the same registered command; the first two were stopped by the computer before any result was written (ISSUES #17, #18). | The run ran out of memory inside its own final self-check, after every result had been written (ISSUES #19). No computer with more memory was available. | None on any number: all results were written by the frozen code in one uninterrupted pass and none was changed; the seal uses the frozen integrity functions. A full repeat on a larger computer is planned as a reproduction check. |
| 3 | 2026-11-28 | A (hidden years) | The registered Stage A tests (H1a to H4 with Holm, the India focus check, the country-equal check and the fixed secondary results) are computed by `tools/stageA_registered.py` on the run's own sealed forecasts with target months 2020-01 onward, as the plan's section 2.2 defines Stage A, using the frozen test functions with the same settings and seed. The run's own `tables/hypotheses.csv` (all target months from 2012) is kept and reported as not the registered test. | The frozen pipeline's test period starts at `first_test_origin` (2012-01) and does not restrict Stage A to the locked months (ISSUES #20). Found after the run, before any write-up. | The registered test now matches the plan. Fewer forecasts are scored (hidden years only), so intervals are wider. Both sets of numbers are reported side by side. |


---
*This page is copied from [docs/deviations.md](https://github.com/keyur140/early-act-kp26/blob/main/docs/deviations.md) in the repository; the repository copy is the reference.*
