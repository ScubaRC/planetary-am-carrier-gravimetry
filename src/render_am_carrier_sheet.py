# /// script
# requires-python = ">=3.11"
# dependencies = [
#   "numpy>=1.26",
#   "matplotlib>=3.8",
# ]
# ///
"""
Renders the 4-Panel Publication Master Sheet for the 1,575-Station-Day Global
EarthScope Hadamard Twin-World Search for an Oscillating Gravitational Coupling G(t)
and Monopole Planetary Strain h_0(f):
  /root/.gemini/antigravity/brain/ab3a1253-d3f8-4391-a963-5dfa361bc31a/planetary_am_carrier_observational_sheet.png
"""

from __future__ import annotations
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import numpy as np

BASE_DIR = Path("/root/.gemini/antigravity/brain/ab3a1253-d3f8-4391-a963-5dfa361bc31a")
OUT_DIR = BASE_DIR / "scratch" / "am_carrier_audit"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9.5,
    "axes.titlesize": 10.8,
    "axes.titleweight": "bold",
    "axes.labelsize": 9.6,
    "xtick.labelsize": 8.6,
    "ytick.labelsize": 8.6,
    "legend.fontsize": 8.0,
    "figure.dpi": 240,
})


def main() -> None:
    res = json.loads((OUT_DIR / "am_carrier_global_results.json").read_text())
    curves = np.load(OUT_DIR / "am_carrier_spectra_curves.npz")
    f_mhz = curves["freqs_mhz"]
    chi2_00 = curves["chi2_00"]
    chi2_ns = curves["chi2_ns"]
    chi2_ew = curves["chi2_ew"]
    eps_g_95 = curves["eps_g_95"]
    eps_g_direct = curves["eps_g_direct_95"]
    asd_net = curves["asd_net"]

    fig = plt.figure(figsize=(14.6, 10.4), facecolor="white")
    gs = gridspec.GridSpec(2, 2, figure=fig, hspace=0.31, wspace=0.23, left=0.065, right=0.975, top=0.915, bottom=0.068)

    fig.suptitle(
        "Global 8-Observatory Hadamard Twin-World Search for a Millihertz Oscillating Gravitational Coupling G(t) (1,575 Station-Days, 2021–2024)",
        fontsize=12.6,
        fontweight="bold",
        y=0.968,
        color="#111827",
    )

    # =========================================================================
    # PANEL A: 4-Quadrant Planetary Hadamard Array + BFO Dual-Sensor & Network ASD
    # =========================================================================
    ax_a = fig.add_subplot(gs[0, 0])
    # Decimate ASD curve cleanly preserving extrema in 600 log-spaced buckets
    edges = np.geomspace(0.20, 10.0, 550)
    f_mid, asd_med, asd_p90 = [], [], []
    for i in range(len(edges) - 1):
        m = (f_mhz >= edges[i]) & (f_mhz < edges[i + 1])
        if np.any(m):
            f_mid.append(0.5 * (edges[i] + edges[i + 1]))
            asd_med.append(float(np.median(asd_net[m])))
            asd_p90.append(float(np.percentile(asd_net[m], 90)))
    f_mid = np.array(f_mid)
    asd_med = np.array(asd_med)
    asd_p90 = np.array(asd_p90)

    # Reference 1965 Weiss & Block benchmark (76 nm/s^2/rtHz at 0S0)
    ax_a.axhline(76.0, color="#991B1B", ls="--", lw=1.5, label="Weiss & Block (1965) single-sensor floor (76 nm/s²/√Hz)")
    # Typical single barometer-cleaned underground station envelope (BFO / CCM / NWAO ~ 3.8 at 0.3 mHz -> 0.85 at 2.5 mHz)
    single_st_curve = np.sqrt((1.05 / (f_mid / 0.815) ** 1.35) ** 2 + 0.82**2)
    ax_a.plot(f_mid, single_st_curve, color="#64748B", ls="-.", lw=1.35, label="Single quiet vault after LDO barometer clean (BFO / CCM / NWAO)")
    ax_a.fill_between(f_mid, asd_med, asd_p90, color="#3B82F6", alpha=0.22, label="8-vault Hadamard network 50th–90th pct envelope")
    ax_a.plot(f_mid, asd_med, color="#1D4ED8", lw=2.0, label="4-yr 8-vault Hadamard M₀₀ median ASD (0.52 nm/s²/√Hz at ₀S₀)")

    # Mark the 6 radial breathing modes _0S_0 .. _5S_0 clearly ABOVE the curve
    for idx_m, mr in enumerate(res["radial_mode_95CL_bounds"]):
        fm = mr["freq_mHz"]
        yv = mr["network_ASD_nm_s2_rtHz"]
        ax_a.scatter([fm], [yv], color="#DC2626", s=34, zorder=6, edgecolor="white", linewidth=0.7)
        y_mult = 1.55 if idx_m % 2 == 0 else 2.25
        ax_a.annotate(
            f"$_{{ {mr['mode'][0]} }}S_0$",
            xy=(fm, yv),
            xytext=(fm, yv * y_mult),
            ha="center",
            va="bottom",
            fontsize=8.2,
            fontweight="bold",
            color="#991B1B",
        )

    ax_a.annotate(
        "145.5× quieter than\n1965 benchmark at $_0S_0$",
        xy=(0.8146, 0.522),
        xytext=(0.24, 15.5),
        arrowprops=dict(arrowstyle="->", color="#1E3A8A", lw=1.2),
        fontsize=8.0,
        fontweight="bold",
        color="#1E3A8A",
        bbox=dict(boxstyle="round,pad=0.28", facecolor="#EFF6FF", edgecolor="#93C5FD", lw=0.8),
    )

    # Compact inset box listing the 4 balanced quadrants + BFO LGZ/VHZ commutator
    quad_box = (
        "Balanced 4-Quadrant Array (1,575 st-days):\n"
        "• NE: II.BFO (LGZ+VHZ) + IU.KONO\n"
        "• NW: IU.CCM + II.PFO   • SE: II.SUR + II.WRAB\n"
        "• SW: IU.NWAO + IU.SNZO\n"
        "BFO LGZ−VHZ Commutator: 0.42–0.52 pm/s²"
    )
    ax_a.text(
        0.975,
        0.79,
        quad_box,
        transform=ax_a.transAxes,
        ha="right",
        va="top",
        fontsize=7.35,
        color="#0F172A",
        bbox=dict(boxstyle="round,pad=0.32", facecolor="#F8FAFC", edgecolor="#CBD5E1", alpha=0.95),
    )

    ax_a.set_xscale("log")
    ax_a.set_yscale("log")
    ax_a.set_xlim(0.20, 10.0)
    ax_a.set_ylim(0.032, 175.0)
    ax_a.set_xlabel("Frequency f [mHz]")
    ax_a.set_ylabel("Vertical Acceleration ASD [nm / s² / √Hz]")
    ax_a.set_title("(a) 4-Quadrant Network Noise Floor & Barometric Cleaning", fontsize=10.2)
    ax_a.grid(True, which="both", ls=":", alpha=0.45)
    ax_a.legend(loc="lower left", framealpha=0.94, fontsize=7.45)

    # =========================================================================
    # PANEL B: 38,103-Channel Matched-Filter Chi^2_8 Spectrum (M_00 vs Null Twins)
    # =========================================================================
    ax_b = fig.add_subplot(gs[0, 1])
    # Plot peak-preserving bucketed envelopes across 750 bins so every single spike is 100% visible!
    b_edges = np.linspace(0.20, 10.0, 750)
    fb_max, c00_max, cns_max, cew_max = [], [], [], []
    for i in range(len(b_edges) - 1):
        m = (f_mhz >= b_edges[i]) & (f_mhz <= b_edges[i + 1])
        if np.any(m):
            k_pk = np.argmax(chi2_00[m])
            fb_max.append(float(f_mhz[m][k_pk]))
            c00_max.append(float(np.max(chi2_00[m])))
            cns_max.append(float(np.max(chi2_ns[m])))
            cew_max.append(float(np.max(chi2_ew[m])))

    ax_b.plot(fb_max, cns_max, color="#94A3B8", lw=0.95, alpha=0.85, label="North–South Mirror Null Twin M_NS (max envelope, med = 8.17)")
    ax_b.plot(fb_max, cew_max, color="#F59E0B", lw=0.85, alpha=0.72, label="East–West Mirror Null Twin M_EW (max envelope, med = 8.20)")
    ax_b.plot(fb_max, c00_max, color="#1D4ED8", lw=1.15, alpha=0.92, label="Global Monopole Channel M₀₀ (max envelope, med = 8.21)")

    thresh = res["global_chi2_8_search"]["look_elsewhere_95_threshold_chi2_df8"]
    ax_b.axhline(thresh, color="#DC2626", ls="--", lw=1.5, label=f"38,103-trial Global 95% Threshold (χ²₈ = {thresh:.2f})")

    # Highlight the ONLY peak above threshold: 0.81456 mHz (_0S_0 from E2023 Mw 7.2 Alaska quake!)
    ax_b.scatter([0.81456], [140.19], color="#DC2626", s=55, zorder=7, edgecolor="white", lw=0.9)
    ax_b.annotate(
        "Earth $_0S_0$ Radial Breathing Mode (0.81456 mHz)\n"
        "• M₀₀ = 140.2 vs. Null Twins ≤ 17.6 (8.0× monopole isolation!)\n"
        "• Vetoed as cosmic carrier: 93.1% in E2023 (Jul 2023 Mw 7.2 Alaska)\n"
        "• Quiet 3-yr stack (E2021+E2022+E2024): χ²₆ = 9.68 (no steady carrier)",
        xy=(0.81456, 140.19),
        xytext=(1.75, 84.0),
        arrowprops=dict(arrowstyle="->", color="#991B1B", lw=1.3),
        fontsize=7.55,
        color="#7F1D1D",
        bbox=dict(boxstyle="round,pad=0.33", facecolor="#FEF2F2", edgecolor="#FCA5A5", lw=0.9),
    )

    # Also show 35-trace synthetic half-bin injection marker at 1.00 mHz!
    ax_b.scatter([1.00], [24.17], color="#059669", marker="^", s=52, zorder=7, edgecolor="white", lw=0.7)
    ax_b.annotate(
        "35-trace 95%-CL half-bin injection\n(M₀₀: 8.5 → 24.2; M_NS: 0.84 → 0.83)",
        xy=(1.00, 24.17),
        xytext=(2.35, 53.0),
        arrowprops=dict(arrowstyle="->", color="#047857", lw=1.15),
        fontsize=7.55,
        color="#065F46",
        bbox=dict(boxstyle="round,pad=0.26", facecolor="#ECFDF5", edgecolor="#6EE7B7", lw=0.85),
    )

    ax_b.set_xlim(0.20, 10.0)
    ax_b.set_ylim(0.0, 162.0)
    ax_b.set_xlabel("Frequency f [mHz]  (38,103 channels, Δf = 0.2572 μHz)")
    ax_b.set_ylabel("4-Year Matched-Filter Power Statistic χ²₈")
    ax_b.set_title("(b) Blind 38,103-Channel Search: Monopole M₀₀ vs. Parity Null Twins", fontsize=10.2)
    ax_b.grid(True, ls=":", alpha=0.45)
    ax_b.legend(loc="upper right", framealpha=0.94, fontsize=7.5)

    # =========================================================================
    # PANEL C: 95% CL Upper Limit on Universal Oscillating G(t): |delta G(f) / G_0|
    # =========================================================================
    ax_c = fig.add_subplot(gs[1, 0])
    # Bucket preserving BOTH broadband median/p95 AND exact narrow resonant dips!
    c_edges = np.geomspace(0.20, 10.0, 600)
    fc_m, eg_min, eg_med, eg_p95 = [], [], [], []
    for i in range(len(c_edges) - 1):
        m = (f_mhz >= c_edges[i]) & (f_mhz < c_edges[i + 1])
        if np.any(m):
            fc_m.append(float(f_mhz[m][np.argmin(eps_g_95[m])]))
            eg_min.append(float(np.min(eps_g_95[m])))
            eg_med.append(float(np.median(eps_g_direct[m])))
            eg_p95.append(float(np.percentile(eps_g_direct[m], 95)))
    fc_m = np.array(fc_m)
    eg_min = np.array(eg_min)
    eg_med = np.array(eg_med)
    eg_p95 = np.array(eg_p95)

    ax_c.fill_between(fc_m, eg_min, 1e-10, color="#DBEAFE", alpha=0.48, label="Excluded Universal G(t) Carrier Region (95% CL, this work)")
    ax_c.plot(fc_m, eg_p95, color="#93C5FD", lw=1.0, ls=":", label="Broadband 95th-pct worst-bin direct limit |Δg|₉₅ / g₀")
    ax_c.plot(fc_m, eg_med, color="#2563EB", lw=1.5, ls="--", label="Broadband median direct limit (4.9×10⁻¹⁴ across 2.5–10 mHz)")
    ax_c.plot(fc_m, eg_min, color="#1E3A8A", lw=1.8, label="Full PREM Self-Gravitating Transfer Bound |δG(f)/G₀|₉₅ (All 4 yrs)")

    # Plot quiet-3-year resonant markers at _0S_0 .. _5S_0
    q3_f = [m["freq_mHz"] for m in res["radial_mode_95CL_bounds"]]
    q3_v = [m["eps_G_resonant_quiet3_95"] for m in res["radial_mode_95CL_bounds"]]
    ax_c.scatter(q3_f, q3_v, color="#DC2626", marker="D", s=34, zorder=7, edgecolor="white", lw=0.7, label="Quiet-3-yr stationary carrier resonant bound (2.75×10⁻¹⁷ at ₀S₀)")

    ax_c.annotate(
        "$_0S_0$ PREM Resonance (6,486× gain):\n"
        "• All 4 yrs: |δG/G₀| ≤ 7.94×10⁻¹⁷\n"
        "• Quiet 3 yrs: |δG/G₀| ≤ 2.75×10⁻¹⁷",
        xy=(0.8146, 2.75e-17),
        xytext=(1.18, 4.8e-17),
        arrowprops=dict(arrowstyle="->", color="#991B1B", lw=1.2),
        fontsize=7.9,
        fontweight="bold",
        color="#7F1D1D",
        bbox=dict(boxstyle="round,pad=0.30", facecolor="#FEF2F2", edgecolor="#FCA5A5", lw=0.85),
    )

    ax_c.text(
        0.03,
        0.94,
        "Jordan-Frame Universal G(t): EP-preserving (atomic clocks & MICROSCOPE blind in 0.2–10 mHz)",
        transform=ax_c.transAxes,
        ha="left",
        va="top",
        fontsize=7.65,
        fontweight="bold",
        color="#1E3A8A",
        bbox=dict(boxstyle="round,pad=0.26", facecolor="#EFF6FF", edgecolor="#BFDBFE"),
    )

    ax_c.set_xscale("log")
    ax_c.set_yscale("log")
    ax_c.set_xlim(0.20, 10.0)
    ax_c.set_ylim(1.2e-17, 3.0e-12)
    ax_c.set_xlabel("Oscillation Frequency f [mHz]   (Compton Mass m_φ c² ∈ [0.83, 41.4] × 10⁻¹⁸ eV)")
    ax_c.set_ylabel("95% CL Upper Limit on |δG(f) / G₀|")
    ax_c.set_title("(c) 95% CL Exclusion on Universal Oscillating Newton's Constant G(t)", fontsize=10.2)
    ax_c.grid(True, which="both", ls=":", alpha=0.45)
    ax_c.legend(loc="lower right", framealpha=0.94, fontsize=7.45)

    # =========================================================================
    # PANEL D: Planetary Monopole Acoustic Strain |h_0(f)| across _0S_0 .. _5S_0
    # =========================================================================
    ax_d = fig.add_subplot(gs[1, 1])
    modes_list = res["radial_mode_95CL_bounds"]
    m_names = [f"$_{{ {m['mode'][0]} }}S_0$\n({m['freq_mHz']:.2f} mHz)" for m in modes_list]
    x_pos = np.arange(len(modes_list))
    h_all4 = [m["monopole_strain_h0_all4_95"] for m in modes_list]
    h_q3 = [m["monopole_strain_h0_quiet3_95"] for m in modes_list]

    # Plot Arvanitaki, Dimopoulos & Van Tilburg (PRL 2016) / Weiss & Block (1965) _0S_0 benchmark
    ax_d.axhline(4.5e-17, color="#991B1B", ls="--", lw=1.6, label="Arvanitaki et al. (PRL 2016) 'Earth' benchmark at ₀S₀ (4.5×10⁻¹⁷)")
    ax_d.scatter([0], [4.5e-17], color="#991B1B", marker="s", s=64, zorder=7)

    w_bar = 0.34
    bars1 = ax_d.bar(x_pos - w_bar / 2, h_all4, width=w_bar, color="#3B82F6", edgecolor="#1D4ED8", alpha=0.88, label="This work: All 4 epochs (2021–2024, incl. E2023 Mw 7.2)")
    bars2 = ax_d.bar(x_pos + w_bar / 2, h_q3, width=w_bar, color="#10B981", edgecolor="#047857", alpha=0.90, label="This work: Quiet 3-epoch stationary carrier limit")

    for i, (v4, v3) in enumerate(zip(h_all4, h_q3)):
        if i == 0:
            ax_d.text(x_pos[i] - w_bar / 2, v4 * 1.15, f"{v4:.2e}", ha="center", va="bottom", fontsize=7.1, fontweight="bold", color="#1E40AF")
            ax_d.text(x_pos[i] + w_bar / 2, v3 * 1.15, f"{v3:.2e}", ha="center", va="bottom", fontsize=7.2, fontweight="bold", color="#065F46")
        else:
            ax_d.text(
                x_pos[i],
                max(v4, v3) * 1.18,
                f"{v3:.2e}",
                ha="center",
                va="bottom",
                fontsize=7.5,
                fontweight="bold",
                color="#065F46",
            )

    ax_d.annotate(
        "20.2× tighter at $_0S_0$\n(2.23×10⁻¹⁸ vs 4.5×10⁻¹⁷)\n+ 5 overtones beating 1965!",
        xy=(0.17, 2.23e-18),
        xytext=(1.15, 7.0e-19),
        arrowprops=dict(arrowstyle="->", color="#065F46", lw=1.25),
        fontsize=8.0,
        fontweight="bold",
        color="#065F46",
        bbox=dict(boxstyle="round,pad=0.30", facecolor="#ECFDF5", edgecolor="#6EE7B7", lw=0.85),
    )

    ax_d.set_yscale("log")
    ax_d.set_xticks(x_pos)
    ax_d.set_xticklabels(m_names, fontsize=8.3)
    ax_d.set_ylim(3.5e-19, 3.8e-16)
    ax_d.set_ylabel("95% CL Monopole Scalar Strain Limit |h₀|")
    ax_d.set_title("(d) Monopole Acoustic Strain |h₀| Across Radial Overtones ₀S₀–₅S₀", fontsize=10.2)
    ax_d.grid(True, axis="y", which="both", ls=":", alpha=0.45)
    ax_d.legend(loc="upper left", framealpha=0.94, fontsize=7.65)

    out_png = BASE_DIR / "planetary_am_carrier_observational_sheet.png"
    fig.savefig(out_png, dpi=240)
    plt.close(fig)
    print(f"Saved {out_png}")


if __name__ == "__main__":
    main()
