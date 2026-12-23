# ALP-ttbar Toy MC v4.1b — Post-Registration

**Near/Far Material Categories in a Joint Dielectron Mass Fit in a Simplified LHCb VELO Geometry (Follow-up of the v4.0c Pilot) — Results**

- DOI: [10.5281/zenodo.25548836](https://doi.org/10.5281/zenodo.25548836)
- Pre-registration: [10.5281/zenodo.25436040](https://doi.org/10.5281/zenodo.25436040) (code: [ALP-ttbar-Toy-MC-v4.1b-Prereg](https://github.com/wspaik5/ALP-ttbar-Toy-MC-v4.1b-Prereg))
- Follows: v4.0c pilot [10.5281/zenodo.25236454](https://doi.org/10.5281/zenodo.25236454); v4.1 post-registration [10.5281/zenodo.25388157](https://doi.org/10.5281/zenodo.25388157)
- Date: 2026-12-23
- Author: Won Shik Paik (Independent Researcher, Auckland, New Zealand)

A toy Monte Carlo study of a displaced 17 MeV ALP → e⁺e⁻ in tt̄, not a detector simulation.

## Verdict: SUPPORTED

C1 (primary), C2, C3 and C4 confirmed; S2 and D1 confirmed; S1 refuted. All gates passed: the v4.0c pilot reproduced exactly (G0), 160 published v4.1 values reproduced with 0 mismatches (G0b), G1 passed. The registered run started 2026-12-21 12:06 UTC, after publication, and took 1973 s. Nothing was changed after publication.

## Notation

| Symbol | Meaning |
|---|---|
| near, far | reconstructed z within band half-width + 2σ_z of a band centre, or not |
| single, joint | one summed mass spectrum (7 bins); near and far fitted together (2 × 7 bins) |
| UL | the pilot's expected-limit indicator (lower is better); not an analysis limit |
| R_cat | UL_joint / UL_single for the same candidates; below 1 the categories help |
| floor | minimum expected background per bin (0.05 registered) |

## Results (seeds 700–799)

| Cell | cut t | B_raw | R_cat | bootstrap 95% |
|---|---|---|---|---|
| L0, x = 0 | 9 | 0.62 | 0.9637 | [0.8882, 0.9719] |
| L0, x = 100 | 8 | 1.32 | 0.8188 | [0.8234, 0.9186] |
| L1, x = 0 | 3 | 0.00 | 0.9407 | – |
| L1, x = 100 | 3 | 0.00 | 0.9479 | – |

- **C1, C2:** the gain replicates at about half the pilot's size (3.6% vs 7.3%; pilot ratio 0.9268).
- **C3:** all six shared background scenarios keep R_cat < 1 (0.906–0.965).
- **C4, S2:** at overlay x = 100 the gain is larger: 18.1% at the point value, about 8–18% over the bootstrap range (a seed-resampling range, not a sensitivity interval); the whole bootstrap interval lies below 1. Only two overlay settings were run.
- **S1 refuted:** with L1 no background survives the cut, so every bin is the floor; the L1 ratio reflects the floor rule, not material information.
- **D1:** releasing the full-tag cut makes the joint limit 2.12× worse.

## Main caveat

At x = 0 only 0.62 background events survive in 14 bins, and 10 of them are below the 0.05 floor. With a floor of 0.02 the gain vanishes (R_cat = 1.0099); with 0.10 it is 0.9372 (reported without prediction). The x = 0 result is a property of the floored model. At x = 100 only one bin is floored and the result depends much less on this choice. The bootstrap draws are not centred on the point value (below the point at x = 0, above it at x = 100, where the point lies just below its interval), so the interval is read as a stability check.

## Files

- **Registered outputs:** `v41b_prereg_results.json`, `v41b_prereg_templates.csv`, `v41b_prereg_prediction_scorecard.csv`, `v41b_registered_closure.json`, `registered_run.log`
- **This report:** `generate_v41b_postreg.py`, the post-registration PDF
- **Pre-registration package, byte-identical to its archive:** pre-registration PDF, `README_prereg.md`, `run_v41b_prereg.py`, logic tests and output, `v41b_prefreeze_closure.json`, closure and smoke logs, `v40c_pilot_results.json`, v4.1–v3.2 modules and reference data, `frozen/`

## Reproduce

Run in a separate, freshly unzipped copy: the registered run overwrites the `v41b_prereg_*` outputs.

```
python run_v41b_prereg.py           # registered run (G0, G0b, then seeds 800-849 and 700-799), ~33 min on 2 cores
python generate_v41b_postreg.py     # this report from the registered outputs
```

Requires Python 3, NumPy, SciPy, Matplotlib and ReportLab (run with Python 3.13.18, NumPy 2.5.3, SciPy 1.18.1). The PDF generators load DejaVu fonts from `/usr/share/fonts/truetype/dejavu/`. The results JSON records the run time, so its MD5 can differ on a rerun; compare values.

## Next

- **v4.2:** VELO-like σ_z scan, then the field-free region; R_cat reported at each σ_z at x = 0 and 100.
- **Background-model follow-up:** a conversion sample large enough to fill the selected templates (or the shape from the uncut sample), fixed in advance instead of a floor; may be folded into v4.2.
- **Later:** a resolution-aware longitudinal term; π⁰ Dalitz pairs as a second background class; a two-dimensional geometry. Full-chain simulation is outside the scope of this series.

## License

Code: MIT. Text and figures: CC BY 4.0.
