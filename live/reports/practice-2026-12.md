# EARLY-ACT KP26 issue 2026-12: what the sealed forecasts say

**Author:** KEYUR SHAILESHKUMAR PATEL · ORCID https://orcid.org/0009-0008-5261-043X · KP26 Research Lab, London, UK
**Issue:** 2026-12, PRACTICE issue (never counted) · data up to 2026-11 · sealed 2026-12-10 20:13 UTC
**Preregistration:** https://doi.org/10.17605/OSF.IO/8EYXK · **This issue on OSF:** https://osf.io/avkrm/

*Made by `tools/issue_report.py` from the sealed files. Every number below comes from `forecasts.csv` of this issue; nothing is typed by hand.*

> **In easy words:** once a month EARLY-ACT seals forecasts of food prices in thousands of markets before the real prices exist, so nobody can change them later. This report says what the sealed forecasts predict. It is **not** a result yet: each forecast is checked against the real price only once that price is final (two full months after the target month).

> **Practice note:** this is the rehearsal issue. It is never counted in the registered test. It shows that the routine works from start to end.

## Highlights

- **6,653** market series sealed: **1,487** markets, **51** countries, **107** foods, each forecast 1, 2, 3, 6, 12 months ahead (133,060 forecast rows over 4 models).
- 1 month ahead (Dec 2026): **0** red warnings (0.00% of series); average spike chance 7.4%.
- 2 months ahead (Jan 2027): **6** red warnings (0.09% of series); average spike chance 10.5%.
- 3 months ahead (Feb 2027): **8** red warnings (0.12% of series); average spike chance 11.9%.
- 6 months ahead (May 2027): **49** red warnings (0.74% of series); average spike chance 16.7%.
- 12 months ahead (Nov 2027): **135** red warnings (2.03% of series); average spike chance 20.1%.
- India: 20 series; 0 red warnings at 3 months, 16 over all horizons.

## Seal

