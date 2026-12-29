# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Timothy E. Herbin, Scuba Research Collective (ScubaRC)
# /// script
# requires-python = ">=3.11"
# dependencies = [
#   "numpy>=1.26",
# ]
# ///
"""
Offline deterministic CI invariant verifier for ScubaRC/planetary-am-carrier-gravimetry.
Checks the bundled 38,103-channel Hadamard spectra (`data/am_carrier_spectra_curves.npz`),
channel-epoch metadata (`data/global_fetch_manifest.json`), and global results JSON
(`data/am_carrier_global_results.json`). Note: raw upstream FDSN miniSEED waveforms are
unbundled and are not re-deconvolved in CI.
"""

from __future__ import annotations
import json
from pathlib import Path
import numpy as np

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / "data"


def main() -> None:
    res = json.loads((DATA_DIR / "am_carrier_global_results.json").read_text(encoding="utf-8"))
    manifest = json.loads((DATA_DIR / "global_fetch_manifest.json").read_text(encoding="utf-8"))
    npz = np.load(DATA_DIR / "am_carrier_spectra_curves.npz")

    records = manifest["records"]
    assert len(records) == 35 and manifest["n_ok"] == 35, f"Expected 35 channel-epochs, got {len(records)}"
    obs_epochs = {(r["epoch"], ".".join(r["station_id"].split(".")[:2])) for r in records}
    assert len(obs_epochs) == 31, f"Expected 31 distinct observatory-epochs (1,395 obs-days), got {len(obs_epochs)}"
    n_baro = sum(1 for r in records if r.get("baro_subtracted") is True)
    assert n_baro == 21, f"Expected baro_subtracted on 21/35 channel-epochs, got {n_baro}"

    freqs = npz["freqs_mhz"]
    chi2_00 = npz["chi2_00"]
    chi2_ns = npz["chi2_ns"]
    chi2_ew = npz["chi2_ew"]

    assert len(freqs) == 38103, f"Expected 38,103 narrowband channels, got {len(freqs)}"
    peak_idx = int(np.argmax(chi2_00))
    peak_f_mhz = float(freqs[peak_idx])
    peak_chi2 = float(chi2_00[peak_idx])

    # Verify observed E2023 0S0-band normal-mode excess at 0.81456-0.81481 mHz
    assert 0.8140 <= peak_f_mhz <= 0.8152, f"Unexpected peak frequency {peak_f_mhz} mHz"
    assert peak_chi2 > 135.0, f"Expected chi2_00 > 135 at 0S0, got {peak_chi2}"
    assert float(chi2_ns[peak_idx]) < 20.0 and float(chi2_ew[peak_idx]) < 20.0, "Null twins leaked at 0S0!"

    # Verify 0S0 quiet-epoch |h_0| <= 2.23e-18 (20.2x tighter than PRL 116, 031102 = 4.5e-17)
    modes = res["radial_mode_95CL_bounds"]
    m0 = modes[0]
    assert m0["mode"] == "0S0", f"Expected 0S0 first mode, got {m0['mode']}"
    h0_quiet = float(m0["monopole_strain_h0_quiet3_95"])
    dg_quiet = float(m0["eps_G_resonant_quiet3_95"])
    assert 2.0e-18 <= h0_quiet <= 2.5e-18, f"Unexpected h0_95_quiet_3yr: {h0_quiet}"
    assert 2.5e-17 <= dg_quiet <= 3.0e-17, f"Unexpected deltaG_over_G0_95_quiet_3yr: {dg_quiet}"

    print(
        json.dumps(
            {
                "status": "PASS",
                "n_channel_epochs_verified": len(records),
                "n_observatory_epochs_verified": len(obs_epochs),
                "n_baro_subtracted_verified": n_baro,
                "n_channels_verified": len(freqs),
                "observed_0S0_peak_mHz": round(peak_f_mhz, 5),
                "observed_0S0_chi2_8": round(peak_chi2, 2),
                "quiet_0S0_deltaG_over_G0_95CL": dg_quiet,
                "quiet_0S0_h0_95CL": h0_quiet,
                "improvement_over_PRL116_031102_x": round(4.5e-17 / h0_quiet, 2),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
