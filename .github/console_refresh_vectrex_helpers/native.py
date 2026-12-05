# SPDX-License-Identifier: GPL-2.0-or-later
"""The two exact reviewed, behavior-preserving native scaler substitutions."""
import json

ASCAL_ORIGINAL_GUARD = b"IF o_vcpt_pre3+1>=o_vtotal THEN"
ASCAL_REVIEWED_GUARD = b"IF o_vcpt_pre3>=o_vtotal-1 THEN"
ASCAL_ORIGINAL_HACC = b"o_hacc_next<=(dif_v + 2*o_ihsize + (4*OHRESH)) MOD (4*OHRESH);"
ASCAL_REVIEWED_HACC = b"o_hacc_next<=(o_hacc_next + (2*o_ihsize - 2*o_hsize) + (4*OHRESH)) MOD (4*OHRESH);"

LOGIC_TIMING_CANDIDATE = {
    "placement_seed": 2,
    "previous_placement_seed": 3,
    "parent_source_commit": "8bfa127fb07f80fa771fc6241d175114c44d41b8",
    "parent_source_tree": "93845304e15355205b941a04fb7419a5a1b72b74",
    "parent_run_id": 47498487154,
    "parent_timing_accepted": False,
    "measured_seed2_source_commit": "ee6722a878ad74eaae170a1fe2ac9c934a24c14d",
    "measured_seed2_source_tree": "988ea889044aaf937c94815d9429d42b63bc929c",
    "measured_seed2_run_id": 47494118393,
    "rtl_scope": "Only sCOPY ELSE o_hacc_next modular RHS reassociation; retain the reviewed vertical counter guard",
    "qsf_scope": "Explicitly revert the failed seed 3 to the measured seed 2; every other QSF byte preserved",
    "clocks_sdc_latency_and_priorities_changed": False,
    "polyphase_and_framebuffer_changed": False,
    "acceptance_thresholds_changed": False,
    "automatic_seed_sweep": False,
    "result": "pending_new_build",
}


def reviewed_logic_manifest(manifest):
    """Reject contradictory current-candidate provenance, including bool/int aliases."""
    actual = json.dumps(manifest.get("logic_timing_candidate"), sort_keys=True, allow_nan=False)
    expected = json.dumps(LOGIC_TIMING_CANDIDATE, sort_keys=True, allow_nan=False)
    if actual != expected:
        raise ValueError("Manifest does not declare the exact reviewed hacc candidate on restored seed 2")
    previous = manifest.get("placement_retry", {})
    if previous.get("seed") != 3 or previous.get("result") != "failed_timing":
        raise ValueError("The preceding seed-3 placement failure must remain explicit")


def reviewed_ascal_source(upstream):
    """Return exact upstream bytes with only the reviewed guard and modular RHS."""
    if upstream.count(ASCAL_ORIGINAL_GUARD) != 1 or ASCAL_REVIEWED_GUARD in upstream:
        raise ValueError("Pinned upstream does not contain the unique original scaler guard")
    if upstream.count(ASCAL_ORIGINAL_HACC) != 1 or ASCAL_REVIEWED_HACC in upstream:
        raise ValueError("Pinned upstream does not contain the unique original modular hacc RHS")
    return upstream.replace(ASCAL_ORIGINAL_GUARD, ASCAL_REVIEWED_GUARD, 1).replace(
        ASCAL_ORIGINAL_HACC, ASCAL_REVIEWED_HACC, 1)
