# SPDX-License-Identifier: GPL-2.0-or-later
"""Fail-closed readers for original Quartus Vectrex build evidence."""
import hashlib
import math
from pathlib import Path
import re

TIMING_CATEGORIES = {"setup", "hold", "recovery", "removal", "minimum pulse width"}
TIMING_FAILURE_MESSAGE = "Critical Warning (332148): Timing requirements not met"
EXPECTED_CORNERS = {
    f"{speed} 1100mV {temperature}C Model"
    for speed in ("Slow", "Fast") for temperature in (-40, 100)
}
REQUIRED_SDC = {"sys/sys_top.sdc", "Vectrex.sdc", "llapi/constraints.sdc"}
REQUIRED_NETLIST_FILES = {
    "llapi/rtl/llapi_protocol.sv", "llapi/rtl/llapi_controller_port.sv",
    "llapi/rtl/llapi_snapshot_cdc.sv", "llapi/rtl/vectrex_llapi_bridge.sv",
    "llapi/rtl/vectrex_llapi_decode.sv",
}


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def fresh_file(path, started_ns):
    path = Path(path)
    return path.is_file() and path.stat().st_size > 0 and path.stat().st_mtime_ns >= started_ns


def read_report(path, started_ns):
    if not fresh_file(path, started_ns):
        raise ValueError(f"Missing, empty or stale report: {path}")
    return Path(path).read_text(errors="replace")


def finite_number(text):
    value = float(text)
    if not math.isfinite(value):
        raise ValueError("Non-finite timing value")
    return value


def timing_evidence(path, started_ns, multicorner=False):
    result = {"accepted": False, "report": str(path), "multicorner": multicorner,
              "required_categories": sorted(TIMING_CATEGORIES)}
    try:
        raw = read_report(path, started_ns)
        result["report_sha256"] = sha256(path)
        result["timing_failure_messages"] = [line.strip() for line in raw.splitlines()
                                             if line.strip() == TIMING_FAILURE_MESSAGE]
        rows = [(kind.lower().strip(), finite_number(number)) for kind, number in re.findall(
            r"Worst-case ([A-Za-z ]+?) slack is\s+(\S+)", raw)]
        if TIMING_CATEGORIES - {kind for kind, _ in rows}:
            raise ValueError("Missing one or more of the five global timing categories")
        result["reported_global_rows"] = rows
        result["worst_slack_ns"] = {
            kind: min(value for category, value in rows if category == kind)
            for kind in sorted(TIMING_CATEGORIES)
        }
        all_nonnegative = all(value >= 0 for _, value in rows)
        if multicorner:
            corners = {}
            current = None
            for line in raw.splitlines():
                heading = re.fullmatch(
                    r"\s*;\s*(.+? Model) (Setup|Hold|Recovery|Removal|Minimum Pulse Width) Summary\s*;\s*",
                    line, re.I)
                if heading:
                    corner, category = heading.group(1).strip(), heading.group(2).lower()
                    current = corners.setdefault(corner, {}).setdefault(category, [])
                    continue
                if not line.strip():
                    current = None
                if current is None or not line.lstrip().startswith(";"):
                    continue
                cells = [part.strip() for part in line.strip().strip(";").split(";")]
                if len(cells) != 3 or cells[1].lower() == "slack":
                    continue
                slack, tns = finite_number(cells[1]), finite_number(cells[2])
                current.append({"clock": cells[0], "slack_ns": slack, "end_point_tns_ns": tns})
                all_nonnegative &= slack >= 0 and tns >= 0
            result["expected_corners"] = sorted(EXPECTED_CORNERS)
            result["corners"] = corners
            if EXPECTED_CORNERS - corners.keys():
                raise ValueError("Incomplete slow/fast, -40C/100C multicorner coverage")
            for corner, categories in corners.items():
                if TIMING_CATEGORIES - categories.keys() or any(not values for values in categories.values()):
                    raise ValueError(f"Missing or empty timing category for {corner}")
        result["accepted"] = bool(all_nonnegative) and not result["timing_failure_messages"]
        if not all_nonnegative:
            result["error"] = "At least one reported slack or TNS is negative"
        elif result["timing_failure_messages"]:
            result["error"] = "Quartus reports unmet timing requirements (332148)"
    except (OSError, ValueError) as exc:
        result["error"] = str(exc)
    return result


