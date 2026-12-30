#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Install only the pinned experimental Display and Memory Lab packages."""
import collections, csv, hashlib, io, json, re, stat, sys, zipfile
from pathlib import Path, PurePosixPath
CATEGORIES={'Setup','Hold','Recovery','Removal','Minimum Pulse Width'}
MODELS={'Slow 1100mV 100C','Slow 1100mV -40C','Fast 1100mV 100C','Fast 1100mV -40C'}
def require(ok,msg):
    if not ok: raise ValueError(msg)
def sha(b): return hashlib.sha256(b).hexdigest()
def verify(meta,here):
    raw=(here/meta['archive']).read_bytes()
    require(sha(raw)==meta['sha256'],'archive SHA-256 mismatch')
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        names=meta['names']
        require(len(z.infolist())==len(names) and set(z.namelist())==set(names),'archive inventory')
        require(all(stat.S_ISREG(x.external_attr>>16) and x.file_size>0 and not x.flag_bits&1 for x in z.infolist()) and sum(x.file_size for x in z.infolist())<64*1024*1024,'unsafe archive')
        files={k:z.read(k) for k in names}
    q=json.loads(files[meta['qual']])
    require(q['source']==meta['source'] and q['hardware_verified'] is False and q['simulation_passed'] is True and q['timing_passed'] is True and q['tns_zero'] is True,'qualification')
    require(set(q['files'])==set(files)-{meta['qual']},'manifest inventory')
    require(all(v=={'bytes':len(files[k]),'sha256':sha(files[k])} for k,v in q['files'].items()),'member digest')
    core=PurePosixPath(meta['core'])
    require(core.parts[:2]==('_Enhanced SNAC+LLAPI','_Utilities') and core.suffix=='.rbf','core path')
    for k in files:
        p=PurePosixPath(k)
        require(not p.is_absolute() and '..' not in p.parts and (k==meta['core'] or p.parts[:2]==('docs',q['lab']+'-Lab')),'unsafe member')
    summary=files[meta['report']].decode()
    rows=re.findall(r"^Type\s*:\s*(.*?) Model (Setup|Hold|Recovery|Removal|Minimum Pulse Width) '([^']+)'\s*\nSlack\s*:\s*([-+]?\d+(?:\.\d+)?)\s*\nTNS\s*:\s*([-+]?\d+(?:\.\d+)?)\s*$",summary,re.M)
    require(len(rows)==meta['rows']==q['rows']==len(re.findall(r'^Type\s*:',summary,re.M)),'incomplete report')
    require({(a,b) for a,b,*_ in rows}=={(a,b) for a in MODELS for b in CATEGORIES},'incomplete corners')
    require(all(float(s)>=0 and float(t)==0 for a,b,k,s,t in rows),'timing violation')
    require(all(any(a==m and b==c and meta['clock'] in k for a,b,k,*_ in rows) for m in MODELS for c in ('Setup','Hold')),'core clock missing')
    observed=[];key=None
    for line in files[meta['raw']].decode(errors='replace').splitlines():
        p=re.fullmatch(r'; (.*?) Model (Setup|Hold|Recovery|Removal|Minimum Pulse Width) Summary\s*;',line)
        if p: key=p.groups();continue
        if key:
            cells=[v.strip() for v in line.strip().strip(';').split(';')]
            if len(cells)==3 and re.fullmatch(r'[-+]?\d+(?:\.\d+)?',cells[1]) and re.fullmatch(r'[-+]?\d+(?:\.\d+)?',cells[2]):
                observed.append((*key,cells[0],float(cells[1]),float(cells[2])))
            elif line.startswith(';') and len(cells)==1: key=None
    require(collections.Counter(observed)==collections.Counter((a,b,k,float(s),float(t)) for a,b,k,s,t in rows),'raw and summary reports differ')
    require(q['worst_slack_ns']=={c:min(float(r[3]) for r in rows if r[1]==c) for c in CATEGORIES},'slack receipt differs')
    return files,q
