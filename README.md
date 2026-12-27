# Global 8-Observatory Hadamard Search for a Millihertz Oscillating Gravitational Coupling `G(t)` and Monopole Planetary Strain (`2021–2024`, `1,575` Station-Days)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25672654.svg)](https://doi.org/10.5281/zenodo.25672654)

**Author:** Timothy E. Herbin (*Scuba Research Collective / ScubaRC*, ORCID: `0009-0003-3707-1216`)  
**Zenodo DOI (`v1.0.0`):** [`10.5281/zenodo.25672654`](https://doi.org/10.5281/zenodo.25672654) (Concept DOI: [`10.5281/zenodo.25672653`](https://doi.org/10.5281/zenodo.25672653))  
**Verification:** 6 Lean 4.34.1 Theorems (`0 sorryAx`) + Reproducible Public EarthScope FDSN Pipeline (`35` 45-day channel-epochs, `38,103` narrowband channels across `0.20–10.00 mHz`).

## Summary of Key Empirical Results
1. **Barometrically Decontaminated 8-Vault Network (`0.522 nm/s²/√Hz` at `₀S₀`):** Combines 8 deep-bedrock observatories balanced across 4 planetary quadrants (`II.BFO` dual `00.LGZ`+`00.VHZ` and `IU.KONO` in Europe; `IU.CCM` and `II.PFO` in North America; `II.SUR` and `II.WRAB` in Southern Africa/Northern Australia; `IU.NWAO` and `IU.SNZO` in Western Australia/New Zealand), achieving a `145.5×` lower vertical acceleration noise floor at `₀S₀` than Weiss & Block (1965).
2. **Blind Physical Monopole Calibration (`0.81456 mHz`):** Across `38,103` narrowband channels (`Δf = 0.2572 μHz`), only Earth's fundamental radial breathing mode `₀S₀` (`0.81456–0.81481 mHz`) exceeds the global `95%` look-elsewhere threshold (`χ²₈ = 140.19` in `M_00` vs. `≤ 17.55` in parity-flipped Null Twins `M_NS, M_EW, M_Saddle`), isolating the 12-day radial ringdown of the July 16, 2023 `M_w 7.2` Alaska Peninsula earthquake (`93.1%` single-epoch concentration) while confirming zero steady cosmic carrier (`χ²₆ = 9.68` across the three quiet years).
3. **Direct `95% CL` Bounds on Universal EP-Preserving `G(t)` & Monopole Strain `|h₀|`:**
   - **Broadband universal `|δG(f)/G₀|`:** `≤ 3.29 × 10⁻¹³` (`0.20–0.50 mHz`), `≤ 1.50 × 10⁻¹³` (`0.50–1.00 mHz`), and `≤ 4.93 × 10⁻¹⁴` (`2.50–5.00 mHz`).
   - **PREM self-gravitating radial resonances (`₀S₀–₅S₀`):** `|δG/G₀| ≤ 2.75 × 10⁻¹⁷` (`7.94 × 10⁻¹⁷` including `E2023`) at `₀S₀` (`6,486×` gain), `≤ 3.91 × 10⁻¹⁶` at `₁S₀`, and `≤ 1.33 × 10⁻¹⁵` at `₂S₀`.
   - **Monopole acoustic scalar strain `|h₀|`:** Tightens Arvanitaki, Dimopoulos & Van Tilburg's (*Phys. Rev. Lett.* **116**, 031102, 2016) terrestrial `₀S₀` benchmark (`4.5 × 10⁻¹⁷`) by **`20.2×`** to `|h₀| ≤ 2.23 × 10⁻¹⁸` (`6.44 × 10⁻¹⁸` all-4-years) and establishes sub-`1.1 × 10⁻¹⁷` bounds across `₁S₀–₄S₀`.

## Repository Layout
- `src/fetch_and_clean_global_gravimetry.py` — Downloads public EarthScope FDSN waveforms & `StationXML` responses, performs complex pole-zero deconvolution to `m/s²`, applies smooth MAD transient masking, and subtracts co-located `LDO` microbarometer pressure.
- `src/break_test_and_finalize_am_carrier.py` — Solves the self-gravitating PREM radial Sturm–Liouville eigenmodes (`₀S₀–₅S₀`), computes the 4-quadrant Hadamard monopole & Null-Twin spectra with hollowed ring-median noise estimation and worst-case half-bin Hann scalloping, runs the 5-vector break-test + 35-trace waveform injection, and outputs `data/am_carrier_global_results.json`.
- `src/render_am_carrier_sheet.py` — Generates `figures/planetary_am_carrier_observational_sheet.png`.
- `lean/PlanetaryAMCarrierTheorems.lean` — 6 kernel-checked Lean 4.34.1 theorems (`0 sorryAx`).
- `paper/Planetary_AM_Carrier_OscillatingG_Preprint.pdf` (`.tex`) — 3-page two-column technical preprint.

## Data Acknowledgments
Waveform and `StationXML` metadata were accessed via the EarthScope Consortium FDSN Web Services (`https://service.earthscope.org`) from Global Seismographic Network (`II`, Scripps/IDA; `IU`, Albuquerque Seismological Laboratory/USGS) observatories (`BFO`, `KONO`, `CCM`, `PFO`, `SUR`, `WRAB`, `NWAO`, `SNZO`).
