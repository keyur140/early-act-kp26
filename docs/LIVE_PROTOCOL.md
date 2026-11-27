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
| 1 | Download new data | `python -m earlyact fetch` | 1 to 2 hours, mostly waiting |
| 2 | Seal the forecasts | `python -m earlyact issue --month 2027-01` | up to a few hours (not yet timed for the whole world) |
| 3 | Time-stamp the seal | `ots stamp live/issues/2027-01/ISSUE_ROOT.txt` | 1 minute |
| 4 | Publish before the month ends | Upload the issue folder to OSF, "Live issues" | 5 minutes |
| 5 | Rebuild the website | `python -m earlyact site --issue 2027-01` | 1 minute |

The same steps in detail:

1. **New data:** `python -m earlyact fetch` (full global snapshot). Note the snapshot fingerprint it prints.
2. **Seal the forecasts:** `python -m earlyact issue --month 2027-01`
   - Uses the latest snapshot and the frozen code. Warns (and records a deviation) if the code fingerprint differs from `config/prereg_lock.yaml`.
   - Writes `live/issues/2027-01/`: `forecasts.csv` (primary and baseline models), `forecasts_all_models.csv`, `issue_manifest.json`, `SHA256SUMS`, `ISSUE_ROOT.txt` (SHA-256 of SHA256SUMS + Merkle root).
3. **Timestamp:** `pip install opentimestamps-client` once, then `ots stamp live/issues/2027-01/ISSUE_ROOT.txt` (the issue command does this automatically if `ots` is installed). Keep the `.ots` file.
4. **Publish before the month ends:** upload the whole issue folder to the OSF project's "Live issues" component. OSF records the upload time. Optionally also push it to the public GitHub repository.
5. **Website:** `python -m earlyact site --issue 2027-01` rebuilds `live/site/` from the sealed issue, with the live track record (hits, misses and false alarms) once issues are scored. Publish that folder (for example on GitHub Pages or as an OSF file).

> **Important:** a published issue is never overwritten. The issue command refuses to run if the folder for that month already exists.

## Scoring (vintage rule)

> **In easy words:** prices are uploaded late, sometimes weeks after the month ends. To be fair, each forecast is checked only after waiting two full months, and always with the first data download made after that wait.

A forecast for target month T is scored with the **first snapshot fetched at least 2 full months after the end of T** (so late uploads to WFP are included). Example: target March 2027 is scored with a snapshot fetched on or after 1 June 2027.

`python -m earlyact score --month 2027-01` re-checks every fingerprint of the issue first and refuses to score a changed issue. Scores are written to `live/scores/scores_2027-01.csv` with the fingerprint of the snapshot used. Horizons whose target is not yet past the vintage date are scored later by running the command again with a newer snapshot; the first valid scoring is kept.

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
