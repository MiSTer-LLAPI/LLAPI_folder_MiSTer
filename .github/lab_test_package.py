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
    # Explicitly pin the only four approved identities and destinations.
    # Do not allow arbitrary additional versions or overwrite the 0.5 RC1.
    approved={
        ('Display','4d649a10e4a0a3a6c23e72161a8e6cd6a05c8737'):'_Enhanced SNAC+LLAPI/_Utilities/Display_Lab_20261211.rbf',
        ('Memory','204b80dca9d8c8ed48556121f26ca647f384cd47'):'_Enhanced SNAC+LLAPI/_Utilities/Memory_Lab_20261211.rbf',
        ('Memory','f67a1a9a6608427ae9f2a353aa44a90efbc0be61'):'_Enhanced SNAC+LLAPI/_Utilities/Memory_Lab_v0.6_RC1_20261211.rbf',
        ('Memory','475bc03979edb4cf9a9e5c0f53d928bbdc33c749'):'_Enhanced SNAC+LLAPI/_Utilities/Memory_Lab_v0.7_RC1_20261211.rbf',
    }
    require(len(records)==len(approved),'package count')
    payload={};identities=set()
    for meta in records:
        files,q=verify(meta,here)
        identity=(q['lab'],q['source'])
        require(identity in approved and identity not in identities and meta['core']==approved[identity],'lab identity')
        identities.add(identity)
        require(not (set(payload)&set(files)),'package collision')
        payload.update(files)
    require(identities==set(approved),'missing approved Lab')
    allowed={root/p for p in approved.values()}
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
    print('PASS: four explicitly approved experimental Lab packages, original timing reports and source installed;',len(payload),'files')
if __name__=='__main__': install(Path(sys.argv[1]).resolve())
