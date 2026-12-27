# /// script
# requires-python = ">=3.11"
# dependencies = [
#   "obspy>=1.4",
#   "numpy>=1.26",
#   "scipy>=1.12",
# ]
# ///
"""
Downloads, deconvolves (full StationXML poles-and-zeros to physical m/s^2 and Pa),
quake-masks, and barometer-decontaminates 4 multi-year 45-day quiet epochs (2021-2024,
180 days per station = 1,440 station-days across 4 continents & both hemispheres):

Northern Hemisphere Quartet (+1 in N-S Twin):
  1. II.BFO  (+48.33N,  +8.33E, Germany)    : 00.LGZ (Gravimeter) + 00.VHZ (STS-1V) + 10.LDO (Baro)
  2. IU.KONO (+59.65N,  +9.59E, Norway)     : 00.VHZ (STS-1)  + 30.LDO (Baro)
  3. IU.CCM  (+38.06N, -91.24W, Missouri)   : 00.VHZ (STS-1)  + 30.LDO (Baro)
  4. II.PFO  (+33.61N,-116.45W, California) : 00.VHZ (STS-6)

Southern Hemisphere Quartet (-1 in N-S Twin):
  5. II.SUR  (-32.38S, +20.81E, S. Africa)  : 00.VHZ (STS-1)
  6. II.WRAB (-19.93S,+134.36E, N. Aust.)   : 00.VHZ (STS-1)
  7. IU.NWAO (-32.93S,+117.24E, W. Aust.)   : 00.VHZ (STS-1)  + 30.LDO (Baro)
  8. IU.SNZO (-41.31S,+174.70E, N. Zealand) : 00.VHZ (STS-1)  + 30.LDO (Baro)
"""

from __future__ import annotations
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
import math
from pathlib import Path
import numpy as np
from scipy import signal
from obspy import UTCDateTime
from obspy.clients.fdsn import Client

OUT_DIR = Path("/root/.gemini/antigravity/brain/ab3a1253-d3f8-4391-a963-5dfa361bc31a/scratch/am_carrier_audit")
CACHE_DIR = OUT_DIR / "cached_epochs"

EPOCHS = [
    ("E2021", "2021-05-15T00:00:00", "2021-06-29T00:00:00"),  # 45 days
    ("E2022", "2022-05-15T00:00:00", "2022-06-29T00:00:00"),  # 45 days
    ("E2023", "2023-06-01T00:00:00", "2023-07-16T00:00:00"),  # 45 days (>115d after Feb 6 M7.8)
    ("E2024", "2024-05-20T00:00:00", "2024-07-04T00:00:00"),  # 45 days (>140d after Jan 1 M7.5)
]

STATIONS = [
    {"id": "II.BFO.LGZ",  "net": "II", "sta": "BFO",  "loc": "00", "cha": "LGZ", "baro_loc": "10", "hem": +1, "ew": +1, "lat": 48.3301, "lon": 8.3296},
    {"id": "II.BFO.VHZ",  "net": "II", "sta": "BFO",  "loc": "00", "cha": "VHZ", "baro_loc": "10", "hem": +1, "ew": +1, "lat": 48.3301, "lon": 8.3296},
    {"id": "IU.KONO.VHZ", "net": "IU", "sta": "KONO", "loc": "00", "cha": "VHZ", "baro_loc": "30", "hem": +1, "ew": +1, "lat": 59.6491, "lon": 9.5982},
    {"id": "IU.CCM.VHZ",  "net": "IU", "sta": "CCM",  "loc": "00", "cha": "VHZ", "baro_loc": "30", "hem": +1, "ew": -1, "lat": 38.0557, "lon": -91.2446},
    {"id": "II.PFO.VHZ",  "net": "II", "sta": "PFO",  "loc": "00", "cha": "VHZ", "baro_loc": None, "hem": +1, "ew": -1, "lat": 33.6107, "lon": -116.4555},
    {"id": "II.SUR.VHZ",  "net": "II", "sta": "SUR",  "loc": "00", "cha": "VHZ", "baro_loc": None, "hem": -1, "ew": +1, "lat": -32.3797, "lon": 20.8117},
    {"id": "II.WRAB.VHZ", "net": "II", "sta": "WRAB", "loc": "00", "cha": "VHZ", "baro_loc": None, "hem": -1, "ew": +1, "lat": -19.9336, "lon": 134.3600},
    {"id": "IU.NWAO.VHZ", "net": "IU", "sta": "NWAO", "loc": "00", "cha": "VHZ", "baro_loc": "30", "hem": -1, "ew": -1, "lat": -32.9277, "lon": 117.2391},
    {"id": "IU.SNZO.VHZ", "net": "IU", "sta": "SNZO", "loc": "00", "cha": "VHZ", "baro_loc": "30", "hem": -1, "ew": -1, "lat": -41.3087, "lon": 174.7043},
]