def verify_x1(meta,files,q,evidence,qsf):
    # This build has no shared output path. Never treat it as a VGA or Dual variant.
    require(meta['sha256']=='6f1dc47e99c477cfbbfebe41574fa7566f10a06e37814e51f621299c180d706c','X1 distribution archive')
    require(q['version']=='1.0 X1' and q['artifact_id']==16678407400 and q['reports_id']==16678935626,'X1 artifacts')
    digests=['29a23e66323091296c5969ff396776de1f117d7d4205e17a22364e6ed71677e1',
             'f3bee998c971a96ba78dd19398ca84f6c93f5c5c360872d8c1016e285162eff5']
    require([q['artifact_sha256'],q['reports_sha256']]==digests and
            [r.split()[0] for r in files[evidence+'ci-artifacts.sha256'].decode().splitlines()]==digests,'X1 artifact digests')
    require('sys_analog.tcl' not in qsf and 'MISTER_DUAL_SDRAM' not in qsf,'X1 pin template')
    pins=list(csv.DictReader(io.StringIO(files[evidence+'inputs.csv'].decode())))
    fitted=files[evidence+'Memory_Lab.pin'].decode(errors='replace')
    assigned=files[evidence+'sys/x1.tcl'].decode().splitlines()
    require(len(pins)==len({p['Pin #'] for p in pins})==36,'X1 shared pin count')
    for i,pin in enumerate(pins):
        name='ML10_SHARED['+str(i)+']'
        ball=pin['Pin #']
        require(pin['Name']==name and pin['Weak Pull Up']=='Off' and pin['Bus Hold']=='no' and
                pin['Termination']=='Off' and pin['Location assigned by']=='User','X1 passive input')
        require('set_location_assignment PIN_'+ball+' -to {'+name+'}' in assigned and
                re.search(r'^'+re.escape(name)+r'\s*:\s*'+re.escape(ball)+r'\s*:\s*input\s*:',fitted,re.M),'X1 fitted input')
    audit=files[evidence+'x1-audit.txt'].decode()
    require('PASS 145 assigned locations, 36 shared inputs without pull-up, hold or termination, 69 primary packed registers' in audit and
            'PASS 164 timing rows cross-checked' in audit and 'SHA256 '+sha(files[meta['core']])+' Memory_Lab.rbf' in audit,'X1 fit audit')
    sim=files[evidence+'simulation-x1.log'].decode()
    require('PASS 23 X1 source, ROM and assignment hashes match CI' in sim and
            re.findall(r'^PASS X1 case (\d+)',sim,re.M)==[str(i) for i in range(13)] and
            'PASS keyless 96 to 48 to MemTest Auto 167 MHz, primary write without Start' in sim,'X1 startup and bank simulations')

# Experimental XSD and XDS are fixed pinouts. Admit the two audited images together.
# (source, variant) -> (version, attempt, artifact ID, CI digest, distribution digest)
PAIR={
    ('9ac37f767a59a3f94dfc4d757da7e72f6c99550b','vga'): (
        '1.0 XSD',1,16694713804,
        'dbe54c94c679d9fdbb01af1a3be6d50a39bd0d6922a114a07173a592543ff411',
        'f1295dd7f1f2ed9126ab2e24e63e8eab52c46082dedacb0a7aefbed785b90a92'),
    ('9ac37f767a59a3f94dfc4d757da7e72f6c99550b','dual'): (
        '1.0 XDS',1,16694663266,
        '05dc06bd6189b470723c680599b4ec1cc2ce26fde87499ef3d24080c181c3a36',
        'ec6adf851dc760d8d6d14fa20d1ee41386985123c4bd08519affa67d60509725'),
}

