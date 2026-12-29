# Constraints on Millihertz Oscillations of Newton's Gravitational Constant and Scalar Monopole Strain from Eight Global Underground Observatories (2021–2024)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25672654.svg)](https://doi.org/10.5281/zenodo.25672654)
[![Verify EarthScope Spectra & Auxiliary Checks](https://github.com/ScubaRC/planetary-am-carrier-gravimetry/actions/workflows/verify.yml/badge.svg)](https://github.com/ScubaRC/planetary-am-carrier-gravimetry/actions/workflows/verify.yml)
[![ORCID: 0009-0003-3707-1216](https://img.shields.io/badge/ORCID-0009--0003--3707--1216-A6CE39.svg)](https://orcid.org/0009-0003-3707-1216)
[![License: MIT / CC-BY-4.0](https://img.shields.io/badge/License-MIT%20%2F%20CC--BY--4.0-blue.svg)](LICENSE)

**Author:** Timothy E. Herbin (*Scuba Research Collective — ScubaRC* · [ORCID 0009-0003-3707-1216](https://orcid.org/0009-0003-3707-1216) · `herbin.tim@gmail.com`)  
**Zenodo DOI (`v1.0.0`):** [`10.5281/zenodo.25672654`](https://doi.org/10.5281/zenodo.25672654) (Concept DOI: [`10.5281/zenodo.25672653`](https://doi.org/10.5281/zenodo.25672653))  
**Manuscript:** [`paper/Planetary_AM_Carrier_OscillatingG_Preprint.pdf`](paper/Planetary_AM_Carrier_OscillatingG_Preprint.pdf) ([`.tex` source](paper/Planetary_AM_Carrier_OscillatingG_Preprint.tex))

Global underground gravimetry and long-period vertical seismometry spectral analysis (`35` forty-five-day channel-epochs = `1,575` nominal channel-days across `9` vertical channels at `8` observatories; `31` distinct observatory-epochs = `1,395` nominal observatory-days; co-located `LDO` barometric pressure subtraction on `21/35` channel-epochs; `38,103` narrowband frequency bins across `0.20–10.00 mHz`) constraining Equivalence-Principle-preserving oscillations of Newton's gravitational constant $G(t)$ and acoustic monopole scalar dark-matter strain $h_0(f)$. Across the four tested annual windows, the analysis reports an **observed `E2023` `${}_0S_0$-band excess and no statistically significant steady AM carrier under the specified spherical-harmonic model and tested epoch windows**.

![Planetary EarthScope Millihertz G(t) Observational Sheet](figures/planetary_am_carrier_observational_sheet.png)

## Post-v1.0.0 Provenance & Errata Notice

> [!IMPORTANT]
> **Historical Archive vs. Current `main` Corrections:** The tagged `v1.0.0` release ([`2f6f1e3c`](https://github.com/ScubaRC/planetary-am-carrier-gravimetry/releases/tag/v1.0.0), archived at Zenodo DOI [`10.5281/zenodo.25672654`](https://doi.org/10.5281/zenodo.25672654)) and intermediate `main` commit `cf568ff0` are preserved unaltered at their historical bytes. Relative to those archived records, current `main` incorporates the following provenance and scope corrections:
> 1. **Named-earthquake attribution withdrawn:** Specific attribution of the `E2023` (`2023-06-01..2023-07-16` UTC) `${}_0S_0$-band excess ($\chi^2 = 130.51$ of $140.19$) to named seismic events (`July 2023 M_w 7.2 Alaska` in the `v1.0.0` release summary / `June 15 Tonga` in `cf568ff0`) is withdrawn because bundled channel-epoch spectral summaries do not retain sub-epoch FDSN event response timestamps. `E2023` is reported strictly as an observed `${}_0S_0$-band excess with no statistically significant steady AM carrier under the specified spherical-harmonic model and tested epoch windows.
> 2. **Channel-days vs. observatory-days:** Analyzed coverage comprises `35` forty-five-day channel-epochs = **`1,575` nominal channel-days** across `9` vertical channels at `8` observatories (`II.BFO` contributes co-located `00.LGZ` + `00.VHZ`), corresponding to `31` distinct observatory-epochs = **`1,395` nominal observatory-days** (correcting `"1,575 observatory-days / station-days"` in the `v1.0.0` release/DOI title), with co-located `LDO` barometric regression on `21/35` channel-epochs.
> 3. **Radial mode count & model-specific comparator scope:** All $|\delta G/G_0|$ and $|h_0|$ values are **PREM/spherical-harmonic model-specific limit estimates** compared against one historical single-`${}_0S_0` benchmark ($|h_0| = 4.5\times 10^{-17}$ in Arvanitaki et al. 2016, translated from Weiss & Block 1965 `${}_0S_0` gravimeter noise), not equivalent direct instrument sensitivity measurements across modes. **`5` total radial modes** (`₀S₀` fundamental plus `4` radial overtones `₁S₀–₄S₀`, not `"5 overtones"`) yield model-estimated $|h_0|$ limits below that single-`${}_0S_0` reference number, while the 5th overtone `${}_5S_0` quiet-epoch model estimate is $|h_0| \le 1.47\times 10^{-16}$ (with no 1965 `${}_5S_0` comparator).
> 4. **Injection/Fourier diagnostic scope & what remains untested:** Time-domain bandpass (`0.16–20 mHz`) sinusoid injection runs on the `35` cached post-deconvolution `acc_clean` traces, and the `5,000`-trial (`1,000 × 5` frequencies) Monte Carlo tests idealized single-bin Fourier-phasor sub-bin threshold-exceedance recovery (`95.9–97.9%`), not whole-pipeline confidence-interval coverage. Raw EarthScope FDSN miniSEED continuous waveforms and `StationXML` responses remain external unbundled archives (end-to-end raw-waveform deconvolution replay is not executed in CI). Auxiliary pinned `Lean 4.34.1` checks cover `8` theorems ([`lean/PlanetaryAMCarrierTheorems.lean`](lean/PlanetaryAMCarrierTheorems.lean), updated from `6` in `v1.0.0`) and a `4`-page manuscript ([`paper/Planetary_AM_Carrier_OscillatingG_Preprint.pdf`](paper/Planetary_AM_Carrier_OscillatingG_Preprint.pdf)).

---

## Dataset Scope, Bundled Artifacts & Unbundled Raw Upstream Archives

Continuous waveforms and `StationXML` complex pole-zero transfer functions were retrieved upstream from EarthScope FDSN across four annual 45-day nominal UTC windows (`0.1 Hz` uniform sampling, `N = 388,800` samples/trace):

- **`E2021`:** `2021-05-15T00:00:00` to `2021-06-29T00:00:00` UTC (`9/9` channels)
- **`E2022`:** `2022-05-15T00:00:00` to `2022-06-29T00:00:00` UTC (`9/9` channels)
- **`E2023`:** `2023-06-01T00:00:00` to `2023-07-16T00:00:00` UTC (`9/9` channels)
- **`E2024`:** `2024-05-20T00:00:00` to `2024-07-04T00:00:00` UTC (`8/9` channels; `IU.CCM.00.VHZ` excluded due to an incomplete archive window, documented in [`data/global_fetch_manifest.json`](data/global_fetch_manifest.json))

Total analyzed coverage is **`35` forty-five-day channel-epochs (`1,575` nominal channel-days across `9` vertical channels at `8` underground observatories, including co-located `II.BFO` `00.LGZ` spring gravimeter + `00.VHZ` Streckeisen STS-1V; `31` distinct observatory-epochs = `1,395` nominal observatory-days; co-located `LDO` barometric pressure subtraction applied on `21/35` channel-epochs)**.

**Bundled vs. Unbundled Provenance Scope:** Raw EarthScope FDSN miniSEED waveforms and `StationXML` files are external unbundled upstream archives. This repository bundles the per-trace fetch/cleaning metadata ([`data/global_fetch_manifest.json`](data/global_fetch_manifest.json)) and post-processed spectral summary artifacts ([`data/am_carrier_global_results.json`](data/am_carrier_global_results.json), [`data/am_carrier_spectra_curves.npz`](data/am_carrier_spectra_curves.npz)), verified via SHA-256 and claim-lock checks in [`src/verify_provenance_and_claims.py`](src/verify_provenance_and_claims.py); raw miniSEED end-to-end deconvolution replay is unbundled and not executed in CI.

---

## Summary of Key Empirical Results

1. **Barometrically Decontaminated 8-Observatory Network (`0.522 nm/s²/√Hz` at `${}_0S_0`):** Combines 8 deep-bedrock observatories balanced across 4 planetary quadrants (`II.BFO` dual `00.LGZ`+`00.VHZ` and `IU.KONO` in Europe; `IU.CCM` and `II.PFO` in North America; `II.SUR` and `II.WRAB` in Southern Africa/Northern Australia; `IU.NWAO` and `IU.SNZO` in Western Australia/New Zealand), with co-located `LDO` microbarometer regression on `21/35` channel-epochs (`55.1–82.6%` sub-millihertz variance reduction across the `19/21` standard `LDO` fits) achieving a `145.5×` lower vertical acceleration noise floor at `${}_0S_0` than Weiss & Block (1965).
2. **Blind Physical Monopole Calibration (`0.81456 mHz`):** Across `38,103` narrowband channels ($\Delta f = 0.2572\,\mu\mathrm{Hz}$), only Earth's fundamental radial breathing mode `${}_0S_0` (`0.81456–0.81481 mHz`) exceeds the global `95%` look-elsewhere threshold ($\chi^2_8 = 140.19$ in $M_{00}$ vs. $\le 17.55$ in parity-flipped null channels $M_{\mathrm{NS}}, M_{\mathrm{EW}}, M_{\mathrm{Sad}}$), showing an **observed `E2023` `${}_0S_0$-band excess and no statistically significant steady AM carrier under the specified spherical-harmonic model and tested epoch windows** (`93.1%` single-epoch power concentration, $\chi^2 = 130.51$ in the `E2023` `2023-06-01..2023-07-16` nominal UTC window without named-earthquake event attribution; $\chi^2_6 = 9.68$ across the three quiet epochs `E2021`, `E2022`, `E2024`).
3. **Cached-Trace Bandpass Injection & Idealized Sub-Bin Fourier Recovery Diagnostic (`src/break_test_and_finalize_am_carrier.py`):** Bandpass-filtered (`0.16–20 mHz`) synthetic half-bin $G(t)$ sinusoids injected onto the `35` cached cleaned `acc_clean` traces under fixed `smooth_mask` and baseline hollowed-ring variances at `1.00 mHz` shift $\chi^2_{00}$ from `8.46 -> 24.17` while leaving $M_{\mathrm{NS}}$ unchanged (`0.84 -> 0.83`), and a separate idealized single-bin Fourier-phasor sub-bin scalloping + random-phase threshold-exceedance diagnostic (`n_mc = 1,000` trials at each of `5` test frequencies = `5,000` total trials adding analytic Hann-scalloped phasors directly to cached complex Fourier bins under fixed ring variances; this tests idealized single-bin Fourier bound-exceedance recovery rather than whole-pipeline end-to-end confidence-interval coverage over time-domain windowing, glitch masking, and barometric regression, and is not raw pre-deconvolution miniSEED injection) yields `95.9–97.9%` threshold-exceedance recovery with `0.00%` null-channel false vetoes.
4. **Direct `95% CL` Bounds on Universal EP-Preserving `G(t)` & Dimensionless Monopole Strain `|h₀|`:**
   - **Broadband universal $|\delta G(f)/G_0|$:** $\le 3.29 \times 10^{-13}$ (`0.20–0.50 mHz`), $\le 1.50 \times 10^{-13}$ (`0.50–1.00 mHz`), and $\le 4.93 \times 10^{-14}$ (`2.50–5.00 mHz`).
   - **PREM self-gravitating radial resonances (`₀S₀–₅S₀`):** $|\delta G/G_0| \le 2.75 \times 10^{-17}$ (`7.94 × 10⁻¹⁷` including `E2023`) at `${}_0S_0` (`6,486×` gain), $\le 3.91 \times 10^{-16}$ at `${}_1S_0`, and $\le 1.33 \times 10^{-15}$ at `${}_2S_0`.
   - **Dimensionless monopole acoustic scalar strain $|h_0|$:** Tightens Arvanitaki, Dimopoulos & Van Tilburg's (*Phys. Rev. Lett.* **116**, 031102, 2016) single-`${}_0S_0` terrestrial benchmark ($|h_0| = 4.5 \times 10^{-17}$, translated from Weiss & Block's 1965 `${}_0S_0` acceleration noise floor) by **`20.2×`** to $|h_0| \le 2.23 \times 10^{-18}$ ($6.44 \times 10^{-18}$ all-4-years), and yields model-specific sub-$1.1 \times 10^{-17}$ dimensionless $|h_0|$ limit estimates across `5` total radial modes (`₀S₀` fundamental plus `4` radial overtones `₁S₀–₄S₀`), while the `5`th overtone `${}_5S_0` yields $|h_0| \le 1.47 \times 10^{-16}$ quiet-3 ($1.40 \times 10^{-16}$ all-4, with no 1965 `${}_5S_0` strain benchmark).

---

## Reproduction (Bundled Summary Verification & Auxiliary Lean 4.34.1 Gate)

```bash
# 1. Pre-run provenance hash, pinned claim-inventory, semantic-unit, and scope check:
uv run python src/verify_provenance_and_claims.py --phase pre --manifest data/provenance_manifest.json --claims data/manuscript_claims.json

# 2. Verify 38,103 narrowband channels, epoch/barometer counts & 0S0 invariants from bundled artifacts:
uv run src/verify_published_am_carrier_invariants.py

# 3. Re-render 4-panel observational summary figure and reconcile post-run input & PNG invariants:
uv run src/render_am_carrier_sheet.py
uv run python src/verify_provenance_and_claims.py --phase post --manifest data/provenance_manifest.json --claims data/manuscript_claims.json

# 4. Run pinned Lean 4.34.1 proof check, fresh kernel replay, and environment axiom auditor:
lean -DwarningAsError=true -o lean/PlanetaryAMCarrierTheorems.olean lean/PlanetaryAMCarrierTheorems.lean
LEAN_PATH=lean "$(elan which leanchecker)" --fresh PlanetaryAMCarrierTheorems
LEAN_PATH=lean lean --run lean/VerifyModuleAxioms.lean
```

---

## Data Acknowledgments & Citation

Waveform and `StationXML` metadata were accessed via the EarthScope Consortium FDSN Web Services (`https://service.earthscope.org`) from Global Seismographic Network (`II`, Scripps/IDA; `IU`, Albuquerque Seismological Laboratory/USGS) observatories (`BFO`, `KONO`, `CCM`, `PFO`, `SUR`, `WRAB`, `NWAO`, `SNZO`).

```bibtex
@software{herbin_2026_25672654,
  author       = {Herbin, Timothy E.},
  title        = {{Constraints on Millihertz Oscillations of Newton's Gravitational Constant and Scalar Monopole Strain from Eight Global Underground Observatories (2021--2024)}},
  month        = dec,
  year         = 2026,
  publisher    = {Zenodo},
  version      = {1.0.0},
  doi          = {10.5281/zenodo.25672654},
  url          = {https://doi.org/10.5281/zenodo.25672654}
}
```