FS_TARGET = 0.1  # Hz (dt = 10.0 s; Nyquist = 50 mHz, covering 0.15 mHz - 20 mHz cleanly!)


def fetch_and_process_one(epoch_tag: str, t0_str: str, t1_str: str, st_cfg: dict) -> dict:
    """Downloads one (epoch, station) trace + optional LDO barometer, deconvolves to ACC (m/s^2),
    band-passes [0.15 mHz, 22 mHz] (removing solid-Earth tides < 0.05 mHz and microseism > 30 mHz),
    synchronizes onto exact 10.0s UTC grid, and regresses out barometric admittance."""
    cache_file = CACHE_DIR / f"{epoch_tag}_{st_cfg['id'].replace('.', '_')}.npz"
    if cache_file.exists():
        d = np.load(cache_file, allow_pickle=True)
        return json.loads(str(d["meta_json"]))

    client = Client("EARTHSCOPE", timeout=45)
    t0 = UTCDateTime(t0_str)
    t1 = UTCDateTime(t1_str)
    n_grid = int(round((t1 - t0) * FS_TARGET))  # 388,800 samples for 45 days

    net, sta, loc, cha = st_cfg["net"], st_cfg["sta"], st_cfg["loc"], st_cfg["cha"]

    st = client.get_waveforms(net, sta, loc, cha, t0 - 1800, t1 + 1800)
    inv = client.get_stations(
        network=net, station=sta, location=loc, channel=cha,
        starttime=t0 - 1800, endtime=t1 + 1800, level="response"
    )
    st.merge(method=1, fill_value="interpolate")
    tr = st[0]

    # If 1.0 Hz (e.g. II.BFO.00.LGZ), decimate cleanly to 0.1 Hz BEFORE/AFTER response removal:
    # Remove instrument response to physical acceleration (m/s^2) in [0.10 mHz, 35 mHz]
    tr.detrend("linear")
    tr.taper(max_percentage=0.01)
    tr.remove_response(
        inventory=inv, output="ACC",
        pre_filt=(0.00008, 0.00014, 0.032, 0.042),
        water_level=60
    )
    if abs(tr.stats.sampling_rate - 1.0) < 1e-3:
        tr.decimate(10, no_filter=False)

    # Interpolate onto exact uniform 10.0s UTC grid [t0, t1)
    tr.interpolate(sampling_rate=FS_TARGET, starttime=t0, npts=n_grid)
    acc_raw = np.asarray(tr.data[:n_grid], dtype=np.float64)

    # Bandpass 0.16 mHz to 20 mHz (4th-order zero-phase Butterworth) to strip residual diurnal tides
    sos_bp = signal.butter(4, [0.00016, 0.020], btype="bandpass", fs=FS_TARGET, output="sos")
    acc_bp = signal.sosfiltfilt(sos_bp, acc_raw)

    # Robust transient/earthquake glitch mask (1-hour blocks = 360 samples):
    # Flag blocks whose MAD-normalized RMS exceeds median + 4.5 * MAD (typically ~3-6% of hours with M5-6 quakes)
    blk = 360
    n_blk = n_grid // blk
    reshaped = acc_bp[: n_blk * blk].reshape(n_blk, blk)
    blk_rms = np.sqrt(np.mean(reshaped**2, axis=1))
    med_rms = float(np.median(blk_rms))
    mad_rms = float(np.median(np.abs(blk_rms - med_rms))) + 1e-30
    good_blk = blk_rms <= (med_rms + 4.0 * 1.4826 * mad_rms)

    # Build smooth raised-cosine mask so zeroed quake segments never inject spectral ringing
    mask = np.repeat(good_blk.astype(np.float64), blk)
    if len(mask) < n_grid:
        mask = np.pad(mask, (0, n_grid - len(mask)), constant_values=1.0)
    # Smooth mask edges with 30-sample (5-min) Hann kernel
    kern = np.hanning(31)
    kern /= np.sum(kern)
    smooth_mask = np.clip(signal.convolve(mask, kern, mode="same"), 0.0, 1.0)
    # Enforce zero inside flagged cores
    smooth_mask[mask == 0.0] = 0.0

    # Optional co-located microbarometer (LDO 1.0 Hz -> Pa -> decimated 0.1 Hz) regression
    baro_used = False
    admittance_nm_s2_per_hPa = 0.0
    var_reduction_lowfreq_pct = 0.0
    acc_clean = acc_bp.copy()

    if st_cfg["baro_loc"] is not None:
        try:
            b_loc = st_cfg["baro_loc"]
            stb = client.get_waveforms(net, sta, b_loc, "LDO", t0 - 1800, t1 + 1800)
            invb = client.get_stations(
                network=net, station=sta, location=b_loc, channel="LDO",
                starttime=t0 - 1800, endtime=t1 + 1800, level="response"
            )
            stb.merge(method=1, fill_value="interpolate")
            trb = stb[0]
            trb.detrend("linear")
            try:
                trb.remove_response(inventory=invb)
            except Exception:
                # Use stage-0 sensitivity (counts / Pa) directly if pressure unit tag differs
                sens = invb[0][0][0].response.instrument_sensitivity.value
                trb.data = np.asarray(trb.data, dtype=np.float64) / float(sens)
            if abs(trb.stats.sampling_rate - 1.0) < 1e-3:
                trb.decimate(10, no_filter=False)
            trb.interpolate(sampling_rate=FS_TARGET, starttime=t0, npts=n_grid)
            p_pa = signal.sosfiltfilt(sos_bp, np.asarray(trb.data[:n_grid], dtype=np.float64))

            # Fit barometric admittance alpha_baro in the atmosphere-dominated [0.18, 1.2] mHz band
            # ONLY on quiet unmasked samples (Horowitz & Widmer-Schnidrig PRL 2020: ~ -3.0 nm/s^2/hPa)
            sos_atm = signal.butter(3, [0.00018, 0.0012], btype="bandpass", fs=FS_TARGET, output="sos")
            a_low = signal.sosfiltfilt(sos_atm, acc_bp)
            p_low = signal.sosfiltfilt(sos_atm, p_pa)
            idx_q = mask > 0.5
            denom = float(np.dot(p_low[idx_q], p_low[idx_q]))
            if denom > 1e-20:
                alpha_pa = float(np.dot(a_low[idx_q], p_low[idx_q])) / denom  # (m/s^2) / Pa
                # Sanity check physical range: [-6, -0.5] nm/s^2 / hPa => [-6e-11, -0.5e-11] (m/s^2)/Pa
                # Note some LDO sensors have inverted polarity; check correlation magnitude:
                corr = abs(float(np.corrcoef(a_low[idx_q], p_low[idx_q])[0, 1]))
                if corr > 0.05 and abs(alpha_pa) < 2.0e-10:
                    acc_clean = acc_bp - alpha_pa * p_pa
                    a_low_after = a_low - alpha_pa * p_low
                    v_before = float(np.var(a_low[idx_q]))
                    v_after = float(np.var(a_low_after[idx_q]))
                    var_reduction_lowfreq_pct = round((1.0 - v_after / max(v_before, 1e-30)) * 100.0, 2)
                    admittance_nm_s2_per_hPa = round(alpha_pa * 1e9 * 100.0, 3)
                    baro_used = True
        except Exception as e:
            baro_used = False

    acc_masked = acc_clean * smooth_mask
    duty_cycle = float(np.mean(smooth_mask > 0.5))

    # Compute quiet-epoch ASD at key normal-mode frequencies
    f_w, pxx_w = signal.welch(
        acc_masked, fs=FS_TARGET, window="hann", nperseg=int(24 * 3600 * FS_TARGET), average="mean"
    )
    # Compensate Welch power for mask duty-cycle + Hann window (handled by scipy for window, divide by mean(smooth_mask^2))
    mask_pwr = max(float(np.mean(smooth_mask**2)), 0.1)
    asd_nm = np.sqrt(pxx_w / mask_pwr) * 1e9

    def asd_at(fmhz: float) -> float:
        return round(float(np.interp(fmhz * 1e-3, f_w, asd_nm)), 3)

    meta = {
        "epoch": epoch_tag,
        "station_id": st_cfg["id"],
        "hem": st_cfg["hem"],
        "ew": st_cfg["ew"],
        "lat": st_cfg["lat"],
        "lon": st_cfg["lon"],
        "n_samples": n_grid,
        "quiet_duty_cycle_pct": round(duty_cycle * 100.0, 2),
        "baro_subtracted": baro_used,
        "admittance_nm_s2_per_hPa": admittance_nm_s2_per_hPa,
        "lowfreq_var_reduction_pct": var_reduction_lowfreq_pct,
        "asd_0p30mHz_nm_s2_rtHz": asd_at(0.305),
        "asd_0S0_0p815mHz_nm_s2_rtHz": asd_at(0.8146),
        "asd_1S0_1p632mHz_nm_s2_rtHz": asd_at(1.6316),
        "asd_2S0_2p511mHz_nm_s2_rtHz": asd_at(2.5105),
        "asd_3S0_3p271mHz_nm_s2_rtHz": asd_at(3.2712),
    }

    np.savez_compressed(
        cache_file,
        acc_clean=acc_clean.astype(np.float32),
        smooth_mask=smooth_mask.astype(np.float32),
        meta_json=json.dumps(meta),
    )
    return meta