def verify_pair(meta,files,q,evidence):
    source,variant=q['source'],q['variant']
    version,attempt,artifact,digest,archive=PAIR[(source,variant)]
    require(q['version']==version and meta['sha256']==archive,'fixed pinout distribution identity')
    require(q['artifact_id']==artifact and q['artifact_sha256']==digest,'fixed pinout CI artifact')
    require(files[evidence+'ci-artifact.sha256'].decode().split()[0]==digest,'fixed pinout artifact digest')
    label='XSD' if variant=='vga' else 'XDS'
    packing=69 if variant=='vga' else 136
    audit=files[evidence+'offline-audit.txt'].decode().splitlines()
    require(f'PASS {label} {source} run {q["run"]} attempt {attempt} seed {q["seed"]}' in audit and
            'SHA256 '+sha(files[meta['core']])+' Memory_Lab.rbf' in audit and
            'PASS 672 package positions and 145 user I/O directions and electrical settings' in audit and
            f'PASS {variant}: 145/145 physical pin locations; {packing}/{packing} I/O registers' in audit and
            f'PASS {q["rows"]} timing rows cross-checked against the full report' in audit,'fixed pinout fit audit')
    staged=files[evidence+'staged.sha256'].decode().splitlines()
    require(f'PASS {len(staged)} staged hashes and project settings' in audit,'project hashes')
    sim=files[evidence+'simulation-pair.log'].decode().splitlines()
    require(sim and all(line.startswith('PASS '+label+' ') for line in sim) and
            any('keyless' in line for line in sim),'fixed pinout simulation')
    if variant=='dual':
        require('PASS XDS 20 tri-state outputs, 16 registered DQ enables with weak pull-ups' in audit and
                all(any(line.startswith(f'PASS XDS Dual case {i} ') for line in sim) for i in range(16)),'Dual consent checks')
    else:
        require(all(any(line.startswith(f'PASS XSD VGA case {i},') for line in sim) for i in (0,1)),'VGA scan checks')
    src=[raw for name,raw in files.items() if name.endswith('/source/Memory-Lab-1.0-XSD-XDS-Source.zip')]
    require(len(src)==1,'fixed pinout source archive')
    with zipfile.ZipFile(io.BytesIO(src[0])) as z:
        require(z.comment.decode()==source and z.testzip() is None,'fixed pinout source revision')
    tests=[raw for name,raw in files.items() if name.endswith('/source/Memory-Lab-1.0-XSD-XDS-Tests.zip')]
    require(len(tests)==1,'fixed pinout tests archive')
    with zipfile.ZipFile(io.BytesIO(tests[0])) as z:
        require(z.comment.decode()==q['validation_source'] and z.testzip() is None,'fixed pinout tests revision')

# Locally fitted releases carry a SHA-256 source identifier, not a CI run ID.
GRID_SOURCE = '9974ad3925794fbd73a185759233b4e8423400043760acd6fc267c84b357072a'
GRID_PAIR = {
    'vga': ('XSD', 6, 'e4158162359337e5502f1c7f1667696f741aaec4504bfb850fb1137904af66c0',
            'fff9868fb6e747319b4ce336b41be09c6bad7b829a9d4336a3a929daf2a5480a',
            '_Enhanced SNAC+LLAPI/_Utilities/Memory_Lab_v1.2_RC2_XSD_Single_RAM_20261230.rbf'),
    'dual': ('XDS', 8, '40efabffbbe329989f0562d9ef40e06b4aa86a656f9ee09bb7711fdefd918e9b',
             '96fa5ade6288dba279a2f2bb5ac661cc877f2b33b76dd47a0b0b2edbe14e3a27',
             '_Enhanced SNAC+LLAPI/_Utilities/Memory_Lab_v1.2_RC2_XDS_Dual_RAM_20261230.rbf'),
}

