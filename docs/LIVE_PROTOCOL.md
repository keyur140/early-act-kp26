# Live protocol (Stage B): 12 sealed monthly issues

**Author:** KEYUR SHAILESHKUMAR PATEL · ORCID https://orcid.org/0009-0008-5261-043X
**Affiliations:** 1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; 2) Independent researcher
*Conducted independently; not an official Brunel University London project.*

---

> **In easy words: the monthly routine**
> - Once a month you run two commands, upload one folder to OSF and stamp one small file.
> - That locks the month's forecasts so that nobody, including you, can change them.
> - About five months later you run one more command to check the 3-month forecasts against the real prices.
> - You do this 12 times. Then one last command runs the registered test.

![Why the order matters: the forecast is fingerprinted, published and time-stamped before the real prices exist.](img/sealed_forecasts.png)

![Where the live year sits in the whole study.](img/timeline.png)

## When it starts

The first counted issue is **2027-01**. If the OSF registration is not public by 31 December 2026, the first counted issue is the first month that starts after it becomes public (for example 2027-02). This rule is in the preregistration, so using it is not a deviation.

## Practice issue (December 2026, not counted)

> **In easy words:** do one full rehearsal before the real thing. It is stored in a separate folder and never counted.

Run the whole routine once with `--practice`: `python -m earlyact issue --month 2026-12 --practice`. It is written to `live/practice/2026-12/`, marked PRACTICE in its manifest and ISSUE_ROOT.txt, and is never scored with the counted issues or tested. Use it to check timing, uploads and how many markets have a recent price.

## Every month (issue month I, for example 2027-01)

| Step | What you do | Command or place | About how long |
|---|---|---|---|
| 1 | Download new data | `python -m earlyact fetch` | about 25 minutes (the full download of 27 Nov 2026 took 22 minutes) |
| 2 | Seal the forecasts | `python -m earlyact issue --month 2027-01` | up to a few hours (not yet timed for the whole world) |
| 3 | Time-stamp the seal | `ots stamp live/issues/2027-01/ISSUE_ROOT.txt` | 1 minute |
| 4 | Publish before the month ends | `python tools/osf_register_issue.py live/issues/2027-01` (its own OSF registration) | 5 minutes |
| 5 | Rebuild the website | `python -m earlyact site --issue 2027-01` | 1 minute |

The same steps in detail:

1. **New data:** `python -m earlyact fetch` (full global snapshot). Note the snapshot fingerprint it prints.
2. **Seal the forecasts:** `python -m earlyact issue --month 2027-01`
   - Uses the latest snapshot and the frozen code. Warns (and records a deviation) if the code fingerprint differs from `config/prereg_lock.yaml`.
   - Writes `live/issues/2027-01/`: `forecasts.csv` (primary and baseline models), `forecasts_all_models.csv`, `issue_manifest.json`, `SHA256SUMS`, `ISSUE_ROOT.txt` (SHA-256 of SHA256SUMS + Merkle root).
3. **Timestamp:** `pip install opentimestamps-client` once, then `ots stamp live/issues/2027-01/ISSUE_ROOT.txt` (the issue command does this automatically if `ots` is installed). Keep the `.ots` file.
4. **Publish before the month ends:** register the whole issue folder on OSF with `python tools/osf_register_issue.py live/issues/2027-01` (OSF no longer creates projects, so each issue is its own public registration with its own date and DOI). OSF records the registration time. Optionally also push it to the public GitHub repository.
5. **Website:** `python -m earlyact site --issue 2027-01` rebuilds `live/site/` from the sealed issue, with the live track record (hits, misses and false alarms) once issues are scored. Publish that folder (for example on GitHub Pages or as an OSF file).

> **Important:** a published issue is never overwritten. The issue command refuses to run if the folder for that month already exists.

## Automated routine on GitHub (recommended)

