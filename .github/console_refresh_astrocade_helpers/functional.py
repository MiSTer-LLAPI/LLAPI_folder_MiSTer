# SPDX-License-Identifier: GPL-2.0-or-later
"""Bind the Astrocade functional receipt to the exact current integration files."""
import hashlib
import json
from pathlib import Path

from .latest_upstream import LLAPI_REFERENCE_SHA, UPSTREAM_SHA

REQUIRED_CASES = {
    'source_contracts',
    'guide_menu',
    'profiles',
    'native_routes',
    'mailbox_1_7',
    'mailbox_30_7',
    'mailbox_30_35',
    'serial_bridge_35000',
    'serial_bridge_11003',
    'llapi12_port_ack0',
    'llapi12_port_ack1',
    'cdc_inventory',
}
# Every active upstream file is bound; historical releases/*.rbf remain in Git.
FIXED_SOURCES = {
    '.gitignore',
    'Astrocade.qpf',
    'Astrocade.qsf',
    'Astrocade.srf',
    'Astrocade.sv',
    'LICENSE',
    'README.md',
    'clean.bat',
    'doc/readme.txt',
    'files.qip',
    'llapi/CONTROLLER-MAP.json',
    'llapi/UPSTREAM.json',
    'llapi/rtl/llapi_controller_port.sv',
    'llapi/rtl/llapi_protocol.sv',
    'rtl/Astrocade_input.sv',
    'rtl/T80/T80.qip',
    'rtl/T80/T80.vhd',
    'rtl/T80/T80_ALU.vhd',
    'rtl/T80/T80_MCode.vhd',
    'rtl/T80/T80_Reg.vhd',
    'rtl/T80/T80pa.vhd',
    'rtl/T80/T80s.vhd',
    'rtl/astrocade_llapi_bridge.sv',
    'rtl/astrocade_llapi_profile.sv',
    'rtl/bally.vhd',
    'rtl/bally_addr.vhd',
    'rtl/bally_col_pal.vhd',
    'rtl/bally_data.vhd',
    'rtl/bally_io.vhd',
    'rtl/bally_rams.vhd',
    'rtl/bram.vhd',
    'rtl/llapi_cdc.sdc',
    'rtl/llapi_snapshot_cdc.sv',
    'rtl/pll.qip',
    'rtl/pll.v',
    'rtl/pll/pll_0002.qip',
    'rtl/pll/pll_0002.v',
    'rtl/pll/pll_0002_q13.qip',
    'sys/alsa.sv',
    'sys/arcade_video.v',
    'sys/ascal.vhd',
    'sys/audio_out.sv',
    'sys/build_id.tcl',
    'sys/ddr_svc.sv',
    'sys/emu_ports.vh',
    'sys/f2sdram_safe_terminator.sv',
    'sys/gamma_corr.sv',
    'sys/hps_io.sv',
    'sys/hq2x.sv',
    'sys/i2c.v',
    'sys/i2s.v',
    'sys/iir_filter.v',
    'sys/ltc2308.sv',
    'sys/math.sv',
    'sys/mcp23009.sv',
    'sys/mt32pi.sv',
    'sys/osd.v',
    'sys/pll.13.qip',
    'sys/pll_audio.13.qip',
    'sys/pll_audio.qip',
    'sys/pll_audio.v',
    'sys/pll_audio/pll_audio_0002.qip',
    'sys/pll_audio/pll_audio_0002.v',
    'sys/pll_cfg.qip',
    'sys/pll_cfg/altera_pll_reconfig_core.v',
    'sys/pll_cfg/altera_pll_reconfig_top.v',
    'sys/pll_cfg/pll_cfg.v',
    'sys/pll_cfg/pll_cfg_hdmi.v',
    'sys/pll_hdmi.13.qip',
    'sys/pll_hdmi.qip',
    'sys/pll_hdmi.v',
    'sys/pll_hdmi/pll_hdmi_0002.qip',
    'sys/pll_hdmi/pll_hdmi_0002.v',
    'sys/pll_hdmi_adj.vhd',
    'sys/pll_q13.qip',
    'sys/pll_q17.qip',
    'sys/scandoubler.v',
    'sys/scanlines.v',
    'sys/sd_card.sv',
    'sys/shadowmask.sv',
    'sys/sigma_delta_dac.v',
    'sys/spdif.v',
    'sys/sys.qip',
    'sys/sys.tcl',
    'sys/sys_analog.tcl',
    'sys/sys_dual_sdram.tcl',
    'sys/sys_top.sdc',
    'sys/sys_top.v',
    'sys/sysmem.sv',
    'sys/vga_out.sv',
    'sys/video_cleaner.sv',
    'sys/video_freak.sv',
    'sys/video_freezer.sv',
    'sys/video_mixer.sv',
    'sys/yc_out.sv',
}


def source_paths(root):
    root = Path(root)
    return FIXED_SOURCES | {
        str(path.relative_to(root)) for path in (root / "llapi/tests").glob("*")
        if path.suffix in (".sv", ".py", ".tcl")
    }


def functional_evidence(path, root, archive=None):
    path, root = Path(path), Path(root)
    result = {"accepted": False, "receipt": str(path),
              "required_cases": sorted(REQUIRED_CASES)}
    try:
        raw = path.read_bytes()
        result["receipt_sha256"] = hashlib.sha256(raw).hexdigest()
        data = json.loads(raw)
        if not isinstance(data, dict) or data.get("accepted_for_functional_review") is not True:
            raise ValueError("The functional suite did not accept this source")
        if data.get("failure") or data.get("upstream_reference") != UPSTREAM_SHA or data.get("llapi_reference") != LLAPI_REFERENCE_SHA or data.get("driver_version") != "1.2":
            raise ValueError("The functional receipt has failed or different reviewed provenance")
        if data.get("llapi_default_on") is not True or data.get("osd_banner") != "LLAPI 1.2 - Default On":
            raise ValueError("The functional receipt does not establish the reviewed default-on OSD contract")
        tests = data.get("tests")
        if not isinstance(tests, list) or len(tests) != len(REQUIRED_CASES) or any(not isinstance(test, dict) or test.get("passed") is not True for test in tests):
            raise ValueError("The complete successful functional suite is required")
        if {test.get("case") for test in tests} != REQUIRED_CASES:
            raise ValueError("Missing, duplicated or unexpected functional case")
        declared = data.get("sources_sha256")
        required = source_paths(root)
        if not isinstance(declared, dict) or set(declared) != required:
            raise ValueError("Functional source hash inventory is incomplete or unexpected")
        mismatches = [name for name in sorted(required)
                      if hashlib.sha256((root / name).read_bytes()).hexdigest() != declared[name]]
        result["mismatched_sources"] = mismatches
        if mismatches:
            raise ValueError("Functional evidence belongs to different source bytes")
        if archive is not None:
            archive = Path(archive)
            archive.parent.mkdir(parents=True, exist_ok=True)
            with archive.open("xb") as stream:
                stream.write(raw)
            result["archived_as"] = "functional/VALIDATION.json"
        result.update(accepted=True, passed_cases=len(tests), verified_source_files=len(required))
    except (OSError, ValueError, TypeError) as exc:
        result["error"] = str(exc)
    return result
