# How to register EARLY-ACT KP26 on OSF (step by step)

**Author:** KEYUR SHAILESHKUMAR PATEL · ORCID https://orcid.org/0009-0008-5261-043X
**Affiliations:** 1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; 2) Independent researcher
*Conducted independently; not an official Brunel University London project.*

---

> **In easy words**
> - You create a free OSF project, upload the plan and the code, press "Register", and copy the link back into one settings file.
> - From then on the plan cannot be changed, and everyone can see that it was fixed before the results.
> - Do it before **31 December 2026** so that the first live issue can be January 2027. If it is later, the live year simply starts the month after.

![Where registration sits in the study: it is the first step, before the hidden years are opened and before any live issue.](../docs/img/timeline.png)

## What is already done

| Item | Status |
|---|---|
| All design choices confirmed by the author (2026-11-08) and written into the plan and `config/` | done |
| Code frozen, with fingerprint `ba004ee5ff8abcbb840b53c5f814775959ebeaffd14f19333da2ecccdf006059` | done |
| Fake-world validation (11 of 11) and two practice runs, disclosed in sections 2.3 and 5.10 of the plan | done |
| World data download and its fingerprint (section 3.2 of the plan) | to do (step 2) |
| OSF project, upload and registration | to do (steps 6 to 9) |

> **Important:** do not edit anything in `src/` or `config/` from now on. Any change there changes the code fingerprint, and the registered plan would no longer match the code.

## The steps

1. **Choices: done.** All judgement calls were confirmed on 2026-11-08 and are written into the plan and `config/`.
2. **Freeze the data:** `python -m earlyact fetch` (global). Copy the printed snapshot fingerprint into section 3.2.
3. **Check the code:** `python -m earlyact hash-code` must print `ba004ee5ff8abcbb840b53c5f814775959ebeaffd14f19333da2ecccdf006059` (already in section 3.2). If it prints anything else, the code was changed: stop and find out why.
4. **Optional explainer digest:** `python -m earlyact llm-check` (not used in any test).
5. **Disclosures: done.** Sections 2.3 (exploratory runs) and 5.10 (fake-world validation) are filled in.
6. **Make the zip:** zip the whole project folder (without `data/raw` and `.venv`), then `sha256sum early-act-kp26.zip` (Windows: `certutil -hashfile early-act-kp26.zip SHA256`).
7. **Create the OSF project** at https://osf.io (free): title as in section 1.1; add components "Preregistration", "Code", "Exploratory runs", "Live issues".
8. **Upload:** the preregistration PDF (`prereg/preregistration_DRAFT.pdf`, rebuilt with `python tools/make_docs_pdfs.py` after your edits, renamed without DRAFT), the zip and its SHA-256, the exploratory run folder(s) and the fake-world validation folder.
9. **Register:** Registries → "OSF Preregistration" (or "Secondary data analysis") → paste the sections → no embargo (public) or an embargo of your choice → submit. Add your ORCID to your OSF profile so the registration links to it.
10. **Lock it in code:** put the OSF link, DOI, both fingerprints and the date into `config/prereg_lock.yaml`.
11. **Stage A:** `python -m earlyact run --stage confirmatory` once; upload its run folder to OSF.
12. **Stage B:** a practice issue in December 2026, then follow `docs/LIVE_PROTOCOL.md` from the first counted issue (2027-01, or the month after registration if that is later).

## Words used here

| Word | Meaning |
|---|---|
| OSF | Open Science Framework (https://osf.io), a free website for registering research plans and sharing files |
| Preregistration | Publishing the plan before seeing the results |
| Fingerprint (SHA-256) | A short code computed from a file or folder. Any change gives a different code |
| Embargo | A waiting time during which a registration stays private. "No embargo" means public at once |
| Stage A, Stage B | The test on the hidden past years, and the 12 live months |
