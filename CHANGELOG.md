# Changelog

**Author:** KEYUR SHAILESHKUMAR PATEL · ORCID 0009-0008-5261-043X

## December 2026 (repository only; registered code unchanged, fingerprint still ba004ee5...)
- 2026-12-03: Stage A paper rewritten in formal prose with nine figures (`docs/STAGE_A_PAPER.md`, PDF) and resubmitted to SocArXiv (ISSUES #22); release v0.1.0 with the OSF-checked code zip and PDFs; wiki; KP26 Research Lab as second affiliation.
- 2026-12-04: new code on GitHub under AGPL-3.0-only or a commercial licence; the registered code and v0.1.0 stay MIT (`NOTICE.md`, `COMMERCIAL.md`, ISSUES #23).
- 2026-12-10: `REPRODUCE.md`; Zenodo metadata for archived releases; practice issue 2026-12 sealed, released and registered on OSF (https://osf.io/avkrm/); commit step of the routine fixed (`--autostash`, ISSUES #24).
- 2026-12-11: plain-language issue report made from the sealed files (`tools/issue_report.py`; `live/reports/practice-2026-12.md`, PDF and warnings list), now written by the routine for every issue and attached to its release and OSF registration; OSF duplicate registrations of the practice issue found and the cause fixed (ISSUES #25); outcome column note (ISSUES #26).
- 2026-12-22: older documents brought up to date (introduction, project brief, impact, model card, README, wiki): they still said that the registered tests were to come. Stage A was run on 2026-11-28; its result is now stated next to the practice results.
- 2026-12-22: rainfall download of the monthly routine made reliable (`tools/live_fetch.py`, ISSUES #27): CHIRPS is read in larger pieces and failed months are asked for again; the NASA POWER backup is faster and asks again for places without an answer; the rainfall source is recorded and named in every issue report, including the practice report; `live-fetch-test` workflow. The two duplicate OSF registrations are withdrawn (ISSUES #25).

## 0.1.0, documentation update (2026-11-12)
- Documents only; the code and configuration are unchanged (code fingerprint still
  ba004ee5ff8abcbb840b53c5f814775959ebeaffd14f19333da2ecccdf006059).
- New colourful PDFs for every document, each with an easy-language part: project brief, introduction in three
  layers, impact, practice results, live protocol, data card, model card, registration guide, preregistration
  draft (explanatory pictures only; text unchanged) and a "Read me first" guide.
- 15 pictures drawn from the runs' own result files (`tools/make_visuals.py`), 8 website screenshots
  (`tools/make_screenshots.js`), and a new PDF builder with pictures, coloured boxes and tables
  (`tools/make_docs_pdfs.py`).
- Corrections: the main live result is expected about May 2028 (not March 2028); the test count is 28.

## 0.1.0 (2026-11-08)
- First complete version: data fetchers (WFP, CHIRPS v3, NASA POWER backup, UCDP, FAO), past-only features,
  future-data guard, eight-model ladder with conformal calibration, scoring and cluster-bootstrap tests,
  live issue/score protocol with SHA-256, Merkle root and OpenTimestamps, number-checked plain-language
  explainer, PDF report, static website with Easy/Expert views, fake-world validation, 28 tests.
- First real-data exploratory run (East Africa, development years only); problems found are in ISSUES.md.
- After that run, before registration: M2's spike chance is now each series' own past spike rate (ISSUES.md #8); run folders never shared (#12);
  spike chances rounded to 10 decimals (#9); horizons 1, 2, 3, 6 and 12 months; India focus check;
  pre-specified country-equal check; practice issues (`issue --practice`); live issues forecast every market
  whose latest price is at most 2 months old; author choices confirmed. Code fingerprint for registration:
  ba004ee5ff8abcbb840b53c5f814775959ebeaffd14f19333da2ecccdf006059.