def verify_grid_pair(meta, files, q, payload):
    variant = q['variant']
    label, seed, rbf, archive, core = GRID_PAIR[variant]
    require(q['version'] == '1.2 RC2' and q['seed'] == seed and q['rows'] == 164, '1.2 build')
    require(meta['sha256'] == archive and meta['core'] == core and sha(files[core]) == rbf, '1.2 image')
    prefix = 'docs/Memory-Lab/20261230-' + GRID_SOURCE[:12] + '-' + label.lower() + '/'
    evidence = prefix + 'evidence/'
    code = files[prefix + 'source/MemoryLab-1.2-RC2-Sources.zip']
    require(sha(code) == GRID_SOURCE, '1.2 source digest')
    qsf = files[evidence + 'Memory_Lab.qsf']
    require(files[evidence + 'variant.txt'].decode().strip() == variant, '1.2 variant')
    require((b'source sys/sys_dual_sdram.tcl' in qsf) == (variant == 'dual') and
            (b'source sys/sys_analog.tcl' in qsf) == (variant == 'vga'), '1.2 header assignment')
    require(re.search(r'^set_global_assignment -name SEED ' + str(seed) + r'\s*$',
                      qsf.decode(), re.M), '1.2 fitter seed')
    with zipfile.ZipFile(io.BytesIO(code)) as z:
        base = 'MemoryLab-1.2-RC2-Sources/' + label
        inputs = files[evidence + 'build-inputs.sha256']
        require(z.read(base + '.inputs') == inputs and z.read(base + '/Memory_Lab.qsf') == qsf,
                '1.2 project manifest')
        for line in inputs.decode().splitlines():
            digest, path = line.split(None, 1)
            require(sha(z.read(base + '/' + path)) == digest, '1.2 project input ' + path)
    # Compare every fitted pin row against the existing fixed-pinout release.
    def pin_rows(raw):
        return sorted(line.strip() for line in raw.splitlines() if line.count(b':') >= 5)
    previous = 'docs/Memory-Lab/20261213-9ac37f767a59-' + label.lower() + '/evidence/Memory_Lab.pin'
    rows = pin_rows(files[evidence + 'Memory_Lab.pin'])
    require(len(rows) == 673 and rows == pin_rows(payload[previous]), '1.2 pin compatibility')
    arcs = files[evidence + 'phase-audit.txt'].decode().splitlines()
    paths = [line.split() for line in arcs if line.startswith('arc ')]
    require(len(paths) == (512 if variant == 'dual' else 256) and
            all(float(p[4]) > 0 for p in paths), '1.2 DDIO timing')
    log = files[evidence + 'simulation.log'].decode().splitlines()
    require('PASS 26 XDS consent cases, 2 deliberate launches' in log and
            any('50 runs including late errors' in line for line in log) and
            any('all OSD visibility' in line and label in line for line in log), '1.2 regression')
    if variant == 'dual':
        tests = json.loads(files[evidence + 'board/results.json'])
        require(set(tests) == {'quick', 'sweep', 'primary100', 'secondary48', 'secondary96'}
                and all(r['status'] == 'PASS' for r in tests.values()), '1.2 board tests')
        quick = tests['quick']
        require(quick['slots'] == 'BOTH' and len(quick['stages']) == 10 and
                set(quick['stages'].values()) == {'PASS'} and
                all(quick[slot]['cycles'] >= 3 and quick[slot]['word_errors'] == 0
                    for slot in ('ram1', 'ram2')), '1.2 Factory Quick')
        for rate in (48, 96):
            item = tests['secondary' + str(rate)]
            require(item['slots'] == 'SECONDARY' and item['clock_MHz'] == rate and
                    item['ram2']['jt_bank_mask'] == '0000', '1.2 secondary')


