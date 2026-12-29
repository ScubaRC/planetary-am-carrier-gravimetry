#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Timothy E. Herbin, Scuba Research Collective (ScubaRC)
"""Fail-closed pinned-inventory provenance, semantic-unit, and post-output verifier.

Enforces:
  1. Exact authorized SHA-256 and canonical JSON content digests for
     ``data/provenance_manifest.json`` and all authorized ``data/manuscript_*claims.json`` files.
  2. Complete hardcoded ``REQUIRED_ARTIFACT_IDS_AND_PATHS`` and ``REQUIRED_CLAIM_IDS_AND_UNITS``
     inventories so deleting any required claim or deleting any unreferenced artifact entry
     (even if also deleted on disk) fails closed (`rc = 1`).
  3. Dual semantic unit verification cross-checking every claim's ``units`` string against both
     its exact pinned canonical unit and ``SOURCE_PATH_SEMANTIC_UNIT_RULES``.
  4. Bounded claim-verification scope: validates all declared, source-mapped numerical statistics
     in the pinned inventory (not an assertion of exhaustive manuscript prose coverage or physical
     raw-waveform/hardware validation).
  5. Pre-run (``--phase pre``) and post-regeneration (``--phase post``) reconciliation verifying
     input/summary immutability plus valid regenerated PNG outputs and exact pixel dimensions.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import struct
import sys
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
EXPECTED_REPOSITORY = 'planetary-am-carrier-gravimetry'
ALLOWED_EVIDENCE_TIERS = {"bundled_summary_json", "bundled_fetch_manifest"}
REQUIRED_ARTIFACT_KEYS = {
    "artifact_id",
    "path",
    "bytes",
    "sha256",
    "role",
    "provenance_note",
}
REQUIRED_CLAIM_KEYS = {
    "claim_id",
    "manuscript_location",
    "source_file",
    "json_path",
    "expected_value",
    "abs_tol",
    "units",
    "evidence_tier",
}

AUTHORIZED_MANIFEST_RELPATH = "data/provenance_manifest.json"
AUTHORIZED_MANIFEST_FILE_SHA256 = '34dd49acf5df831f950d083663e095f0f5d980e2f8c415c03afc4f613a550019'
AUTHORIZED_MANIFEST_CANONICAL_SHA256 = '96a19493bca3bebd3e11f8195628fe93c29d14f049fc0aefde7885b390864ea4'

# rel_path -> (exact_file_sha256, canonical_json_sha256)
AUTHORIZED_CLAIMS_FILES_SHA256: dict[str, tuple[str, str]] = {'data/manuscript_claims.json': ('821fc4304c4facd7e2b82e7da5f13279424224266b4aab3e28c0e7ec4cbad4d4',
                                 '39e315cfed085c437e48a5b2c142202265642b92917db875482e0d0a3a18101f')}

# artifact_id -> expected repo-relative path
REQUIRED_ARTIFACT_IDS_AND_PATHS: dict[str, str] = {'am_carrier_global_results': 'data/am_carrier_global_results.json',
 'am_carrier_spectra_curves': 'data/am_carrier_spectra_curves.npz',
 'break_test_and_finalize_am_carrier_py': 'src/break_test_and_finalize_am_carrier.py',
 'fetch_and_clean_global_gravimetry_py': 'src/fetch_and_clean_global_gravimetry.py',
 'global_fetch_manifest': 'data/global_fetch_manifest.json',
 'planetary_lean_auditor': 'lean/VerifyModuleAxioms.lean',
 'planetary_lean_theorems': 'lean/PlanetaryAMCarrierTheorems.lean',
 'render_am_carrier_sheet_py': 'src/render_am_carrier_sheet.py',
 'verify_published_am_carrier_invariants_py': 'src/verify_published_am_carrier_invariants.py'}

# claim_id -> (expected_claims_file, expected_source_file, expected_json_path, expected_canonical_unit)
REQUIRED_CLAIM_IDS_AND_UNITS: dict[str, tuple[str, str, str, str]] = {'plan_0S0_arvanitaki_ratio': ('data/manuscript_claims.json',
                               'data/am_carrier_global_results.json',
                               'radial_mode_95CL_bounds.0.arvanitaki_2016_h0_improvement_quiet3_x',
                               'ratio'),
 'plan_0S0_weiss_block_ratio': ('data/manuscript_claims.json',
                                'data/am_carrier_global_results.json',
                                'radial_mode_95CL_bounds.0.weiss_block_1965_improvement_ASD_x',
                                'ratio'),
 'plan_bfo_comm_max_2023': ('data/manuscript_claims.json',
                            'data/am_carrier_global_results.json',
                            'bfo_dual_sensor_commutator_audit.2.median_commutator_diff_pms2',
                            'pm/s^2'),
 'plan_bfo_comm_min_2021': ('data/manuscript_claims.json',
                            'data/am_carrier_global_results.json',
                            'bfo_dual_sensor_commutator_audit.0.median_commutator_diff_pms2',
                            'pm/s^2'),
 'plan_broadband_band0_median_epsG95': ('data/manuscript_claims.json',
                                        'data/am_carrier_global_results.json',
                                        'broadband_95CL_bounds.0.median_direct_eps_G_95',
                                        'dimensionless'),
 'plan_broadband_band1_median_epsG95': ('data/manuscript_claims.json',
                                        'data/am_carrier_global_results.json',
                                        'broadband_95CL_bounds.1.median_direct_eps_G_95',
                                        'dimensionless'),
 'plan_broadband_band2_median_epsG95': ('data/manuscript_claims.json',
                                        'data/am_carrier_global_results.json',
                                        'broadband_95CL_bounds.2.median_direct_eps_G_95',
                                        'dimensionless'),
 'plan_broadband_band3_median_epsG95': ('data/manuscript_claims.json',
                                        'data/am_carrier_global_results.json',
                                        'broadband_95CL_bounds.3.median_direct_eps_G_95',
                                        'dimensionless'),
 'plan_broadband_band4_median_epsG95': ('data/manuscript_claims.json',
                                        'data/am_carrier_global_results.json',
                                        'broadband_95CL_bounds.4.median_direct_eps_G_95',
                                        'dimensionless'),
 'plan_diag_doppler_planewave_10mHz': ('data/manuscript_claims.json',
                                       'data/am_carrier_global_results.json',
                                       'break_test_diagnostics.vector5_orbital_doppler_coherence.massless_planewave_max_45day_bin_drift_at_10mHz',
                                       'bins'),
 'plan_diag_doppler_planewave_1mHz': ('data/manuscript_claims.json',
                                      'data/am_carrier_global_results.json',
                                      'break_test_diagnostics.vector5_orbital_doppler_coherence.massless_planewave_max_45day_bin_drift_at_1mHz',
                                      'bins'),
 'plan_diag_doppler_virial_10mHz': ('data/manuscript_claims.json',
                                    'data/am_carrier_global_results.json',
                                    'break_test_diagnostics.vector5_orbital_doppler_coherence.virial_massive_scalar_Q1e6_bin_drift_at_10mHz',
                                    'bins'),
 'plan_diag_edge_outliers_after': ('data/manuscript_claims.json',
                                   'data/am_carrier_global_results.json',
                                   'break_test_diagnostics.vector1_edge_padding_fix.n_false_edge_outliers_after_fix',
                                   'bins'),
 'plan_diag_edge_outliers_before': ('data/manuscript_claims.json',
                                    'data/am_carrier_global_results.json',
                                    'break_test_diagnostics.vector1_edge_padding_fix.n_false_edge_outliers_before_fix',
                                    'bins'),
 'plan_diag_inj_chi2_00_after': ('data/manuscript_claims.json',
                                 'data/am_carrier_global_results.json',
                                 'break_test_diagnostics.vector3_full_35trace_timedomain_halfbin_injection_1mHz.recovered_chi2_00_after_35trace_injection',
                                 'chi2_df8'),
 'plan_diag_inj_chi2_00_before': ('data/manuscript_claims.json',
                                  'data/am_carrier_global_results.json',
                                  'break_test_diagnostics.vector3_full_35trace_timedomain_halfbin_injection_1mHz.observed_chi2_00_before_injection',
                                  'chi2_df8'),
 'plan_diag_inj_chi2_ns_after': ('data/manuscript_claims.json',
                                 'data/am_carrier_global_results.json',
                                 'break_test_diagnostics.vector3_full_35trace_timedomain_halfbin_injection_1mHz.recovered_chi2_NS_after_35trace_injection',
                                 'chi2_df8'),
 'plan_diag_inj_chi2_ns_before': ('data/manuscript_claims.json',
                                  'data/am_carrier_global_results.json',
                                  'break_test_diagnostics.vector3_full_35trace_timedomain_halfbin_injection_1mHz.observed_chi2_NS_before_injection',
                                  'chi2_df8'),
 'plan_diag_mc_cov_max': ('data/manuscript_claims.json',
                          'data/am_carrier_global_results.json',
                          'break_test_diagnostics.vector4_subbin_monte_carlo_coverage.4.empirical_coverage_at_claimed_95CL',
                          'probability'),
 'plan_diag_mc_cov_min': ('data/manuscript_claims.json',
                          'data/am_carrier_global_results.json',
                          'break_test_diagnostics.vector4_subbin_monte_carlo_coverage.0.empirical_coverage_at_claimed_95CL',
                          'probability'),
 'plan_diag_mean_g0': ('data/manuscript_claims.json',
                       'data/am_carrier_global_results.json',
                       'break_test_diagnostics.vector2_wgs84_oblateness_leakage.mean_network_g0_m_s2',
                       'm/s^2'),
 'plan_diag_wgs84_leakage_db': ('data/manuscript_claims.json',
                                'data/am_carrier_global_results.json',
                                'break_test_diagnostics.vector2_wgs84_oblateness_leakage.M_NS_power_leakage_dB',
                                'dB'),
 'plan_scope_freq_res_uHz': ('data/manuscript_claims.json',
                             'data/am_carrier_global_results.json',
                             'dataset_scope.freq_resolution_uHz',
                             'uHz'),
 'plan_scope_hann_scallop': ('data/manuscript_claims.json',
                             'data/am_carrier_global_results.json',
                             'dataset_scope.hann_worst_case_halfbin_scallop_included',
                             'dimensionless'),
 'plan_scope_n_baro_subtracted': ('data/manuscript_claims.json',
                                  'data/global_fetch_manifest.json',
                                  '$count_true:records.baro_subtracted',
                                  'channel-epochs'),
 'plan_scope_n_channel_epochs_manifest': ('data/manuscript_claims.json',
                                          'data/global_fetch_manifest.json',
                                          'n_ok',
                                          'channel-epochs'),
 'plan_scope_n_channel_epochs_summary': ('data/manuscript_claims.json',
                                         'data/am_carrier_global_results.json',
                                         'dataset_scope.n_channel_epochs_analyzed',
                                         'channel-epochs'),
 'plan_scope_n_channels': ('data/manuscript_claims.json',
                           'data/am_carrier_global_results.json',
                           'dataset_scope.n_channels_including_bfo_dual',
                           'channels'),
 'plan_scope_n_freq_bins': ('data/manuscript_claims.json',
                            'data/am_carrier_global_results.json',
                            'dataset_scope.n_freq_bins',
                            'bins'),
 'plan_scope_n_observatory_epochs': ('data/manuscript_claims.json',
                                     'data/global_fetch_manifest.json',
                                     '$count_distinct_observatory_epochs:records',
                                     'observatory-epochs'),
 'plan_scope_n_stations': ('data/manuscript_claims.json',
                           'data/am_carrier_global_results.json',
                           'dataset_scope.n_stations',
                           'observatories'),
 'plan_scope_nominal_channel_days': ('data/manuscript_claims.json',
                                     'data/am_carrier_global_results.json',
                                     'dataset_scope.total_station_days',
                                     'nominal_channel_days'),
 'plan_scope_samples_per_trace': ('data/manuscript_claims.json',
                                  'data/global_fetch_manifest.json',
                                  'records.0.n_samples',
                                  'samples'),
 'plan_search_cand0_chi2': ('data/manuscript_claims.json',
                            'data/am_carrier_global_results.json',
                            'global_chi2_8_search.candidates.0.chi2_00_df8',
                            'chi2_df8'),
 'plan_search_cand0_e2023_chi2': ('data/manuscript_claims.json',
                                  'data/am_carrier_global_results.json',
                                  'global_chi2_8_search.candidates.0.epoch_chi2_breakdown.E2023',
                                  'chi2_df2'),
 'plan_search_cand0_e2023_frac': ('data/manuscript_claims.json',
                                  'data/am_carrier_global_results.json',
                                  'global_chi2_8_search.candidates.0.max_single_year_power_fraction',
                                  'fraction'),
 'plan_search_cand0_freq': ('data/manuscript_claims.json',
                            'data/am_carrier_global_results.json',
                            'global_chi2_8_search.candidates.0.freq_mHz',
                            'mHz'),
 'plan_search_cand0_max_null': ('data/manuscript_claims.json',
                                'data/am_carrier_global_results.json',
                                'global_chi2_8_search.candidates.0.max_null_twin_chi2_df8',
                                'chi2_df8'),
 'plan_search_cand1_chi2': ('data/manuscript_claims.json',
                            'data/am_carrier_global_results.json',
                            'global_chi2_8_search.candidates.1.chi2_00_df8',
                            'chi2_df8'),
 'plan_search_cand1_freq': ('data/manuscript_claims.json',
                            'data/am_carrier_global_results.json',
                            'global_chi2_8_search.candidates.1.freq_mHz',
                            'mHz'),
 'plan_search_med_m00': ('data/manuscript_claims.json',
                         'data/am_carrier_global_results.json',
                         'global_chi2_8_search.median_chi2_00_observed',
                         'chi2_df8'),
 'plan_search_med_mew': ('data/manuscript_claims.json',
                         'data/am_carrier_global_results.json',
                         'global_chi2_8_search.median_chi2_EW_null_twin',
                         'chi2_df8'),
 'plan_search_med_mns': ('data/manuscript_claims.json',
                         'data/am_carrier_global_results.json',
                         'global_chi2_8_search.median_chi2_NS_null_twin',
                         'chi2_df8'),
 'plan_search_med_msad': ('data/manuscript_claims.json',
                          'data/am_carrier_global_results.json',
                          'global_chi2_8_search.median_chi2_Saddle_null_twin',
                          'chi2_df8'),
 'plan_search_threshold_95': ('data/manuscript_claims.json',
                              'data/am_carrier_global_results.json',
                              'global_chi2_8_search.look_elsewhere_95_threshold_chi2_df8',
                              'chi2_df8'),
 'plan_tab1_0S0_Q': ('data/manuscript_claims.json',
                     'data/am_carrier_global_results.json',
                     'radial_mode_95CL_bounds.0.Q',
                     'dimensionless'),
 'plan_tab1_0S0_asd': ('data/manuscript_claims.json',
                       'data/am_carrier_global_results.json',
                       'radial_mode_95CL_bounds.0.network_ASD_nm_s2_rtHz',
                       'nm/s^2/rtHz'),
 'plan_tab1_0S0_chi2_all4': ('data/manuscript_claims.json',
                             'data/am_carrier_global_results.json',
                             'radial_mode_95CL_bounds.0.chi2_00_at_nearest_bin_all4',
                             'chi2_df8'),
 'plan_tab1_0S0_chi2_quiet3': ('data/manuscript_claims.json',
                               'data/am_carrier_global_results.json',
                               'radial_mode_95CL_bounds.0.chi2_00_quiet3_df6',
                               'chi2_df6'),
 'plan_tab1_0S0_dg_all4': ('data/manuscript_claims.json',
                           'data/am_carrier_global_results.json',
                           'radial_mode_95CL_bounds.0.dg_straddle_all4_95_pms2',
                           'pm/s^2'),
 'plan_tab1_0S0_dg_quiet3': ('data/manuscript_claims.json',
                             'data/am_carrier_global_results.json',
                             'radial_mode_95CL_bounds.0.dg_quiet3_95_pms2',
                             'pm/s^2'),
 'plan_tab1_0S0_epsG_all4': ('data/manuscript_claims.json',
                             'data/am_carrier_global_results.json',
                             'radial_mode_95CL_bounds.0.eps_G_resonant_all4_95',
                             'dimensionless'),
 'plan_tab1_0S0_epsG_quiet3': ('data/manuscript_claims.json',
                               'data/am_carrier_global_results.json',
                               'radial_mode_95CL_bounds.0.eps_G_resonant_quiet3_95',
                               'dimensionless'),
 'plan_tab1_0S0_freq': ('data/manuscript_claims.json',
                        'data/am_carrier_global_results.json',
                        'radial_mode_95CL_bounds.0.freq_mHz',
                        'mHz'),
 'plan_tab1_0S0_h0_all4': ('data/manuscript_claims.json',
                           'data/am_carrier_global_results.json',
                           'radial_mode_95CL_bounds.0.monopole_strain_h0_all4_95',
                           'dimensionless_strain'),
 'plan_tab1_0S0_h0_quiet3': ('data/manuscript_claims.json',
                             'data/am_carrier_global_results.json',
                             'radial_mode_95CL_bounds.0.monopole_strain_h0_quiet3_95',
                             'dimensionless_strain'),
 'plan_tab1_0S0_mass': ('data/manuscript_claims.json',
                        'data/am_carrier_global_results.json',
                        'radial_mode_95CL_bounds.0.compton_mass_eV',
                        'eV'),
 'plan_tab1_0S0_prem_gain': ('data/manuscript_claims.json',
                             'data/am_carrier_global_results.json',
                             'prem_radial_modes.0.peak_gravimeter_gain_on_dG_over_G',
                             'dimensionless'),
 'plan_tab1_1S0_Q': ('data/manuscript_claims.json',
                     'data/am_carrier_global_results.json',
                     'radial_mode_95CL_bounds.1.Q',
                     'dimensionless'),
 'plan_tab1_1S0_asd': ('data/manuscript_claims.json',
                       'data/am_carrier_global_results.json',
                       'radial_mode_95CL_bounds.1.network_ASD_nm_s2_rtHz',
                       'nm/s^2/rtHz'),
 'plan_tab1_1S0_chi2_all4': ('data/manuscript_claims.json',
                             'data/am_carrier_global_results.json',
                             'radial_mode_95CL_bounds.1.chi2_00_at_nearest_bin_all4',
                             'chi2_df8'),
 'plan_tab1_1S0_chi2_quiet3': ('data/manuscript_claims.json',
                               'data/am_carrier_global_results.json',
                               'radial_mode_95CL_bounds.1.chi2_00_quiet3_df6',
                               'chi2_df6'),
 'plan_tab1_1S0_dg_all4': ('data/manuscript_claims.json',
                           'data/am_carrier_global_results.json',
                           'radial_mode_95CL_bounds.1.dg_straddle_all4_95_pms2',
                           'pm/s^2'),
 'plan_tab1_1S0_dg_quiet3': ('data/manuscript_claims.json',
                             'data/am_carrier_global_results.json',
                             'radial_mode_95CL_bounds.1.dg_quiet3_95_pms2',
                             'pm/s^2'),
 'plan_tab1_1S0_epsG_all4': ('data/manuscript_claims.json',
                             'data/am_carrier_global_results.json',
                             'radial_mode_95CL_bounds.1.eps_G_resonant_all4_95',
                             'dimensionless'),
 'plan_tab1_1S0_epsG_quiet3': ('data/manuscript_claims.json',
                               'data/am_carrier_global_results.json',
                               'radial_mode_95CL_bounds.1.eps_G_resonant_quiet3_95',
                               'dimensionless'),
 'plan_tab1_1S0_freq': ('data/manuscript_claims.json',
                        'data/am_carrier_global_results.json',
                        'radial_mode_95CL_bounds.1.freq_mHz',
                        'mHz'),
 'plan_tab1_1S0_h0_all4': ('data/manuscript_claims.json',
                           'data/am_carrier_global_results.json',
                           'radial_mode_95CL_bounds.1.monopole_strain_h0_all4_95',
                           'dimensionless_strain'),
 'plan_tab1_1S0_h0_quiet3': ('data/manuscript_claims.json',
                             'data/am_carrier_global_results.json',
                             'radial_mode_95CL_bounds.1.monopole_strain_h0_quiet3_95',
                             'dimensionless_strain'),
 'plan_tab1_1S0_mass': ('data/manuscript_claims.json',
                        'data/am_carrier_global_results.json',
                        'radial_mode_95CL_bounds.1.compton_mass_eV',
                        'eV'),
 'plan_tab1_1S0_prem_gain': ('data/manuscript_claims.json',
                             'data/am_carrier_global_results.json',
                             'prem_radial_modes.1.peak_gravimeter_gain_on_dG_over_G',
                             'dimensionless'),
 'plan_tab1_2S0_Q': ('data/manuscript_claims.json',
                     'data/am_carrier_global_results.json',
                     'radial_mode_95CL_bounds.2.Q',
                     'dimensionless'),
 'plan_tab1_2S0_asd': ('data/manuscript_claims.json',
                       'data/am_carrier_global_results.json',
                       'radial_mode_95CL_bounds.2.network_ASD_nm_s2_rtHz',
                       'nm/s^2/rtHz'),
 'plan_tab1_2S0_chi2_all4': ('data/manuscript_claims.json',
                             'data/am_carrier_global_results.json',
                             'radial_mode_95CL_bounds.2.chi2_00_at_nearest_bin_all4',
                             'chi2_df8'),
 'plan_tab1_2S0_chi2_quiet3': ('data/manuscript_claims.json',
                               'data/am_carrier_global_results.json',
                               'radial_mode_95CL_bounds.2.chi2_00_quiet3_df6',
                               'chi2_df6'),
 'plan_tab1_2S0_dg_all4': ('data/manuscript_claims.json',
                           'data/am_carrier_global_results.json',
                           'radial_mode_95CL_bounds.2.dg_straddle_all4_95_pms2',
                           'pm/s^2'),
 'plan_tab1_2S0_dg_quiet3': ('data/manuscript_claims.json',
                             'data/am_carrier_global_results.json',
                             'radial_mode_95CL_bounds.2.dg_quiet3_95_pms2',
                             'pm/s^2'),
 'plan_tab1_2S0_epsG_all4': ('data/manuscript_claims.json',
                             'data/am_carrier_global_results.json',
                             'radial_mode_95CL_bounds.2.eps_G_resonant_all4_95',
                             'dimensionless'),
 'plan_tab1_2S0_epsG_quiet3': ('data/manuscript_claims.json',
                               'data/am_carrier_global_results.json',
                               'radial_mode_95CL_bounds.2.eps_G_resonant_quiet3_95',
                               'dimensionless'),
 'plan_tab1_2S0_freq': ('data/manuscript_claims.json',
                        'data/am_carrier_global_results.json',
                        'radial_mode_95CL_bounds.2.freq_mHz',
                        'mHz'),
 'plan_tab1_2S0_h0_all4': ('data/manuscript_claims.json',
                           'data/am_carrier_global_results.json',
                           'radial_mode_95CL_bounds.2.monopole_strain_h0_all4_95',
                           'dimensionless_strain'),
 'plan_tab1_2S0_h0_quiet3': ('data/manuscript_claims.json',
                             'data/am_carrier_global_results.json',
                             'radial_mode_95CL_bounds.2.monopole_strain_h0_quiet3_95',
                             'dimensionless_strain'),
 'plan_tab1_2S0_mass': ('data/manuscript_claims.json',
                        'data/am_carrier_global_results.json',
                        'radial_mode_95CL_bounds.2.compton_mass_eV',
                        'eV'),
 'plan_tab1_2S0_prem_gain': ('data/manuscript_claims.json',
                             'data/am_carrier_global_results.json',
                             'prem_radial_modes.2.peak_gravimeter_gain_on_dG_over_G',
                             'dimensionless'),
 'plan_tab1_3S0_Q': ('data/manuscript_claims.json',
                     'data/am_carrier_global_results.json',
                     'radial_mode_95CL_bounds.3.Q',
                     'dimensionless'),
 'plan_tab1_3S0_asd': ('data/manuscript_claims.json',
                       'data/am_carrier_global_results.json',
                       'radial_mode_95CL_bounds.3.network_ASD_nm_s2_rtHz',
                       'nm/s^2/rtHz'),
 'plan_tab1_3S0_chi2_all4': ('data/manuscript_claims.json',
                             'data/am_carrier_global_results.json',
                             'radial_mode_95CL_bounds.3.chi2_00_at_nearest_bin_all4',
                             'chi2_df8'),
 'plan_tab1_3S0_chi2_quiet3': ('data/manuscript_claims.json',
                               'data/am_carrier_global_results.json',
                               'radial_mode_95CL_bounds.3.chi2_00_quiet3_df6',
                               'chi2_df6'),
 'plan_tab1_3S0_dg_all4': ('data/manuscript_claims.json',
                           'data/am_carrier_global_results.json',
                           'radial_mode_95CL_bounds.3.dg_straddle_all4_95_pms2',
                           'pm/s^2'),
 'plan_tab1_3S0_dg_quiet3': ('data/manuscript_claims.json',
                             'data/am_carrier_global_results.json',
                             'radial_mode_95CL_bounds.3.dg_quiet3_95_pms2',
                             'pm/s^2'),
 'plan_tab1_3S0_epsG_all4': ('data/manuscript_claims.json',
                             'data/am_carrier_global_results.json',
                             'radial_mode_95CL_bounds.3.eps_G_resonant_all4_95',
                             'dimensionless'),
 'plan_tab1_3S0_epsG_quiet3': ('data/manuscript_claims.json',
                               'data/am_carrier_global_results.json',
                               'radial_mode_95CL_bounds.3.eps_G_resonant_quiet3_95',
                               'dimensionless'),
 'plan_tab1_3S0_freq': ('data/manuscript_claims.json',
                        'data/am_carrier_global_results.json',
                        'radial_mode_95CL_bounds.3.freq_mHz',
                        'mHz'),
 'plan_tab1_3S0_h0_all4': ('data/manuscript_claims.json',
                           'data/am_carrier_global_results.json',
                           'radial_mode_95CL_bounds.3.monopole_strain_h0_all4_95',
                           'dimensionless_strain'),
 'plan_tab1_3S0_h0_quiet3': ('data/manuscript_claims.json',
                             'data/am_carrier_global_results.json',
                             'radial_mode_95CL_bounds.3.monopole_strain_h0_quiet3_95',
                             'dimensionless_strain'),
 'plan_tab1_3S0_mass': ('data/manuscript_claims.json',
                        'data/am_carrier_global_results.json',
                        'radial_mode_95CL_bounds.3.compton_mass_eV',
                        'eV'),
 'plan_tab1_3S0_prem_gain': ('data/manuscript_claims.json',
                             'data/am_carrier_global_results.json',
                             'prem_radial_modes.3.peak_gravimeter_gain_on_dG_over_G',
                             'dimensionless'),
 'plan_tab1_4S0_Q': ('data/manuscript_claims.json',
                     'data/am_carrier_global_results.json',
                     'radial_mode_95CL_bounds.4.Q',
                     'dimensionless'),
 'plan_tab1_4S0_asd': ('data/manuscript_claims.json',
                       'data/am_carrier_global_results.json',
                       'radial_mode_95CL_bounds.4.network_ASD_nm_s2_rtHz',
                       'nm/s^2/rtHz'),
 'plan_tab1_4S0_chi2_all4': ('data/manuscript_claims.json',
                             'data/am_carrier_global_results.json',
                             'radial_mode_95CL_bounds.4.chi2_00_at_nearest_bin_all4',
                             'chi2_df8'),
 'plan_tab1_4S0_chi2_quiet3': ('data/manuscript_claims.json',
                               'data/am_carrier_global_results.json',
                               'radial_mode_95CL_bounds.4.chi2_00_quiet3_df6',
                               'chi2_df6'),
 'plan_tab1_4S0_dg_all4': ('data/manuscript_claims.json',
                           'data/am_carrier_global_results.json',
                           'radial_mode_95CL_bounds.4.dg_straddle_all4_95_pms2',
                           'pm/s^2'),
 'plan_tab1_4S0_dg_quiet3': ('data/manuscript_claims.json',
                             'data/am_carrier_global_results.json',
                             'radial_mode_95CL_bounds.4.dg_quiet3_95_pms2',
                             'pm/s^2'),
 'plan_tab1_4S0_epsG_all4': ('data/manuscript_claims.json',
                             'data/am_carrier_global_results.json',
                             'radial_mode_95CL_bounds.4.eps_G_resonant_all4_95',
                             'dimensionless'),
 'plan_tab1_4S0_epsG_quiet3': ('data/manuscript_claims.json',
                               'data/am_carrier_global_results.json',
                               'radial_mode_95CL_bounds.4.eps_G_resonant_quiet3_95',
                               'dimensionless'),
 'plan_tab1_4S0_freq': ('data/manuscript_claims.json',
                        'data/am_carrier_global_results.json',
                        'radial_mode_95CL_bounds.4.freq_mHz',
                        'mHz'),
 'plan_tab1_4S0_h0_all4': ('data/manuscript_claims.json',
                           'data/am_carrier_global_results.json',
                           'radial_mode_95CL_bounds.4.monopole_strain_h0_all4_95',
                           'dimensionless_strain'),
 'plan_tab1_4S0_h0_quiet3': ('data/manuscript_claims.json',
                             'data/am_carrier_global_results.json',
                             'radial_mode_95CL_bounds.4.monopole_strain_h0_quiet3_95',
                             'dimensionless_strain'),
 'plan_tab1_4S0_mass': ('data/manuscript_claims.json',
                        'data/am_carrier_global_results.json',
                        'radial_mode_95CL_bounds.4.compton_mass_eV',
                        'eV'),
 'plan_tab1_4S0_prem_gain': ('data/manuscript_claims.json',
                             'data/am_carrier_global_results.json',
                             'prem_radial_modes.4.peak_gravimeter_gain_on_dG_over_G',
                             'dimensionless'),
 'plan_tab1_5S0_Q': ('data/manuscript_claims.json',
                     'data/am_carrier_global_results.json',
                     'radial_mode_95CL_bounds.5.Q',
                     'dimensionless'),
 'plan_tab1_5S0_asd': ('data/manuscript_claims.json',
                       'data/am_carrier_global_results.json',
                       'radial_mode_95CL_bounds.5.network_ASD_nm_s2_rtHz',
                       'nm/s^2/rtHz'),
 'plan_tab1_5S0_chi2_all4': ('data/manuscript_claims.json',
                             'data/am_carrier_global_results.json',
                             'radial_mode_95CL_bounds.5.chi2_00_at_nearest_bin_all4',
                             'chi2_df8'),
 'plan_tab1_5S0_chi2_quiet3': ('data/manuscript_claims.json',
                               'data/am_carrier_global_results.json',
                               'radial_mode_95CL_bounds.5.chi2_00_quiet3_df6',
                               'chi2_df6'),
 'plan_tab1_5S0_dg_all4': ('data/manuscript_claims.json',
                           'data/am_carrier_global_results.json',
                           'radial_mode_95CL_bounds.5.dg_straddle_all4_95_pms2',
                           'pm/s^2'),
 'plan_tab1_5S0_dg_quiet3': ('data/manuscript_claims.json',
                             'data/am_carrier_global_results.json',
                             'radial_mode_95CL_bounds.5.dg_quiet3_95_pms2',
                             'pm/s^2'),
 'plan_tab1_5S0_epsG_all4': ('data/manuscript_claims.json',
                             'data/am_carrier_global_results.json',
                             'radial_mode_95CL_bounds.5.eps_G_resonant_all4_95',
                             'dimensionless'),
 'plan_tab1_5S0_epsG_quiet3': ('data/manuscript_claims.json',
                               'data/am_carrier_global_results.json',
                               'radial_mode_95CL_bounds.5.eps_G_resonant_quiet3_95',
                               'dimensionless'),
 'plan_tab1_5S0_freq': ('data/manuscript_claims.json',
                        'data/am_carrier_global_results.json',
                        'radial_mode_95CL_bounds.5.freq_mHz',
                        'mHz'),
 'plan_tab1_5S0_h0_all4': ('data/manuscript_claims.json',
                           'data/am_carrier_global_results.json',
                           'radial_mode_95CL_bounds.5.monopole_strain_h0_all4_95',
                           'dimensionless_strain'),
 'plan_tab1_5S0_h0_quiet3': ('data/manuscript_claims.json',
                             'data/am_carrier_global_results.json',
                             'radial_mode_95CL_bounds.5.monopole_strain_h0_quiet3_95',
                             'dimensionless_strain'),
 'plan_tab1_5S0_mass': ('data/manuscript_claims.json',
                        'data/am_carrier_global_results.json',
                        'radial_mode_95CL_bounds.5.compton_mass_eV',
                        'eV'),
 'plan_tab1_5S0_prem_gain': ('data/manuscript_claims.json',
                             'data/am_carrier_global_results.json',
                             'prem_radial_modes.5.peak_gravimeter_gain_on_dG_over_G',
                             'dimensionless')}

# Source json_path regex -> allowed physical/statistical unit family
SOURCE_PATH_SEMANTIC_UNIT_RULES: tuple[tuple[str, tuple[str, ...]], ...] = (
    ('^dataset_scope\\.n_stations$', ('observatories',)),
    ('^dataset_scope\\.n_channels_including_bfo_dual$', ('channels',)),
    ('^(dataset_scope\\.n_channel_epochs_analyzed|n_ok|\\$count_true:records\\.baro_subtracted)$', ('channel-epochs',)),
    ('^dataset_scope\\.total_station_days$', ('nominal_channel_days',)),
    ('^\\$count_distinct_observatory_epochs:records$', ('observatory-epochs',)),
    ('^records\\.\\d+\\.n_samples$', ('samples',)),
    ('(n_freq_bins$|n_false_edge_outliers_|_bin_drift_)', ('bins',)),
    ('_uHz$', ('uHz',)),
    ('freq_mHz$', ('mHz',)),
    ('compton_mass_eV$', ('eV',)),
    ('_m_s2$', ('m/s^2',)),
    ('_pms2$', ('pm/s^2',)),
    ('_nm_s2_rtHz$', ('nm/s^2/rtHz',)),
    ('_dB$', ('dB',)),
    ('(_df8$|chi2_00_before_injection$|chi2_00_after_35trace_injection$|chi2_NS_before_injection$|chi2_NS_after_35trace_injection$|\\.median_chi2_|chi2_00_at_nearest_bin_all4$)', ('chi2_df8',)),
    ('chi2_00_quiet3_df6$', ('chi2_df6',)),
    ('epoch_chi2_breakdown\\.E\\d{4}$', ('chi2_df2',)),
    ('empirical_coverage_at_claimed_95CL$', ('probability',)),
    ('_power_fraction$', ('fraction',)),
    ('_(improvement_.*_x)$', ('ratio',)),
    ('monopole_strain_h0_', ('dimensionless_strain',)),
    ('(hann_worst_case_halfbin_scallop_included$|\\.Q$|peak_gravimeter_gain_on_dG_over_G$|eps_G_)', ('dimensionless',)),
)

EXPECTED_POST_RENDER_OUTPUTS: tuple[dict[str, Any], ...] = (
    {'expected_height': 2496,
 'expected_width': 3504,
 'output_id': 'planetary_am_carrier_observational_sheet_png',
 'path': 'figures/planetary_am_carrier_observational_sheet.png',
 'reference_bytes': 1320142,
 'reference_sha256': 'a61250bca92b75104912cfe893d9e0e35dbb49519c29452bd70b602bc5329b2c'},
)


class GateRecorder:
    def __init__(self) -> None:
        self.failures: list[tuple[str, str]] = []

    def fail(self, code: str, detail: str) -> None:
        self.failures.append((code, detail))

    def exit_if_failed(self) -> None:
        if self.failures:
            for code, detail in self.failures:
                print(f"PROVENANCE_CLAIM_GATE_FAIL [{code}]: {detail}", file=sys.stderr)
            sys.exit(1)


def fatal_now(code: str, detail: str) -> None:
    print(f"PROVENANCE_CLAIM_GATE_FAIL [{code}]: {detail}", file=sys.stderr)
    sys.exit(1)


def is_number(val: Any) -> bool:
    return isinstance(val, (int, float)) and not isinstance(val, bool)


def canonical_json_sha256(obj: Any) -> str:
    payload = json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def resolve_safe_repo_path(rel_path: str, rec: GateRecorder) -> Path | None:
    if not isinstance(rel_path, str) or not rel_path.strip():
        rec.fail("INVALID_PATH", f"Empty or non-string path: {rel_path!r}")
        return None
    p = Path(rel_path)
    if p.is_absolute() or ".." in p.parts:
        rec.fail("UNSAFE_PATH", f"Path must be relative to repository root without '..': {rel_path!r}")
        return None
    resolved = (REPO_ROOT / p).resolve()
    try:
        resolved.relative_to(REPO_ROOT)
    except ValueError:
        rec.fail("PATH_ESCAPE", f"Path escapes repository root: {rel_path!r}")
        return None
    return resolved


def to_repo_relpath(p: Path) -> str | None:
    try:
        return p.resolve().relative_to(REPO_ROOT).as_posix()
    except ValueError:
        return None


def load_json_file_with_digests(path: Path, label: str) -> tuple[Any, str, str]:
    if not path.exists() or not path.is_file():
        fatal_now("MISSING_FILE", f"{label} does not exist: {path}")
    try:
        raw_bytes = path.read_bytes()
        raw_text = raw_bytes.decode("utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        fatal_now("UNREADABLE_FILE", f"Cannot read UTF-8 {label} ({path}): {exc}")
    try:
        obj = json.loads(raw_text)
    except json.JSONDecodeError as exc:
        fatal_now("INVALID_JSON", f"Malformed JSON in {label} ({path}): {exc}")
    return obj, hashlib.sha256(raw_bytes).hexdigest(), canonical_json_sha256(obj)


def infer_semantic_allowed_units(json_path: str) -> set[str]:
    allowed: set[str] = set()
    for pattern, unit_tuple in SOURCE_PATH_SEMANTIC_UNIT_RULES:
        if re.search(pattern, json_path):
            allowed.update(unit_tuple)
    return allowed


def resolve_json_path(doc: Any, expr: str, source_file: str) -> tuple[Any, str | None]:
    if not isinstance(expr, str) or not expr.strip():
        return None, f"Empty json_path for {source_file}"

    if expr == "$count_true:records.baro_subtracted":
        if not isinstance(doc, dict) or not isinstance(doc.get("records"), list):
            return None, f"{expr} requires list at 'records' in {source_file}"
        return sum(1 for r in doc["records"] if isinstance(r, dict) and r.get("baro_subtracted") is True), None

    if expr == "$count_distinct_observatory_epochs:records":
        if not isinstance(doc, dict) or not isinstance(doc.get("records"), list):
            return None, f"{expr} requires list at 'records' in {source_file}"
        pairs = set()
        for r in doc["records"]:
            if not isinstance(r, dict) or "epoch" not in r or "station_id" not in r:
                return None, f"Malformed record in {source_file} for {expr}"
            obs = ".".join(str(r["station_id"]).split(".")[:2])
            pairs.add((str(r["epoch"]), obs))
        return len(pairs), None

    cur = doc
    for part in expr.split("."):
        if isinstance(cur, list):
            if not part.isdigit():
                return None, f"Expected integer list index at '{part}' in '{expr}' ({source_file})"
            idx = int(part)
            if idx < 0 or idx >= len(cur):
                return None, f"Index {idx} out of range in '{expr}' ({source_file})"
            cur = cur[idx]
        elif isinstance(cur, dict):
            if part not in cur:
                return None, f"Key '{part}' missing in '{expr}' ({source_file})"
            cur = cur[part]
        else:
            return None, f"Cannot traverse '{part}' on scalar in '{expr}' ({source_file})"
    return cur, None


def verify_manifest(manifest_path: Path, rec: GateRecorder) -> tuple[dict[str, dict[str, Any]], list[str], str]:
    manifest, actual_file_sha, actual_canon_sha = load_json_file_with_digests(manifest_path, "provenance manifest")
    rel_m = to_repo_relpath(manifest_path)
    if rel_m != AUTHORIZED_MANIFEST_RELPATH:
        rec.fail(
            "UNAPPROVED_MANIFEST_PATH",
            f"Manifest path {str(manifest_path)!r} (rel={rel_m!r}) != authorized {AUTHORIZED_MANIFEST_RELPATH!r}",
        )

    if actual_file_sha != AUTHORIZED_MANIFEST_FILE_SHA256 or actual_canon_sha != AUTHORIZED_MANIFEST_CANONICAL_SHA256:
        rec.fail(
            "AUTHORIZED_MANIFEST_DIGEST_MISMATCH",
            f"provenance_manifest.json digest mismatch (file_sha={actual_file_sha} vs {AUTHORIZED_MANIFEST_FILE_SHA256}; "
            f"canonical_sha={actual_canon_sha} vs {AUTHORIZED_MANIFEST_CANONICAL_SHA256})",
        )

    if not isinstance(manifest, dict):
        fatal_now("INVALID_MANIFEST_SCHEMA", "Root of provenance manifest must be a JSON object")

    if manifest.get("repository") != EXPECTED_REPOSITORY:
        rec.fail(
            "REPOSITORY_ID_MISMATCH",
            f"Manifest repository={manifest.get('repository')!r} != expected {EXPECTED_REPOSITORY!r}",
        )

    scope_statement = manifest.get("scope_statement")
    if not isinstance(scope_statement, str) or not scope_statement.strip():
        rec.fail("MISSING_SCOPE_STATEMENT", "provenance_manifest.json must declare a non-empty 'scope_statement'")
        scope_statement = ""

    limitations = manifest.get("unbundled_inputs_and_limitations")
    if not isinstance(limitations, list) or not limitations or not all(
        isinstance(item, str) and item.strip() for item in limitations
    ):
        rec.fail(
            "MISSING_LIMITATIONS_SECTION",
            "provenance_manifest.json must declare a non-empty 'unbundled_inputs_and_limitations' string list",
        )
        limitations = []

    artifacts = manifest.get("tracked_artifacts")
    if not isinstance(artifacts, list) or not artifacts:
        rec.fail("EMPTY_MANIFEST_ARTIFACTS", "provenance_manifest.json must contain non-empty 'tracked_artifacts'")
        artifacts = []

    verified_by_path: dict[str, dict[str, Any]] = {}
    seen_ids: dict[str, str] = {}

    for idx, entry in enumerate(artifacts):
        if not isinstance(entry, dict):
            rec.fail("INVALID_ARTIFACT_ENTRY", f"Artifact index {idx} is not an object")
            continue
        missing_keys = REQUIRED_ARTIFACT_KEYS - set(entry.keys())
        if missing_keys:
            rec.fail("MISSING_ARTIFACT_KEYS", f"Artifact index {idx} missing keys: {sorted(missing_keys)}")
            continue

        aid = entry["artifact_id"]
        rel_path = entry["path"]
        exp_bytes = entry["bytes"]
        exp_sha = entry["sha256"]

        if not isinstance(aid, str) or not aid.strip() or aid in seen_ids:
            rec.fail("DUPLICATE_OR_INVALID_ARTIFACT_ID", f"Invalid or duplicate artifact_id: {aid!r}")
            continue
        seen_ids[aid] = rel_path

        if aid not in REQUIRED_ARTIFACT_IDS_AND_PATHS:
            rec.fail("UNAPPROVED_EXTRA_ARTIFACT_ID", f"Artifact ID '{aid}' is not in REQUIRED_ARTIFACT_IDS_AND_PATHS")
        elif REQUIRED_ARTIFACT_IDS_AND_PATHS[aid] != rel_path:
            rec.fail(
                "ARTIFACT_PATH_PIN_MISMATCH",
                f"Artifact '{aid}' path '{rel_path}' != required '{REQUIRED_ARTIFACT_IDS_AND_PATHS[aid]}'",
            )

        if rel_path in verified_by_path:
            rec.fail("DUPLICATE_ARTIFACT_PATH", f"Duplicate path in provenance manifest: {rel_path!r}")
            continue

        if not isinstance(exp_bytes, int) or isinstance(exp_bytes, bool) or exp_bytes < 0:
            rec.fail("INVALID_EXPECTED_BYTES", f"Invalid byte size for {rel_path}: {exp_bytes!r}")
            continue

        if (
            not isinstance(exp_sha, str)
            or len(exp_sha) != 64
            or any(ch not in "0123456789abcdef" for ch in exp_sha)
        ):
            rec.fail("INVALID_EXPECTED_SHA256", f"Invalid lowercase hex SHA-256 for {rel_path}: {exp_sha!r}")
            continue

        target = resolve_safe_repo_path(rel_path, rec)
        if target is None:
            continue
        if not target.exists() or not target.is_file():
            rec.fail("MISSING_FILE", f"Tracked artifact missing on disk: {rel_path}")
            continue
        try:
            data = target.read_bytes()
        except OSError as exc:
            rec.fail("UNREADABLE_FILE", f"Tracked artifact unreadable ({rel_path}): {exc}")
            continue

        actual_bytes = len(data)
        if actual_bytes != exp_bytes:
            rec.fail(
                "BYTE_SIZE_MISMATCH",
                f"{rel_path}: expected {exp_bytes} bytes, found {actual_bytes} bytes",
            )

        actual_sha = hashlib.sha256(data).hexdigest()
        if actual_sha != exp_sha:
            rec.fail(
                "SHA256_MISMATCH",
                f"{rel_path}: expected sha256={exp_sha}, found sha256={actual_sha}",
            )

        verified_by_path[rel_path] = entry

    # Enforce complete required artifact inventory (catches deletion from manifest + disk simultaneously!):
    for req_aid, req_rel_path in REQUIRED_ARTIFACT_IDS_AND_PATHS.items():
        if req_aid not in seen_ids:
            rec.fail(
                "MISSING_REQUIRED_ARTIFACT_ID",
                f"Required artifact '{req_aid}' ({req_rel_path}) missing from provenance_manifest.json",
            )
            req_target = REPO_ROOT / req_rel_path
            if not req_target.exists() or not req_target.is_file():
                rec.fail(
                    "MISSING_REQUIRED_ARTIFACT_FILE",
                    f"Required artifact '{req_aid}' ({req_rel_path}) was also deleted from disk",
                )

    return verified_by_path, limitations, scope_statement


def verify_claims_files(
    claims_paths: list[Path],
    verified_by_path: dict[str, dict[str, Any]],
    rec: GateRecorder,
) -> int:
    if not claims_paths:
        rec.fail("NO_CLAIMS_FILES", "At least one --claims JSON file must be supplied")
        return 0

    supplied_by_rel: dict[str, Path] = {}
    for cp in claims_paths:
        rel_c = to_repo_relpath(cp)
        if rel_c is None or rel_c not in AUTHORIZED_CLAIMS_FILES_SHA256:
            rec.fail(
                "UNAPPROVED_CLAIMS_FILE",
                f"Claims file {str(cp)!r} (rel={rel_c!r}) not in authorized set {sorted(AUTHORIZED_CLAIMS_FILES_SHA256)}",
            )
        else:
            supplied_by_rel[rel_c] = cp

    for req_crel in AUTHORIZED_CLAIMS_FILES_SHA256:
        if req_crel not in supplied_by_rel:
            rec.fail("MISSING_AUTHORIZED_CLAIMS_FILE", f"Required claims file '{req_crel}' was not supplied")

    json_cache: dict[str, Any] = {}
    seen_claim_ids: set[str] = set()
    total_claims = 0

    for cp in claims_paths:
        rel_c = to_repo_relpath(cp)
        doc, actual_f_sha, actual_c_sha = load_json_file_with_digests(cp, f"claims file {cp.name}")
        if rel_c in AUTHORIZED_CLAIMS_FILES_SHA256:
            exp_f_sha, exp_c_sha = AUTHORIZED_CLAIMS_FILES_SHA256[rel_c]
            if actual_f_sha != exp_f_sha or actual_c_sha != exp_c_sha:
                rec.fail(
                    "AUTHORIZED_CLAIMS_DIGEST_MISMATCH",
                    f"{rel_c} digest mismatch (file_sha={actual_f_sha} vs {exp_f_sha}; "
                    f"canonical_sha={actual_c_sha} vs {exp_c_sha})",
                )

        if not isinstance(doc, dict):
            rec.fail("INVALID_CLAIMS_SCHEMA", f"Claims root must be an object in {cp}")
            continue
        scope_note = doc.get("scope_note")
        if not isinstance(scope_note, str) or not scope_note.strip():
            rec.fail("MISSING_CLAIMS_SCOPE_NOTE", f"Claims file {cp.name} must declare a non-empty 'scope_note'")
        claims = doc.get("claims")
        if not isinstance(claims, list) or not claims:
            rec.fail("EMPTY_CLAIMS_LIST", f"Claims file {cp} must declare a non-empty 'claims' list")
            continue

        for idx, claim in enumerate(claims):
            if not isinstance(claim, dict):
                rec.fail("INVALID_CLAIM_ENTRY", f"Claim index {idx} in {cp.name} is not an object")
                continue
            missing = REQUIRED_CLAIM_KEYS - set(claim.keys())
            if missing:
                rec.fail(
                    "MISSING_CLAIM_KEYS",
                    f"Claim index {idx} in {cp.name} missing required keys: {sorted(missing)}",
                )
                continue

            cid = claim["claim_id"]
            if not isinstance(cid, str) or not cid.strip() or cid in seen_claim_ids:
                rec.fail("DUPLICATE_OR_INVALID_CLAIM_ID", f"Invalid or duplicate claim_id: {cid!r}")
                continue
            seen_claim_ids.add(cid)

            bad_field = False
            for str_field in ("manuscript_location", "source_file", "json_path", "units", "evidence_tier"):
                if not isinstance(claim[str_field], str) or not claim[str_field].strip():
                    rec.fail("INVALID_CLAIM_FIELD", f"Claim '{cid}' has empty/non-string '{str_field}'")
                    bad_field = True
            if bad_field:
                continue

            # 1. Pinned inventory + canonical unit & source-binding check:
            if cid not in REQUIRED_CLAIM_IDS_AND_UNITS:
                rec.fail("UNAPPROVED_EXTRA_CLAIM_ID", f"Claim '{cid}' is not in REQUIRED_CLAIM_IDS_AND_UNITS")
            else:
                exp_crel, exp_src, exp_jpath, exp_unit = REQUIRED_CLAIM_IDS_AND_UNITS[cid]
                if rel_c is not None and rel_c != exp_crel:
                    rec.fail("CLAIM_FILE_MISMATCH", f"Claim '{cid}' found in '{rel_c}', expected '{exp_crel}'")
                if claim["source_file"] != exp_src or claim["json_path"] != exp_jpath:
                    rec.fail(
                        "CLAIM_SOURCE_BINDING_MISMATCH",
                        f"Claim '{cid}' bound to {claim['source_file']}:{claim['json_path']}, "
                        f"expected {exp_src}:{exp_jpath}",
                    )
                if claim["units"] != exp_unit:
                    rec.fail(
                        "SEMANTIC_UNIT_MISMATCH",
                        f"Claim '{cid}' has units={claim['units']!r}, expected canonical unit {exp_unit!r}",
                    )

            # 2. Independent source-key / physical-unit-family semantic rule check:
            allowed_sem_units = infer_semantic_allowed_units(claim["json_path"])
            if not allowed_sem_units:
                rec.fail(
                    "UNMAPPED_SEMANTIC_UNIT_PATH",
                    f"Claim '{cid}' json_path={claim['json_path']!r} matched no semantic unit rule",
                )
            elif claim["units"] not in allowed_sem_units:
                rec.fail(
                    "SEMANTIC_UNIT_MISMATCH",
                    f"Claim '{cid}' units={claim['units']!r} violates semantic unit family "
                    f"{sorted(allowed_sem_units)} for json_path={claim['json_path']!r}",
                )

            tier = claim["evidence_tier"]
            if tier not in ALLOWED_EVIDENCE_TIERS:
                rec.fail(
                    "INVALID_EVIDENCE_TIER",
                    f"Claim '{cid}' has unsupported evidence_tier={tier!r}; allowed={sorted(ALLOWED_EVIDENCE_TIERS)}",
                )

            src_rel = claim["source_file"]
            if src_rel not in verified_by_path:
                rec.fail(
                    "UNPINNED_CLAIM_SOURCE",
                    f"Claim '{cid}' references '{src_rel}', which is not hash-verified in provenance_manifest.json",
                )
                continue

            abs_tol = claim["abs_tol"]
            if not is_number(abs_tol) or not math.isfinite(float(abs_tol)) or float(abs_tol) < 0.0:
                rec.fail("INVALID_ABS_TOL", f"Claim '{cid}' has invalid abs_tol={abs_tol!r}")
                continue

            if src_rel not in json_cache:
                src_path = resolve_safe_repo_path(src_rel, rec)
                if src_path is None:
                    continue
                json_cache[src_rel], _, _ = load_json_file_with_digests(src_path, f"claim source {src_rel}")

            actual, path_err = resolve_json_path(json_cache[src_rel], claim["json_path"], src_rel)
            if path_err is not None:
                rec.fail("JSON_PATH_NOT_FOUND", f"Claim '{cid}': {path_err}")
                continue

            expected = claim["expected_value"]
            if is_number(expected):
                if not math.isfinite(float(expected)):
                    rec.fail("NONFINITE_EXPECTED_VALUE", f"Claim '{cid}' expected_value is non-finite")
                    continue
                if not is_number(actual) or not math.isfinite(float(actual)):
                    rec.fail(
                        "CLAIM_TYPE_MISMATCH",
                        f"Claim '{cid}' expected numeric value {expected!r}, found {actual!r}",
                    )
                    continue
                diff = abs(float(actual) - float(expected))
                if diff > float(abs_tol):
                    rec.fail(
                        "CLAIM_VALUE_MISMATCH",
                        f"Claim '{cid}' ({claim['manuscript_location']}): "
                        f"source={src_rel}:{claim['json_path']} actual={actual!r} vs expected={expected!r} "
                        f"(|diff|={diff:.6e} > abs_tol={float(abs_tol):.6e} [{claim['units']}])",
                    )
            else:
                if float(abs_tol) != 0.0:
                    rec.fail("NONZERO_TOL_FOR_EXACT_CLAIM", f"Non-numeric claim '{cid}' must set abs_tol=0.0")
                if actual != expected:
                    rec.fail(
                        "CLAIM_VALUE_MISMATCH",
                        f"Claim '{cid}' ({claim['manuscript_location']}): actual={actual!r} != expected={expected!r}",
                    )

            total_claims += 1

    # Enforce complete required claim inventory (catches deletion of any required claim!):
    for req_cid, (req_crel, req_src, req_jpath, _) in REQUIRED_CLAIM_IDS_AND_UNITS.items():
        if req_cid not in seen_claim_ids:
            rec.fail(
                "MISSING_REQUIRED_CLAIM_ID",
                f"Required claim '{req_cid}' ({req_crel} -> {req_src}:{req_jpath}) missing from claims input",
            )

    return total_claims


def verify_post_render_outputs(strict_post_sha256: bool, rec: GateRecorder) -> list[str]:
    post_summaries: list[str] = []
    for spec in EXPECTED_POST_RENDER_OUTPUTS:
        rel_p = spec["path"]
        target = resolve_safe_repo_path(rel_p, rec)
        if target is None:
            continue
        if not target.exists() or not target.is_file():
            rec.fail("POST_OUTPUT_MISSING", f"Expected regenerated output missing on disk: {rel_p}")
            continue
        try:
            raw = target.read_bytes()
        except OSError as exc:
            rec.fail("POST_OUTPUT_UNREADABLE", f"Cannot read regenerated output {rel_p}: {exc}")
            continue

        if len(raw) < 36 or raw[:8] != b"\x89PNG\r\n\x1a\n":
            rec.fail("POST_OUTPUT_INVALID_PNG", f"{rel_p} lacks valid 8-byte PNG signature")
            continue
        ihdr_len, ihdr_type = struct.unpack(">I4s", raw[8:16])
        if ihdr_type != b"IHDR" or ihdr_len != 13:
            rec.fail("POST_OUTPUT_INVALID_PNG", f"{rel_p} lacks valid 13-byte IHDR chunk")
            continue
        width, height = struct.unpack(">II", raw[16:24])
        if raw[-12:] != b"\x00\x00\x00\x00IEND\xaeB`\x82":
            rec.fail("POST_OUTPUT_INVALID_PNG", f"{rel_p} lacks valid PNG IEND trailer (truncated render)")
            continue

        exp_w = spec["expected_width"]
        exp_h = spec["expected_height"]
        if (width, height) != (exp_w, exp_h):
            rec.fail(
                "POST_OUTPUT_DIMENSION_MISMATCH",
                f"{rel_p} pixel dimensions {width}x{height} != expected {exp_w}x{exp_h}",
            )
            continue

        actual_sha = hashlib.sha256(raw).hexdigest()
        ref_sha = spec["reference_sha256"]
        exact_match = actual_sha == ref_sha
        if strict_post_sha256 and not exact_match:
            rec.fail(
                "POST_OUTPUT_SHA256_MISMATCH",
                f"{rel_p} sha256={actual_sha} != reference_sha256={ref_sha}",
            )
        note = (
            "EXACT_REFERENCE_SHA256_MATCH"
            if exact_match
            else f"POST_RENDER_NONDETERMINISM_NOTICE (reference_sha256={ref_sha})"
        )
        post_summaries.append(
            f"{rel_p}: valid PNG {width}x{height}, bytes={len(raw)}, sha256={actual_sha} [{note}]"
        )
    return post_summaries


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Fail-closed pinned-inventory SHA-256 provenance, semantic-unit, and post-output verifier."
    )
    parser.add_argument(
        "--manifest",
        default=AUTHORIZED_MANIFEST_RELPATH,
        help=f"Relative or absolute path to {AUTHORIZED_MANIFEST_RELPATH}",
    )
    parser.add_argument(
        "--claims",
        action="append",
        help="Relative or absolute path to an authorized manuscript claims JSON file (repeatable)",
    )
    parser.add_argument(
        "--phase",
        choices=("pre", "post"),
        default="pre",
        help="Verification phase: 'pre' (inputs, scripts & pinned claims) or 'post' (re-verify inputs + rendered PNGs)",
    )
    parser.add_argument(
        "--strict-post-sha256",
        action="store_true",
        help="Require exact byte-level SHA-256 match on regenerated PNGs in --phase post (local same-font pin)",
    )
    args = parser.parse_args()

    manifest_path = Path(args.manifest)
    if not manifest_path.is_absolute():
        manifest_path = (REPO_ROOT / manifest_path).resolve()

    raw_claims = args.claims if args.claims else list(AUTHORIZED_CLAIMS_FILES_SHA256.keys())
    claims_paths: list[Path] = []
    for raw_cp in raw_claims:
        cp = Path(raw_cp)
        if not cp.is_absolute():
            cp = (REPO_ROOT / cp).resolve()
        claims_paths.append(cp)

    rec = GateRecorder()
    verified_by_path, limitations, scope_statement = verify_manifest(manifest_path, rec)
    total_claims = verify_claims_files(claims_paths, verified_by_path, rec)
    post_summaries: list[str] = []
    if args.phase == "post":
        post_summaries = verify_post_render_outputs(args.strict_post_sha256, rec)

    rec.exit_if_failed()

    print("========================================================================")
    print(f"PROVENANCE, PINNED INVENTORY & SEMANTIC CLAIM-LOCK ({args.phase.upper()}): PASS")
    print(f"  Verified pinned artifacts (SHA-256 + byte size):  {len(verified_by_path)} / {len(REQUIRED_ARTIFACT_IDS_AND_PATHS)}")
    print(f"  Verified pinned claims (value + semantic units):  {total_claims} / {len(REQUIRED_CLAIM_IDS_AND_UNITS)}")
    if args.phase == "post":
        print(f"  Reconciled post-regeneration PNG outputs:         {len(post_summaries)} / {len(EXPECTED_POST_RENDER_OUTPUTS)}")
        for ps in post_summaries:
            print(f"    * {ps}")
    print(f"  Bounded claim scope: all declared, source-mapped numerical statistics in the pinned inventory")
    print("                       (not an assertion of exhaustive prose coverage or physical raw-waveform/hardware validation).")
    print(f"  Scope statement: {scope_statement}")
    print("  UNBUNDLED INPUTS & SCOPE LIMITATIONS (NOT VERIFIED IN CI):")
    for idx, item in enumerate(limitations, start=1):
        print(f"    [{idx}] {item}")
    print("========================================================================")


if __name__ == "__main__":
    main()