> **In easy words:** GitHub does the monthly routine for you, for free. On the 10th of every month (with a retry on the 20th) it downloads new data, seals the month's forecasts, time-stamps them, registers them on OSF, keeps a copy as a GitHub release, scores older issues when they are old enough, and rebuilds the website. You get an email if anything fails.

The workflow is `.github/workflows/live-monthly.yml`; its helper is `tools/live_cycle.py` (both outside the code fingerprint). It does exactly the steps above, in this order:

1. Stops unless `python -m earlyact hash-code` equals the registered fingerprint in `config/prereg_lock.yaml`.
2. Restores every sealed issue from its GitHub release and checks it against its SHA256SUMS. A released issue always counts as sealed, so no month is ever made twice.
3. Plans the month: 2026-12 is the practice issue; counted issues start in the first live month (2027-01 for this registration) and stop after 12, within at most 3 extra months.
4. `python tools/live_fetch.py`: the registered `fetch`, with rainfall reads that GitHub's computers can finish in time (`ISSUES.md` #27). CHIRPS is read in 10 MB pieces and months that fail are asked for again, for up to 150 minutes. If any month is still missing, all places use NASA POWER instead (the registered rule), asked for four places at a time, and places without an answer are asked for again. The rainfall source is written to `live/snapshots/<snapshot>_sources.json` and named in the issue report. Then scores every sealed issue under the vintage rule (`python tools/live_cycle.py score`, see below).
5. `python -m earlyact issue --month YYYY-MM` (`--practice` in 2026-12). The OpenTimestamps proof is made automatically.
6. Keeps the whole sealed folder as release `live-YYYY-MM` (or `practice-2026-12`) and registers it on OSF as its own public registration (`tools/osf_register_issue.py`; OSF no longer creates projects, see `docs/deviations.md` #1). Any sealed issue not yet registered is registered on the next run; before registering, the tool asks OSF for an earlier registration with the same title and seal, so an issue is never registered twice (`ISSUES.md` #25).
7. Writes a plain-language report of the new issue (`tools/issue_report.py`: what the sealed forecasts say, red warnings by country and food, India; outside the seal) to `live/reports/`, attaches it to the release and uploads it to the issue's OSF registration in a folder `report/`.
8. Commits the small public record to the repository: each issue's `SHA256SUMS`, `ISSUE_ROOT.txt`, `ISSUE_ROOT.txt.ots` and `issue_manifest.json`, the snapshot checksums, `live/scoring_progress.csv` and the monthly report `live/LIVE_RESULTS.md` (`tools/live_report.py`: descriptive running results; the registered test is `live-final` at the end). Scores are kept in release `live-scores`.
9. Rebuilds the website and publishes it on GitHub Pages from the `gh-pages` branch (https://keyur140.github.io/early-act-kp26/).

**One-time setup (the author):**

| What | Where |
|---|---|
| Repository secret `OSF_TOKEN` (an OSF token with `osf.full_write`) | GitHub repository, Settings, Secrets and variables, Actions, "New repository secret" |
| Website: Pages source "Deploy from a branch", branch `gh-pages`, folder `/ (root)` | GitHub repository, Settings, Pages |

To check everything without making an issue: Actions tab, "live-monthly", "Run workflow" with "dry run" ticked (the default). It installs, checks the fingerprint, runs the tests (synthetic data only), prints the plan and checks the OSF settings. Nothing is downloaded, sealed or committed.

To test the data download on its own: Actions tab, "live-fetch-test", "Run workflow" (`.github/workflows/live-fetch-test.yml`). It runs the same download as the routine and prints the rainfall source and every checksum. Nothing is sealed, scored, published or committed.

If the OSF registration fails, the issue is still sealed and released on GitHub and the job fails at the end so you get an email; the next run (on the 20th) tries again, or run `python tools/osf_register_issue.py live/issues/YYYY-MM` by hand before the month ends. OSF emails you an approval link for each registration; it approves itself after 48 hours. If a whole run fails, use "Run workflow" with "dry run" unticked; a sealed issue is never re-made.

**Vintage rule in the routine.** The frozen `score` command scores every target month that already has a price. The routine therefore gives it only the prices of target months T with a snapshot fetch date on or after the first day of T + 3 months, so each forecast is first scored exactly as the rule says (`ISSUES.md` #16). Run by hand, use `python tools/live_cycle.py score` instead of `python -m earlyact score`.

## Scoring (vintage rule)

> **In easy words:** prices are uploaded late, sometimes weeks after the month ends. To be fair, each forecast is checked only after waiting two full months, and always with the first data download made after that wait.

A forecast for target month T is scored with the **first snapshot fetched at least 2 full months after the end of T** (so late uploads to WFP are included). Example: target March 2027 is scored with a snapshot fetched on or after 1 June 2027.

`python tools/live_cycle.py score` runs the frozen `python -m earlyact score` for every sealed issue, giving it only target months past their vintage date (see ISSUES.md #16). The score command re-checks every fingerprint of the issue first and refuses to score a changed issue. Scores are written to `live/scores/scores_2027-01.csv` with the fingerprint of the snapshot used. Horizons whose target is not yet past the vintage date are scored later by running the command again with a newer snapshot; the first valid scoring is kept.

### Calendar for the main test (3 months ahead)

An issue uses prices up to the month before it (prices are published with a one-month delay). "3 months ahead" is counted from that last price month.

| Issue | Uses prices up to | 3-month target | Score on or after |
|---|---|---|---|
| 2027-01 | Dec 2026 | Mar 2027 | 1 Jun 2027 |
| 2027-02 | Jan 2027 | Apr 2027 | 1 Jul 2027 |
| 2027-03 | Feb 2027 | May 2027 | 1 Aug 2027 |
| 2027-04 | Mar 2027 | Jun 2027 | 1 Sep 2027 |
| 2027-05 | Apr 2027 | Jul 2027 | 1 Oct 2027 |
| 2027-06 | May 2027 | Aug 2027 | 1 Nov 2027 |
| 2027-07 | Jun 2027 | Sep 2027 | 1 Dec 2027 |
| 2027-08 | Jul 2027 | Oct 2027 | 1 Jan 2028 |
| 2027-09 | Aug 2027 | Nov 2027 | 1 Feb 2028 |
| 2027-10 | Sep 2027 | Dec 2027 | 1 Mar 2028 |
| 2027-11 | Oct 2027 | Jan 2028 | 1 Apr 2028 |
| 2027-12 | Nov 2027 | Feb 2028 | 1 May 2028 |

If the first counted issue moves to a later month (see "When it starts"), every row moves by the same number of months.

## After the 12th issue

Run `python -m earlyact live-final` only after the **3-month** forecasts of the 12th issue are scored (target month plus the 2-month vintage wait; for a 2027-12 issue that is about May 2028). The command itself only checks that 12 issues have some scores (ISSUES.md #10), so this timing is your job. 6- and 12-month results are added as they become scorable (the last 12-month targets in early 2029). It runs the preregistered hypotheses (H1a to H4) as one family with Holm correction and writes `live/live_final_hypotheses.csv`, and the India focus check to `live/live_final_focus_IND.csv`.

## If something goes wrong

| Problem | What to do |
|---|---|
| A source is down all month | Skip the month, record it in `docs/deviations.md`, continue (up to 3 extra months; see the preregistration, section 3.5) |
| A bug is found after registration | Fix it in a new version; record the change, its reason and its expected effect in `docs/deviations.md`; report results with and without the fix where possible |
| An issue was published with a mistake | Never edit a published issue. Record the mistake in `docs/deviations.md` |
| The code fingerprint differs from the registered one | Stop and find out why before issuing. `python -m earlyact hash-code` must print the registered fingerprint |