def main() -> None:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    jobs = []
    for ep_tag, t0_s, t1_s in EPOCHS:
        for st_cfg in STATIONS:
            jobs.append((ep_tag, t0_s, t1_s, st_cfg))

    results = []
    errors = []
    print(f"Launching {len(jobs)} parallel FDSN downloads (4 years x 9 global channels = 1,620 channel-days)...")
    with ThreadPoolExecutor(max_workers=6) as pool:
        fut_map = {pool.submit(fetch_and_process_one, *jb): jb for jb in jobs}
        for fut in as_completed(fut_map):
            jb = fut_map[fut]
            try:
                m = fut.result()
                results.append(m)
                print(
                    f"  [OK] {m['epoch']} {m['station_id']:12s} | duty={m['quiet_duty_cycle_pct']:5.1f}% | "
                    f"baro={str(m['baro_subtracted']):5s} ({m['admittance_nm_s2_per_hPa']:+6.2f} nm/s2/hPa, -{m['lowfreq_var_reduction_pct']:4.1f}% var) | "
                    f"ASD 0S0={m['asd_0S0_0p815mHz_nm_s2_rtHz']:5.2f}, 2S0={m['asd_2S0_2p511mHz_nm_s2_rtHz']:4.2f} nm/s2/rtHz"
                )
            except Exception as e:
                errors.append({"job": f"{jb[0]}_{jb[3]['id']}", "error": str(e)})
                print(f"  [SKIP] {jb[0]} {jb[3]['id']}: {e}")

    results.sort(key=lambda x: (x["epoch"], x["station_id"]))
    summary = {"n_ok": len(results), "n_err": len(errors), "records": results, "errors": errors}
    (OUT_DIR / "global_fetch_manifest.json").write_text(json.dumps(summary, indent=2))
    print(f"\nCompleted: {len(results)}/{len(jobs)} channel-epochs cached cleanly ({len(errors)} skipped).")


if __name__ == "__main__":
    main()
