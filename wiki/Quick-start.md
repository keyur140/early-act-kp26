## Quick start

You need Python 3.11 or newer (tested on 3.13). No API key is needed for the study.

```bash
# macOS / Linux
./run_all.sh            # installs, runs the tests and the fake-world validation, downloads data, runs the exploratory stage

# Windows
run_all.bat
```

Or step by step:

```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
export PYTHONPATH=src                                    # Windows: set PYTHONPATH=src
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1        # one maths thread per run: much faster for parallel runs, identical reruns
python -m pytest -q                                      # 34 tests, including the leak trap
python -m earlyact validate --processes 2                # fake worlds with planted truths (about 30 to 60 minutes)
python -m earlyact fetch --region east_africa --last-year 2019   # small download (about 250 MB, 10 minutes)
python -m earlyact run --region east_africa              # exploratory run, development years only
```

Open `runs/<run>/reports/report.pdf` (easy-language report) and `runs/<run>/site/index.html` (website).

**Optional, free local AI explainer:** install [Ollama](https://ollama.com), then `ollama pull qwen2.5:7b` and `python -m earlyact llm-check`. Without it, explanations use a code template (the forecasts are identical either way).

**Global runs:** `python -m earlyact fetch` (all countries; about 1.2 GB and 1 to 2 hours, mostly reading rainfall at every market) then `python -m earlyact run`. A full global run takes several hours on a laptop; `--fast` gives a quick check (not results).

## Commands

| Command | What it does |
| --- | --- |
| `python -m earlyact fetch [--region R] [--countries A,B] [--last-year Y]` | Download all sources into `data/raw/<UTC time>/` and freeze them with SHA-256 |
| `python -m earlyact verify` | Check the latest snapshot against its `SHA256SUMS` |
| `python -m earlyact hash-code` | Print the code and configuration fingerprint for the preregistration |
| `python -m earlyact run` | Exploratory run (2020 onward stays hidden) |
| `python -m earlyact run --stage confirmatory` | Stage A, allowed only after OSF registration |
| `python -m earlyact run --synthetic W1_planted --fast` | Pipeline test on SYNTHETIC data (never results) |
| `python -m earlyact validate` | All four fake worlds against the pre-stated expectations |
| `python -m earlyact issue --month 2027-01` | Live: seal the forecasts for one month (Stage B) |
| `python -m earlyact issue --month 2026-12 --practice` | Practice issue: rehearse the routine; stored apart and never counted |
| `python -m earlyact run --region india` | Small run for India only (the author's focus country) |
| `python -m earlyact score --month 2027-01` | Live: score a sealed issue once real prices exist (refuses if the issue changed) |
| `python -m earlyact live-final` | Live: the confirmatory test after all 12 issues are scored |
| `python -m earlyact verify-run [runs/<run>]` | Re-verify a finished run (3 layers + SHA-256 of every file) |
| `python -m earlyact llm-check` | Check the local explainer model and print its digest |

## The research workflow (keep this order)

1. `python -m earlyact validate`: fake worlds must meet their pre-stated expectations.
2. `python -m earlyact fetch` and `python -m earlyact run`: exploratory, development years only.
3. Judgement calls: confirmed by the author on 2026-11-08 (marked [CONFIRMED] in `config/`). Results of steps 1 and 2 so far: `docs/EXPLORATORY_RESULTS.md` and `examples/`.
4. `python -m earlyact hash-code` must print `ba004ee5ff8abcbb840b53c5f814775959ebeaffd14f19333da2ecccdf006059` (the registered code). Fetch the global snapshot, fill its fingerprint into the preregistration, submit on OSF (`prereg/OSF_SUBMISSION_GUIDE.md`).
5. Put the OSF link and fingerprints into `config/prereg_lock.yaml`.
6. Stage A: `python -m earlyact run --stage confirmatory` once.
7. Stage B: a practice issue in December 2026, then 12 monthly issues from 2027-01 following `docs/LIVE_PROTOCOL.md`; score each; then `live-final`. The GitHub workflow `.github/workflows/live-monthly.yml` does the monthly steps automatically on the 10th of each month (setup in `docs/LIVE_PROTOCOL.md`, "Automated routine on GitHub"). Running live results: [`live/LIVE_RESULTS.md`](https://github.com/keyur140/early-act-kp26/blob/main/live/LIVE_RESULTS.md); website: https://keyur140.github.io/early-act-kp26/
8. Record any change after registration in `docs/deviations.md`.

## What every run saves

`runs/<UTC time>_<stage>/` contains `manifest.json` (authors, seed, code, configuration and data fingerprints, package versions, steps, audit counts), `logs/run.log`, `logs/audit.jsonl` (every fallback, capped value, rejected AI sentence and guard result), `logs/llm_calls.jsonl`, all tables (`tables/`), figures, `reports/report.pdf`, `reports/number_provenance.json`, the outlook forecasts, the website (`site/`), `verification.json`, `SHA256SUMS`, and `RUN_FINGERPRINT.txt` (SHA-256 of `SHA256SUMS` and a Merkle root of all files). `runs/index.csv` lists every run.


---
*This page is copied from [README.md](https://github.com/keyur140/early-act-kp26/blob/main/README.md) in the repository; the repository copy is the reference.*
