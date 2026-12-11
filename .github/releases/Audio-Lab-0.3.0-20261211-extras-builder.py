#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
from pathlib import Path
import hashlib, importlib.util, json, zipfile, stat
import subprocess
import sys
if len(sys.argv)!=3: raise SystemExit('Usage: builder.py INPUT_OUTPUT_DIRECTORY SID_SOURCE_CHECKOUT')
P=Path(sys.argv[1]).resolve(strict=True)
SOURCE=Path(sys.argv[2]).resolve(strict=True)
def sha(b):return hashlib.sha256(b).hexdigest()
def rec(b):return {'sha256':sha(b),'bytes':len(b)}
def dump(x):return (json.dumps(x,sort_keys=True,indent=2,ensure_ascii=False)+'\n').encode()
def read(name,expected):
 b=(P/name).read_bytes();assert sha(b)==expected;return b
bank=read('GeneralUser-GS.sf2','9575028c7a1f589f5770fccc8cff2734566af40cd26ed836944e9a5152688cfe')
lic=read('GeneralUser-GS-LICENSE.txt','7b32efefdf95ce38a043799f0659853ddc00fbaa14d8c50f0aca16b9b8b405be')
assert bank[:4]==b'RIFF' and bank[8:12]==b'sfbk'
files={'games/AudioLab/SoundFonts/GeneralUser-GS.sf2':bank,'docs/Audio-Lab/GeneralUser-GS-LICENSE.txt':lic,
       'docs/Audio-Lab/GeneralUser-GS-README.txt':b'GeneralUser GS 2.0.3 by S. Christian Collins. Unmodified bank; accompanying license applies. Project: https://www.schristiancollins.com/generaluser ; source revision 684543d5e5efaef08d02be50dcda8d552478fa60 at https://github.com/mrbumpy409/GeneralUser-GS .\nAudio Lab supplies this bank free of charge. Existing user bank is not overwritten.\n'}
spec=importlib.util.spec_from_file_location('fixtures',SOURCE/'native/player/test/fixtures.py')
f=importlib.util.module_from_spec(spec);spec.loader.exec_module(f)
pref='games/AudioLab/Demos/SID Tests/'
for n,label in [(1,'Single SID'),(2,'Dual SID'),(3,'Triple SID')]:
 name=pref+label+'.sid'; files[name]=f.sid(n)
 files[name+'.demo.txt']=(f'title={label} Test\ngroup=Audio Lab\nplatform=Commodore 64 / PSID\nmusic=Original diagnostic\nyear=2026\ndescription=Original {n}-chip diagnostic with two subtunes. Use the engine selector and listen for changes.\ndescription_pt=Teste original de {n} chip(s) SID com duas subtunes. Compara os motores.\nimage_credit=Original Audio Lab test card\nsource=Audio Lab fixtures.py\n').encode()
 palette=bytes([8,14,32,64,204,219,255,206,118,243,104,168,230,240,255])+bytes(384-15)
 pixels=bytearray(320*240)
 for y in range(240):
  for x in range(320):
   c=0
   if x<4 or x>315 or y<4 or y>235:c=1
   elif 24<=x<296 and 24<=y<54:c=2
   elif 76<=y<204:
    w=272//n;j=(x-24)//w
    if 0<=j<n and 24+j*w<=x<24+(j+1)*w-6:
     if y<88 or y>192 or (x-24)%w<3 or (x-24)%w>w-12:c=(j%3)+1
     elif 100<=y<=180 and (x+y*2+j*9)%30<4:c=(j%3)+1
   pixels[y*320+x]=c
 files[name+'.demo.a8']=b'ALD1'+palette+pixels