| Item | Value |
|---|---|
| SHA-256 of SHA256SUMS | `9aea2bad8c514c4d5b664fcb99c4a5716aed23c45eda4e456fafed9a62ed76f9` |
| Merkle root | `8524f84bd6fa7e81ebd9bd3567cbdcad6de3f0ef157ea776d1a156cfd150bd9f` |
| Code fingerprint | `ba004ee5ff8abcbb840b53c5f814775959ebeaffd14f19333da2ecccdf006059` |
| Data snapshot fingerprint | `c90d4a8de0d4137f36e4b8929192072095f566caa3031671cb8c2abf61a3d425` |
| GitHub release | [practice-2026-12](https://github.com/keyur140/early-act-kp26/releases/tag/practice-2026-12) |
| OSF registration | https://osf.io/avkrm/ |

Check it yourself: download the release zip, unzip it, and run `sha256sum -c SHA256SUMS` inside the folder (see `REPRODUCE.md`).

## Forecasts by horizon (main model M7)

| Months ahead | Target month | Series | Red (spike chance ≥ 50%) | Amber (20% to 50%) | Green (< 20%) | Average spike chance | Typical price change (median) | Typical 80% range | Scored from |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Dec 2026 | 6,653 | 0 | 43 | 6,610 | 7.4% | +0.0% | -5.3% to +6.7% | Mar 2027 |
| 2 | Jan 2027 | 6,653 | 6 | 340 | 6,307 | 10.5% | +0.1% | -9.5% to +12.7% | Apr 2027 |
| 3 | Feb 2027 | 6,653 | 8 | 652 | 5,993 | 11.9% | +0.3% | -11.4% to +16.6% | May 2027 |
| 6 | May 2027 | 6,653 | 49 | 1,851 | 4,753 | 16.7% | +1.5% | -14.1% to +28.9% | Aug 2027 |
| 12 | Nov 2027 | 6,653 | 135 | 2,554 | 3,964 | 20.1% | +4.0% | -19.3% to +48.0% | Feb 2028 |

Price changes are against the last known price of each series. "Typical" is the median over all series. A red warning is the registered trigger (spike chance at least 50%); a spike is a rise of at least one usual spread above normal. "Scored from" is the first monthly routine (the 10th) that may score that horizon under the vintage rule.

## Where the red warnings are

| Country | 2 mo | 3 mo | 6 mo | 12 mo | All horizons |
|---|---|---|---|---|---|
| BEN | 1 | 1 | 22 | 62 | 86 |
| CMR | 1 | 2 | 3 | 15 | 21 |
| IND | 0 | 0 | 5 | 11 | 16 |
| MWI | 2 | 2 | 5 | 1 | 10 |
| SEN | 0 | 0 | 0 | 10 | 10 |
| BFA | 0 | 1 | 3 | 3 | 7 |
| IRQ | 0 | 0 | 1 | 5 | 6 |
| GNB | 0 | 1 | 3 | 1 | 5 |
| SDN | 2 | 0 | 2 | 0 | 4 |
| COD | 0 | 0 | 0 | 4 | 4 |
| TLS | 0 | 1 | 1 | 1 | 3 |
| KEN | 0 | 0 | 2 | 1 | 3 |
| MLI | 0 | 0 | 1 | 2 | 3 |
| UGA | 0 | 0 | 1 | 2 | 3 |
| NER | 0 | 0 | 0 | 3 | 3 |

Top 15 countries by number of red warnings. The full list (198 warnings) is in [`practice-2026-12_warnings.csv`](practice-2026-12_warnings.csv).

Foods with the most red warnings (all horizons): Maize (yellow) (41); Rice (local) (18); Wheat (10); Cassava (9); Cassava meal (gari, fine) (9); Rice (8); Cassava (fresh) (8); Sweet potatoes (7); Sorghum (imported) (6); Sorghum (6).

### Every red warning at 3 months (the main test horizon)

| Country | Market id | Food | Spike chance | Median change | 80% range |
|---|---|---|---|---|---|
| MWI | 806 | Cassava | 82% | +169.0% | +51.2% to +410.9% |
| MWI | 771 | Cassava | 64% | +30.1% | +2.5% to +89.9% |
| BEN | 2765 | Cassava meal (gari, fine) | 56% | +18.1% | -2.3% to +91.3% |
| CMR | 2311 | Potatoes | 55% | +176.0% | +31.3% to +417.3% |
| CMR | 7605 | Cassava (fresh) | 53% | +20.4% | -3.8% to +79.0% |
| TLS | 9093 | Rice (white, imported) | 53% | +2.7% | -1.6% to +14.0% |
| GNB | 4578 | Maize | 51% | +39.8% | +1.4% to +133.2% |
| BFA | 1043 | Rice (local) | 50% | +20.9% | -3.6% to +74.7% |

## India

20 Indian market series are in this issue. At 3 months the average spike chance is 27.3% and there are 0 red warnings. Over all horizons there are 16: Rice (market 9642, 6 months, 60%); Wheat (market 9641, 6 months, 57%); Rice (market 9640, 6 months, 52%); Wheat flour (market 9641, 6 months, 52%); Wheat (market 9639, 6 months, 50%); Rice (market 9642, 12 months, 84%); Wheat (market 9639, 12 months, 77%); Wheat (market 9641, 12 months, 72%); Wheat flour (market 9641, 12 months, 71%); Rice (market 9639, 12 months, 71%); Rice (market 9638, 12 months, 67%); Rice (market 9640, 12 months, 65%); Wheat (market 9640, 12 months, 64%); Wheat flour (market 9639, 12 months, 58%); Wheat (market 9642, 12 months, 56%); Wheat (market 9638, 12 months, 51%).

## Honest notes

> **Honest note:** red warnings were weak in the hidden-years test (Stage A): they came before only a small share of real spikes, and the registered results say so. Read a red warning as "watch this market", not as a promise. Missing a spike is likely; false alarms happen too.

- For 4,782 series the sealed file already carries a value in the outcome column (`y`, 1 month ahead only), because some December 2026 prices were already published when the data were fetched. The models never use it: they are trained only on outcomes known at the data month, and scoring uses a later snapshot under the vintage rule (`ISSUES.md` #26). This report does not use it either.
- Nothing here is a hit, a miss or a skill number. Those appear in [`live/LIVE_RESULTS.md`](https://github.com/keyur140/early-act-kp26/blob/main/live/LIVE_RESULTS.md) as each horizon becomes scorable.
- Data: WFP market prices (Humanitarian Data Exchange) and the open sources listed in `docs/DATA_CARD.md`.
- Rainfall source of this issue: **NASA POWER (backup, about 50 km)**. This was worked out afterwards, not recorded at the time (ISSUES.md #27): the routine did not keep this snapshot's file list. The snapshot held 30 files, the number a snapshot has when CHIRPS failed and the backup was used (a complete CHIRPS download leaves 29), and the next download three hours later, whose file list was kept, used the backup. The registered rule is CHIRPS, or NASA POWER for all places if any CHIRPS month cannot be read (never mixed).
