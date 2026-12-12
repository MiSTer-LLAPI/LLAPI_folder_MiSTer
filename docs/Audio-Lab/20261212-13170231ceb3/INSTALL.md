# Audio Lab • MiSTer

**Experimental.** Check the release manifest for the exact source version and
hardware-test state. The FPGA core and ARM player must come from the same
release. The two included versions of **Photon Drift** are original Audio Lab
examples. No ROMs or SoundFonts are supplied.

## Quick start

1. Run Update All with the LLAPI distribution enabled, or extract the complete
   Audio Lab ZIP at the root of the MiSTer SD card. Keep its folder structure.
2. **Demos → Photon Drift.mod** is ready to play with its own samples.
   To hear **Photon Drift.mid**, supply a compatible SF2 SoundFont in
   `games/AudioLab/SoundFonts/` or use a configured MT32-Pi. Put your own
   music in `games/AudioLab/`. The MT32-Pi uses its own sound data.
3. Open **Scripts → Audio Lab** (`Scripts/Audio_Lab.sh`). It loads the
   matching FPGA image and starts only this player. Start at a low audio volume.
4. Optional: run **Scripts → Audio Lab Autostart** once. It adds a marked entry
   to `linux/user-startup.sh` and starts an AudioLab-only watcher. Then open
   **Enhanced SNAC+LLAPI → Utilities → Audio Lab** directly. If you only see
   the core's waiting screen, use the standalone script in step 3.

To disable automatic launching, run
`bash /media/fat/Scripts/Audio_Lab_Autostart.sh disable` in a MiSTer terminal.
`status`, `start` and `stop` affect only this watcher. Existing unrelated
startup lines are retained. The watcher logs to `/tmp/audio_lab.log`.
Installing the ZIP or using Update All does not modify startup settings,
start the watcher or install other Hybrid ports. A manual ZIP cannot remove
older manually copied Audio Lab RBFs: leave the one named in
`games/AudioLab/core.path`. Keep your own music, settings and sound data.
When extracting a manual ZIP, skip existing files in `games/AudioLab/Demos/`
if you have edited or replaced the examples.

## Início rápido

1. Usa o Update All com a distribuição LLAPI ativa ou extrai o ZIP completo
   na raiz do cartão SD, mantendo a estrutura das pastas.
2. Ouve **Demos → Photon Drift.mod** de imediato, com os sons do próprio
   módulo. Para ouvires **Photon Drift.mid**, coloca uma SoundFont SF2 em
   `games/AudioLab/SoundFonts/` ou usa um MT32-Pi configurado. Coloca a tua
   música em `games/AudioLab/`. Ao extrair o ZIP manual, mantém as cópias
   existentes em `Demos/` se tiveres alterado os exemplos.
3. Abre **Scripts → Audio Lab**. O script carrega o core e o leitor ARM
   correspondentes. Começa com o volume baixo.
4. Opcionalmente, executa **Scripts → Audio Lab Autostart** uma vez para
   poderes abrir o core em **Enhanced SNAC+LLAPI → Utilities → Audio Lab**.
   O script acrescenta uma entrada identificada ao arranque da MiSTer.
   Para a retirar, executa o comando `disable` indicado acima.

## Source and notices

The release-specific folder under `docs/Audio-Lab/` contains the user guide,
original build evidence, the license and `source/AudioLab-sources.tar.gz`.
The source archive contains a per-file SHA-256 inventory with Git blob IDs
and the source commit. It includes the build workflow, launcher scripts and
corresponding FPGA, ARM, Hybrid, JTOPL and libxmp-lite source and notices.
Audio Lab extends ItsDanik's MIDIPlayer_MiSTer and Hybrid_MiSTer; upstream
authors and licenses are retained in their files. No other private repository
history or unrelated projects are required to inspect the distributed code.
