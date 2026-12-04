#!/usr/bin/env bash
# Copyright (c) 2021-2022 José Manuel Barroso Galindo <theypsilon@gmail.com>

set -euo pipefail

source .github/update_distribution_devel.sh

files_with_stripped_date() {
    local FOLDER="${1}"
    pushd "${FOLDER}" > /dev/null 2>&1
    for file in *; do
        local WITH_DATE="${file%.*}"
        if [[ "${WITH_DATE}" =~ ^.+_([0-9]{8})$ ]] && [[ "${WITH_DATE}" =~ LLAPI ]] ; then
            echo "${WITH_DATE%%?????????}"
        fi
    done
    popd > /dev/null 2>&1
}

CORE_URLS=
fetch_core_urls() {
    local MISTER_URL="https://github.com/MiSTer-LLAPI/Updater_script_MiSTer"
    CORE_URLS="user-content-consoles---classic"$'\n'$(curl -sSLf "$MISTER_URL/wiki"| grep -ioE '(https://github.com/[a-zA-Z0-9./_-]*[_-]MiSTer/tree/[_a-zA-Z0-9-]+)|(https://github.com/[a-zA-Z0-9./_-]*[_-]MiSTer)|(user-content-[a-zA-Z0-9-]*)' | sed '/^.*Updater_script_MiSTer.*/d' | sed '/^user-.*/d')
    CORE_URLS=${CORE_URLS}$'\n'"user-content-arcade-cores"$'\n'$(curl -sSLf "$MISTER_URL/wiki/Arcade-Cores-List"| grep -ioE '(https://github.com/[a-zA-Z0-9./_-]*[_-]MiSTer/tree/[_a-zA-Z0-9-]+)|(https://github.com/[a-zA-Z0-9./_-]*[_-]MiSTer)|(user-content-[a-zA-Z0-9-]*)' | sed '/^.*Updater_script_MiSTer.*/d' | sed '/^user-.*/d')
}

install_console_core() {
    local TMP_FOLDER="${1}"
    local TARGET_DIR="${2}"
    local IFS=$'\n'

    if [ ! -d "${TMP_FOLDER}/releases" ] ; then
        return
    fi

    for bin in $(files_with_stripped_date "${TMP_FOLDER}/releases" | uniq) ; do

        if is_arcade_core "${bin}" ; then
            continue
        fi
        
        get_latest_release "${TMP_FOLDER}" "${bin}"
        local LAST_RELEASE_FILE="${GET_LATEST_RELEASE_RET}"

        if is_not_rbf_release "${LAST_RELEASE_FILE}" ; then
            continue
        fi

        copy_file "${TMP_FOLDER}/releases/${LAST_RELEASE_FILE}" "${TARGET_DIR}/_LLAPI/${LAST_RELEASE_FILE}"
    done
}

install_arcade_core() {
    local TMP_FOLDER="${1}"
    local TARGET_DIR="${2}"
    local IFS=$'\n'

    if [ ! -d "${TMP_FOLDER}/releases" ] ; then
        return
    fi

    local BINARY_NAMES=$(files_with_stripped_date "${TMP_FOLDER}/releases" | uniq)
    if [[ "${BINARY_NAMES}" == "MRA-Alternatives" ]] ; then
        return
    fi
    
    local ARCADE_INSTALLED="false"

    for bin in ${BINARY_NAMES} ; do

        get_latest_release "${TMP_FOLDER}" "${bin}"
        local LAST_RELEASE_FILE="${GET_LATEST_RELEASE_RET}"

        if is_not_rbf_release "${LAST_RELEASE_FILE}" ; then
            continue
        fi

        if is_arcade_core "${bin}" ; then
            ARCADE_INSTALLED="true"
        elif [[ "${ARCADE_INSTALLED}" == "true" ]] ; then
            continue
        fi

        copy_file "${TMP_FOLDER}/releases/${LAST_RELEASE_FILE}" "${TARGET_DIR}/_LLAPI/cores/${LAST_RELEASE_FILE#Arcade-}"
    done

    for mra in $(mra_files "${TMP_FOLDER}/releases") ; do
        copy_file "${TMP_FOLDER}/releases/${mra}" "${TARGET_DIR}/_LLAPI/_Arcade/${mra}"
    done
}


# Final 1943 controller release, promoted by maintainer on 31 October 2026.
install_1943_llapi_snac_pilot() {
    local TARGET_DIR="${1}" TMP_PILOT
    local TAG="v1943-llapi-snac-20261030-freebuttons-experimental"
    local RELEASE_URL="https://github.com/MiSTer-LLAPI/jtcores/releases/download/${TAG}"
    TMP_PILOT="$(mktemp -d)"
    cat > "${TMP_PILOT}/accepted-assets.sha256" <<'SUMS'
f7786e16354f6fe90a632f8ad822807e4f956890ca99fbc0786a86c46cb37f18  jt1943_llapi_snac_20261030_freebuttons.rbf
2fbd5ec30285cb10f0d2f406731fab379aff8d8b321c024fa5149310ab214f8c  1943-LLAPI-SNAC-Test.mra
8cce28aa8b1116a6ef0dff2de48ba84bc0381f5034288d99cce564d34e22b26e  timing-acceptance.json
SUMS
    local ASSET
    for ASSET in jt1943_llapi_snac_20261030_freebuttons.rbf 1943-LLAPI-SNAC-Test.mra timing-acceptance.json; do
        curl -fsSL "${RELEASE_URL}/${ASSET}" -o "${TMP_PILOT}/${ASSET}"
    done
    (cd "${TMP_PILOT}" && sha256sum -c accepted-assets.sha256)
    python3 - "${TMP_PILOT}" <<'PYCODE'
import json,math,sys,xml.etree.ElementTree as ET
from pathlib import Path
p=Path(sys.argv[1]); d=json.loads((p/'timing-acceptance.json').read_text())
required={'setup','hold','recovery','removal','minimum pulse width'}
assert d['accepted'] and required.issubset(d['worst_slack_ns'])
assert all(math.isfinite(v) and v>=0 for v in d['worst_slack_ns'].values())
m=ET.parse(p/'1943-LLAPI-SNAC-Test.mra')
assert m.findtext('rbf')=='jt1943_llapi_snac_20261030_freebuttons'
assert m.findtext('setname')=='1943'
PYCODE
    rm -f "${TARGET_DIR}/_LLAPI/cores/"jt1943_llapi_snac*.rbf
    copy_file "${TMP_PILOT}/jt1943_llapi_snac_20261030_freebuttons.rbf" "${TARGET_DIR}/_LLAPI/cores/jt1943_llapi_snac_20261030_freebuttons.rbf"
    # Final launcher label only; verified ROM definitions, RBF reference and notices are retained.
    python3 - "${TMP_PILOT}/1943-LLAPI-SNAC-Test.mra" <<'PYCODE'
from pathlib import Path
import sys
p=Path(sys.argv[1]); d=p.read_bytes()
old="LLAPI + SNAC TEST".encode(); new=b'LLAPI + SNAC'
assert d.count(old)==1
p.write_bytes(d.replace(old,new,1))
PYCODE
    copy_file "${TMP_PILOT}/1943-LLAPI-SNAC-Test.mra" "${TARGET_DIR}/_LLAPI/_Arcade/1943-LLAPI.mra"
    rm -rf "${TMP_PILOT}"
}


# Experimental Amiga LLAPI only; SNAC variants withdrawn from this catalogue.
install_amiga_experimental() {
    local TARGET_DIR="${1}" TMP_AMIGA
    local RELEASE_URL="https://github.com/MiSTer-LLAPI/Minimig-AGA_MiSTer/releases/download/amiga-llapi-snac-20261029-accepted"
    local ASSET="Amiga_LLAPI-2P_20261029_experimental.rbf"
    TMP_AMIGA="$(mktemp -d)"
    curl -fsSL "${RELEASE_URL}/${ASSET}" -o "${TMP_AMIGA}/${ASSET}"
    printf '%s\n' '4a98b08637a0b38552b08359df7a31ad2d61e8ad4e9e09c5b2160148303debdb  Amiga_LLAPI-2P_20261029_experimental.rbf' | (cd "${TMP_AMIGA}" && sha256sum -c -)
    local MENU_NAME="Amiga_LLAPI-2P_20261029.rbf"
    copy_file "${TMP_AMIGA}/${ASSET}" "${TARGET_DIR}/_LLAPI/_Experimental/${MENU_NAME}"
    mkdir -p "${TARGET_DIR}/docs/Amiga-LLAPI-Experimental"
    cat > "${TARGET_DIR}/docs/Amiga-LLAPI-Experimental/AVAILABLE-BUILDS.md" <<'DOC'
# Amiga LLAPI 2P — experimental
The MiSTer menu filename is Amiga_LLAPI-2P_20261029.rbf. The published release asset keeps its original experimental suffix. The SNAC variants have been withdrawn at the maintainer's request.
Uses the official MiSTer Main. Compilation and timing passed; hardware testing is pending. USER is dedicated to LLAPI, so physical floppy / MT32-pi are disabled in this RBF. Virtual ADF/HDF remain available. For USER MIDI/floppy peripherals use the official Amiga core.
Source: https://github.com/MiSTer-LLAPI/Minimig-AGA_MiSTer/tree/f48ad51a2305130e01aff89804ac248eeb43eeae
Original authors and licenses are preserved. No Kickstart or game data is included.
DOC
    rm -rf "${TMP_AMIGA}"
}

