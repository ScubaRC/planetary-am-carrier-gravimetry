# Global 8-Observatory EarthScope Search for a Millihertz Oscillating Gravitational Coupling `G(t)` and Monopole Planetary Strain (`1,575` Station-Days, `2021–2024`)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25672654.svg)](https://doi.org/10.5281/zenodo.25672654)
[![Verify EarthScope Spectra & Lean 4 Proofs](https://github.com/ScubaRC/planetary-am-carrier-gravimetry/actions/workflows/verify.yml/badge.svg)](https://github.com/ScubaRC/planetary-am-carrier-gravimetry/actions/workflows/verify.yml)
[![ORCID: 0009-0003-3707-1216](https://img.shields.io/badge/ORCID-0009--0003--3707--1216-A6CE39.svg)](https://orcid.org/0009-0003-3707-1216)
[![Lean 4.34.1: 6 Theorems (0 sorryAx)](https://img.shields.io/badge/Lean%204.34.1-6%20Theorems%20(0%20sorryAx)-success.svg)](lean/PlanetaryAMCarrierTheorems.lean)
[![License: MIT / CC-BY-4.0](https://img.shields.io/badge/License-MIT%20%2F%20CC--BY--4.0-blue.svg)](LICENSE)

**Author:** Timothy E. Herbin (*Scuba Research Collective — ScubaRC* · [ORCID 0009-0003-3707-1216](https://orcid.org/0009-0003-3707-1216) · `herbin.tim@gmail.com`)  
**Zenodo DOI (`v1.0.0`):** [`10.5281/zenodo.25672654`](https://doi.org/10.5281/zenodo.25672654) (Concept DOI: [`10.5281/zenodo.25672653`](https://doi.org/10.5281/zenodo.25672653))  
**Preprint Manuscript:** [`paper/Planetary_AM_Carrier_OscillatingG_Preprint.pdf`](paper/Planetary_AM_Carrier_OscillatingG_Preprint.pdf)

Reproducible global underground gravimetry/seismometry pipeline (`35` 45-day channel-epochs, `38,103` narrowband channels across `0.20–10.00 mHz`) and **6 kernel-checked Lean 4.34.1 theorems (`0 sorryAx`)** bounding universal millihertz oscillations of Newton's gravitational constant $G(t)$ and acoustic monopole scalar dark-matter strain $h_0(f)$ (**Gate 3** of the **ScubaRC 4-Gate Gravity Program**).

![Planetary EarthScope Millihertz G(t) Observational Sheet](figures/planetary_am_carrier_observational_sheet.png)

---

## ScubaRC 4-Gate Gravitational Elimination Program

| Program Component | Physical Scale | Primary Result | Lean 4 | Repository & Zenodo DOI |
| :--- | :--- | :--- | :--- | :--- |
| **Gate 1: Tabletop Big-$G$** | `6–15 cm`, $g_\oplus$ | Exotic $G(d,a,t)$ fails `LOOCV`/`LOIO`; $^{88}\mathrm{Sr}$ `MAGIA-4f` (`2.12–6.63 ppm`) | 13 decls | [`ScubaRC/codata-bigg-commutator-audit`](https://github.com/ScubaRC/codata-bigg-commutator-audit) · [`10.5281/zenodo.25665842`](https://doi.org/10.5281/zenodo.25665842) |
| **Gate 2: Sub-50 μm Chip** | `4.55–38.6 μm`, $g_\oplus$ | Cryogenic Iso-Casimir Bilayer (`ICBT v2`): $\|\alpha\|=1$ to `4.55 μm`, Ghost-Free $\ell_c \ge 5.55\,\mu\mathrm{m}$ | 12 thms | [`ScubaRC/iso-casimir-sub50um-twin`](https://github.com/ScubaRC/iso-casimir-sub50um-twin) · [`10.5281/zenodo.25672652`](https://doi.org/10.5281/zenodo.25672652) |
| **Gate 3 (This Repo)** | `0.2–10 mHz`, $R_\oplus$ | `1,575` station-days EarthScope: $\|\delta G/G_0\| \le 2.75\times 10^{-17}$ (`20.2×` vs *PRL* **116**, 031102) | 6 thms | [`10.5281/zenodo.25672654`](https://doi.org/10.5281/zenodo.25672654) |
| **Gate 4: Saddle & SPARC** | `0.25 m` Saddle → `149` Galaxies | Zero-param $a_0 = cH_0/2\pi$ (`0.1327 dex`; `0.1513` HI gas); `258,809 km` 3D AQUAL/QUMOND PDE (`SNR > 11,500`) | 8 thms | [`ScubaRC/cislunar-saddle-sparc-forensics`](https://github.com/ScubaRC/cislunar-saddle-sparc-forensics) · [`10.5281/zenodo.25677665`](https://doi.org/10.5281/zenodo.25677665) |
| **Two-Boundary Synthesis** | `10⁻⁶ m` → `10²¹ m` | Ghost-Free $e^{-\ell_c^2\Box}$ UV softening ($\ell_c = 18.05\text{--}18.79\,\mu\mathrm{m}$, `8.6σ–133σ` in `ICBT v2`) + `<10⁻²²` UV–IR decoupling | 8 thms | [`ScubaRC/two-boundary-gravity-synthesis`](https://github.com/ScubaRC/two-boundary-gravity-synthesis) · [`10.5281/zenodo.25700331`](https://doi.org/10.5281/zenodo.25700331) |

---

## Summary of Key Empirical Results

1. **Barometrically Decontaminated 8-Vault Network (`0.522 nm/s²/√Hz` at `${}_0S_0`):** Combines 8 deep-bedrock observatories balanced across 4 planetary quadrants (`II.BFO` dual `00.LGZ`+`00.VHZ` and `IU.KONO` in Europe; `IU.CCM` and `II.PFO` in North America; `II.SUR` and `II.WRAB` in Southern Africa/Northern Australia; `IU.NWAO` and `IU.SNZO` in Western Australia/New Zealand), achieving a `145.5×` lower vertical acceleration noise floor at `${}_0S_0` than Weiss & Block (1965).
2. **Blind Physical Monopole Calibration (`0.81456 mHz`):** Across `38,103` narrowband channels ($\Delta f = 0.2572\,\mu\mathrm{Hz}$), only Earth's fundamental radial breathing mode `${}_0S_0` (`0.81456–0.81481 mHz`) exceeds the global `95%` look-elsewhere threshold ($\chi^2_8 = 140.19$ in $M_{00}$ vs. $\le 17.55$ in parity-flipped Null Twins $M_{\mathrm{NS}}, M_{\mathrm{EW}}, M_{\mathrm{Saddle}}$), isolating the 12-day radial ringdown of the July 16, 2023 $M_w\,7.2$ Alaska Peninsula earthquake (`93.1%` single-epoch concentration) while confirming zero steady cosmic carrier ($\chi^2_6 = 9.68$ across the three quiet years).
3. **Direct `95% CL` Bounds on Universal EP-Preserving `G(t)` & Monopole Strain `|h₀|`:**
   - **Broadband universal $|\delta G(f)/G_0|$:** $\le 3.29 \times 10^{-13}$ (`0.20–0.50 mHz`), $\le 1.50 \times 10^{-13}$ (`0.50–1.00 mHz`), and $\le 4.93 \times 10^{-14}$ (`2.50–5.00 mHz`).
   - **PREM self-gravitating radial resonances (`₀S₀–₅S₀`):** $|\delta G/G_0| \le 2.75 \times 10^{-17}$ (`7.94 × 10⁻¹⁷` including `E2023`) at `${}_0S_0` (`6,486×` gain), $\le 3.91 \times 10^{-16}$ at `${}_1S_0`, and $\le 1.33 \times 10^{-15}$ at `${}_2S_0`.
   - **Monopole acoustic scalar strain $|h_0|$:** Tightens Arvanitaki, Dimopoulos & Van Tilburg's (*Phys. Rev. Lett.* **116**, 031102, 2016) terrestrial `${}_0S_0` benchmark ($4.5 \times 10^{-17}$) by **`20.2×`** to $|h_0| \le 2.23 \times 10^{-18}$ ($6.44 \times 10^{-18}$ all-4-years).

---

## One-Command Portable Reproduction

```bash
# 1. Deterministically verify all 38,103 narrowband channels & 0S0 bounds offline (<2s):
uv run src/verify_published_am_carrier_invariants.py

# 2. Re-render 4-panel master observational sheet from bundled spectra:
uv run src/render_am_carrier_sheet.py

# 3. Kernel-check all 6 formal theorems in Lean 4.34.1 (0 sorryAx):
lean lean/PlanetaryAMCarrierTheorems.lean

# (Optional) Re-fetch raw 1,575 station-day waveforms live from EarthScope FDSN:
# uv run src/fetch_and_clean_global_gravimetry.py && uv run src/break_test_and_finalize_am_carrier.py
```

---

## Data Acknowledgments & Citation

Waveform and `StationXML` metadata were accessed via the EarthScope Consortium FDSN Web Services (`https://service.earthscope.org`) from Global Seismographic Network (`II`, Scripps/IDA; `IU`, Albuquerque Seismological Laboratory/USGS) observatories (`BFO`, `KONO`, `CCM`, `PFO`, `SUR`, `WRAB`, `NWAO`, `SNZO`).

```bibtex
@software{herbin_2026_25672654,
  author       = {Herbin, Timothy E.},
  title        = {{Global 8-Observatory Hadamard Search for a Millihertz Oscillating Gravitational Coupling G(t) and Monopole Planetary Strain}},
  month        = dec,
  year         = 2026,
  publisher    = {Zenodo},
  version      = {1.0.0},
  doi          = {10.5281/zenodo.25672654},
  url          = {https://doi.org/10.5281/zenodo.25672654}
}
```
