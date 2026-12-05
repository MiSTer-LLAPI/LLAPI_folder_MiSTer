#!/usr/bin/env python3
"""Seal a reviewed console build while preserving original Actions ZIPs and API receipts."""
import argparse
from datetime import datetime
import gzip
import io
from pathlib import Path
import tarfile

from controller_profiles_experimental import json_bytes, require, sha256, zip_files
from package_controller_profiles import build_zip
from console_refresh_experimental import (
    DESTINATION, MAX_ARCHIVE_BYTES, PACKAGE, ROLES, VALIDATORS,
    SPECIAL_VALIDATORS, artifact_kinds, evidence_roles, encode_json, experimental_disposition,
    git_object, outcome_keys, require_generated_rbf, source_tree_sha, validate_package, verify_core,
    package_limit, release_transport,
)


def source_snapshot(given, build, commit_data, tree_data):
    root = Path(given['source_directory']).resolve()
    commit, tree = json_bytes(commit_data), json_bytes(tree_data)
    require(commit.get('sha') == build['source_commit'] and
            commit.get('tree', {}).get('sha') == tree.get('sha') == build['source_tree'] and
            tree.get('truncated') is False, 'source API receipts do not describe the compiled commit/tree')
    records, source, gitlinks = {}, {}, {}
    for item in tree['tree']:
        if item['type'] == 'tree':
            continue
        name = item['path']
        if item['type'] == 'commit':
            gitlinks[name] = {'mode': item['mode'], 'git_commit_sha': item['sha']}
            continue
        require(item['type'] == 'blob' and item['mode'] in ('100644', '100755'), 'unsupported source entry')
        require(name in build['source_files_sha256'], 'source path missing from build inventory: ' + name)
        record = {'mode': item['mode'], 'git_blob_sha': item['sha'], 'bytes': item['size'],
                  'sha256': build['source_files_sha256'][name]}
        records[name] = record
        if name.startswith('releases/') and name.endswith('.rbf'):
            continue
        path = root / name
        require(path.resolve().is_relative_to(root) and path.is_file() and not path.is_symlink(),
                'missing/unsafe local source: ' + name)
        data = path.read_bytes()
        require(sha256(data) == record['sha256'] and len(data) == record['bytes'] and
                git_object('blob', data) == record['git_blob_sha'], 'local source differs from compiled bytes: ' + name)
        source[name] = data
    require(set(records) == set(build['source_files_sha256']) and
            source_tree_sha(records, gitlinks) == build['source_tree'], 'full source inventory/tree mismatch')
    inventory = {'schema_version': 1, 'source_commit': build['source_commit'],
                 'source_tree': build['source_tree'], 'files': records, 'gitlinks': gitlinks}
    output = io.BytesIO()
    with gzip.GzipFile(fileobj=output, mode='wb', mtime=0) as compressed:
        with tarfile.open(fileobj=compressed, mode='w') as archive:
            for name, data in sorted(source.items()):
                item = tarfile.TarInfo('source/' + name)
                item.size = len(data)
                item.mode = int(records[name]['mode'], 8) & 0o777
                item.mtime = 0
                archive.addfile(item, io.BytesIO(data))
    return output.getvalue(), encode_json(inventory), sorted(set(records) - source.keys())


def prepare_core(core, given, date):
    require(core in VALIDATORS, 'console validator has not been reviewed: ' + core)
    require(given.get('ready_for_experimental_handoff') is True,
            core + ': input handoff is pending; no installable package will be created')
    config = VALIDATORS[core]
    files, paths = {}, {}
    generated_roles = {'source_archive', 'source_inventory'}
    for role, filename in evidence_roles(config).items():
        destination = 'cores/' + core + '/' + filename
        paths[role] = destination
        if role not in generated_roles:
            source = Path(given[role])
            require(source.is_file(), 'missing evidence input: ' + role)
            files[destination] = source.read_bytes()
    reports = zip_files(files[paths['build_archive']])
    build = json_bytes(reports['BUILD.json'])
    require_generated_rbf(build)
    require(build['source_commit'] == given['expected_source_commit'] and
            str(build['run_id']) == str(given['expected_run_id']), 'handoff source/run mismatch')
    archive, inventory, excluded = source_snapshot(
        given, build, files[paths['source_commit_api']], files[paths['source_tree_api']])
    files[paths['source_archive']], files[paths['source_inventory']] = archive, inventory
    generated = build['generated_rbf']
    entry = {key: config[key] for key in ('repository', 'revision', 'upstream_repository', 'variant', 'validator')}
    entry.update(
        source_commit=build['source_commit'], source_tree=build['source_tree'],
        upstream_commit=build['upstream_commit'], legacy_llapi_commit=build['legacy_llapi_commit'],
        run_id=str(build['run_id']), run_attempt=str(build['run_attempt']),
        artifact_ids={kind: given[kind + '_artifact_id'] for kind in artifact_kinds(config)},
        files=paths, build_json_sha256=sha256(reports['BUILD.json']), excluded_source_paths=excluded,
        original_outcomes={key: build.get(key) for key in outcome_keys(config)},
        disposition=experimental_disposition(build, json_bytes(reports['TIMING-native.json']),
                                             json_bytes(reports['TIMING-multicorner.json'])),
        rbf={'member': generated['archived_as'], 'bytes': generated['bytes'], 'sha256': generated['sha256'],
             'menu_name': config['menu_prefix'] + '_Experimental_' + date + '.rbf'},
    )
    for key in config.get('source_reference_fields', ()):
        require(key in build, 'missing original source reference: ' + key)
        entry[key] = build[key]
    policy = SPECIAL_VALIDATORS.get(config.get('validator'))
    if policy is not None and hasattr(policy, 'prepare_launcher'):
        entry['launcher'] = policy.prepare_launcher(entry, date)
    _, summary = verify_core(core, entry, files, date)
    return entry, files, summary


