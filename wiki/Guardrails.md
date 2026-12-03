## Guardrails (enforced in code, each checked by a test)

| Guardrail | How it works |
| --- | --- |
| Locked period | The loader removes every month from 2020-01 before anything else runs; an assertion stops the run if one slips through |
| No future data | Values after three random cut-off months are changed (×50 + 7); if any feature before the cut-off moves, the run stops. A test plants a leaky feature and checks it is caught |
| Past-only normals | Rainfall "normal", seasonal patterns and each market's usual change use earlier data only (MEWS issue 12) |
| Model ladder | Each model must beat the simpler ones on the same forecasts: no change, seasonal, usual change, linear, boosted trees, neural net, ensemble, ensemble + conformal |
| Honest ranges | Conformal calibration re-sizes ranges from the model's own past-only mistakes |
| AI fenced in | The AI only re-words computed facts; invented numbers are rejected; a code template is the fallback |
| Safety cap | No forecast may exceed a 5× rise or fall; every use is logged (MEWS issue 3) |
| Deterministic | Fixed seeds, deterministic LightGBM, NumPy neural net, pinned packages, Dockerfile; a seeded block is re-run and must match exactly |
| Triple verification | Number provenance, independent recomputation (scikit-learn, statsmodels, pinball-form WIS), re-execution |
| Sealed live issues | SHA-256 + Merkle root + OSF upload + OpenTimestamps; scoring refuses a changed issue |


---
*This page is copied from [README.md](https://github.com/keyur140/early-act-kp26/blob/main/README.md) in the repository; the repository copy is the reference.*