# Final 1944 controller release, promoted by maintainer on 31 October 2026.
install_1944_llapi_snac_pilot() {
    local TARGET_DIR="${1}" TMP_PILOT
    local TAG="v1944-llapi-snac-20261030-freebuttons-experimental"
    local RELEASE_URL="https://github.com/MiSTer-LLAPI/jtcores/releases/download/${TAG}"
    TMP_PILOT="$(mktemp -d)"
    cat > "${TMP_PILOT}/accepted-assets.sha256" <<'SUMS'
729ce0307dd6a9f885c666ae7efa95b70f5133fe74f4ab7252551bc77a67db24  jt1944_llapi_snac_20261030_freebuttons.rbf
bc5578a0f426508b57e7702fdc9e1c194c0cf68363f2a2d7d78172b27790387a  1944-LLAPI-Test.mra
5feb489fe2fdf20eca856f12452466bc459e8e8c6c02c7452b4c4f734d9e476c  timing-acceptance.json
SUMS
    local ASSET
    for ASSET in jt1944_llapi_snac_20261030_freebuttons.rbf 1944-LLAPI-Test.mra timing-acceptance.json; do
        curl -fsSL "${RELEASE_URL}/${ASSET}" -o "${TMP_PILOT}/${ASSET}"
    done
    (cd "${TMP_PILOT}" && sha256sum -c accepted-assets.sha256)
    python3 - "${TMP_PILOT}" <<'PYCODE'
import json,math,sys,xml.etree.ElementTree as ET
from pathlib import Path
p=Path(sys.argv[1]); d=json.loads((p/'timing-acceptance.json').read_text())
required={'setup','hold','recovery','removal','minimum pulse width'}
assert d['accepted'] and required.issubset(d['worst_slack_ns'])
assert all(math.isfinite(v) and v>=0 for v in d['worst_slack_ns'].values())
m=ET.parse(p/'1944-LLAPI-Test.mra')
assert m.findtext('rbf')=='jt1944_llapi_snac'
assert m.findtext('setname')=='1944'
PYCODE
    rm -f "${TARGET_DIR}/_LLAPI/cores/"jt1944_llapi_snac*.rbf
    copy_file "${TMP_PILOT}/jt1944_llapi_snac_20261030_freebuttons.rbf" "${TARGET_DIR}/_LLAPI/cores/jt1944_llapi_snac_20261030_freebuttons.rbf"
    # Final launcher label only; verified ROM definitions, RBF reference and notices are retained.
    python3 - "${TMP_PILOT}/1944-LLAPI-Test.mra" <<'PYCODE'
from pathlib import Path
import sys
p=Path(sys.argv[1]); d=p.read_bytes()
old="LLAPI Test".encode(); new=b'LLAPI + SNAC'
assert d.count(old)==1
p.write_bytes(d.replace(old,new,1))
PYCODE
    copy_file "${TMP_PILOT}/1944-LLAPI-Test.mra" "${TARGET_DIR}/_LLAPI/_Arcade/1944-LLAPI.mra"
    rm -rf "${TMP_PILOT}"
}

# Experimental PSX: only explicitly accepted hardware variants are listed here.
install_psx_experimental() {
    local TARGET_DIR="${1}" TMP_PSX
    local RELEASE_URL="https://github.com/MiSTer-LLAPI/PSX_MiSTer/releases/download/v2026.10.31-llapi-rumble-normal-dual-experimental"
    local ASSET="PSX_LLAPI_normal_dual_20261031_seed3_experimental.rbf"
    TMP_PSX="$(mktemp -d)"
    curl -fsSL "${RELEASE_URL}/${ASSET}" -o "${TMP_PSX}/${ASSET}"
    curl -fsSL "${RELEASE_URL}/TIMING.json" -o "${TMP_PSX}/TIMING.json"
    printf '%s\n' 'b434654eb4f9b76ee1f60de0b6a2bc477475c425b310809e2c5ed71129b6b79d  PSX_LLAPI_normal_dual_20261031_seed3_experimental.rbf' | (cd "${TMP_PSX}" && sha256sum -c -)
    python3 - "${TMP_PSX}/TIMING.json" <<'PYCODE'
import json,math,sys
d=json.load(open(sys.argv[1]))
required={'setup','hold','recovery','removal','minimum pulse width'}
assert d['accepted'] and required.issubset(d['worst_slack_ns'])
assert all(math.isfinite(v) and v>=0 for v in d['worst_slack_ns'].values())
PYCODE
    local MENU_NAME="PSX_LLAPI_DS_20261031.rbf"
    copy_file "${TMP_PSX}/${ASSET}" "${TARGET_DIR}/_LLAPI/_Experimental/${MENU_NAME}"
    mkdir -p "${TARGET_DIR}/docs/PSX-LLAPI-Experimental"
    cat > "${TARGET_DIR}/docs/PSX-LLAPI-Experimental/AVAILABLE-BUILDS.md" <<'DOC'
# PSX LLAPI rumble — experimental
This build requires Dual SDRAM hardware and uses normal CPU speed. Do not use it on Single SDRAM hardware. The MiSTer menu filename is PSX_LLAPI_DS; DS means Dual SDRAM, matching the Saturn naming convention.
Rumble is OFF by default (OSD LLAPI rumble test). Combined finite jolts only; independent motor intensity is not supported. OSD disconnects LLAPI; effect expiry depends on adapter firmware. Physical testing remains pending.
Quartus compilation and five timing categories passed. Setup margin is only +0.007 ns.
Compiled source: c16632f952811a60b66c6cbf1b54a23bd14bd112 plus ONLY the attached QSF SEED 2 to 3 patch. No RTL/clocks/SDC/features changed.
Release, source, patch, license, checksums and reports: https://github.com/MiSTer-LLAPI/PSX_MiSTer/releases/tag/v2026.10.31-llapi-rumble-normal-dual-experimental
Except for the explicitly documented Single RAM Diagnostic below, other variants require compilation and all timing checks to pass. No BIOS or game data is included.
DOC
    rm -rf "${TMP_PSX}"
}

# Explicit maintainer exception: this exact Single RAM artifact is diagnostic only.
install_psx_single_diagnostic() {
    local TARGET_DIR="${1}" TMP_SINGLE
    local RELEASE_URL="https://github.com/MiSTer-LLAPI/PSX_MiSTer/releases/download/v2026.10.31-llapi-rumble-single-diagnostic"
    local ASSET="PSX_LLAPI_SingleRAM_Diagnostic_20261031.rbf"
    TMP_SINGLE="$(mktemp -d)"
    curl -fsSL "${RELEASE_URL}/${ASSET}" -o "${TMP_SINGLE}/${ASSET}"
    curl -fsSL "${RELEASE_URL}/TIMING.json" -o "${TMP_SINGLE}/TIMING.json"
    printf '%s\n' '1a5c267777018b33cc2134f710fc028ee2b670794c63c88b06fbe06141ee6e85  PSX_LLAPI_SingleRAM_Diagnostic_20261031.rbf' | (cd "${TMP_SINGLE}" && sha256sum -c -)
    python3 - "${TMP_SINGLE}/TIMING.json" <<'PYCODE'
import json,sys
d=json.load(open(sys.argv[1]))
assert d['accepted'] is False
assert d['worst_slack_ns']=={'setup':-0.523,'hold':-0.064,'recovery':3.783,'removal':1.081,'minimum pulse width':1.122}
PYCODE
    copy_file "${TMP_SINGLE}/${ASSET}" "${TARGET_DIR}/_LLAPI/_Experimental/${ASSET}"
    mkdir -p "${TARGET_DIR}/docs/PSX-LLAPI-Experimental"
    cp "${TMP_SINGLE}/TIMING.json" "${TARGET_DIR}/docs/PSX-LLAPI-Experimental/SingleRAM-Diagnostic-TIMING.json"
    cat >> "${TARGET_DIR}/docs/PSX-LLAPI-Experimental/AVAILABLE-BUILDS.md" <<'DOC'

## Single RAM Diagnostic — explicit timing exception
PSX_LLAPI_SingleRAM_Diagnostic_20261031.rbf uses normal CPU speed and Single SDRAM hardware. Compilation and fitting completed, but timing FAILED: setup -0.523 ns and hold -0.064 ns. TIMING.json remains accepted=false. This exact artifact is included by explicit maintainer authorization for diagnosis only; it is not stable or timing-approved. Use disposable memory cards/saves and keep backups. Hardware validation is pending. Rumble defaults OFF; finite combined jolts only, no independent motor control.
Source is c16632f952811a60b66c6cbf1b54a23bd14bd112 plus ONLY QSF SEED 2->3 and packing LOW->HIGH. Exact compiled source, patch, license, reports and checksums: https://github.com/MiSTer-LLAPI/PSX_MiSTer/releases/tag/v2026.10.31-llapi-rumble-single-diagnostic
This is existing LLAPI rumble integration, not the new Enhanced driver. Stable PSX and the accepted Dual SDRAM build are preserved. No 2x CPU artifact is included.
DOC
    rm -rf "${TMP_SINGLE}"
}