def make_package(inputs, transport='local'):
    limit = package_limit(transport)
    require(inputs.get('schema_version') == 1 and inputs.get('package') == PACKAGE and
            inputs.get('destination') == DESTINATION, 'unsupported console handoff identity/destination')
    date = inputs['date']
    require(datetime.strptime(date, '%Y%m%d').strftime('%Y%m%d') == date, 'invalid release date')
    require(inputs.get('cores') and set(inputs['cores']).issubset(VALIDATORS), 'unsupported/empty handoff cores')
    files, entries, summaries = {}, {}, []
    for core, given in inputs['cores'].items():
        entry, additions, summary = prepare_core(core, given, date)
        entries[core] = entry
        files.update(additions)
        summaries.append(summary)
    rows = []
    for core, entry in entries.items():
        outcome = entry['original_outcomes']
        timing = 'passou' if outcome['compile_and_timing_passed'] else '**falhou — diagnóstico experimental**'
        rows.append('| ' + core + ' | ' + entry['variant'] + ' | ' + timing + ' | [' + entry['source_commit'][:8] +
                    '](https://github.com/' + entry['repository'] + '/commit/' + entry['source_commit'] + ') | [' +
                    entry['run_id'] + '](https://github.com/' + entry['repository'] + '/actions/runs/' + entry['run_id'] + ') |')
    usage = []
    for core in entries:
        notes = VALIDATORS[core].get('usage_notes', ())
        if notes:
            usage.append('## ' + core + '\n\n' + '\n\n'.join(notes))
    files['README.pt.md'] = ('# Consolas LLAPI 1.2 — builds experimentais\n\n'
        'Destino: `' + DESTINATION + '`. Os clássicos e os builds anteriores permanecem disponíveis.\n\n'
        '| Core | Variante | Compilação e timing | Fonte | Run |\n| --- | --- | --- | --- | --- |\n' +
        '\n'.join(rows) + '\n\n'
        '**Validação física de CDC e hardware pendente. Nenhum build deste pacote é declarado estável.** '
        'Os resultados de timing são os originais; um RBF gerado não representa aprovação de timing. '
        'Os ZIPs Actions, comprovativos API e fontes são preservados sem alterar os resultados. '
        'O manifest fixa SHA do core/upstream, variante, ferramenta, artefactos, hashes e limitações.\n' +
        ('\n' + '\n\n'.join(usage) + '\n' if usage else '')).encode()
    manifest = {'schema_version': 1, 'package': PACKAGE, 'date': date, 'destination': DESTINATION,
                'driver_version': '1.2', 'stable_accepted': False, 'hardware_validation': 'pending',
                'cores': entries, 'files': {name: {'bytes': len(data), 'sha256': sha256(data)}
                                          for name, data in files.items()}}
    if transport == release_transport.TRANSPORT:
        require(set(entries) == {'Vectrex'}, 'Release transport is reviewed only for this Vectrex bundle')
        manifest['transport'] = transport
    files['MANIFEST.json'] = encode_json(manifest)
    data = build_zip(files, date)
    require(len(data) < limit, 'package exceeds its reviewed transport limit; preserve all original evidence')
    _, payloads, summaries = validate_package(data, sha256(data), transport)
    return data, {'schema_version': 1, 'archive_bytes': len(data), 'archive_sha256': sha256(data),
                  'destination': DESTINATION, 'files_to_install': len(payloads), 'cores': summaries,
                  'original_actions_archives_unmodified': True, 'source_git_tree_verified': True,
                  'stable_accepted': False, 'hardware_validation': 'pending',
                  'transport': transport, 'archive_limit_bytes': limit}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--inputs', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--receipt', type=Path, required=True)
    parser.add_argument('--transport', choices=('local', release_transport.TRANSPORT), default='local')
    args = parser.parse_args()
    data, receipt = make_package(json_bytes(args.inputs.read_bytes()), args.transport)
    # Refuse to replace an earlier sealed archive or receipt with different bytes.
    for path, content in ((args.output, data), (args.receipt, encode_json(receipt))):
        require(not path.exists() or path.read_bytes() == content, 'refusing to overwrite sealed package/receipt')
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.receipt.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(data)
    args.receipt.write_bytes(encode_json(receipt))
    print(encode_json(receipt).decode(), end='')


if __name__ == '__main__':
    main()
