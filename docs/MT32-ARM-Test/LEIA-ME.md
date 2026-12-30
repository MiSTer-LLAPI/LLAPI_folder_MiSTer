# MT-32 ARM Test • MiSTer • 11 de dezembro de 2026

**Experiência independente.** O programa mede a síntese de um ficheiro MIDI em blocos, sem usar a saída de áudio da MiSTer. Com ROMs compatíveis, foi preparado para produzir uma pré-escuta WAV. O Audio Lab mantém os dois destinos MIDI originais; este diagnóstico é independente. Este teste não altera o core, o arranque, o MidiLink, os bancos ou as preferências.

## Como testar

1. O Update All instala o diagnóstico. Sem a coleção pessoal, usa automaticamente Photon Drift.mid (teste básico, não uma banda sonora MT-32 original). Se a coleção pessoal estiver presente, usa os teus próprios MIDIs de `games/AudioLab/Classics Vol 1/09 Sierra MT-32/`.
2. O pacote complementar manual Audio-Lab-Extras-20261211.zip também pode ser extraído na raiz do SD. Mantém as fontes e licenças na pasta docs.
3. Sem ROMs, abre **Scripts → MT32 ARM Test** (`MT32_ARM_Test.sh`). O teste percorre os ficheiros disponíveis, confirma que a biblioteca reconhece a falta das ROMs e recompõe as mensagens SysEx. Não vais ouvir som nesta fase.
4. Se tiveres uma cópia própria e compatível de **MT32_CONTROL.ROM** e **MT32_PCM.ROM**, podes usar a pasta habitual do MidiLink, `/media/fat/linux/mt32-rom-data/`. Os dois ficheiros têm de estar completos e corresponder ao mesmo modelo. O teste não inclui nem descarrega ROMs. Dispensa o MT32-Pi e a porta USER I/O. Uma SoundFont GM não substitui as ROMs.
5. Com as ROMs, volta a executar o script. Reserva 12 MB livres por ensaio. O programa tenta gerar 60 segundos do primeiro MIDI por ordem alfabética, ou Photon Drift se não tiveres a coleção pessoal. Cada execução cria uma pasta nova em `games/AudioLab/MT32-ARM-Test/run-XXXXXX/`. Lê `report.txt` e ouve `preview.wav` no computador. A duração até à primeira nota depende da faixa. Se a síntese falhar, ignora qualquer WAV incompleto.

## O que foi validado

- Compilei o programa estático duas vezes para Linux ARMv7 hard-float com GCC/G++ 14.2 e obtive o mesmo SHA-256, `c7e3e158cc2b9b1d23c5ebc75b28dab7887446c6a06dc2b9399a8e5afdc0c46a`.
- O QEMU em modo Cortex-A9 executou a versão ARM com a biblioteca Munt. O programa percorreu 279 084 eventos, dos quais 338 eram mensagens SysEx. Na ausência de ROMs, fez apenas a leitura e preparação dos eventos. Rejeitou um par vazio sem escrever áudio.
- Falta testar a abertura de ROMs reais, a síntese, o WAV e o desempenho no HPS da MiSTer. Uma execução no QEMU não prova velocidade na placa.

| Banda sonora | Eventos | SysEx | Máximo de eventos por bloco |
|---|---:|---:|---:|
| Space Quest III | 39 376 | 100 | 82 |
| King’s Quest V | 143 138 | 165 | 90 |
| Leisure Suit Larry 1 | 96 570 | 73 | 86 |

## Medir e interpretar

O programa usa o leitor de MIDI do Audio Lab, a API C da libmt32emu 2.8.6, o motor de 16 bits e o conversor interno em modo rápido para 44,1 kHz. Mede o tempo de envio dos eventos e de síntese. Exclui a escrita do WAV, o arranque e a apresentação gráfica. `peak` deve ser superior a zero. `p99_ms` representa o percentil 99 do tempo de cálculo. Um bloco de 512 amostras dura 11,61 ms. `over_11.61_ms` conta blocos acima desse orçamento, sem medir diretamente cortes na saída.

Para medir uma passagem mais longa sem escrever WAV, usa um terminal na MiSTer. O último argumento numérico é a duração máxima, entre 1 e 600 segundos.

```sh
cd /media/fat/games/AudioLab
rom=/media/fat/linux/mt32-rom-data
./MT32-ARM-Test/mt32-arm-test 'Classics Vol 1/09 Sierra MT-32/02 Kings Quest V - MT-32.mid' "$rom/MT32_CONTROL.ROM" "$rom/MT32_PCM.ROM" 600
```

**Critério proposto para avançar** — Procurar um p99 abaixo de 9 ms. Se a margem for suficiente, implementar o destino local em `native/player/src/player.c`, usando a saída PCM de `MH_AudioWrite` antes do equalizador. Repetir com interface, polifonia, reverberação e SysEx durante dez minutos e confirmar zero esvaziamentos do buffer. O ensaio offline não substitui este teste. Se não houver margem, considerar pré-renderização para PCM.

Antes de permitir saltos numa faixa, verificar a reposição dos timbres. O leitor 0.2.0 guarda até 64 mensagens SysEx para reenvio. As três bandas sonoras excedem esse número ao longo da reprodução. Para os testes iniciais, começar do princípio.

## Recompilar

As fontes do ensaio encontram-se em `tools/` e `native/player/src/`. O ZIP inclui os mesmos ficheiros em `docs/MT32-ARM-Test/source/`, juntamente com o arquivo do Munt. O script de compilação usa CMake, Make e a cadeia C e C++ para ARM Linux hard-float, com bibliotecas estáticas. Na raiz do repositório ou na pasta source extraída, executa os seguintes comandos.

```sh
tar -xzf munt-2.8.4.tar.gz
export MUNT="$PWD/munt-f5b968c4faf180c7e687346a4e0ad426eee5f2af"
bash tools/build_mt32_probe.sh
```

Numa cópia do repositório sem o arquivo, define MUNT com o caminho de um checkout da revisão indicada. O executável fica em `build/mt32-arm-test/mt32-arm-test`. O teste é independente do fluxo de compilação do FPGA.

## Referências

- [Código do Munt 2.8.4, incluindo libmt32emu 2.8.6](https://github.com/munt/munt/tree/f5b968c4faf180c7e687346a4e0ad426eee5f2af/mt32emu) e respetivas licenças LGPL.
- [MidiLink para MiSTer](https://github.com/MiSTer-devel/MidiLink_MiSTer) e [limites do processador da MiSTer](https://github.com/dwhinham/mt32-pi/wiki/FAQ).
- O ensaio do Audio Lab usa GPLv3 ou posterior. O código do Munt mantém os avisos e termos originais.