# Explicit maintainer exception (2026-12-03): both compiled Jaguar profile-3
# binaries may be distributed under Enhanced Experimental despite failed timing
# and incomplete physical CDC. These are the exact reviewed run's artifacts.
# The versioned manifest pins every input; stable acceptance remains false.
install_jaguar_experimental() {
    python3 - "${1}" <<'JAGUAR_EXPERIMENTAL'
import hashlib
import json
import math
import re
import stat
import sys
from pathlib import Path, PurePosixPath
from zipfile import ZipFile

target = Path(sys.argv[1])
docs = PurePosixPath('docs/Jaguar-LLAPI-Experimental')

def require(condition, message):
    if not condition:
        raise SystemExit('Jaguar experimental: ' + message)

def relative_path(value):
    require(isinstance(value, str) and value and '\\' not in value,
            'invalid relative path')
    path = PurePosixPath(value)
    require(not path.is_absolute() and '..' not in path.parts
            and path.as_posix() == value and value != '.', 'unsafe relative path: ' + value)
    return path

with ZipFile('.github/Jaguar-LLAPI-Experimental-20261203.zip') as archive:
    members, seen = {}, set()
    for member in archive.infolist():
        name = member.filename[:-1] if member.is_dir() else member.filename
        name = relative_path(name).as_posix()
        require(name not in seen, 'duplicate archive member: ' + name)
        seen.add(name)
        kind = stat.S_IFMT(member.external_attr >> 16)
        require(kind in (0, stat.S_IFDIR if member.is_dir() else stat.S_IFREG)
                and not (member.flag_bits & 1), 'unsupported archive member: ' + name)
        if not member.is_dir():
            members[name] = member
    require('MANIFEST.json' in members, 'manifest must be at the archive root')
    # Read through ZipFile for CRC verification; never extract archive paths.
    archive_files = {name: archive.read(member) for name, member in members.items()}
manifest_bytes = archive_files['MANIFEST.json']
manifest = json.loads(manifest_bytes)
consumed = {'MANIFEST.json'}

def checked_input(spec):
    require(isinstance(spec, dict) and set(spec) == {'path', 'bytes', 'sha256'},
            'invalid pinned-file record')
    relative = relative_path(spec['path']).as_posix()
    require(relative in archive_files, 'missing archive input: ' + relative)
    require(type(spec['bytes']) is int and spec['bytes'] > 0
            and isinstance(spec['sha256'], str)
            and re.fullmatch(r'[0-9a-f]{64}', spec['sha256']), 'invalid file hash/size')
    payload = archive_files[relative]
    require(len(payload) == spec['bytes']
            and hashlib.sha256(payload).hexdigest() == spec['sha256'],
            'hash/size mismatch: ' + str(relative))
    consumed.add(relative)
    return payload

require(isinstance(manifest, dict) and set(manifest) == {
    'schema_version', 'channel', 'source_repository', 'source_commit', 'run_id',
    'run_attempt', 'controller_profile', 'driver_version', 'hardware_validation',
    'stable_accepted', 'variants', 'documents'}, 'invalid manifest schema')
require(type(manifest['schema_version']) is int and manifest['schema_version'] == 1,
        'unsupported manifest version')
require(manifest['channel'] == 'experimental' and manifest['stable_accepted'] is False
        and manifest['hardware_validation'] == 'pending', 'invalid release classification')
require(manifest['source_repository'] == 'MiSTer-LLAPI/Jaguar_MiSTer'
        and isinstance(manifest['source_commit'], str)
        and re.fullmatch(r'[0-9a-f]{40}', manifest['source_commit']), 'invalid source identity')
require(all(isinstance(manifest[key], str) and re.fullmatch(r'[1-9][0-9]*', manifest[key])
            for key in ('run_id', 'run_attempt')), 'invalid CI identity')
require(manifest['source_commit'] == '243a28de9dd2d75f96528f3336bac78291ad2e0d'
        and manifest['run_id'] == '47082542982' and manifest['run_attempt'] == '1',
        'not the reviewed experimental source/build')
require(type(manifest['controller_profile']) is int and manifest['controller_profile'] == 3
        and manifest['driver_version'] == '1.2', 'unexpected LLAPI profile/driver')
expected = {
    'single': ('Jaguar_LLAPI_Single', 'Jaguar_LLAPI_Single_Experimental_20261203.rbf'),
    'dual': ('Jaguar_LLAPI', 'Jaguar_LLAPI_DS_Experimental_20261203.rbf'),
}
require(isinstance(manifest['variants'], dict)
        and set(manifest['variants']) == {'single', 'dual'},
        'both reviewed Single SDRAM and Dual SDRAM artifacts are required')
categories = {'setup', 'hold', 'recovery', 'removal', 'minimum pulse width'}
payloads = {docs / 'MANIFEST.json': manifest_bytes}
builds = []
for variant, (revision, menu_name) in expected.items():
    if variant not in manifest['variants']:
        continue
    entry = manifest['variants'][variant]
    require(isinstance(entry, dict) and set(entry) == {
        'revision', 'menu_name', 'cdc_status', 'worst_slack_ns', 'files'},
        'invalid variant schema: ' + variant)
    require(entry['revision'] == revision and entry['menu_name'] == menu_name
            and entry['cdc_status'] == 'incomplete', 'unexpected variant identity/status')
    files = entry['files']
    require(isinstance(files, dict) and set(files) == {'rbf', 'build', 'timing', 'cdc', 'sta'},
            'missing or unexpected variant inputs')
    data = {name: checked_input(spec) for name, spec in files.items()}
    build, timing, cdc = (json.loads(data[name]) for name in ('build', 'timing', 'cdc'))
    require(build['schema_version'] == 1 and build['variant'] == variant
            and build['revision'] == revision, 'BUILD variant mismatch')
    require(all(build[key] == manifest[key] for key in (
        'source_commit', 'run_id', 'run_attempt', 'controller_profile',
        'driver_version', 'hardware_validation')), 'BUILD provenance mismatch')
    require(build['compile_success'] is True and build['compile_returncode'] == 0
            and build['candidate_accepted'] is False
            and build['five_category_timing_passed'] is False
            and build['physical_cdc_passed'] is False, 'unexpected candidate acceptance state')
    require(build['compiled_rbf'] == {
        'name': revision + '.rbf', 'bytes': files['rbf']['bytes'],
        'sha256': files['rbf']['sha256']}, 'RBF does not match BUILD receipt')
    require(timing['accepted'] is False and set(timing['worst_slack_ns']) == categories
            and set(timing['required_categories']) == categories, 'unexpected timing receipt')
    slack = timing['worst_slack_ns']
    require(all(type(value) in (int, float) and math.isfinite(value) for value in slack.values())
            and min(slack.values()) < 0 and slack == entry['worst_slack_ns'],
            'timing values do not match the reviewed exception')
    require(timing['report_sha256'] == files['sta']['sha256'], 'STA receipt hash mismatch')
    require(cdc['schema_version'] == 1 and cdc['revision'] == revision
            and cdc['accepted'] is False
            and cdc.get('failure') == 'Jaguar LLAPI CDC gate: no explicit clock-uncertainty point for 0/request->request_meta'
            and cdc['max_data_path_delay_ns'] is None and cdc['bound_ns'] == 8.0
            and type(cdc['total_data_paths']) is int and cdc['total_data_paths'] == 0,
            'CDC receipt does not document incomplete physical validation')
    for role, report_name in (('timing', 'TIMING.json'), ('cdc', 'cdc/CDC.json'),
                              ('sta', revision + '.sta.rpt')):
        require(build['report_files_sha256'].get(report_name) == files[role]['sha256'],
                'report does not match BUILD receipt: ' + report_name)
    # Preserve the complete original evidence, including fitter/top-path logs
    # and settings. Recalculating the outer manifest must not replace a hash
    # recorded by the original build. The retained RBF is renamed at ZIP root.
    reports = build.get('report_files_sha256')
    require(isinstance(reports, dict) and reports,
            'complete original report inventory is required: ' + variant)
    original_rbf = relative_path(build['experimental_artifact']['path']).as_posix()
    require(reports.get(original_rbf) == files['rbf']['sha256'],
            'retained RBF is missing from the original report inventory')
    for report_name, expected_hash in reports.items():
        report_name = relative_path(report_name).as_posix()
        require(isinstance(expected_hash, str) and re.fullmatch(r'[0-9a-f]{64}', expected_hash),
                'invalid original report hash: ' + report_name)
        if report_name == original_rbf:
            original_bytes = data['rbf']
        else:
            evidence_path = (PurePosixPath('evidence') / variant / report_name).as_posix()
            require(evidence_path in archive_files,
                    'missing original report: ' + evidence_path)
            original_bytes = archive_files[evidence_path]
        require(hashlib.sha256(original_bytes).hexdigest() == expected_hash,
                'original BUILD report hash mismatch: ' + report_name)
    # The complete distribution renames this staging root to _SNAC+LLAPI Enhanced.
    payloads[PurePosixPath('_LLAPI Enhanced/_Experimental') / menu_name] = data['rbf']
    for role, name in (('build', 'BUILD.json'), ('timing', 'TIMING.json'),
                       ('cdc', 'CDC.json'), ('sta', revision + '.sta.rpt')):
        payloads[docs / variant / name] = data[role]
    builds.append(build)

documents = manifest['documents']
require(isinstance(documents, dict) and {'README.md', 'LICENSE', 'SOURCE.json'} <= set(documents),
        'README, license and source provenance are required')
for name, spec in documents.items():
    destination = docs / relative_path(name)
    require(destination not in payloads, 'duplicate output: ' + str(destination))
    payloads[destination] = checked_input(spec)
require(all(build['source_files_sha256'].get('LICENSE') == documents['LICENSE']['sha256']
            for build in builds), 'license does not match the compiled source')
source = json.loads(payloads[docs / 'SOURCE.json'])
require(all(source[key] == manifest[key] for key in (
    'source_repository', 'source_commit', 'run_id', 'run_attempt')),
    'source document provenance mismatch')
require(source['source_url'] == 'https://github.com/MiSTer-LLAPI/Jaguar_MiSTer/tree/'
        + manifest['source_commit'], 'source URL must identify the compiled commit')
require(set(archive_files) == consumed, 'archive contains unpinned files')
require(all(parent not in payloads for relative in payloads for parent in relative.parents),
        'conflicting output paths')

# No files are installed until every provided binary and all evidence are verified.
# Write the verified bytes, not a second read of potentially changed inputs.
for relative, payload in payloads.items():
    destination = target / relative
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(payload)
    require(destination.read_bytes() == payload, 'installed bytes differ: ' + str(relative))
print('Installed Jaguar ' + '/'.join(name for name in expected if name in manifest['variants'])
      + ' experimental artifacts; stable acceptance remains false.')
JAGUAR_EXPERIMENTAL
}

# Experimental Enhanced package; existing LLAPI finals remain separate.
install_1944_enhanced() {
    local TARGET_DIR="${1}" TMP_ENHANCED ASSET
    local RELEASE_URL="https://github.com/MiSTer-LLAPI/jtcores/releases/download/v0.2.0-1944-enhanced"
    TMP_ENHANCED="$(mktemp -d)"
    for ASSET in jt1944_llapi_enhanced_v0_2_0_20261101.rbf 1944-LLAPI-Enhanced.mra TIMING.json README.md LICENSE; do
        curl -fsSL "${RELEASE_URL}/${ASSET}" -o "${TMP_ENHANCED}/${ASSET}"
    done
    cat > "${TMP_ENHANCED}/expected.sha256" <<'HASHES'
95dae115940f2c1e223049d915499aac59d875138ffe662fc743e05a0dbb1dce  jt1944_llapi_enhanced_v0_2_0_20261101.rbf
d0fc595b70461578e4a935a09172d8b0de9e1ff3e0e4793f9fca33db6ce3302c  1944-LLAPI-Enhanced.mra
65bf21b9e2d74b848019efaa29a7ed286ef1e948fd38fdc6a767ae76965c6409  TIMING.json
ed75b021bafcedf8d9f12b165b1ed05a0327fd66d5b62012cb5842aac5117310  README.md
589ed823e9a84c56feb95ac58e7cf384626b9cbf4fda2a907bc36e103de1bad2  LICENSE
HASHES
    (cd "${TMP_ENHANCED}" && sha256sum -c expected.sha256)
    python3 - "${TMP_ENHANCED}" <<'PYCODE'
import json,math,sys,xml.etree.ElementTree as ET
from pathlib import Path
p=Path(sys.argv[1]);d=json.loads((p/'TIMING.json').read_text())
required={'setup','hold','recovery','removal','minimum pulse width'}
assert d['accepted'] and required.issubset(d['worst_slack_ns'])
assert all(math.isfinite(v) and v>=0 for v in d['worst_slack_ns'].values())
m=ET.parse(p/'1944-LLAPI-Enhanced.mra')
assert m.findtext('rbf')=='jt1944_llapi_enhanced_v0_2_0' and m.findtext('setname')=='1944'
PYCODE
    copy_file "${TMP_ENHANCED}/jt1944_llapi_enhanced_v0_2_0_20261101.rbf" "${TARGET_DIR}/_LLAPI Enhanced/cores/jt1944_llapi_enhanced_v0_2_0_20261101.rbf"
    # Rename the launcher only; retain the verified RBF and its reference.
    python3 - "${TMP_ENHANCED}/1944-LLAPI-Enhanced.mra" <<'PYCODE'
from pathlib import Path
import sys
p=Path(sys.argv[1]); data=p.read_text()
old='<name>1944: The Loop Master (Europe 000620) — LLAPI Enhanced v0.2.0</name>'
assert data.count(old)==1
p.write_text(data.replace(old,'<name>1944-LLAPI-SNAC</name>',1))
PYCODE
    rm -f "${TARGET_DIR}/_LLAPI Enhanced/_Arcade/1944-LLAPI-Enhanced.mra"
    copy_file "${TMP_ENHANCED}/1944-LLAPI-Enhanced.mra" "${TARGET_DIR}/_LLAPI Enhanced/_Arcade/1944-LLAPI-SNAC.mra"
    for ASSET in README.md TIMING.json LICENSE; do
        copy_file "${TMP_ENHANCED}/${ASSET}" "${TARGET_DIR}/docs/1944-LLAPI-Enhanced/${ASSET}"
    done
    rm -rf "${TMP_ENHANCED}"
}