with zipfile.ZipFile(P/'mt32-arm.zip') as z:
 assert sha((P/'mt32-arm.zip').read_bytes())=='63f7d05b6af12c637671419ca9875dca807cccdcad62b29e98953817d88cee3f'
 orig={n:z.read(n) for n in z.namelist()}
 for line in orig['docs/MT32-ARM-Test/SHA256SUMS.txt'].decode().splitlines():
  h,n=line.split('  ',1);assert sha(orig[n])==h
 assert sha(orig['games/AudioLab/MT32-ARM-Test/mt32-arm-test'])=='c7e3e158cc2b9b1d23c5ebc75b28dab7887446c6a06dc2b9399a8e5afdc0c46a'
 assert not any(n.lower().endswith(('.rom','.mid','.mod','.sf2','.sid')) for n in orig)
 script=orig['Scripts/MT32_ARM_Test.sh'].decode()
 script=script.replace('[[ -x "$PROBE" ]] || fail \'Missing ARM executable in games/AudioLab/MT32-ARM-Test.\'','[[ -f "$PROBE" && ! -L "$PROBE" ]] || fail \'Missing ARM executable in games/AudioLab/MT32-ARM-Test.\'\n[[ -x "$PROBE" ]] || chmod +x "$PROBE" || fail \'Cannot execute the ARM test.\'')
 script=script.replace('[[ -d "$SONGS" ]] || fail \'Install Classics Vol 1 first.\'\n','')
 script=script.replace('files=("$SONGS"/*.mid)','files=("$SONGS"/*.mid)\n# Original demonstration is a fallback.\nif (( ${#files[@]} == 0 )); then\n    [[ -f "$BASE/Demos/Photon Drift.mid" ]] || fail \'Missing MIDI test file.\'\n    files=("$BASE/Demos/Photon Drift.mid")\n    printf \'%s\\n\' \'Using original Photon Drift MIDI (basic diagnostic, not native MT-32 soundtrack).\'\nfi')
 script=script.replace('(( ${#files[@]} )) || fail \'No MT-32 MIDI files found.\'\n','')
 script=script.replace('shopt -s nullglob nocaseglob','shopt -s nullglob nocaseglob nocasematch')
 script=script.replace('controls=("$ROM"/MT32_CONTROL.ROM*)',"controls=('' \"$ROM\"/MT32_CONTROL.ROM*)")
 script=script.replace('samples=("$ROM"/MT32_PCM.ROM*)',"samples=('' \"$ROM\"/MT32_PCM.ROM*)")
 script=script.replace('${name^^} == "$expected"','"$name" == "$expected"')
 assert 'Install Classics Vol 1 first' not in script and 'Using original Photon Drift MIDI' in script
 orig['Scripts/MT32_ARM_Test.sh']=script.encode()
 orig['docs/MT32-ARM-Test/source/tools/MT32_ARM_Test.sh']=script.encode()
 olddoc=orig['docs/MT32-ARM-Test/LEIA-ME.md'].decode()
 olddoc=olddoc.replace('A versão pública do Audio Lab 0.2.0 mantém os dois destinos MIDI originais.','O Audio Lab mantém os dois destinos MIDI originais; este diagnóstico é independente.')
 olddoc=olddoc.replace('Instala a seleção pessoal **Classics Vol. 1**. O teste espera encontrar os três MIDIs de `games/AudioLab/Classics Vol 1/09 Sierra MT-32/`.','O Update All instala o diagnóstico. Sem a coleção pessoal, usa automaticamente Photon Drift.mid (teste básico, não uma banda sonora MT-32 original). Se a coleção pessoal estiver presente, usa os teus próprios MIDIs de `games/AudioLab/Classics Vol 1/09 Sierra MT-32/`.')
 olddoc=olddoc.replace('Extrai [MT32-ARM-Test-20261211.zip](https://github.com/MiSTer-LLAPI/AudioLab_MiSTer/blob/tests/mt32-arm-20261211/docs/testing/MT32-ARM-Test-20261211.zip) e junta as pastas `Scripts` e `games` à raiz do cartão SD. A pasta `docs` contém as fontes e as licenças, e pode ficar no computador.','O pacote complementar manual Audio-Lab-Extras-20261211.zip também pode ser extraído na raiz do SD. Mantém as fontes e licenças na pasta docs.')
 olddoc=olddoc.replace('O teste percorre os três ficheiros,','O teste percorre os ficheiros disponíveis,').replace('normalmente *Space Quest III*.','ou Photon Drift se não tiveres a coleção pessoal.').replace('Espera cerca de sete segundos pela primeira nota desta faixa.','A duração até à primeira nota depende da faixa.')
 orig['docs/MT32-ARM-Test/LEIA-ME.md']=olddoc.encode()
 orig.pop('docs/MT32-ARM-Test/SHA256SUMS.txt')
 orig['docs/MT32-ARM-Test/SHA256SUMS.txt']=''.join(sha(b)+'  '+n+'\n' for n,b in sorted(orig.items())).encode()
 files.update(orig)
files['docs/Audio-Lab/SID-TESTS-README.txt']=b'Audio Lab 0.3.0 experimental. Original single, dual and triple SID diagnostic fixtures, each with two subtunes and a synthetic offline test card. No C64 or Roland ROMs, third-party tracks or external demo screenshots included. Select SIDLite first on the physical MiSTer and compare reSIDfp HQ/Fast. F7 Demo Info. Real-time physical performance not yet verified. Unknown SID duration plays continuously.\n'
files['docs/Audio-Lab/0.3.0-RELEASE.txt']=b'Audio Lab 0.3.0 experimental / 2026-12-11. SID Multi-Engine and Demo Info from tested source fe81a7f6ba8ba837e48f4c9ec1f82463caac6bbb. The FPGA RBF is byte-identical to the qualified 0.2.0 RBF; only the dated filename and ARM application change. Hardware verification remains pending. GeneralUser GS 2.0.3 and original SID diagnostics are starter content and are not overwritten. MT32 ARM Test is an offline, independent diagnostic, not an integrated MIDI destination. Requires your own compatible Roland ROMs for synthesis.\n'
manifest='docs/Audio-Lab/Extras-20261211.json'
files[manifest]=dump({'schema':1,'version':'0.3.0','channel':'experimental','sid_source':'fe81a7f6ba8ba837e48f4c9ec1f82463caac6bbb','mt32_source':'36d84e1ac592a1048afadd7c0bcb4f16e8026175','hardware_verified':False,'files':{n:rec(b) for n,b in sorted(files.items())}})
out=P/'Audio-Lab-Extras-20261211.zip'
with zipfile.ZipFile(out,'x') as z:
 for n,b in sorted(files.items()):
  info=zipfile.ZipInfo(n,date_time=(2026,12,11,0,0,0));info.create_system=3
  info.external_attr=(stat.S_IFREG|(0o755 if n=='Scripts/MT32_ARM_Test.sh' or n.endswith('/mt32-arm-test') else 0o644))<<16
  z.writestr(info,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=7)
with zipfile.ZipFile(out) as z:
 assert z.testzip() is None and set(z.namelist())==set(files) and all(z.read(n)==b for n,b in files.items())
print('EXTRAS',len(files),out.stat().st_size,sha(out.read_bytes()))
(P/'Audio-Lab-Extras-20261211.zip.sha256').write_text(sha(out.read_bytes())+'  '+out.name+'\n')
