#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Require the reviewed Vectrex source to match the live official master ref."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess

UPSTREAM_REPOSITORY = "MiSTer-devel/Vectrex_MiSTer"
UPSTREAM_REF = "refs/heads/master"
UPSTREAM_SHA = "33a82999e2ffaede20e50693db469bf9b0f57705"
REVIEWED_SOURCE_CANDIDATE = "d8612f8538111d60fedd66938c3c47a67ccfccf2"
REMOTE_URL = "https://github.com/" + UPSTREAM_REPOSITORY + ".git"
QUERY_TIMEOUT_SECONDS = 45


def latest_upstream_evidence(manifest):
    """Query the remote now; an unavailable or changed ref is a rejection."""
    manifest = Path(manifest)
    result = {
        "schema_version": 1, "accepted": False, "manifest": str(manifest),
        "upstream_repository": UPSTREAM_REPOSITORY, "ref": UPSTREAM_REF,
        "remote": REMOTE_URL, "reviewed_upstream_commit": UPSTREAM_SHA,
        "reviewed_source_candidate": REVIEWED_SOURCE_CANDIDATE,
        "reviewed_candidate_role": "Historical local source review, not an ancestry requirement",
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "observed_upstream_commit": None,
        "timeout_seconds": QUERY_TIMEOUT_SECONDS,
        "command": ["git", "ls-remote", "--exit-code", "--refs", REMOTE_URL, UPSTREAM_REF],
    }
    try:
        raw = manifest.read_bytes()
        result["manifest_sha256"] = hashlib.sha256(raw).hexdigest()
        declared = json.loads(raw)
        if not isinstance(declared, dict):
            raise ValueError("UPSTREAM.json must contain a provenance object")
        expected = {
            "schema_version": 1, "upstream_repository": UPSTREAM_REPOSITORY,
            "upstream_branch": "master", "upstream_commit": UPSTREAM_SHA,
            "driver_version": "1.2",
            "reviewed_source_candidate": REVIEWED_SOURCE_CANDIDATE,
            "default_llapi_enabled": True,
        }
        result["declared_provenance"] = {key: declared.get(key) for key in expected}
        for key, value in expected.items():
            if declared.get(key) != value:
                raise ValueError(f"UPSTREAM.json {key} differs from the reviewed build provenance")
        # A hard-coded public remote prevents local remote configuration or a
        # changed manifest from silently checking a different upstream. No
        # cached ref or stale checkout is accepted when this query fails.
        environment = dict(os.environ, GIT_TERMINAL_PROMPT="0", GCM_INTERACTIVE="never")
        query = subprocess.run(result["command"], capture_output=True, text=True,
                               timeout=QUERY_TIMEOUT_SECONDS, env=environment)
        result.update(returncode=query.returncode, stdout=query.stdout, stderr=query.stderr)
        if query.returncode != 0:
            raise RuntimeError("Cannot verify the live MiSTer-devel master ref; the remote query failed")
        match = re.fullmatch(r"([0-9a-f]{40})\s+" + re.escape(UPSTREAM_REF), query.stdout.strip())
        if not match:
            raise ValueError("The remote query did not return exactly one valid master commit")
        observed = match.group(1)
        result["observed_upstream_commit"] = observed
        if observed != declared["upstream_commit"]:
            raise RuntimeError(
                f"Official master changed to {observed}; UPSTREAM.json records {declared['upstream_commit']}. "
                "Integrate and revalidate the latest upstream before compiling.")
        result["accepted"] = True
    except subprocess.TimeoutExpired:
        result["error"] = f"The live upstream query exceeded {QUERY_TIMEOUT_SECONDS} seconds"
    except (OSError, ValueError, RuntimeError) as exc:
        result["error"] = str(exc)
    result["finished_at"] = datetime.now(timezone.utc).isoformat()
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=Path(__file__).resolve().parents[1] / "UPSTREAM.json")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        # Preserve evidence from earlier attempts instead of overwriting it.
        with args.output.open("x") as stream:
            result = latest_upstream_evidence(args.manifest)
            stream.write(json.dumps(result, indent=2, allow_nan=False) + "\n")
    except OSError as exc:
        print(str(exc), flush=True)
        return 1
    print(json.dumps(result, allow_nan=False), flush=True)
    return 0 if result["accepted"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