install_1943_enhanced() {
    local TARGET_DIR="${1}"
    local TMP_1943_ENHANCED
    TMP_1943_ENHANCED="$(mktemp -d)"
    local RELEASE_URL="https://github.com/MiSTer-LLAPI/jtcores/releases/download/v0.9.0-1943-enhanced"
    local ASSET
    for ASSET in 1943-LLAPI-SNAC.rbf 1943-LLAPI-SNAC.mra LLAPI-VERSION.json RELEASE-NOTES.md LICENSE; do
        curl -fsSL "${RELEASE_URL}/${ASSET}" -o "${TMP_1943_ENHANCED}/${ASSET}"
    done
    python3 - "${TMP_1943_ENHANCED}" <<'PYCODE'
from pathlib import Path
import sys,hashlib,xml.etree.ElementTree as ET
p=Path(sys.argv[1])
expected={'1943-LLAPI-SNAC.rbf':'d63834d448bbc8f03a4cf0fcad3614e7de461e7b5012dfa41bbcfd8cb2ed3a21','1943-LLAPI-SNAC.mra':'d8c6c2040c8538d8f74e102716ffe916fbf700340a0137b8da7b52eb9e688f69'}
for name,digest in expected.items():
    assert hashlib.sha256((p/name).read_bytes()).hexdigest()==digest,name
m=ET.parse(p/'1943-LLAPI-SNAC.mra')
assert m.findtext('rbf')=='1943-LLAPI-SNAC'
assert m.findtext('name')=='1943-LLAPI-SNAC'
PYCODE
    copy_file "${TMP_1943_ENHANCED}/1943-LLAPI-SNAC.rbf" "${TARGET_DIR}/_LLAPI Enhanced/cores/1943-LLAPI-SNAC.rbf"
    copy_file "${TMP_1943_ENHANCED}/1943-LLAPI-SNAC.mra" "${TARGET_DIR}/_LLAPI Enhanced/_Arcade/1943-LLAPI-SNAC.mra"
    for ASSET in LLAPI-VERSION.json RELEASE-NOTES.md LICENSE; do
        copy_file "${TMP_1943_ENHANCED}/${ASSET}" "${TARGET_DIR}/docs/1943-LLAPI-SNAC/${ASSET}"
    done
    rm -rf "${TMP_1943_ENHANCED}"
}

install_goldenaxe_enhanced() (
    set -e
    local target="$1" tmp url
    tmp="$(mktemp -d)"
    trap 'rm -rf "$tmp"' EXIT
    url="https://github.com/MiSTer-LLAPI/jtcores/releases/download/v1.0.0-goldenaxe-enhanced"
    curl -fsSL "$url/Golden.Axe.-.LLAPI.Enhanced.1.0.mra" -o "$tmp/game"
    (cd "$tmp" && sha256sum -c <<'SUMS'
79eb951f47e4d3af047906b3dcf505a04f447df5e4be75a251512e11f9faec5a  game
SUMS
    )
    printf '%s  %s\n' '77622f19e872190ba502c184a6ca7b4dae65ac2e1fdf0f9e66e9b8cb59e8bcd7' '.github/arcade/jtgoldnaxe_llapi21.rbf' | sha256sum -c - || exit 1
    copy_file '.github/arcade/jtgoldnaxe_llapi21.rbf' "$target/_LLAPI Enhanced/cores/jtgoldnaxe_llapi21.rbf"
    rm -f "$target/_LLAPI Enhanced/cores/jtgoldnaxe_llapi10.rbf"
    sed -e 's|<name>Golden Axe (set 6, US) (8751 317-123A)</name>|<name>Golden Axe</name>|' -e 's|<rbf>jtgoldnaxe_llapi10</rbf>|<rbf>jtgoldnaxe_llapi21</rbf>|' "$tmp/game" > "$tmp/Golden Axe.mra"
    copy_file "$tmp/Golden Axe.mra" "$target/_LLAPI Enhanced/_Arcade/Golden Axe.mra"
    rm -f "$target/_LLAPI Enhanced/_Arcade/Golden Axe - LLAPI Enhanced 1.0.mra"
)

install_contra_enhanced() {
    local TARGET_DIR="${1}"
    local TMP_CONTRA_ENHANCED
    TMP_CONTRA_ENHANCED="$(mktemp -d)"
    local RELEASE_URL="https://github.com/MiSTer-LLAPI/jtcores/releases/download/v0.8.0-contra-enhanced"
    local ASSET
    for ASSET in Contra-LLAPI-SNAC.rbf Contra-LLAPI-SNAC.mra LLAPI-VERSION.json RELEASE-NOTES.md LICENSE; do
        curl -fsSL "${RELEASE_URL}/${ASSET}" -o "${TMP_CONTRA_ENHANCED}/${ASSET}"
    done
    python3 - "${TMP_CONTRA_ENHANCED}" <<'PYCODE'
from pathlib import Path
import sys,hashlib,xml.etree.ElementTree as ET
p=Path(sys.argv[1])
expected={'Contra-LLAPI-SNAC.rbf':'0c260adf68641fbb2e11bafb8c236350848d24b4b47472bd7e6439d47208d130','Contra-LLAPI-SNAC.mra':'98c43101af8c3e8a4e7446d0bbd87edf27ce5b92cc223f2da3e3b41987f77864'}
for name,digest in expected.items():
    assert hashlib.sha256((p/name).read_bytes()).hexdigest()==digest,name
m=ET.parse(p/'Contra-LLAPI-SNAC.mra')
assert m.findtext('rbf')=='Contra-LLAPI-SNAC'
assert m.findtext('name')=='Contra-LLAPI-SNAC'
PYCODE
    copy_file "${TMP_CONTRA_ENHANCED}/Contra-LLAPI-SNAC.rbf" "${TARGET_DIR}/_LLAPI Enhanced/cores/Contra-LLAPI-SNAC.rbf"
    copy_file "${TMP_CONTRA_ENHANCED}/Contra-LLAPI-SNAC.mra" "${TARGET_DIR}/_LLAPI Enhanced/_Arcade/Contra-LLAPI-SNAC.mra"
    for ASSET in LLAPI-VERSION.json RELEASE-NOTES.md LICENSE; do
        copy_file "${TMP_CONTRA_ENHANCED}/${ASSET}" "${TARGET_DIR}/docs/Contra-LLAPI-SNAC/${ASSET}"
    done
    rm -rf "${TMP_CONTRA_ENHANCED}"
}

if [[ "${BASH_SOURCE[0]}" == "${0}" ]] ; then
    update_distribution "${1}" ""
    install_1943_llapi_snac_pilot "${1}"
    install_amiga_experimental "${1}"
    install_psx_experimental "${1}"
    install_psx_single_diagnostic "${1}"
    install_jaguar_experimental "${1}"
    install_1943_enhanced "${1}"
    install_contra_enhanced "${1}"
    install_goldenaxe_enhanced "${1}"
    # Install the separate P1 timing build from its verified CI archive.
    python3 - "${1}" <<'P1TIMING'
import hashlib, io, sys, zipfile
from pathlib import Path
root = Path(sys.argv[1])
archive = Path('.github/Contra-P1-Timing.zip').read_bytes()
if hashlib.sha256(archive).hexdigest() != 'cb6c8ce7afec9bb12f55284997b9416ed22fa9c8f36cdc072d2aa531c5da1253':
    raise SystemExit('Unexpected Contra P1 Timing archive')
with zipfile.ZipFile(io.BytesIO(archive)) as package:
    with zipfile.ZipFile(io.BytesIO(package.read('MiSTer-install.zip'))) as install:
        for name in ('_LLAPI Enhanced/cores/Contra-LLAPI-Diag.rbf', '_LLAPI Enhanced/_Arcade/Contra-LLAPI-Diag.mra'):
            target = root / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(install.read(name))
    docs = root / 'docs/Contra-LLAPI-Diag'
    docs.mkdir(parents=True, exist_ok=True)
    for name in ('README.txt', 'LICENSE', 'LLAPI-LICENSE.txt', 'build.json'):
        (docs / name).write_bytes(package.read(name))
P1TIMING
    python3 - "${1}/_LLAPI Enhanced/_Arcade" <<'TITLES'
from pathlib import Path
import re
import sys

arcade = Path(sys.argv[1])
for original, title in {
    "1943-LLAPI-SNAC": "1943",
    "Contra-LLAPI-SNAC": "Contra",
    "Contra-LLAPI-Diag": "Contra (P1 Timing)",
}.items():
    source = arcade / (original + ".mra")
    data = source.read_bytes()
    pattern = rb"<name>[^<]*</name>"
    assert len(re.findall(pattern, data)) == 1, source
    (arcade / (title + ".mra")).write_bytes(re.sub(pattern, ("<name>" + title + "</name>").encode(), data))
    source.unlink()
TITLES
    # 1942 Enhanced: CI run 44629022165.
    # Verified CI builds: 1944 44560972333, Final Fight 44583668429,
    # The Punisher 44588490334, Darius (rmonic79) 44593996218.
    # Source and workflow history: https://github.com/MiSTer-LLAPI/jtcores/actions
    python3 - "${1}/_LLAPI Enhanced" <<'ENHANCED'
from pathlib import Path
import hashlib, sys, zipfile
archive = Path('.github/Enhanced-Arcade-1.0.zip')
if hashlib.sha256(archive.read_bytes()).hexdigest() != '3420d8555917600f4de105294cd823e9e909ac31d16c32cee9909370367a4e86':
    raise SystemExit('Enhanced archive checksum mismatch')
with zipfile.ZipFile(archive) as package:
    package.extractall(sys.argv[1])
