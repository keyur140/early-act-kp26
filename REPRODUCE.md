# Reproduce EARLY-ACT KP26

**EARLY-ACT KP26**, a KP26 Research Lab project. Author: KEYUR SHAILESHKUMAR PATEL, ORCID [0009-0008-5261-043X](https://orcid.org/0009-0008-5261-043X). Contact: kp26.research.lab@gmail.com
*Conducted independently; not an official Brunel University London project.*

This page lists everything needed to check or repeat the work without asking the author. Every value below is also in the repository or the OSF registrations.

## Fixed values

| Item | Value | Where it is recorded |
|---|---|---|
| Preregistration | [10.17605/OSF.IO/8EYXK](https://doi.org/10.17605/OSF.IO/8EYXK) | OSF |
| Stage A results deposit | [10.17605/OSF.IO/Q3MY5](https://doi.org/10.17605/OSF.IO/Q3MY5) | OSF |
| Registered code | release [v0.1.0](https://github.com/keyur140/early-act-kp26/releases/tag/v0.1.0), commit `bc377e3` | GitHub, OSF |
| Code zip SHA-256 | `ff85fa2dca1df3ece23ff45ae8ecf4452007dd7185e42d86ad25bae2c70d4ec9` | release asset, OSF `03_code_release` |
| Code fingerprint (`src/`, `config/`, `requirements.txt`, `AUTHORS.yaml`) | `ba004ee5ff8abcbb840b53c5f814775959ebeaffd14f19333da2ecccdf006059` | `python -m earlyact hash-code` |
| Stage A data snapshot | `data/raw/20261127T185811Z`, fingerprint `d299b091586bf6b94925b4a5fccaedb53af6097558d9f6a5e3ce69d27a038a63` | preregistration |
| Stage A run | `20261128T120014Z_confirmatory` | `results/stageA/`, OSF q3my5 |
| Master seed | `20261108` | `config/config.yaml` |
| Python | 3.11 or newer (built and tested on 3.13) | `requirements.txt` |
| Package versions | pinned in `requirements.txt` | |
| Language model | none in any forecast; registered runs used `--no-llm`. The optional plain-language explainer is `qwen2.5:7b` through Ollama, and `python -m earlyact llm-check` prints its digest | `README.md` |

## 1. Check the code is the registered code

```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
export PYTHONPATH=src                                    # Windows: set PYTHONPATH=src
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python -m earlyact hash-code                             # must print ba004ee5...006059
```

## 2. Check the pipeline on fake worlds

```bash
python -m pytest -q
python -m earlyact validate --processes 2                # planted truths, about 30 to 60 minutes
```

## 3. Check the Stage A results without re-running

Download the sealed run folder from the OSF deposit (https://osf.io/q3my5/, Files, `03_sealed_run`), then:

```bash
python -m earlyact verify-run <path to the sealed run folder>
sha256sum -c SHA256SUMS                                  # inside the downloaded deposit
```

## 4. Repeat a run

```bash
python -m earlyact fetch --region east_africa --last-year 2019   # small exploratory snapshot
python -m earlyact verify                                         # snapshot against its SHA256SUMS
python -m earlyact run --region east_africa
```

The Stage A command, as registered, was:

```bash
python -m earlyact run --stage confirmatory --snapshot data/raw/20261127T185811Z --no-llm
```

Public data sources change over time, so a fresh download will not match the registered snapshot fingerprint. Any difference must be reported against the fingerprints above.

## 5. Live issues (2027)

Each monthly issue is sealed with SHA-256, time-stamped, registered on OSF and kept as a GitHub release before its outcomes exist. `python -m earlyact score --month YYYY-MM` refuses to score an issue that has changed. See `docs/LIVE_PROTOCOL.md`.

## Licences

See [`NOTICE.md`](NOTICE.md). Cite with [`CITATION.cff`](CITATION.cff).
