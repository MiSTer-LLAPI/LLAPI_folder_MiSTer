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
    }
    require(len(records)==len(approved),'package count')
    payload={};identities=set()
    for meta in records:
        files,q=verify(meta,here)
        identity=(q['lab'],q['source'],q.get('variant'))
        require(q.get('variant')==meta.get('variant'),'variant identity')
        require(identity in approved and identity not in identities and meta['core']==approved[identity],'lab identity')
        if identity[2] is not None:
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
            }
            run,seed,size,digest,pins,other=expected[(identity[1],variant)]
            require(q['run']==run and q['seed']==seed and q['attempt']==1,'variant CI identity')
            require(len(files[meta['core']])==size and sha(files[meta['core']])==digest,'variant RBF identity')
            evidence=str(PurePosixPath(meta['qual']).parent)+'/'
            require(files[evidence+'identity.txt'].decode().strip()==f'{q["source"]} {run} 1 {seed}','CI receipt')
            require(files[evidence+'variant.txt'].decode().strip()==variant,'variant receipt')
            qsf=files[evidence+'Memory_Lab.qsf'].decode()
            require('source sys/'+pins in qsf and 'source sys/'+other not in qsf,'physical pin template')
            require(('pad_bus2' in qsf)==(variant=='dual'),'secondary pin placement')
            require(re.search(r'^set_global_assignment -name SEED '+str(seed)+r'\s*$',qsf,re.M),'QSF seed')
            if variant=='x1-hdmi-primary':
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
    # X1 reuses the unmodified framework already distributed with RC3.
    framework='docs/Memory-Lab/20261212-f24bd9e09db7-vga/source/MemTest-86f89561.tar.gz'
    require(sha(payload[framework])=='fbddbab09afb3abc81683f5182a7ee3a129c90cb62dd70403ad5605958d7e2e0','X1 pinned framework')
    # Keep the original ZIPs, identities and qualifications immutable. Only the
    # public RBF destinations change, at the maintainer's request (2026-12-12).
    # The suffix records the actual build date, not the catalogue edit date.
    legacy='_Enhanced SNAC+LLAPI/_Utilities/Memory_Lab_v0.7_RC1_20261211.rbf'
    require(len(payload[legacy])==2857632 and sha(payload[legacy])=='fc8f70dc3604dd0286f177d9072557c8c526f10fa45b61c0db984a9d06b90627','retired 0.7 identity')
    aliases={
        '_Enhanced SNAC+LLAPI/_Utilities/Memory_Lab_v0.8_RC1_VGA_20261211.rbf':'_Enhanced SNAC+LLAPI/_Utilities/Memory_Lab_Single_RAM_20261211.rbf',
        '_Enhanced SNAC+LLAPI/_Utilities/Memory_Lab_v0.8_RC1_Dual_20261211.rbf':'_Enhanced SNAC+LLAPI/_Utilities/Memory_Lab_Dual_RAM_20261211.rbf',
    }
    require(len(set(aliases.values()))==len(aliases) and not (set(aliases.values()) & set(payload)), 'public Lab destination collision')
    del payload[legacy] # Retire the launcher only; historical archive/evidence remain.
    for original,public in aliases.items():
        payload[public]=payload.pop(original)
    allowed={root/aliases.get(p,p) for p in approved.values() if p!=legacy}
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