ENHANCED
    python3 - "${1}/_LLAPI Enhanced" <<'JOTEGO_ENHANCED'
from pathlib import Path
import hashlib, sys, zipfile
target = Path(sys.argv[1])
packages = {
    'Enhanced-Jotego-2.0.zip': '1e1711dbdf77dc1fcb1ba6aefd867d418b59344bd9471ec3c51f623f35677f6d',
    'Enhanced-Jotego-2.1.zip': '8397676d813344418202c2d226036481f194a6712bef9945a0cf105e74148bec',
}
for name, expected in packages.items():
    archive = Path('.github') / name
    if hashlib.sha256(archive.read_bytes()).hexdigest() != expected:
        raise SystemExit(f'Checksum mismatch: {name}')
    with zipfile.ZipFile(archive) as package:
        if any((target / member).exists() for member in package.namelist()):
            raise SystemExit(f'Duplicate Jotego Enhanced file in {name}')
        package.extractall(target)
JOTEGO_ENHANCED
    printf '%s  %s\n' '8ad6df2d8341090e8db40a03d60c8bccf77d65732ccf898158117e5395ca8f6e' .github/arcade/Toki.mra | sha256sum -c - || exit 1
    copy_file .github/arcade/Toki.mra "${1}/_LLAPI Enhanced/_Arcade/Toki.mra" || exit 1
    printf '%s  %s\n' 'b25f38edd9a4bd0854f15f4e1c015f3cd05368b6aa67b9d6e0f1bf4526fffffb' .github/arcade/jttoki_llapi21.rbf | sha256sum -c - || exit 1
    copy_file .github/arcade/jttoki_llapi21.rbf "${1}/_LLAPI Enhanced/cores/jttoki_llapi21.rbf" || exit 1
    printf '%s  %s\n' 'e3ed47fd9f3cba4e437e2b4f1e65e1a53dc812e2f75fa83313baf7af04b763af' '.github/arcade/Final Fight.mra' | sha256sum -c - || exit 1
    copy_file '.github/arcade/Final Fight.mra' "${1}/_LLAPI Enhanced/_Arcade/Final Fight.mra" || exit 1
    printf '%s  %s\n' 'a899a372192ac9a055dd92346b06025a4af2a3a5db0ee3b7f6947b8f21365268' .github/arcade/jtcps1_llapi21.rbf | sha256sum -c - || exit 1
    copy_file .github/arcade/jtcps1_llapi21.rbf "${1}/_LLAPI Enhanced/cores/jtcps1_llapi21.rbf" || exit 1
    printf '%s  %s\n' 'ed1b545982a258dd9527c87271c4718f66c65222537b1bc55554e7d262b7897e' '.github/arcade/Teenage Mutant Ninja Turtles (World 4 Players, version X).mra' | sha256sum -c - || exit 1
    copy_file '.github/arcade/Teenage Mutant Ninja Turtles (World 4 Players, version X).mra' "${1}/_LLAPI Enhanced/_Arcade/Teenage Mutant Ninja Turtles (World 4 Players, version X).mra" || exit 1
    printf '%s  %s\n' '3814d7013f975b23917d60449c20c425b80b8e9d292917ce599a0e5055459092' .github/arcade/jttmnt_llapi21.rbf | sha256sum -c - || exit 1
    copy_file .github/arcade/jttmnt_llapi21.rbf "${1}/_LLAPI Enhanced/cores/jttmnt_llapi21.rbf" || exit 1
    # Gaiden 2.1 / LLAPI 1.2: replace the shared family core and add the
    # verified World set. The old llapi10 core still serves Ninja Gaiden (US).
    printf '%s  %s\n' '4b1d032c529a7486e807dbaa1cb95e98e0ed69ee3d8ff1e87c9f6551c3f36a3c' '.github/arcade/jtgaiden_llapi21.rbf' | sha256sum -c - || exit 1
    printf '%s  %s\n' '05d7e7484fff0571d138ee1bf8904524e64c09092281754ebe45f732a5344595' '.github/arcade/Shadow Warriors (World, set 1).mra' | sha256sum -c - || exit 1
    copy_file '.github/arcade/jtgaiden_llapi21.rbf' "${1}/_LLAPI Enhanced/cores/jtgaiden_llapi21.rbf"
    copy_file '.github/arcade/Shadow Warriors (World, set 1).mra' "${1}/_LLAPI Enhanced/_Arcade/Shadow Warriors (World, set 1).mra"
    # Road Fighter / Hyper Sports 2.1 with LLAPI 1.2. The existing Hyper Sports
    # MRA is byte-identical to the CI artifact and already targets this core.
    printf '%s  %s\n' '2d810bea18211d3321e3dc95f86f35a71c27b63e1dac4d4291f6c12b02fba134' '.github/arcade/jtroadf_llapi21.rbf' | sha256sum -c - || exit 1
    copy_file '.github/arcade/jtroadf_llapi21.rbf' "${1}/_LLAPI Enhanced/cores/jtroadf_llapi21.rbf"
    # Kiwi Enhanced 2.1 / LLAPI 1.2: six new official games. Preserve TNZS 1.0.
    printf '%s  %s\n' '1934d2335a28cfa34ef3cd5bb1a667a8b4424a5e60de824fe8b90d6571e159f1' '.github/arcade/jtkiwi_llapi21.rbf' | sha256sum -c - || exit 1
    copy_file '.github/arcade/jtkiwi_llapi21.rbf' "${1}/_LLAPI Enhanced/cores/jtkiwi_llapi21.rbf" || exit 1
    printf '%s  %s\n' 'e6d45a2ec6c866bb4d1a36d15f7d227ec9ba67f6da53535e58d04f7d669389fd' '.github/arcade/Arkanoid - Revenge of DOH (World).mra' | sha256sum -c - || exit 1
    copy_file '.github/arcade/Arkanoid - Revenge of DOH (World).mra' "${1}/_LLAPI Enhanced/_Arcade/Arkanoid - Revenge of DOH (World).mra" || exit 1
    printf '%s  %s\n' '0589ec68ef06b415f3ab084d14a23c98dbf91ca610e6aa59f4772ebe4cf0e7e6' '.github/arcade/Chuka Taisen (World) (P0-028-A PCB).mra' | sha256sum -c - || exit 1
    copy_file '.github/arcade/Chuka Taisen (World) (P0-028-A PCB).mra' "${1}/_LLAPI Enhanced/_Arcade/Chuka Taisen (World) (P0-028-A PCB).mra" || exit 1
    printf '%s  %s\n' '4662fe4dd18740bb6d0f4064cbf633653c6b79c30799802a8c5bfa1621f8472e' ".github/arcade/Dr. Toppel's Adventure (World).mra" | sha256sum -c - || exit 1
    copy_file ".github/arcade/Dr. Toppel's Adventure (World).mra" "${1}/_LLAPI Enhanced/_Arcade/Dr. Toppel's Adventure (World).mra" || exit 1
    printf '%s  %s\n' '407ee5bc1f95956bd99d9ea18dbb1365e65b820cb9fcfd5bd42b8d734dfcff0e' '.github/arcade/Extermination (World).mra' | sha256sum -c - || exit 1
    copy_file '.github/arcade/Extermination (World).mra' "${1}/_LLAPI Enhanced/_Arcade/Extermination (World).mra" || exit 1
    printf '%s  %s\n' 'a5275a51af46f254e910ec23bb6a8cb29418bae3f5fc0222e66584cbb1869c5c' '.github/arcade/Insector X (World).mra' | sha256sum -c - || exit 1
    copy_file '.github/arcade/Insector X (World).mra' "${1}/_LLAPI Enhanced/_Arcade/Insector X (World).mra" || exit 1
    printf '%s  %s\n' 'd2d58f355b3338080496c66dd1459eaafa565a248ea842a5e5e56ed8e3fcebc9' '.github/arcade/Kageki (World).mra' | sha256sum -c - || exit 1
    copy_file '.github/arcade/Kageki (World).mra' "${1}/_LLAPI Enhanced/_Arcade/Kageki (World).mra" || exit 1
    # Rastan family 2.1 / LLAPI 1.2: three new games, preserving Rastan 1.0.
    printf '%s  %s\n' '0c7b19f282fbc0b980c333af0e06ed50eebac20a3c9b4725ba816e9cf0f38121' '.github/arcade/Golfing Greats (World, version L).mra' | sha256sum -c - || exit 1
    copy_file '.github/arcade/Golfing Greats (World, version L).mra' "${1}/_LLAPI Enhanced/_Arcade/Golfing Greats (World, version L).mra" || exit 1
    printf '%s  %s\n' 'e5009a9419b8fa5ac9b118fe9ccd2ea1912f76578b18741bd896d582d8224952' '.github/arcade/Lightning Fighters (World).mra' | sha256sum -c - || exit 1
    copy_file '.github/arcade/Lightning Fighters (World).mra' "${1}/_LLAPI Enhanced/_Arcade/Lightning Fighters (World).mra" || exit 1
    printf '%s  %s\n' '5b7167e136d290ada1c7ff6b6f7093ba4b0107751dfb05005b1eddf85ca3f6f5' '.github/arcade/Teenage Mutant Ninja Turtles Turtles in Time (4 Players ver UAA).mra' | sha256sum -c - || exit 1
    copy_file '.github/arcade/Teenage Mutant Ninja Turtles Turtles in Time (4 Players ver UAA).mra' "${1}/_LLAPI Enhanced/_Arcade/Teenage Mutant Ninja Turtles Turtles in Time (4 Players ver UAA).mra" || exit 1
    printf '%s  %s\n' 'a5fc958f4ce961991f2d92ca79eeb3714d38e9cd3adf2a59e3fbda20fa5cc084' .github/arcade/jtriders_llapi21.rbf | sha256sum -c - || exit 1
    copy_file .github/arcade/jtriders_llapi21.rbf "${1}/_LLAPI Enhanced/cores/jtriders_llapi21.rbf" || exit 1
    printf '%s  %s\n' '50996f4de1be9e3ca01567c1c385b65bf469cf70acd194f514fc726670a57bb5' .github/arcade/jtrastan_llapi21.rbf | sha256sum -c - || exit 1
    copy_file .github/arcade/jtrastan_llapi21.rbf "${1}/_LLAPI Enhanced/cores/jtrastan_llapi21.rbf" || exit 1
    printf '%s  %s\n' '53303e0b40e3973f36cb58b39e481edddd0af399b5feaa999c44a1c53dec7f82' '.github/arcade/Operation Wolf (World, rev 2, set 1).mra' | sha256sum -c - || exit 1
    copy_file '.github/arcade/Operation Wolf (World, rev 2, set 1).mra' "${1}/_LLAPI Enhanced/_Arcade/Operation Wolf (World, rev 2, set 1).mra" || exit 1
    printf '%s  %s\n' 'c5405b46fd5dea4766efef50fe29d67725fc78ff8aa785139eed1d9c7f9fdad9' '.github/arcade/Rainbow Islands (rev 1).mra' | sha256sum -c - || exit 1
    copy_file '.github/arcade/Rainbow Islands (rev 1).mra' "${1}/_LLAPI Enhanced/_Arcade/Rainbow Islands (rev 1).mra" || exit 1
    printf '%s  %s\n' '838fbcf8463414b8fc4ce0797bc22438cff924f777a20d565dbea6954f2086cf' '.github/arcade/Rainbow Islands - Extra Version.mra' | sha256sum -c - || exit 1
    copy_file '.github/arcade/Rainbow Islands - Extra Version.mra' "${1}/_LLAPI Enhanced/_Arcade/Rainbow Islands - Extra Version.mra" || exit 1
    # Keep the public 1944 MRA and its RBF path when updating the LLAPI driver.
    printf '%s  %s\n' '0071475a7234878fd21446dcf5ac8d98c4e5caee94e0da85fc35204b5b798e4c' '.github/arcade/jt1944ll12t1.rbf' | sha256sum -c - || exit 1
    copy_file '.github/arcade/jt1944ll12t1.rbf' "${1}/_LLAPI Enhanced/cores/jt1944_llapi050.rbf" || exit 1
    printf '%s  %s\n' '253363c3f855ac61eb441c3ea3146c310d2d90598c21fce13fa1ac611eef1bc9' '.github/consoles/SNES_20261124.rbf' | sha256sum -c - || exit 1
    copy_file '.github/consoles/SNES_20261124.rbf' "${1}/_LLAPI Enhanced/_Console/SNES_20261124.rbf" || exit 1
    printf '%s  %s\n' 'd79c6f723cc6445743eee52ef3f2cc45d2b534166459507bcb9b8e07e0e5da85' '.github/consoles/NeoGeo_Turbo_20261127.rbf' | sha256sum -c - || exit 1
    copy_file '.github/consoles/NeoGeo_Turbo_20261127.rbf' "${1}/_LLAPI Enhanced/_Console/NeoGeo_Turbo_20261127.rbf" || exit 1
    # Reviewed altered-beast-llapi12: CI run 46326691011, source d7efd5f29979f53c411a9d7983e761635ccf6ab8.
    printf '%s  %s\n' 92bbe86aa99ad86cf1e2fb97b66fa5ac08fea79b942de1fa3153eaafd6de4b44 '.github/arcade/Altered Beast (set 8) (8751 317-0078).mra' | sha256sum -c - || exit 1
    copy_file '.github/arcade/Altered Beast (set 8) (8751 317-0078).mra' "${1}/_LLAPI Enhanced/_Arcade/Altered Beast (set 8) (8751 317-0078).mra" || exit 1
    printf '%s  %s\n' 28018bcb1ac0e62edf85b673d0de23fcfbf410d1220439b46e896565f35d8fba '.github/arcade/Altered Beast (set 2) (MC-8123B 317-0066).mra' | sha256sum -c - || exit 1
    copy_file '.github/arcade/Altered Beast (set 2) (MC-8123B 317-0066).mra' "${1}/_LLAPI Enhanced/_Arcade/_alternatives/_Altered Beast/Altered Beast (set 2) (MC-8123B 317-0066).mra" || exit 1
    printf '%s  %s\n' b283c03a14af3ae782042b19748761edd1602f362abd30bb1507cba72182dc9f '.github/arcade/Altered Beast (set 4) (MC-8123B 317-0066).mra' | sha256sum -c - || exit 1
    copy_file '.github/arcade/Altered Beast (set 4) (MC-8123B 317-0066).mra' "${1}/_LLAPI Enhanced/_Arcade/_alternatives/_Altered Beast/Altered Beast (set 4) (MC-8123B 317-0066).mra" || exit 1
    printf '%s  %s\n' 7f5f3a6724a70f7a31f6045716eb7b2253274d9224dd9de2462e090a44db77ef '.github/arcade/Altered Beast (set 5) (FD1094 317-0069).mra' | sha256sum -c - || exit 1
    copy_file '.github/arcade/Altered Beast (set 5) (FD1094 317-0069).mra' "${1}/_LLAPI Enhanced/_Arcade/_alternatives/_Altered Beast/Altered Beast (set 5) (FD1094 317-0069).mra" || exit 1
    printf '%s  %s\n' 0f7166dce1e013ca39d6ee061b5e03e6ec91548e8dbc749259616f3b607300c2 '.github/arcade/Altered Beast (set 6) (8751 317-0076).mra' | sha256sum -c - || exit 1
    copy_file '.github/arcade/Altered Beast (set 6) (8751 317-0076).mra' "${1}/_LLAPI Enhanced/_Arcade/_alternatives/_Altered Beast/Altered Beast (set 6) (8751 317-0076).mra" || exit 1
    printf '%s  %s\n' c5ddfcc833afb1bda8232f1579c555d835098057df7c5fdaf5c89836aa376501 '.github/arcade/Juuouki (set 1, Japan) (FD1094 317-0065).mra' | sha256sum -c - || exit 1
    copy_file '.github/arcade/Juuouki (set 1, Japan) (FD1094 317-0065).mra' "${1}/_LLAPI Enhanced/_Arcade/_alternatives/_Altered Beast/Juuouki (set 1, Japan) (FD1094 317-0065).mra" || exit 1
    printf '%s  %s\n' 229cfe9bc116f10fa69f02953a37488f93aca6d766f5b95b3121b49c430de9d2 '.github/arcade/Juuouki (set 3, Japan) (FD1094 317-0068).mra' | sha256sum -c - || exit 1
    copy_file '.github/arcade/Juuouki (set 3, Japan) (FD1094 317-0068).mra' "${1}/_LLAPI Enhanced/_Arcade/_alternatives/_Altered Beast/Juuouki (set 3, Japan) (FD1094 317-0068).mra" || exit 1
    printf '%s  %s\n' f2fa5599025148f2556a7b438b9fa64c0e8435dc2a9deadd849ac10421b5a391 '.github/arcade/Juuouki (set 7, Japan) (8751 317-0077).mra' | sha256sum -c - || exit 1
    copy_file '.github/arcade/Juuouki (set 7, Japan) (8751 317-0077).mra' "${1}/_LLAPI Enhanced/_Arcade/_alternatives/_Altered Beast/Juuouki (set 7, Japan) (8751 317-0077).mra" || exit 1
    printf '%s  %s\n' b11bca902da7ee34b5b5506591ef1aa9a16102c036917fedf18c914176ad9570 .github/arcade/jtaltbeast_llapi21.rbf | sha256sum -c - || exit 1
    copy_file .github/arcade/jtaltbeast_llapi21.rbf "${1}/_LLAPI Enhanced/cores/jtaltbeast_llapi21.rbf" || exit 1
    # Reviewed 1944-llapi12: CI run 46335045228, source af6d37fe9a315de6a35066efae824ef0e109585a.
    printf '%s  %s\n' e59be389c3fb5d5252d122b1b6d3e831785bdd959bdd9fb2939c3f9c73805b8c .github/arcade/1944.mra | sha256sum -c - || exit 1
    copy_file .github/arcade/1944.mra "${1}/_LLAPI Enhanced/_Arcade/1944.mra" || exit 1
    # Reviewed pktgal-llapi12: CI run 46345648245, source 793e8cc46060cfcc6aaa63f494be35c6e2aaaaf6.
    printf '%s  %s\n' db9b4c5efdba3be8db5fd4aec69081cc5fb94919ad8f1665a5088873c2b567bf '.github/arcade/Pocket Gal (Japan).mra' | sha256sum -c - || exit 1
    copy_file '.github/arcade/Pocket Gal (Japan).mra' "${1}/_LLAPI Enhanced/_Arcade/Pocket Gal (Japan).mra" || exit 1
    printf '%s  %s\n' c2d54634dbc01038cdaa87f258fe0a38d6347b2c6dc88591cbfcef579fef98db '.github/arcade/Pocket Gal (Yada East bootleg).mra' | sha256sum -c - || exit 1
    copy_file '.github/arcade/Pocket Gal (Yada East bootleg).mra' "${1}/_LLAPI Enhanced/_Arcade/_alternatives/_Pocket Gal/Pocket Gal (Yada East bootleg).mra" || exit 1
    printf '%s  %s\n' e36fa52e4085a96eae91db484fd867da46ba513d59938083b4b398a23136213a '.github/arcade/Pocket Gal - unknown card game.mra' | sha256sum -c - || exit 1
    copy_file '.github/arcade/Pocket Gal - unknown card game.mra' "${1}/_LLAPI Enhanced/_Arcade/_alternatives/_Pocket Gal/Pocket Gal - unknown card game.mra" || exit 1
    printf '%s  %s\n' 4fbd7a21eeac1189cea415db6f2f582a40cdcef262309114290022870ad4daa8 '.github/arcade/Pocket Gal 2 (English).mra' | sha256sum -c - || exit 1
    copy_file '.github/arcade/Pocket Gal 2 (English).mra' "${1}/_LLAPI Enhanced/_Arcade/_alternatives/_Pocket Gal/Pocket Gal 2 (English).mra" || exit 1
    printf '%s  %s\n' caffc0a581300af3dd5c03fd95931dc6a2c166e7e068ae5c2829853e1fe3e398 '.github/arcade/Pocket Gal 2 (Japanese).mra' | sha256sum -c - || exit 1
    copy_file '.github/arcade/Pocket Gal 2 (Japanese).mra' "${1}/_LLAPI Enhanced/_Arcade/_alternatives/_Pocket Gal/Pocket Gal 2 (Japanese).mra" || exit 1
    printf '%s  %s\n' 402424ac81086aeafe9540712c2d78a58aca27d387d732c0b294f2b72bfd41a1 '.github/arcade/Super Pool III (English).mra' | sha256sum -c - || exit 1
    copy_file '.github/arcade/Super Pool III (English).mra' "${1}/_LLAPI Enhanced/_Arcade/_alternatives/_Pocket Gal/Super Pool III (English).mra" || exit 1
    printf '%s  %s\n' af34dd1b2571ca7c41f0222bd448743f0c24e7c35fcb03f4f846be72e916f37f '.github/arcade/Super Pool III (I-Vics).mra' | sha256sum -c - || exit 1
    copy_file '.github/arcade/Super Pool III (I-Vics).mra' "${1}/_LLAPI Enhanced/_Arcade/_alternatives/_Pocket Gal/Super Pool III (I-Vics).mra" || exit 1
    printf '%s  %s\n' c41ec6c4cde07bb92c0732301f449f625c3c01d179f490d43571dffc1d437ebe .github/arcade/jtpktgal_llapi20.rbf | sha256sum -c - || exit 1
    copy_file .github/arcade/jtpktgal_llapi20.rbf "${1}/_LLAPI Enhanced/cores/jtpktgal_llapi20.rbf" || exit 1
    # Reviewed cps1-multiplayer-llapi12: CI run 46358688063, source e6d1b68bd5960f6dee9eb7ddc7aeb98b835c5101.
    printf '%s  %s\n' 48e89e46337af8f354f1fe991fca90b5b7456f22acb5d7c0a7f527f9e91d965c '.github/arcade/Adventure Quiz Capcom World 2 (Japan 920611).mra' | sha256sum -c - || exit 1
    copy_file '.github/arcade/Adventure Quiz Capcom World 2 (Japan 920611).mra' "${1}/_LLAPI Enhanced/_Arcade/Adventure Quiz Capcom World 2 (Japan 920611).mra" || exit 1
    printf '%s  %s\n' 57d2a80341e287ac0b7c84303bc80d06463e26bc0503d9ab3791a8c3d1cb36f2 '.github/arcade/Captain Commando (World 911202).mra' | sha256sum -c - || exit 1
    copy_file '.github/arcade/Captain Commando (World 911202).mra' "${1}/_LLAPI Enhanced/_Arcade/Captain Commando (World 911202).mra" || exit 1
    printf '%s  %s\n' 9bfa04c12802af75d02b4f3106f5ba460eca1bd1a5d6000150575608097bbd3d '.github/arcade/Dynasty Wars (USA, B-Board 89624B-x).mra' | sha256sum -c - || exit 1
    copy_file '.github/arcade/Dynasty Wars (USA, B-Board 89624B-x).mra' "${1}/_LLAPI Enhanced/_Arcade/Dynasty Wars (USA, B-Board 89624B-x).mra" || exit 1
    printf '%s  %s\n' 097cc997d592e68e433b51da5f3e429e83bee562487851dd8866c9339a1deafe '.github/arcade/Forgotten Worlds (World, newer).mra' | sha256sum -c - || exit 1
    copy_file '.github/arcade/Forgotten Worlds (World, newer).mra' "${1}/_LLAPI Enhanced/_Arcade/Forgotten Worlds (World, newer).mra" || exit 1
    printf '%s  %s\n' 339cd01a5f233f4ce77c0f7f54552d0dbcf561cc08a786922aa1e3b7da666754 '.github/arcade/Ghouls'"'"'n Ghosts (World).mra' | sha256sum -c - || exit 1
    copy_file '.github/arcade/Ghouls'"'"'n Ghosts (World).mra' "${1}/_LLAPI Enhanced/_Arcade/Ghouls'n Ghosts (World).mra" || exit 1
    printf '%s  %s\n' 131c3397fb9e1b9aaf55ef543b6628e525d2b9f8f747a8445a1a50396410bfe4 '.github/arcade/Gulun.Pa! (Japan 931220 L) (prototype).mra' | sha256sum -c - || exit 1
    copy_file '.github/arcade/Gulun.Pa! (Japan 931220 L) (prototype).mra' "${1}/_LLAPI Enhanced/_Arcade/Gulun.Pa! (Japan 931220 L) (prototype).mra" || exit 1
    printf '%s  %s\n' 5762f0a9c5b3ae5040cd733bddd95a4f68671a9c998c105e9755b7bb8cfa6e35 '.github/arcade/Knights of the Round (World 911127).mra' | sha256sum -c - || exit 1
    copy_file '.github/arcade/Knights of the Round (World 911127).mra' "${1}/_LLAPI Enhanced/_Arcade/Knights of the Round (World 911127).mra" || exit 1
    printf '%s  %s\n' b45ae31ff4db8d4531fc2e4f449b1eda2e54b4c18f91b32becd423f304f8f30f '.github/arcade/Magic Sword Heroic Fantasy (World 900725).mra' | sha256sum -c - || exit 1
    copy_file '.github/arcade/Magic Sword Heroic Fantasy (World 900725).mra' "${1}/_LLAPI Enhanced/_Arcade/Magic Sword Heroic Fantasy (World 900725).mra" || exit 1
    printf '%s  %s\n' a70d5a312cb38852730cf62a0cb6e2664d55da4fd44d7e9987abecdb4a2282db '.github/arcade/Magical Pumpkin Puroland de Daibouken (Japan 960712).mra' | sha256sum -c - || exit 1
    copy_file '.github/arcade/Magical Pumpkin Puroland de Daibouken (Japan 960712).mra' "${1}/_LLAPI Enhanced/_Arcade/Magical Pumpkin Puroland de Daibouken (Japan 960712).mra" || exit 1
    printf '%s  %s\n' 146f166e31cfdc17e32256a9f127748494f95ecc0d624d735418a9fad1266b59 '.github/arcade/Mega Man The Power Battle (CPS1, USA 951006).mra' | sha256sum -c - || exit 1
    copy_file '.github/arcade/Mega Man The Power Battle (CPS1, USA 951006).mra' "${1}/_LLAPI Enhanced/_Arcade/Mega Man The Power Battle (CPS1, USA 951006).mra" || exit 1
    printf '%s  %s\n' 293d5a404fed7819ec1344e29d893bed7daf9303cea137dbd5338afc1f21767f '.github/arcade/Mega Twins (World 900619).mra' | sha256sum -c - || exit 1
    copy_file '.github/arcade/Mega Twins (World 900619).mra' "${1}/_LLAPI Enhanced/_Arcade/Mega Twins (World 900619).mra" || exit 1
    printf '%s  %s\n' a883408c19f29c48417eef1533f95de68b6f1a03c2659dda17ee1b98be64e600 '.github/arcade/Mercs (World 900302).mra' | sha256sum -c - || exit 1
    copy_file '.github/arcade/Mercs (World 900302).mra' "${1}/_LLAPI Enhanced/_Arcade/Mercs (World 900302).mra" || exit 1
    printf '%s  %s\n' 820af90e1afbe30179c340d833fcdd194d858281f72f508ab7c8c18237c0e162 '.github/arcade/Nemo (World 901130).mra' | sha256sum -c - || exit 1
    copy_file '.github/arcade/Nemo (World 901130).mra' "${1}/_LLAPI Enhanced/_Arcade/Nemo (World 901130).mra" || exit 1
    printf '%s  %s\n' 38a5ec775dc764b11a36cf3ce7749b657d83159a077db8aca16b1f5c1133daa2 '.github/arcade/Pang! 3 (Europe 950601).mra' | sha256sum -c - || exit 1
    copy_file '.github/arcade/Pang! 3 (Europe 950601).mra' "${1}/_LLAPI Enhanced/_Arcade/Pang! 3 (Europe 950601).mra" || exit 1
    printf '%s  %s\n' c37779a1585ff47ef7efa07f12990a82be84b1c2e17a57dad15cb520071f254c '.github/arcade/Pnickies (Japan 940608).mra' | sha256sum -c - || exit 1
    copy_file '.github/arcade/Pnickies (Japan 940608).mra' "${1}/_LLAPI Enhanced/_Arcade/Pnickies (Japan 940608).mra" || exit 1
    printf '%s  %s\n' 17d905033177276a503394faa50886815250c6d97cf36dd03eb8aae51885476e '.github/arcade/Pokonyan! Balloon (Japan 940322).mra' | sha256sum -c - || exit 1
    copy_file '.github/arcade/Pokonyan! Balloon (Japan 940322).mra' "${1}/_LLAPI Enhanced/_Arcade/Pokonyan! Balloon (Japan 940322).mra" || exit 1
    printf '%s  %s\n' 8601f598342788ee961d49fe002e21e0746229025b74014184fe7b5a809bc21d '.github/arcade/Quiz & Dragons Capcom Quiz Game (USA 920701).mra' | sha256sum -c - || exit 1
    copy_file '.github/arcade/Quiz & Dragons Capcom Quiz Game (USA 920701).mra' "${1}/_LLAPI Enhanced/_Arcade/Quiz & Dragons Capcom Quiz Game (USA 920701).mra" || exit 1
    printf '%s  %s\n' 9ce9469b794d50160d84922e7756621f4d5ce9449feba5eba74884ec1521bb7a '.github/arcade/Quiz Tonosama no Yabou 2 Zenkoku-ban (Japan 950123).mra' | sha256sum -c - || exit 1
    copy_file '.github/arcade/Quiz Tonosama no Yabou 2 Zenkoku-ban (Japan 950123).mra' "${1}/_LLAPI Enhanced/_Arcade/Quiz Tonosama no Yabou 2 Zenkoku-ban (Japan 950123).mra" || exit 1
    printf '%s  %s\n' 0db85af770c48ebb279695446837a81c87497268f1eb6a9f11e4372a4fab8a71 '.github/arcade/Street Fighter II The World Warrior (World 910522).mra' | sha256sum -c - || exit 1
    copy_file '.github/arcade/Street Fighter II The World Warrior (World 910522).mra' "${1}/_LLAPI Enhanced/_Arcade/Street Fighter II The World Warrior (World 910522).mra" || exit 1
    printf '%s  %s\n' e35f819397882c2785b911670348d0d7f03a3672e4f5fd3fe93b2bc4f1e50ac3 '.github/arcade/Street Fighter II'"'"' Champion Edition (World 920513).mra' | sha256sum -c - || exit 1
    copy_file '.github/arcade/Street Fighter II'"'"' Champion Edition (World 920513).mra' "${1}/_LLAPI Enhanced/_Arcade/Street Fighter II' Champion Edition (World 920513).mra" || exit 1
    printf '%s  %s\n' 9af06401615c222ac21254da5aaba6dcd0dd752477dbf83499ce6432afad53bb '.github/arcade/Street Fighter II'"'"' Champion Re-Edit (Hack, v0.29.7).mra' | sha256sum -c - || exit 1
    copy_file '.github/arcade/Street Fighter II'"'"' Champion Re-Edit (Hack, v0.29.7).mra' "${1}/_LLAPI Enhanced/_Arcade/Street Fighter II' Champion Re-Edit (Hack, v0.29.7).mra" || exit 1
    printf '%s  %s\n' 86d9adffcaef1e80a6fc3566f42feacf6e4a87c6577091a42e9a340e48063263 '.github/arcade/Street Fighter II'"'"' Hyper Fighting (World 921209).mra' | sha256sum -c - || exit 1
    copy_file '.github/arcade/Street Fighter II'"'"' Hyper Fighting (World 921209).mra' "${1}/_LLAPI Enhanced/_Arcade/Street Fighter II' Hyper Fighting (World 921209).mra" || exit 1
    printf '%s  %s\n' c055b332178243a21a5dd5607a79103d4cf844f383d5112ba624af2ab51c4132 '.github/arcade/Street Fighter II'"'"' Special Champion Edition (Sr Street hack).mra' | sha256sum -c - || exit 1
    copy_file '.github/arcade/Street Fighter II'"'"' Special Champion Edition (Sr Street hack).mra' "${1}/_LLAPI Enhanced/_Arcade/Street Fighter II' Special Champion Edition (Sr Street hack).mra" || exit 1
    printf '%s  %s\n' f3703be11416a23427b2d6cac6437cb6cd0438d730a49fd3418b516d4799f2e6 '.github/arcade/Street Fighter Zero (CPS Changer, Japan 951020).mra' | sha256sum -c - || exit 1
    copy_file '.github/arcade/Street Fighter Zero (CPS Changer, Japan 951020).mra' "${1}/_LLAPI Enhanced/_Arcade/Street Fighter Zero (CPS Changer, Japan 951020).mra" || exit 1
    printf '%s  %s\n' a02e7f85ef9e77bf6f1c9232e50d7a6e0bead5b9ffe89a219915404c45cae2c8 '.github/arcade/Strider (USA, B-Board 89624B-2).mra' | sha256sum -c - || exit 1
    copy_file '.github/arcade/Strider (USA, B-Board 89624B-2).mra' "${1}/_LLAPI Enhanced/_Arcade/Strider (USA, B-Board 89624B-2).mra" || exit 1
    printf '%s  %s\n' 013ab6a477b38ea935040cd24bfe60f0af9965dc0323b8966df1612d62fd8263 '.github/arcade/The King of Dragons (World 910805).mra' | sha256sum -c - || exit 1
    copy_file '.github/arcade/The King of Dragons (World 910805).mra' "${1}/_LLAPI Enhanced/_Arcade/The King of Dragons (World 910805).mra" || exit 1
    printf '%s  %s\n' 364f953cf9f0e3e30af6df24aab81c9a8d6f0b7f1951fc7405a65a70f1f2056e '.github/arcade/Three Wonders (World 910520).mra' | sha256sum -c - || exit 1
    copy_file '.github/arcade/Three Wonders (World 910520).mra' "${1}/_LLAPI Enhanced/_Arcade/Three Wonders (World 910520).mra" || exit 1
    printf '%s  %s\n' 3bc03b880ffcf52e69944be0bd199d63c8557bdf4d1ba6c69a39b7b8ca389c1a '.github/arcade/U.N. Squadron (USA).mra' | sha256sum -c - || exit 1
    copy_file '.github/arcade/U.N. Squadron (USA).mra' "${1}/_LLAPI Enhanced/_Arcade/U.N. Squadron (USA).mra" || exit 1
    printf '%s  %s\n' 1deb1d76839fe83adb6265ac06437e1b8461b4fe14214c9a23fb0fd772eefdd4 '.github/arcade/Varth Operation Thunderstorm (World 920714).mra' | sha256sum -c - || exit 1
    copy_file '.github/arcade/Varth Operation Thunderstorm (World 920714).mra' "${1}/_LLAPI Enhanced/_Arcade/Varth Operation Thunderstorm (World 920714).mra" || exit 1
    printf '%s  %s\n' ea664cd8db9ebfbc5d081fa5b73df69a1113e64cf94f6527c554655e1eab6a0b '.github/arcade/Willow (World).mra' | sha256sum -c - || exit 1
    copy_file '.github/arcade/Willow (World).mra' "${1}/_LLAPI Enhanced/_Arcade/Willow (World).mra" || exit 1
    # Reviewed cal50-llapi12: CI run 46392299676, source dba3fcc6228edc597bf7e0720bbf2355428bfafc.
    printf '%s  %s\n' c1677ab7fd4f3996dd9a5304c640893f45491b73de2693d976fd71a3c4d15744 '.github/arcade/Caliber 50 (Ver. 1.01).mra' | sha256sum -c - || exit 1
    copy_file '.github/arcade/Caliber 50 (Ver. 1.01).mra' "${1}/_LLAPI Enhanced/_Arcade/Caliber 50 (Ver. 1.01).mra" || exit 1
    printf '%s  %s\n' 596e89056599fd1497d5376a6df26eeda26b53aba90a93d9c5c0de754af3d44e .github/arcade/jtcal50_llapi20.rbf | sha256sum -c - || exit 1
    copy_file .github/arcade/jtcal50_llapi20.rbf "${1}/_LLAPI Enhanced/cores/jtcal50_llapi20.rbf" || exit 1
    # Reviewed commando-llapi12: CI run 46415445972, source 48bdd87f59de4ded4eeb0a4540ba4fd3d3552bc0.
    printf '%s  %s\n' 6156202bcf1320fd74d8ae7a8362d08934cae8a74699228a0c013737d880be48 .github/arcade/Commando.mra | sha256sum -c - || exit 1
    copy_file .github/arcade/Commando.mra "${1}/_LLAPI Enhanced/_Arcade/Commando.mra" || exit 1
    printf '%s  %s\n' 0cdbd2a06747a6f83a80b315609dca3c0ce15e4691ee4e8ef94891974feadf0e .github/arcade/jtcommnd_llapi10.rbf | sha256sum -c - || exit 1
    copy_file .github/arcade/jtcommnd_llapi10.rbf "${1}/_LLAPI Enhanced/cores/jtcommnd_llapi10.rbf" || exit 1
    # Reviewed black-tiger-llapi12: CI run 46426658388, source 8c6b9ccff04f45b6ca52bafb6ea3da9f309d3095.
    printf '%s  %s\n' cec70689fa2dc785324fc45537f1402340e0ec1a351e0187c16b56b561e4761e '.github/arcade/Black Tiger.mra' | sha256sum -c - || exit 1
    copy_file '.github/arcade/Black Tiger.mra' "${1}/_LLAPI Enhanced/_Arcade/Black Tiger.mra" || exit 1
    printf '%s  %s\n' a763a13c0abacd938b6a3757dac79186df4900d3d1ee4869c9006a60f63c3e04 .github/arcade/jtbtiger_llapi10.rbf | sha256sum -c - || exit 1
    copy_file .github/arcade/jtbtiger_llapi10.rbf "${1}/_LLAPI Enhanced/cores/jtbtiger_llapi10.rbf" || exit 1
    # Reviewed biocom-llapi12: CI run 46476414527, source 87f14e86d8f4eefe310c20077238d6fd1c589c63.
    printf '%s  %s\n' 783f5dbb1d4a97eb6ddc0c7804c0bac53a5bb0f2220e97b3fda7c7c8805dd44c '.github/arcade/Bionic Commando (Euro).mra' | sha256sum -c - || exit 1
    copy_file '.github/arcade/Bionic Commando (Euro).mra' "${1}/_LLAPI Enhanced/_Arcade/Bionic Commando (Euro).mra" || exit 1
    printf '%s  %s\n' a8aa88cb711dbe6afbe6d7c0a4275caad03e699fdc8aa84e7f4f12dfb74c3bbc .github/arcade/jtbiocom_llapi10.rbf | sha256sum -c - || exit 1
    copy_file .github/arcade/jtbiocom_llapi10.rbf "${1}/_LLAPI Enhanced/cores/jtbiocom_llapi10.rbf" || exit 1
    # Reviewed ajax-llapi12: CI run 46493517156, source e8a69ff04f3c645bbc25afadc4c164301fbbe5f0.
    printf '%s  %s\n' 39da0bd47560015e8064f7feaee83f953d0f8ea8a8abec88c9a89b59c4fb192b .github/arcade/Ajax.mra | sha256sum -c - || exit 1
    copy_file .github/arcade/Ajax.mra "${1}/_LLAPI Enhanced/_Arcade/Ajax.mra" || exit 1
    printf '%s  %s\n' 0df84fec5965504c4de4d43187c60d6f18cc62039ac958d123baacfada393cbc .github/arcade/jtajax_llapi10.rbf | sha256sum -c - || exit 1
    copy_file .github/arcade/jtajax_llapi10.rbf "${1}/_LLAPI Enhanced/cores/jtajax_llapi10.rbf" || exit 1
    # Maintainer-requested N64 LLAPI 1.2 rumble test builds. Verify both exact
    # compiled binaries and preserve their original timing acceptance results.
    printf '%s  %s\n' b12ae077de4b1e229af91085ec2760e453bda49fc2810d875bacc6a10bc670f3 .github/N64-LLAPI12-Rumble-Experimental-20261203-r2.zip | sha256sum -c - || exit 1
    python3 .github/n64_experimental.py install \
        --archive .github/N64-LLAPI12-Rumble-Experimental-20261203-r2.zip \
        --target "${1}" || exit 1
    # Experimental controller profiles retain the original source/build evidence
    # and acceptance flags. Validate all six complete packages before writing.
    python3 .github/controller_profiles_experimental.py install \
        --archive .github/LLAPI-Controller-Profiles-Experimental-20261203.zip \
        --sha256 fa74183bad49a3c34274b72e8a3d5291c91e146388832b793b4bd4639e029703 \
        --target "${1}" || exit 1
    # Enhanced LLAPI 1.2 variants keep the four earlier experimental binaries.
    # Verify original build evidence and preserved predecessor hashes before install.
    python3 .github/controller_profiles_experimental.py install \
        --archive .github/LLAPI12-Controller-Profiles-Experimental-20261204.zip \
        --sha256 3961500445820655dcf2423afebed31805d43f7b7d5f0748b973d9a51c29718c \
        --target "${1}" || exit 1
    # Apply the requested SNES NTT menu names after predecessor verification.
    python3 .github/controller_profiles_catalog.py --target "${1}" || exit 1
    # Console upstream refreshes use separately pinned original build packages.
    # Add only to Enhanced experimental staging; keep all existing catalog entries.
    python3 .github/console_refresh_experimental.py install \
        --catalog .github/console_refresh_packages.json \
        --target "${1}" || exit 1
    # Rename the assembled directory before generating the Update All index.
    if [[ -e "${1}/_SNAC+LLAPI Enhanced" ]]; then
        echo "Enhanced catalog destination already exists" >&2
        exit 1
    fi
    mv -- "${1}/_LLAPI Enhanced" "${1}/_SNAC+LLAPI Enhanced" || exit 1
fi