def install(root):
    here=Path(__file__).resolve().parent
    records=json.loads((here/'lab_test_packages.json').read_text())
    # Explicitly pin each approved identity (including physical variant) and destination.
    # Do not allow arbitrary additional versions or overwrite any approved core.
    approved={
        ('Display','4d649a10e4a0a3a6c23e72161a8e6cd6a05c8737',None):'_Enhanced SNAC+LLAPI/_Utilities/Display_Lab_20261211.rbf',
        ('Memory','475bc03979edb4cf9a9e5c0f53d928bbdc33c749',None):'_Enhanced SNAC+LLAPI/_Utilities/Memory_Lab_v0.7_RC1_20261211.rbf',
        ('Memory','c05d1cb1fa76a993800406a6d3d1ae693c2f9ecd','vga'):'_Enhanced SNAC+LLAPI/_Utilities/Memory_Lab_v0.8_RC1_VGA_20261211.rbf',
        ('Memory','c05d1cb1fa76a993800406a6d3d1ae693c2f9ecd','dual'):'_Enhanced SNAC+LLAPI/_Utilities/Memory_Lab_v0.8_RC1_Dual_20261211.rbf',
        ('Memory','540b8bc1c3e69511556253c414327b640bfcfde1','vga'):'_Enhanced SNAC+LLAPI/_Utilities/Memory_Lab_v0.9_RC1_Single_RAM_20261212.rbf',
        ('Memory','36ebe793a646d7af3b6bc97715282748abb40043','dual'):'_Enhanced SNAC+LLAPI/_Utilities/Memory_Lab_v0.9_RC1_Dual_RAM_20261212.rbf',
        ('Memory','f24bd9e09db7bf688f5ee7a200731d6e4e352edf','vga'):'_Enhanced SNAC+LLAPI/_Utilities/Memory_Lab_v0.9_RC3_Single_RAM_20261212.rbf',
        ('Memory','f24bd9e09db7bf688f5ee7a200731d6e4e352edf','dual'):'_Enhanced SNAC+LLAPI/_Utilities/Memory_Lab_v0.9_RC3_Dual_RAM_20261212.rbf',
        ('Memory','709dc2a1817db051ec770d5e8191e473e97a29b7','x1-hdmi-primary'):'_Enhanced SNAC+LLAPI/_Utilities/Memory_Lab_v1.0_X1_HDMI_RAM1_EXP_20261213.rbf',
        ('Memory','9ac37f767a59a3f94dfc4d757da7e72f6c99550b','vga'):'_Enhanced SNAC+LLAPI/_Utilities/Memory_Lab_v1.0_XSD_Single_RAM_20261213.rbf',
        ('Memory','9ac37f767a59a3f94dfc4d757da7e72f6c99550b','dual'):'_Enhanced SNAC+LLAPI/_Utilities/Memory_Lab_v1.0_XDS_Dual_RAM_20261213.rbf',
    }
    for variant, entry in GRID_PAIR.items():
        approved[('Memory', GRID_SOURCE, variant)] = entry[-1]
    require(len(records)==len(approved),'package count')
    payload={};identities=set()
    for meta in records:
        files,q=verify(meta,here)
        identity=(q['lab'],q['source'],q.get('variant'))
        require(q.get('variant')==meta.get('variant'),'variant identity')
        require(identity in approved and identity not in identities and meta['core']==approved[identity],'lab identity')
        if identity[1] == GRID_SOURCE:
            verify_grid_pair(meta, files, q, payload)
        elif identity[2] is not None:
            # Bind the original approved CI build, physical configuration and payload.
            variant=identity[2]
            expected={
                ('c05d1cb1fa76a993800406a6d3d1ae693c2f9ecd','vga'): (48812961911,6,2782472,'51f0233ae606c32d0b96a5a621f9108ec38a0f6c08ec842e9431c20a8167e66b','sys_analog.tcl','sys_dual_sdram.tcl'),
                ('c05d1cb1fa76a993800406a6d3d1ae693c2f9ecd','dual'): (48812971837,8,2851116,'4db6c8d17be8777a90946c3cfac907fc0dfa243a204f1fdedf886ead4b8f807e','sys_dual_sdram.tcl','sys_analog.tcl'),
                ('540b8bc1c3e69511556253c414327b640bfcfde1','vga'): (48983135429,9,2767028,'d0d479c35e6b1023bb58c308ef958399066c8b3901a7dd3bb1255c71806f8239','sys_analog.tcl','sys_dual_sdram.tcl'),
                ('36ebe793a646d7af3b6bc97715282748abb40043','dual'): (48967494675,8,2868560,'850afda9b2eba022971a0e0fe78d99819cca799b38ad3c20465103ab0079fee7','sys_dual_sdram.tcl','sys_analog.tcl'),
                ('f24bd9e09db7bf688f5ee7a200731d6e4e352edf','vga'): (49011306638,9,2755160,'4cb524c7b33810a2575684b892252383212e6837cbb26da75579de8872a24438','sys_analog.tcl','sys_dual_sdram.tcl'),
                ('f24bd9e09db7bf688f5ee7a200731d6e4e352edf','dual'): (49011310343,8,2869736,'867ea13c40f3d87edb8bfdb3e81704a7535f6514da7810b21bfe43d8ee12f04e','sys_dual_sdram.tcl','sys_analog.tcl'),
                ('709dc2a1817db051ec770d5e8191e473e97a29b7','x1-hdmi-primary'): (49117674981,10,2839248,'63b66d0d68605b1d524c5681f4a003b278f5bb24390afc3f93aa1b47bef99f19','x1.tcl','sys_dual_sdram.tcl'),
                ('9ac37f767a59a3f94dfc4d757da7e72f6c99550b','vga'): (49157810143,9,2877828,'5dc1ed6d9e8a402df275dc0f0bc756c496440d41f238269447f2e0be4e967949','sys_analog.tcl','sys_dual_sdram.tcl'),
                ('9ac37f767a59a3f94dfc4d757da7e72f6c99550b','dual'): (49157810143,8,3014744,'07cdfb36e33d2835e9b5189d034817d4e92e51303de26a3d88351363287aba52','sys_dual_sdram.tcl','sys_analog.tcl'),
            }
            run,seed,size,digest,pins,other=expected[(identity[1],variant)]
            pair=PAIR.get((identity[1],variant))
            attempt=pair[1] if pair else 1
            require(q['run']==run and q['seed']==seed and q['attempt']==attempt,'variant CI identity')
            require(len(files[meta['core']])==size and sha(files[meta['core']])==digest,'variant RBF identity')
            evidence=str(PurePosixPath(meta['qual']).parent)+'/'
            require(files[evidence+'identity.txt'].decode().strip()==f'{q["source"]} {run} {attempt} {seed}','CI receipt')
            require(files[evidence+'variant.txt'].decode().strip()==variant,'variant receipt')
            qsf=files[evidence+'Memory_Lab.qsf'].decode()
            require('source sys/'+pins in qsf and 'source sys/'+other not in qsf,'physical pin template')
            require(('pad_bus2' in qsf)==(variant=='dual'),'secondary pin placement')
            require(re.search(r'^set_global_assignment -name SEED '+str(seed)+r'\s*$',qsf,re.M),'QSF seed')
            if pair:
                verify_pair(meta,files,q,evidence)
            elif variant=='x1-hdmi-primary':
                verify_x1(meta,files,q,evidence,qsf)
            else:
                require('PASS VGA 15/31 kHz raster pixel equivalence' in files[evidence+'simulation-vga08.log'].decode(),'VGA regression')
                require(json.loads(files[evidence+'inspect.json'])['status']=='PASS','independent inspection')
            # The 0.9 artifacts include independently downloaded, pinned CI
            # digests, exact fitted pin inventory, and offline audit receipts.
            # RC3 builds share a source commit. The variant identifies the pin map.
            current={
                ('540b8bc1c3e69511556253c414327b640bfcfde1','vga'):('0.9 RC1',16622525209,'f8eb0292423b622e8048616dfba585adf21bc13f732d071f55c47455034a089a',69),
                ('36ebe793a646d7af3b6bc97715282748abb40043','dual'):('0.9 RC1',16614454912,'d38d4b79b5033d4916c881eb8ccf566a4aaf60cbbc36b9ba44c88a2834d526dd',136),
                ('f24bd9e09db7bf688f5ee7a200731d6e4e352edf','vga'):('0.9 RC3',16634470925,'7a8b380237805cb323dfbd793b46cebd61f6c5fb72568c70730372d6a9a26d05',69),
                ('f24bd9e09db7bf688f5ee7a200731d6e4e352edf','dual'):('0.9 RC3',16633444570,'9247ea5d081c5578b29cf1e00069430f9e1e15e811403244f8313994c1af3b59',136),
            }
            if (identity[1],variant) in current:
                version,aid,artifact_sha,packing=current[(identity[1],variant)]
                require(q['version']==version and q['artifact_id']==aid and q['artifact_sha256']==artifact_sha,'0.9 artifact identity')
                require(files[evidence+'ci-artifact.sha256'].decode().split()[0]==artifact_sha,'CI artifact receipt')
                require(len(json.loads(files[evidence+'physical-pins.json']))==145,'full fitted pin inventory')
                receipt=files[evidence+'offline-audit.txt'].decode()
                require(f'PASS {variant}: 145/145 physical pin locations; {packing}/{packing} I/O registers' in receipt and 'PASS offline artifact audit' in receipt,'offline audit receipt')
                require('PASS 13 actual clock-glyph color cases' in files[evidence+'simulation-clock-color.log'].decode(),'clock color regression')
                if version=='0.9 RC3':
                    boot=files[evidence+'simulation-boot09.log'].decode().splitlines()
                    require(any(line.startswith('PASS boot policy:') for line in boot),'boot policy')
                    require(sum('one-shot automatic MemTest, primary-only, Stop/reset/restart' in line for line in boot)==2,'automatic MemTest')
                    require(all(boot.count(f'PASS real emu boot edge case {n}')==2 for n in range(1,8)),'boot edge cases')
                    header=files[evidence+'simulation-header09.log'].decode()
                    require(all(f'PASS {v}: 12 composed headers; exact static and dynamic glyphs, no overlap' in header for v in ('SD','DS')),'header regression')
                    require('PASS 14 composed logical RGB screens; complete footer, diagnostic borders and inactive-slot fields' in files[evidence+'simulation-visual09.log'].decode(),'diagnostic regression')
        identities.add(identity)
        require(not (set(payload)&set(files)),'package collision')
        payload.update(files)
    require(identities==set(approved),'missing approved Lab')
    # X1, XSD and XDS start from the same upstream archive as RC3.
    framework='docs/Memory-Lab/20261212-f24bd9e09db7-vga/source/MemTest-86f89561.tar.gz'
    require(sha(payload[framework])=='fbddbab09afb3abc81683f5182a7ee3a129c90cb62dd70403ad5605958d7e2e0','Memory Lab pinned framework')
    # The oldest archived image predates the per-variant RBF check.
    legacy='_Enhanced SNAC+LLAPI/_Utilities/Memory_Lab_v0.7_RC1_20261211.rbf'
    require(len(payload[legacy])==2857632 and sha(payload[legacy])=='fc8f70dc3604dd0286f177d9072557c8c526f10fa45b61c0db984a9d06b90627','retired 0.7 identity')
    # Keep the existing source, evidence and ZIPs. Start from the approved
    # package paths before any historical aliases and omit retired launchers.
    active={entry[-1] for entry in GRID_PAIR.values()}
    retired={path for (lab,_,_),path in approved.items() if lab=='Memory'}-active
    require(len(active)==2 and len(retired)==10,'Memory Lab launcher inventory')
    for path in retired:
        del payload[path]
    allowed={root/p for p in set(approved.values())-retired}
    utilities=root/'_Enhanced SNAC+LLAPI/_Utilities'
    for p in utilities.iterdir() if utilities.exists() else ():
        if p.suffix.lower()=='.rbf' and p.name.lower().startswith(('display_lab_','memory_lab_')):
            require(p in allowed,'unexpected duplicate Lab')
    require(root.is_dir(),'missing target')
    for k,v in payload.items():
        p=root/k
        require(not p.is_symlink() and all(not x.is_symlink() for x in p.parents),'symlink target')
        require(not p.exists() or (p.is_file() and p.read_bytes()==v),'refuse to overwrite: '+k)
    for k,v in payload.items():
        p=root/k;p.parent.mkdir(parents=True,exist_ok=True)
        if not p.exists(): p.write_bytes(v)
    print('PASS:',len(approved),'verified historical/current Lab packages;',len(allowed),'active RBFs, original reports and source installed;',len(payload),'files')
if __name__=='__main__': install(Path(sys.argv[1]).resolve())
