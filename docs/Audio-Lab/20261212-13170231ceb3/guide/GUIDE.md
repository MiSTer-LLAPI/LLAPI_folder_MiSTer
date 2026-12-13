# Audio Lab • MiSTer FPGA

**Experimental** · [Português](#português) · [English](#english) · [MT32-Pi references](#mt32-pi)

## Português

### Primeira audição

1. Instala o pacote completo. O core FPGA e o leitor ARM devem ser da mesma versão. Abre **Scripts → Audio Lab** e começa com o volume baixo. Se o core ficar à espera do leitor, usa esse mesmo script.
2. Em **Player**, abre **Demos → Photon Drift.mod** com **Enter** ou **A**. O MOD traz as próprias amostras. Segue a linha iluminada e isola um canal com **Y** no comando ou **Shift+M** no teclado. Repete para voltar à mistura.
3. Abre **Guide** com **F4**. Usa **X** para escolher português, as setas para mudar de lição e **A** ou **Enter** para experimentar. A primeira lição toca um tom de 440 Hz a −24 dBFS. Em **Tests**, prime **X** para o parar.
4. Para ouvires **Photon Drift.mid**, escolhe uma das duas saídas MIDI abaixo. Compara a melodia com a versão MOD. O ficheiro MIDI envia notas e instruções aos instrumentos do sintetizador.

Põe a tua música em `games/AudioLab/` ou em subpastas. Podes usar `.mod`, `mod.nome`, `.mid` e `.midi`. O navegador também reconhece `.kar`, `.rmi` e `.mus`. Os exemplos são originais do Audio Lab. O pacote não inclui ROMs nem SoundFonts.

### Duas maneiras de ouvir MIDI

**Sintetizador local.** Copia um banco SoundFont 2 compatível para `games/AudioLab/SoundFonts/`. O limite local é 64 MiB de amostras. Volta a **F5 Fonts** para atualizar a lista. Durante uma música MIDI, seleciona um ficheiro à direita e prime **A** para o ouvir no sintetizador FPGA. Com a música em pausa, **A** permite escolher uma posição à esquerda; confirma de novo com **A**. **X** limpa a atribuição sem apagar o ficheiro. As oito posições ficam em `SoundFonts/slots.txt`. Se o motor não carregar o banco imediatamente, volta a abrir o Audio Lab.

**MT32-Pi.** Com o sistema desligado, liga um adaptador MT32-Pi compatível à porta **USER I/O** da MiSTer. Não uses uma porta USB comum. Confirma no `mt32-pi.cfg` do Pi que tens `output_device = i2s` em `[audio]` e `mister = on` em `[control]`. Segue as [instruções de configuração do Pi](#mt32-pi) para os restantes parâmetros do teu modelo. Quando o Pi for detetado, usa **P** ou **Y em Tests** para escolher a saída. No menu da MiSTer (OSD), ativa **MT32-pi** e escolhe **MT32-pi Synth**:

- **SoundFont:** usa os bancos do cartão do Pi, na pasta `soundfonts`. Para MIDI General MIDI (GM), começa por um banco compatível com GM.
- **MT-32:** escolhe a versão correspondente às tuas ROMs de controlo e PCM no Pi. Experimenta o canal 2: por predefinição, o MT-32 usa os canais 2 a 9 para instrumentos melódicos e 10 para percussão. Um programa GM pode corresponder a outro instrumento no MT-32.

A página **Fonts** só gere o sintetizador local. O Audio Lab não configura outros cores.

### Comandos

A versão do leitor ARM em execução e o canal de lançamento aparecem no cabeçalho e no rodapé de todos os separadores. O menu F12 identifica a revisão do firmware FPGA, que tem numeração independente.

Os botões indicados no rodapé são os do comando. **F1–F5** abrem os separadores; **Tab** ou **Select** avança para o seguinte. **F6** liga ou desliga a animação de fundo. Com o rato, clica num separador ou botão e faz duplo clique num ficheiro.

| Ação | Teclado | Comando |
|---|---|---|
| Abrir, confirmar ou experimentar | Enter | A |
| Voltar ou cancelar | Esc / Backspace | B |
| Biblioteca: repetir / baralhar | R / S | X / Y |
| Biblioteca: ver a música atual | G | Start |
| Leitor: pausa / continuar | Espaço ou Enter | A |
| Leitor: parar e voltar à biblioteca | Q | Start |
| Anterior / seguinte | Vírgula / ponto | L / R |
| Leitor: canal / recuar ou avançar 5 s | ↑ ↓ / ← → | ↑ ↓ / ← → |
| Leitor: silenciar / isolar canal | M / Shift+M | X / Y |
| Equalizador: ativar ou comparar sem EQ / repor ganhos | Enter / X | A / X |
| Testes: parar notas e tons (Panic) | X ou Espaço | X |
| Guia: mudar idioma / experimentar | X / Enter | X / A |

### O que estás a ver e a ouvir

- **F1 Player.** O MOD mostra até sete linhas e quatro colunas de um padrão de cada vez. Cada coluna contém nota, instrumento e efeito. No MIDI, os 16 canais indicam instrumentos ou números de programa. As barras de atividade são uma pista musical; não confirmam a saída de áudio.
- **F2 Equalizer.** Escolhe a banda com ← → e muda o ganho com ↑ ↓. As bandas de 80 Hz, 250 Hz, 1 kHz, 4 kHz e 12 kHz vão de −12 a +12 dB, em passos de 3 dB. O EQ atua na mistura estéreo comum. Começa com **Flat**, ativa **In circuit**, muda uma banda e compara com **Bypass** ao mesmo volume. Se vires **CLIP**, reduz os ganhos.
- **F3 Tests.** Entrar pausa a música e pede a passagem direta sem o EQ do Audio Lab. Escolhe a linha com ↑ ↓ e altera o valor com ← →. Nas quatro primeiras linhas, **A** inicia ou para o tom. Compara **Left only** e **Right only**; em **Right inverted**, o canal direito tem polaridade invertida e os dois canais podem cancelar-se quando somados em mono. Nas últimas três linhas, **A** envia uma nota de 800 ms com o canal, a nota e a intensidade escolhidos. Sair de Tests ou abrir o OSD interrompe o teste. A música fica em pausa até a retomares.
- **F4 Guide.** As oito lições explicam som inicial, MOD, MIDI, MT-32, EQ, estéreo, notas presas e ligação do Pi. **B** regressa à lição após um exercício em Tests ou Equalizer. **F5 Fonts** gere os bancos locais.

**Sem som?** Experimenta primeiro o MOD e o tom. Se ambos funcionarem, confirma o destino MIDI, o banco ou as ROMs e o canal. **Output peak** mostra picos digitais esquerdo/direito após o EQ; não é um espectro nem uma medição das colunas. Se os picos se mexem e não ouves nada, confirma a saída da MiSTer, o cabo, o volume e a entrada do amplificador. **No meter data** indica falta de dados recentes. Se o EQ estiver indisponível, verifica se o core e o leitor são da mesma versão. Para notas presas, usa **X** em Tests; se necessário, usa **Reset Hanging Notes** no OSD do Pi.

## English

### First listen

1. Install the complete package. Use the FPGA core and ARM player from the same release. Open **Scripts → Audio Lab** and start at low volume. If the core is waiting for the player, use that same script.
2. In **Player**, open **Demos → Photon Drift.mod** with **Enter** or **A**. A MOD carries its own samples. Follow the highlighted row. Solo one channel with **Y** on the pad or **Shift+M** on the keyboard, then press again to restore the mix.
3. Press **F4** for **Guide**. **X** changes the language, the arrows change lessons, and **A** or **Enter** tries the exercise. The first lesson plays a 440 Hz tone at −24 dBFS. Press **X** in **Tests** to stop it.
4. To hear **Photon Drift.mid**, set up one of the MIDI outputs below. Compare the tune to the MOD version. The MIDI file sends notes and instructions to the instruments in the selected synth.

Copy your music into `games/AudioLab/` or subfolders. Use `.mod`, `mod.name`, `.mid` or `.midi`. The browser also recognises `.kar`, `.rmi` and `.mus`. The examples are Audio Lab originals. No ROMs or SoundFonts are included.

### Two ways to play MIDI

**Local synthesizer.** Copy a compatible SoundFont 2 bank into `games/AudioLab/SoundFonts/`. The local limit is 64 MiB of samples. Reopen **F5 Fonts** to rescan. While a MIDI file plays, select a file on the right and press **A** to hear it on the FPGA synth. With playback paused, press **A**, choose a slot on the left, then press **A** to assign the file. **X** clears a slot without deleting the file. The eight slots are stored in `SoundFonts/slots.txt`. If the engine does not load the bank immediately, reopen Audio Lab.

**MT32-Pi.** With power off, connect a compatible MT32-Pi adapter to the MiSTer **USER I/O** port. Do not use a standard USB port. In the Pi's `mt32-pi.cfg`, check `output_device = i2s` under `[audio]` and `mister = on` under `[control]`. Follow the [Pi setup instructions](#mt32-pi) for the rest of your board's settings. Once the Pi is detected, select the output with **P** or **Y in Tests**. In the MiSTer on-screen display (OSD), enable **MT32-pi** and choose **MT32-pi Synth**:

- **SoundFont:** uses banks in the `soundfonts` folder on the Pi's own card. For a General MIDI (GM) file, start with a GM-compatible bank.
- **MT-32:** select the model that matches your control and PCM ROMs on the Pi. Try channel 2: by default the MT-32 uses 2–9 for melody parts and 10 for rhythm. A GM program number can select a different instrument on the MT-32.

**Fonts** manages only the local synth. Audio Lab does not configure other cores.

### Controls

The running ARM player version and release channel appear in the header and footer of every page. The F12 menu identifies the separately versioned FPGA firmware.

The prompts at the bottom use controller labels. **F1–F5** open the tabs; **Tab** or **Select** advances to the next one. **F6** toggles background motion. With a mouse, click tabs and buttons, and double-click a file to open it.

| Action | Keyboard | Controller |
|---|---|---|
| Open, confirm or try | Enter | A |
| Back or cancel | Esc / Backspace | B |
| Library: repeat / shuffle | R / S | X / Y |
| Library: show now playing | G | Start |
| Player: pause / resume | Space or Enter | A |
| Player: stop and return to library | Q | Start |
| Previous / next | Comma / period | L / R |
| Player: channel / seek 5 seconds | ↑ ↓ / ← → | ↑ ↓ / ← → |
| Player: mute / solo channel | M / Shift+M | X / Y |
| Equalizer: enable or bypass / reset gains | Enter / X | A / X |
| Tests: stop tones and notes (Panic) | X or Space | X |
| Guide: language / try lesson | X / Enter | X / A |

### What to look and listen for

- **F1 Player.** For a MOD, the tracker shows up to seven rows and four columns of a pattern at a time. Each column contains note, instrument and effect. For MIDI, 16 channels show instrument names or program numbers. The activity bars show musical events; they cannot confirm an audio return.
- **F2 Equalizer.** Use ← → for the band and ↑ ↓ for gain. Bands at 80 Hz, 250 Hz, 1 kHz, 4 kHz and 12 kHz range from −12 to +12 dB in 3 dB steps. The EQ acts on the common stereo mix. Start with **Flat**, select **In circuit**, change one band, then compare with **Bypass** at the same volume. Reduce boosts if **CLIP** appears.
- **F3 Tests.** Entering pauses music and requests Audio Lab EQ bypass. Select a row with ↑ ↓ and change the value with ← →. On the first four rows, **A** starts or stops the tone. Compare **Left only** and **Right only**. **Right inverted** reverses the right channel's polarity; the channels can cancel when summed to mono. On the last three rows, **A** sends an 800 ms note at the selected channel, pitch and velocity. Leaving Tests or opening the OSD stops the test. Music stays paused until you resume it.
- **F4 Guide.** Eight lessons cover first sound, MOD, MIDI, MT-32, EQ, stereo, stuck notes and Pi connections. Press **B** after a Tests or Equalizer exercise to return to the lesson. **F5 Fonts** manages local banks.

**No sound?** Try the MOD and the tone first. If both work, check the MIDI destination, bank or ROMs, and channel. **Output peak** shows left/right digital peaks after EQ. It is neither a frequency spectrum nor a measurement at the speakers. If peaks move but you hear nothing, check MiSTer output selection, cable, volume and amplifier input. **No meter data** means no fresh readings. If EQ is unavailable, check that the core and player versions match. For stuck notes, press **X** in Tests; if necessary, use **Reset Hanging Notes** in the Pi's OSD section.

## MT32-Pi

Documentação do projeto / upstream documentation:

- [MiSTer FPGA connection](https://github.com/dwhinham/mt32-pi/wiki/MiSTer-FPGA) · [Setup and usage](https://github.com/dwhinham/mt32-pi/wiki/MiSTer-FPGA:-Setup-and-usage)
- [MIDI channel assignment](https://github.com/dwhinham/mt32-pi/wiki/MIDI-channel-assignment)
- [MT-32 synthesis and ROMs](https://github.com/dwhinham/mt32-pi/wiki/MT-32-synthesis) · [SoundFont synthesis](https://github.com/dwhinham/mt32-pi/wiki/SoundFont-synthesis)
