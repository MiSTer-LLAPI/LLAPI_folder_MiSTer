# SPDX-License-Identifier: GPL-2.0-or-later
"""The one reviewed, behavior-preserving native scaler expression change."""

ASCAL_ORIGINAL_GUARD = b"IF o_vcpt_pre3+1>=o_vtotal THEN"
ASCAL_REVIEWED_GUARD = b"IF o_vcpt_pre3>=o_vtotal-1 THEN"


def reviewed_ascal_source(upstream):
    """Return exact upstream bytes with only the reviewed counter comparison."""
    if upstream.count(ASCAL_ORIGINAL_GUARD) != 1 or ASCAL_REVIEWED_GUARD in upstream:
        raise ValueError("Pinned upstream does not contain the unique original scaler guard")
    return upstream.replace(ASCAL_ORIGINAL_GUARD, ASCAL_REVIEWED_GUARD, 1)
