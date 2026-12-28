# Constraints on Millihertz Oscillations of Newton's Gravitational Constant and Scalar Monopole Strain from Eight Global Underground Observatories (2021–2024)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25672654.svg)](https://doi.org/10.5281/zenodo.25672654)
[![Verify EarthScope Spectra & Auxiliary Checks](https://github.com/ScubaRC/planetary-am-carrier-gravimetry/actions/workflows/verify.yml/badge.svg)](https://github.com/ScubaRC/planetary-am-carrier-gravimetry/actions/workflows/verify.yml)
[![ORCID: 0009-0003-3707-1216](https://img.shields.io/badge/ORCID-0009--0003--3707--1216-A6CE39.svg)](https://orcid.org/0009-0003-3707-1216)
[![License: MIT / CC-BY-4.0](https://img.shields.io/badge/License-MIT%20%2F%20CC--BY--4.0-blue.svg)](LICENSE)

**Author:** Timothy E. Herbin (*Scuba Research Collective — ScubaRC* · [ORCID 0009-0003-3707-1216](https://orcid.org/0009-0003-3707-1216) · `herbin.tim@gmail.com`)  
**Zenodo DOI (`v1.0.0`):** [`10.5281/zenodo.25672654`](https://doi.org/10.5281/zenodo.25672654) (Concept DOI: [`10.5281/zenodo.25672653`](https://doi.org/10.5281/zenodo.25672653))  
**Manuscript:** [`paper/Planetary_AM_Carrier_OscillatingG_Preprint.pdf`](paper/Planetary_AM_Carrier_OscillatingG_Preprint.pdf) ([`.tex` source](paper/Planetary_AM_Carrier_OscillatingG_Preprint.tex))

Reproducible global underground gravimetry and long-period vertical seismometry analysis (`35` forty-five-day channel-epochs = `1,575` channel-days across `8` observatories / `9` vertical channels, `38,103` narrowband frequency bins across `0.20–10.00 mHz`) constraining Equivalence-Principle-preserving oscillations of Newton's gravitational constant $G(t)$ and acoustic monopole scalar dark-matter strain $h_0(f)$.

![Planetary EarthScope Millihertz G(t) Observational Sheet](figures/planetary_am_carrier_observational_sheet.png)

---

## Dataset Scope & UTC Windows

Continuous waveforms and `StationXML` complex pole-zero transfer functions were retrieved from EarthScope FDSN across four annual 45-day UTC windows (`0.1 Hz` uniform sampling, `N = 388,800` samples/trace):

- **`E2021`:** `2021-05-15T00:00:00` to `2021-06-29T00:00:00` UTC (`9/9` channels)
- **`E2022`:** `2022-05-15T00:00:00` to `2022-06-29T00:00:00` UTC (`9/9` channels)
- **`E2023`:** `2023-06-01T00:00:00` to `2023-07-16T00:00:00` UTC (`9/9` channels)
- **`E2024`:** `2024-05-20T00:00:00` to `2024-07-04T00:00:00` UTC (`8/9` channels; `IU.CCM.00.VHZ` excluded due to an incomplete archive window, documented in [`data/global_fetch_manifest.json`](data/global_fetch_manifest.json))

Total analyzed coverage is **`35` 45-day channel-epochs (`1,575` channel-days across `8` underground observatories / `9` vertical sensors, including co-located `II.BFO` `00.LGZ` spring gravimeter + `00.VHZ` Streckeisen STS-1V, corresponding to up to `1,440` distinct observatory-days)**.

---

## Summary of Key Empirical Results

1. **Barometrically Decontaminated 8-Observatory Network (`0.522 nm/s²/√Hz` at `${}_0S_0`):** Combines 8 deep-bedrock observatories balanced across 4 planetary quadrants (`II.BFO` dual `00.LGZ`+`00.VHZ` and `IU.KONO` in Europe; `IU.CCM` and `II.PFO` in North America; `II.SUR` and `II.WRAB` in Southern Africa/Northern Australia; `IU.NWAO` and `IU.SNZO` in Western Australia/New Zealand), with co-located `LDO` microbarometer regression removing `55–83%` of sub-millihertz atmospheric Newtonian variance and achieving a `145.5×` lower vertical acceleration noise floor at `${}_0S_0` than Weiss & Block (1965).
2. **Blind Physical Monopole Calibration (`0.81456 mHz`):** Across `38,103` narrowband channels ($\Delta f = 0.2572\,\mu\mathrm{Hz}$), only Earth's fundamental radial breathing mode `${}_0S_0` (`0.81456–0.81481 mHz`) exceeds the global `95%` look-elsewhere threshold ($\chi^2_8 = 140.19$ in $M_{00}$ vs. $\le 17.55$ in parity-flipped null channels $M_{\mathrm{NS}}, M_{\mathrm{EW}}, M_{\mathrm{Sad}}$), isolating the high-$Q$ radial normal-mode excitation in `E2023` following the **June 15, 2023 $M_w\,7.2$ Tonga** intermediate-depth earthquake (`18:06 UTC`, `93.1%` single-epoch concentration) while confirming no steady cosmic carrier ($\chi^2_6 = 9.68$ across the three quiet years `E2021`, `E2022`, `E2024`).
3. **Direct `95% CL` Bounds on Universal EP-Preserving `G(t)` & Monopole Strain `|h₀|`:**
   - **Broadband universal $|\delta G(f)/G_0|$:** $\le 3.29 \times 10^{-13}$ (`0.20–0.50 mHz`), $\le 1.50 \times 10^{-13}$ (`0.50–1.00 mHz`), and $\le 4.93 \times 10^{-14}$ (`2.50–5.00 mHz`).
   - **PREM self-gravitating radial resonances (`₀S₀–₅S₀`):** $|\delta G/G_0| \le 2.75 \times 10^{-17}$ (`7.94 × 10⁻¹⁷` including `E2023`) at `${}_0S_0` (`6,486×` gain), $\le 3.91 \times 10^{-16}$ at `${}_1S_0`, and $\le 1.33 \times 10^{-15}$ at `${}_2S_0`.
   - **Monopole acoustic scalar strain $|h_0|$:** Tightens Arvanitaki, Dimopoulos & Van Tilburg's (*Phys. Rev. Lett.* **116**, 031102, 2016) terrestrial `${}_0S_0` benchmark ($4.5 \times 10^{-17}$) by **`20.2×`** to $|h_0| \le 2.23 \times 10^{-18}$ ($6.44 \times 10^{-18}$ all-4-years).

---

## Reproduction

```bash
# 1. Deterministically verify all 38,103 narrowband channels & 0S0 bounds offline (<2s):
uv run src/verify_published_am_carrier_invariants.py

# 2. Re-render 4-panel observational summary figure from bundled spectra:
uv run src/render_am_carrier_sheet.py

# 3. Run auxiliary discrete Hadamard parity & integer-bound check script (Lean 4.34.1):
lean -DwarningAsError=true lean/PlanetaryAMCarrierTheorems.lean

# (Optional) Re-fetch raw 35 channel-epoch waveforms live from EarthScope FDSN:
# uv run src/fetch_and_clean_global_gravimetry.py && uv run src/break_test_and_finalize_am_carrier.py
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
