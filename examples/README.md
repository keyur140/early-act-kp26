# Examples (exploratory runs, development years only)

**Author:** KEYUR SHAILESHKUMAR PATEL · ORCID 0009-0008-5261-043X · *Conducted independently; not an official Brunel University London project.*

Open these to see what the system produces. They use only data up to December 2019 (2020 onward stays hidden
until the registered test), so they are **practice results, not findings**.

| Folder | What it is | Run id (full run folder in `runs/`) |
|---|---|---|
| `east_africa/report.pdf` | Easy-language report: 10 countries, 323 markets | `20261108T173750Z_exploratory_east_africa` |
| `east_africa/website/index.html` | The website (Easy and Expert views, 5 km rainfall map) | same |
| `india/report.pdf` | Easy-language report: India, 57 city markets | `20261108T173750Z_exploratory_india` |
| `india/website/index.html` | The website for India | same |
| `../docs/EXPLORATORY_RESULTS.md` | All headline numbers of both runs and the fake-world validation | |

The full run folders (with every forecast, `manifest.json`, `SHA256SUMS` and `RUN_FINGERPRINT.txt`) are in
`early-act-kp26-v0.1.0_runs_full.zip`; check any of them with `python -m earlyact verify-run runs/<run id>`.
`runs/index.csv` lists every run ever made, including early test runs that were later deleted
(a superseded synthetic run, a fast smoke test, and the two runs that clashed in one folder, ISSUES.md #12).