def constraints_evidence(path, started_ns):
    result = {"accepted": False, "report": str(path), "required_sdc": sorted(REQUIRED_SDC)}
    try:
        raw = read_report(path, started_ns)
        rows = {}
        in_table = False
        for line in raw.splitlines():
            if re.fullmatch(r"\s*;\s*SDC File List\s*;\s*", line):
                in_table = True
                continue
            if in_table and not line.strip():
                in_table = False
            if in_table and line.lstrip().startswith(";"):
                cells = [part.strip() for part in line.strip().strip(";").split(";")]
                if len(cells) >= 3 and cells[0].lower().endswith(".sdc"):
                    rows[cells[0].removeprefix("./")] = cells[1]
        result["sdc_status"] = rows
        messages = [line.strip() for line in raw.splitlines() if re.search(
            r"(?:Error|Warning|Info)(?:\s*\(\d+\))?:.*(?:SDC|constraint|false.path|unconstrained|ignored|LLAPI CDC)", line, re.I)]
        result["constraint_messages"] = messages
        # This exact message reports timing failure, not failure to read/apply an
        # SDC. timing_evidence retains it and rejects timing; all other critical
        # warnings and every error remain fatal here.
        fatal = [line.strip() for line in raw.splitlines() if re.match(
            r"\s*(?:Error|Critical Warning)(?:\s*\(\d+\))?:", line)
            and line.strip() != TIMING_FAILURE_MESSAGE]
        # A successfully read SDC is not enough if one of its LLAPI queries or
        # physical constraints was subsequently ignored.
        fatal += [line for line in messages if re.search(r"llapi|mailbox|holding\[", line, re.I)
                  and re.search(r"ignored|not found|empty|missing|invalid|failed|ambiguous", line, re.I)]
        result["fatal_messages"] = sorted(set(fatal))
        result["report_sha256"] = sha256(path)
        if REQUIRED_SDC - rows.keys():
            raise ValueError("A required native or LLAPI SDC file is missing from the actual STA report")
        if any(status != "OK" for status in rows.values()):
            raise ValueError("At least one reported SDC file was not read successfully")
        if fatal:
            raise ValueError("Timing analysis reports constraint errors or ignored LLAPI constraints")
        result["accepted"] = True
        result["physical_cdc_accepted"] = False
        result["note"] = "Reading scoped net constraints does not prove full-path physical CDC timing."
    except (OSError, ValueError) as exc:
        result["error"] = str(exc)
    return result


def synthesis_evidence(path, started_ns):
    result = {"accepted": False, "report": str(path)}
    try:
        raw = read_report(path, started_ns)
        files = {}
        engines = {}
        for line in raw.splitlines():
            if not line.lstrip().startswith(";"):
                continue
            cells = [part.strip() for part in line.strip().strip(";").split(";")]
            if len(cells) >= 3 and cells[1].lower() in ("yes", "no"):
                files[cells[0].removeprefix("./")] = cells[1].lower()
            if len(cells) >= 10 and cells[8] == "LLAPI_Enhanced":
                aluts = int(cells[1].split()[0])
                registers = int(cells[2].split()[0])
                engines[cells[7]] = {"combinational_aluts": aluts, "registers": registers}
        result["required_files_used_in_netlist"] = {name: files.get(name) for name in sorted(REQUIRED_NETLIST_FILES)}
        result["engine_instances"] = engines
        result["report_sha256"] = sha256(path)
        if any(files.get(name) != "yes" for name in REQUIRED_NETLIST_FILES):
            raise ValueError("An LLAPI integration source is absent or not used in the synthesized netlist")
        if files.get("rtl/llapi.sv") == "yes":
            raise ValueError("The legacy driver is still used in the synthesized netlist")
        if len(engines) != 2 or any(item["registers"] <= 0 or item["combinational_aluts"] <= 0 for item in engines.values()):
            raise ValueError("The synthesis resource report does not contain two implemented LLAPI 1.2 engines")
        result["accepted"] = True
    except (OSError, ValueError, IndexError) as exc:
        result["error"] = str(exc)
    return result
