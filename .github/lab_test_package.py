#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Install only the pinned experimental Display and Memory Lab packages."""
import collections, hashlib, io, json, re, stat, sys, zipfile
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
                'vga': (48812961911,6,2782472,'51f0233ae606c32d0b96a5a621f9108ec38a0f6c08ec842e9431c20a8167e66b','sys_analog.tcl','sys_dual_sdram.tcl'),
                'dual': (48812971837,8,2851116,'4db6c8d17be8777a90946c3cfac907fc0dfa243a204f1fdedf886ead4b8f807e','sys_dual_sdram.tcl','sys_analog.tcl'),
            }
            run,seed,size,digest,pins,other=expected[variant]
            require(q['run']==run and q['seed']==seed and q['attempt']==1,'variant CI identity')
            require(len(files[meta['core']])==size and sha(files[meta['core']])==digest,'variant RBF identity')
            evidence=str(PurePosixPath(meta['qual']).parent)+'/'
            require(files[evidence+'identity.txt'].decode().strip()==f'{q["source"]} {run} 1 {seed}','CI receipt')
            require(files[evidence+'variant.txt'].decode().strip()==variant,'variant receipt')
            qsf=files[evidence+'Memory_Lab.qsf'].decode()
            require('source sys/'+pins in qsf and 'source sys/'+other not in qsf,'physical pin template')
            require(('pad_bus2' in qsf)==(variant=='dual'),'secondary pin placement')
            require(re.search(r'^set_global_assignment -name SEED '+str(seed)+r'\s*$',qsf,re.M),'QSF seed')
            require('PASS VGA 15/31 kHz raster pixel equivalence' in files[evidence+'simulation-vga08.log'].decode(),'VGA regression')
            require(json.loads(files[evidence+'inspect.json'])['status']=='PASS','independent inspection')
        identities.add(identity)
        require(not (set(payload)&set(files)),'package collision')
        payload.update(files)
    require(identities==set(approved),'missing approved Lab')
    # Keep all original package identities, hashes and evidence immutable.
    # Only the public menu paths change; retire the 0.7 executable, not its evidence.
    old_prefix='_Enhanced SNAC+LLAPI/_Utilities/Memory_Lab_'
    destinations={
        old_prefix+'v0.7_RC1_20261211.rbf':None,
        old_prefix+'v0.8_RC1_VGA_20261211.rbf':old_prefix+'Single_RAM_v0.8_RC1_20261211.rbf',
        old_prefix+'v0.8_RC1_Dual_20261211.rbf':old_prefix+'Dual_RAM_v0.8_RC1_20261211.rbf',
    }
    require(set(destinations)<=set(payload),'missing migration source')
    retired={k:payload.pop(k) for k in destinations}
    for old,new in destinations.items():
        if new is not None:
            require(new not in payload,'destination collision')
            payload[new]=retired[old]
    require(root.is_dir(),'missing target')
    allowed={root/p for p in set(payload)|set(retired) if p.endswith('.rbf')}
    utilities=root/'_Enhanced SNAC+LLAPI/_Utilities'
    require(not utilities.is_symlink() and all(not x.is_symlink() for x in utilities.parents),'symlink utilities')
    for p in utilities.iterdir() if utilities.exists() else ():
        if p.suffix.lower()=='.rbf' and p.name.lower().startswith(('display_lab_','memory_lab_')):
            require(p in allowed,'unexpected duplicate Lab')
    # Validate all existing files before any write or removal. Exact old copies
    # are eligible for migration; never delete a foreign or modified core.
    for k,v in {**payload,**retired}.items():
        p=root/k
        require(not p.is_symlink() and all(not x.is_symlink() for x in p.parents),'symlink target')
        require(not p.exists() or (p.is_file() and p.read_bytes()==v),'refuse to overwrite or retire: '+k)
    for old,new in destinations.items():
        if new is not None:
            require(not ((root/old).exists() and (root/new).exists()),'duplicate old and new Lab')
    for k,v in payload.items():
        p=root/k;p.parent.mkdir(parents=True,exist_ok=True)
        if not p.exists(): p.write_bytes(v)
    for k in retired:
        p=root/k
        if p.exists(): p.unlink()
    print('PASS:',len(approved),'original qualified Lab packages verified;',len(payload),'active files; Memory Lab 0.7 RBF retired, evidence retained')
if __name__=='__main__': install(Path(sys.argv[1]).resolve())
