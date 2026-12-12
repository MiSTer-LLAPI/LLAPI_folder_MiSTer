# Memory Lab 0.8 RC1 · Ultimate MiSTer

**Experimental DE10-Nano test candidate. Physical qualification is pending.**

Two separately compiled variants share the same source:

| Variant | Core ID | Physical interface | Tests |
| --- | --- | --- | --- |
| VGA / Single SDRAM | `MEMLAB8V` | Stock `sys_analog.tcl`, analog RGB/VGA and HDMI | MemTest, 48 MHz, 96 MHz (primary only) |
| HDMI / Dual SDRAM | `MEMLAB8D` | Stock `sys_dual_sdram.tcl` | All existing primary/secondary/Both tests and Dual Compare |

**Power off before changing the board or memory.** Do not load the VGA variant with a second SDRAM connected to the shared analog GPIO. Do not select Dual RAM with an analog I/O board occupying that connector. The two physical pin maps are mutually exclusive in this pinned framework; this is not a live remapping or automatic output detection. In the VGA bitstream no secondary SDRAM ports or engines are instantiated, and all stale dual controls are ignored. No tests start automatically. RGB scan rate is selected by the standard forced-scandoubler setting; physical CRT/VGA compatibility still requires a bench test.

The 0.8 candidate incorporates the 0.7.1 logo and reset/video optimizations. SDRAM command sequencing, clock tables, read sampling and refresh are unchanged. Both variants require independent successful synthesis, fitting, timing checks and hardware qualification before distribution.

Local verification: `python3 tools/check_menu_06.py`, `sh tools/test_vga08.sh`, `sh tools/test.sh`, `sh tools/test_06.sh`. The VGA regression checks all three primary modes, reserved selector, stale dual configuration, explicit Start/Stop, real primary writes, inactive secondary selection and 240p/480p pixel/sync consistency. It uses simulated memory and video signals, not measured hardware output.

Build using `python3 tools/prepare.py --variant vga --out build-vga` or `--variant dual --out build-dual`. The GitHub workflow records variant and seed in its artifact. Do not use a bitstream until its original timing reports have passed and the correct physical interface has been confirmed.

---

## Previous 0.7 RC1 documentation (historical reference)
# Memory Lab 0.7 RC1 · Ultimate MiSTer

**Experimental; DE10-Nano, HDMI.** New core ID `MEMLAB07`. The two previous
versions remain available while this candidate is being qualified.
No physical qualification or correction of the previously reported 48 MHz
failure is claimed.

## Changes in 0.7

- **Default SDRAM capacity:** 128 MiB is the first option for both slots.
  F12 still offers 32 and 64 MiB, Auto (slot 1) and Off (slot 2). The
  configured size is not a detection of the installed module. Verify the
  actual capacity before starting; a wrong size can cause aliasing and
  invalid results. No memory writes start automatically.
- **SDRAM 48 MHz / SDRAM 96 MHz → Bank test slots:** select Primary,
  Secondary or Both. Two independent instances of the pinned checker and
  controller run simultaneously in Both; each reads its own pad bus and
  has its own cycle counter and bank error mask. The unselected primary receives NOP with DQ released;
  the unselected secondary interface is high impedance. The secondary
  requires a physically installed compatible SDRAM and SDRAM2_EN.
  Power off before swapping modules; do not fit memory and an A/V module
  on the same GPIO. The 48/96 profiles cover the same 32 MiB address
  range, not all of a larger module.
- **Clock warning:** the frequency number is red below 130 MHz in MemTest
  and Dual RAM (including 62.5 MHz). At 130 MHz and above it retains the
  normal colour. Fixed 48/96 MHz bank profiles are deliberately exempt.
  Auto also shows red LOW FREQUENCY and red last-drop source below 130 MHz,
  including when subsequent sweeps have no errors. Auto continues the search.
  This is a visual warning, not proof of failure or a change to Auto.
- **Results:** fixed bank tests report the cycle count and four-bit bank
  error mask on the selected slot. Timed PASS requires a completed sweep
  and the full duration, with no affected banks. First Error word/address
  diagnostics and Dual Compare remain available for MemTest / Dual RAM
  as before; fixed bank tests report bank masks instead.
- All existing memtest engines, read sampling stages, PLL table, refresh
  timings and automatic frequency stepping are retained. The independent second
  JT checker and secondary pad mux require fresh TimeQuest
  and physical qualification.

## Qualification

Run `sh tools/test.sh` (includes `tb_bank07`, eight end-to-end reduced
CAS-2 tests for both profiles and slots, with clean and corrupted reads;
plus eight concurrent Both trials, secondary pin guards and RGB warning assertions). Then run
`sh tools/test_06.sh` for the diagnostic sequence and original dual
window tests. These benches use reduced / synthetic memory, not a real
board. Check all original Quartus multicorner reports before using a
new RBF. Compare 48/96 MHz on the same module in each slot; repeat
MemTest at 150 MHz against the official RBF, then Auto and Dual Compare.

---

## Previous 0.6 RC1 documentation (historical reference)
# Memory Lab 0.6 RC1 · Ultimate MiSTer

**Experimental; DE10-Nano, HDMI.** Hardware qualification pending. This branch is a new candidate, not the existing 0.5 RC1. The earlier RBF and its separate configuration are preserved. Internal core ID: MEMLAB06 (0.5 uses MEMORYLAB). No changes to the SDRAM read sampling window, PLL frequency table or refresh schedule are claimed.

## New controls (F12)

- **Sequence → Dual Compare** in Dual RAM. Four independently initialized tests: Primary only, Secondary only, Both with Same, Both with Complementary. Continuous / one sweep stops each phase after a complete sweep on every active module. Timed durations apply per phase (10, 60 or 120 minutes). Both memories and their real capacities must be configured; missing secondary interface aborts the suite. If Auto is selected, the sequence uses fixed 150 MHz. Select another fixed preset before starting if needed. Stop aborts the current phase; changing a test setting invalidates the suite.
- **Duration**: Continuous preserves the original automatic search; timed tests use a fixed rate (Auto selects 150 MHz for MemTest / Dual). A timed PASS needs the full duration, a completed sweep of each active module and no recorded errors. Timeout, PLL failure, user stop and incomplete are not PASS. Fixed 48/96 MHz modes retain their fixed clock.
- **SDRAM 1 chips / SDRAM 2 chips**: Both / IC1 / IC2, only for a configured 128 MiB module with two compatible 64 MiB chips. The selected chip alone is read/written; both chips are initialized/refreshed. The word address is a logical address in the controller's traversal, not a byte address or a physical PCB position.
- **View → First Error** shows each module's first observed bad word: nominal frequency, logical word address (hex), logical chip select and bank, expected data, read data and XOR mask. The record persists over Auto frequency drops and comparison phases. Start/restart or a test-configuration change clears it. NO RECORD is not a pass.
- **View → Results** shows four comparison outcomes and per-module error word counts (hex). With View set to Auto, the results page opens on completion. Dashboard, First Error and Results remain directly selectable. For fixed 48/96 MHz bank tests, the result records the hexadecimal four-bank error mask rather than an error-word count. All counts come from coherent snapshots, not injected values. The test only covers the configured capacity/rank and the completed read/write sweeps.
- **Reference comparison:** use the unchanged official MiSTer MemTest as the separate reference RBF, at the same fixed frequency, on the same module and capacity. The original controller has not been incorporated as a second engine in this candidate; doing so could alter placement/timing. See the [A/B comparison sheet](comparison/Memory-Lab-06-AB.csv) and [technical plan](docs/Memory-Lab-0.6.md). Run tools/compare.py against the pinned upstream SDRAM controller for the synthetic command/sample comparison. This does not establish hardware equivalence.

The 90 vs 150 MHz discrepancy remains unproven on hardware. Always power off before swapping memory modules. Do not fit the second SDRAM with an A/V module occupying the same GPIO. HDMI recommended; SW3 / board mode must allow the secondary interface. Timing reports cover the constrained internal paths, not all external board timing.

---

## Previous 0.5 RC1 documentation (historical reference)
# Memory Lab 0.5 RC1 · Ultimate MiSTer

**Ensaios privados · 11 de dezembro de 2026 · DE10-Nano com HDMI**

Esta versão permite comparar os dois módulos instalados. Guarda a última frequência com erros de cada módulo, mesmo que a frequência de teste baixe. A estabilidade a 150 MHz na placa e a diferença entre os resultados de módulos reais continuam por verificar.

## O que mudou desde a 0.4 S8

Em **F12 → Test → Dual RAM → Modules** escolhe o conjunto a testar.

| Modules | O que funciona durante o ensaio |
| --- | --- |
| Both | As duas interfaces trabalham à mesma frequência. Cada uma conta os seus ciclos e erros. |
| Primary only | Só a SDRAM 1 recebe comandos de teste. A interface secundária fica em alta impedância. |
| Secondary only | Só a SDRAM 2 recebe comandos de teste. A SDRAM 1 mantém o relógio, comandos NOP e dados em alta impedância. |

Nos dois ensaios individuais, o primeiro padrão escrito é o mesmo. Para os dois módulos em simultâneo, **Patterns → Complementary** inverte os bits na SDRAM 2, como na 0.4. **Patterns → Same** usa a mesma sequência nos dois controladores. Com capacidades diferentes os controladores podem estar em fases diferentes. Para comparar o efeito de canais adjacentes usa módulos iguais.

- **LAST FAIL** guarda a frequência mais recente à qual o módulo registou pelo menos um erro, incluindo em velocidade fixa. Três traços indicam que ainda não registou falhas neste ensaio ou que o módulo está desativado.
- **LAST DROP** identifica a frequência imediatamente anterior à última descida automática e os módulos com erros nessa altura. **RAM 1**, **RAM 2** ou **BOTH** indicam os contadores que dispararam a descida. A origem física do erro continua a precisar de confirmação.
- **Stop** permite consultar os resultados. **Start / Restart**, reset, alteração dos parâmetros ativos ou ajuste manual de frequência iniciam uma nova medição e limpam o histórico. Guarda os números primeiro.
- **Auto** começa a 167 MHz e segue para 160 e 150 MHz se houver falhas. De 150 até 45 MHz desce em passos de 1 MHz e inclui ainda 62,5 MHz. Os 45 novos valores preenchem os intervalos entre 120 e 70 MHz. Se o teste continuar a falhar no limite, os erros continuam visíveis a 45 MHz. Um relógio que não sincronize ou não passe o controlo de frequência interrompe o ensaio com **PLL FAIL**.

![Apenas o segundo módulo em simulação](docs/secondary.png)

### Comparar na placa

1. Usa o mesmo módulo no primeiro conector, a mesma alimentação, a mesma placa e a capacidade correta. Num módulo de 128 MiB, seleciona os dois chips no MemTest oficial.
2. Usa a frequência fixa de 150 MHz no original e em **F12 → Test → MemTest**, depois **MemTest and Dual → 150 MHz** no Lab. A segunda SDRAM não participa neste ensaio.
3. Anota a versão, o tempo, os ciclos concluídos e os erros após o mesmo intervalo em cada core. Começa com 10 minutos. Se não houver erros, confirma com 1 a 2 horas. Não compares diretamente o número de ciclos entre implementações diferentes.
4. Repete em Auto com o mesmo módulo. Avalia Dual RAM à parte. A frequência comum baixa se qualquer dos módulos registar um erro depois de todos os módulos ativos terem concluído pelo menos um ciclo.

### Simulação da janela de leitura

Executa `python3 tools/compare.py` depois de obter o arquivo de referência com `python3 tools/prepare.py`. Também podes passar o caminho do ficheiro `rtl/sdram.v` da revisão indicada abaixo. O teste usa uma cópia temporária do controlador de referência com a declaração bidirecional adaptada ao Icarus. O teste confirma o intervalo desde o comando de leitura nos pinos até à primeira amostra. Não cobre o percurso elétrico da placa.

| Frequência aproximada | Atraso introduzido no modelo | Leituras incorretas no oficial | Leituras incorretas no Lab 0.5 |
| --- | --- | --- | --- |
| 150 MHz | 2,5 ns | 0 em 16 | 0 em 256 |
| 90 MHz | 5 ns | 0 em 16 | 0 em 256 |
| 150 MHz | 5 ns | 16 em 16 | 256 em 256 |

O terceiro caso força a entrega tardia dos dados para verificar a deteção de erro. Todos os atrasos são hipotéticos. A primeira amostra ocorre quatro ciclos após o comando de leitura. A colocação dos registos é verificada no relatório do Quartus. A estabilidade física exige um ensaio na placa.

## Utilização

**Versão experimental para DE10-Nano, com saída HDMI.** Este core escreve padrões na SDRAM externa. Os dados que lá estavam perdem-se. O arranque abre MemTest com as definições de origem e aguarda uma ordem para iniciar.

| F12 → Test | Cobertura | O que observar |
| --- | --- | --- |
| 1. MemTest | Toda a capacidade configurada da SDRAM 1 | Ciclos completos e palavras incorretas |
| 2. Dual RAM | Uma SDRAM à escolha ou duas em simultâneo | Ciclos e erros independentes por módulo |
| 3. SDRAM 48 MHz | Primeiros 32 MiB do módulo 1, perfil JTFRAME de 48 MHz | Estado individual dos quatro bancos |
| 4. SDRAM 96 MHz | Primeiros 32 MiB do módulo 1, perfil JTFRAME de 96 MHz | Estado individual dos quatro bancos |

## Configurar a interface secundária

**Desliga a alimentação da MiSTer antes de mexeres nos módulos.** Se o módulo A/V ocupar o GPIO secundário, retira-o e instala a segunda SDRAM. Mantém a primeira SDRAM instalada. Usa HDMI para ver o ecrã.

| Placa | Posição do SW3 no DE10-Nano |
| --- | --- |
| Digital I/O clássica | ON para ativar a segunda interface |
| A/V Pro 9.2 reconhecida pelo sistema | Seleção automática. Não é preciso mudar o SW3. O interruptor em ON não substitui o modo que a placa comunica. |

Na [revisão usada nesta versão](https://github.com/MiSTer-devel/MemTest_MiSTer/blob/86f89561b325d329ab96dfa6097d895e79ded36a/sys/sys_top.v#L177), o sistema escolhe `mcp_mode` se detetar o expansor MCP23009. Caso contrário usa `SW[3]`. O sinal resultante é `SDRAM2_EN`. Se a placa não for reconhecida com o módulo A/V montado, o SW3 em ON pode autorizar uma interface que está fisicamente ocupada. Não uses o interruptor como forma de contornar a deteção. Consulta a [configuração oficial dos DIP](https://mister-devel.github.io/MkDocs_MiSTer/basics/troubleshooting/).

**A deteção automática refere-se ao modo da placa.** A capacidade do segundo módulo tem de ser configurada manualmente. Por exemplo, para dois módulos de 128 MiB, escolhe **F12 → Test → Dual RAM**, seleciona **Modules → Both**, confirma **SDRAM 1** e seleciona **SDRAM 2 → 128 MiB**. Para um primeiro ensaio, escolhe **MemTest and Dual → 100 MHz** e prime **Enter**. Verifica se os dois contadores avançam. Não inicies Dual RAM com o módulo A/V instalado em vez da segunda memória.

![Aviso de configuração de Dual RAM em simulação na versão 0.5 RC1](docs/setup.png)

## O que cada modo mede

Os modos de 48 e 96 MHz verificam 8 MiB de cada banco, em quatro rondas de leitura por enchimento. Um módulo de 128 MiB pode passar aqui e falhar noutra zona. O modo MemTest é uma adaptação do original com um controlador revisto. Testa os dois circuitos integrados de uma SDRAM de 128 MiB no mesmo percurso. Esta versão não inclui a seleção isolada de um circuito integrado pela tecla C.

## Controlos

1. Em **F12 → Test**, escolher o modo. A mudança de modo, módulos, padrão, capacidade ativa ou velocidade interrompe o ensaio e limpa os resultados. O arranque requer uma ação explícita.
2. **SDRAM 1 → Auto** usa o tamanho comunicado pelo sistema MiSTer. É possível selecionar manualmente 32, 64 ou 128 MiB. Confirmar a correspondência com a capacidade real.
3. Para **Both** e **Secondary only**, selecionar em **SDRAM 2** a capacidade do módulo presente. O valor inicial é **Off**. O sinal `SDRAM2_EN` tem também de estar ativo. Esta condição indica a disponibilidade da interface e não prova a presença de memória. O programa não mede a capacidade do segundo módulo.
4. Selecionar **MemTest and Dual → Auto** ou uma frequência fixa. Premir **Enter**, **Start** no comando ou **Start / Restart** no menu. Para parar e consultar os últimos resultados, usar **Espaço**, **Stop** no comando ou no menu.
5. Em MemTest e Dual RAM, as setas para cima e para baixo mudam a frequência e passam a controlo manual. A alteração reinicia contadores e tempo. Em Auto, o arranque é a 167 MHz. Se houver erros, o relógio desce depois de cada módulo ativo ter terminado pelo menos um ciclo. Os contadores e os segundos referem-se à frequência atual. O limite inferior é 45 MHz.

### Como interpretar o ecrã

- **CYCLES** conta percursos terminados, incluindo percursos com erros. **ERRORS** conta palavras de 16 bits que diferem do esperado. Os dois contadores usam o sistema decimal. **ELAPSED** mostra o tempo à frequência atual em horas, minutos e segundos, até 2:46:39.
- **RUNNING** indica atividade. Zero erros com zero ciclos não permite concluir que o módulo passou. A duração do ensaio fica ao critério do operador. Para qualificar a uma frequência específica, usar o modo fixo e registar o tempo e os ciclos de cada módulo.
- **TIMEOUT** interrompe a execução se um dos módulos ativos não completar um novo ciclo em cerca de 30 segundos. **PLL FAIL** indica uma falha na programação, sincronização ou verificação do relógio. Uma perda de sincronização durante o ensaio exige um novo arranque.
- Numa configuração híbrida com o módulo A/V montado, manter o segundo slot desligado. Só utilizar a configuração Dual com a segunda SDRAM fisicamente instalada e com a placa configurada para esse efeito. Nunca trocar módulos com alimentação ligada. Os ensaios escrevem sobre a SDRAM externa.
- **READ** e **WRITE** identificam a fase atual em MemTest e Dual RAM. A barra usa os seis bits superiores da posição de cada controlador. A indicação de leitura tem em conta a chegada da última palavra de cada grupo de quatro. Ao completar a fase, a barra recomeça no início da seguinte.
- **SLOT 1?** indica que o sistema não comunicou uma capacidade válida para o primeiro módulo. **SLOT 2?** significa que falta ativar a capacidade do segundo no F12 ou que a placa não disponibilizou a interface secundária. O desenho da placa é ilustrativo. A cor identifica a posição e não um modelo físico.
- Nos modos SDRAM a 48 e 96 MHz, **CHECK** assinala a verificação inicial. **CLEAR** indica um banco sem erros registados após pelo menos um ciclo. **ERROR** assinala falha nesse banco. A indicação fica visível até ao reinício. As quatro verificações de leitura decorrem no primeiro módulo.

## Capturas simuladas

As imagens ilustram a interface da versão 0.5 RC1. Os valores são exemplos introduzidos no simulador para verificar a interface. As imagens são saídas do circuito de vídeo, sem medições da placa.

![MemTest em modo automático](docs/auto.png)

![Dual RAM com dois módulos de 128 MiB](docs/dual.png)

## Interface da série Lab

O cabeçalho cromado, as placas em pixel art e os quatro separadores partilham 1140 padrões de 8 × 8 píxeis e uma paleta de 96 cores. O núcleo lê a arte diretamente das ROMs `rtl/ml_maps.hex`, `rtl/ml_tiles.hex` e `rtl/ml_palette.hex`. Os números, estados e barras são compostos a partir de uma amostra por fotograma. Os dados de exemplo encontram-se em `sim/tb_video.sv`.

As três ROMs estão incluídas. Para alterar a arte e voltar a gerá-las, editar `tools/art.mjs` e executar `node tools/art.mjs`. O teste de vídeo compara os píxeis do mesmo cenário em 240 e 480 linhas, com duplicação vertical. A configuração física de destino continua a usar HDMI.

## Reproduzir em desenvolvimento

Em Linux ou macOS, usar Python 3.9 ou posterior, uma shell POSIX e Icarus Verilog. A versão usada nesta simulação foi 12.0.

```sh
sh tools/test.sh
python3 tools/check_rates.py --full
```

O verificador de frequências testa as 110 entradas no modelo de PLL, incluindo o perfil separado de 96 MHz. O argumento opcional `--legacy` recebe o caminho para `rtl/ml_rates.sv` da 0.4 S8 e verifica os 65 perfis originais.

A simulação rápida inclui janelas com endereços reais de 32, 64 e 128 MiB. A simulação integral de dois módulos de 128 MiB está em `sim/fullsim`. Para a executar em Linux com Verilator 5 e um compilador C++20, usa `sh sim/fullsim/run.sh`. Esta segunda prova faz dois ensaios, um com cada padrão de escrita. Cada um percorre todos os endereços de cada módulo em paralelo e verifica os comandos, os padrões, as máscaras e a atualização das memórias com flancos ideais.

O teste rápido é local e usa apenas os ficheiros deste pacote. Gera dez capturas PPM em `captures/`. As memórias reduzidas e os modelos comportamentais do PLL, HPS e pinos servem para verificar a lógica. A simulação de integração exercita o módulo `emu` e usa eventos simulados de menu, comando e teclado. Não inclui o Linux da MiSTer nem o menu físico.

### Preparar o projeto Quartus

```sh
python3 tools/prepare.py
python3 tools/test_board.py build
cd build
quartus_sh --flow compile Memory_Lab
quartus_sta Memory_Lab --multicorner=on --do_report_timing
quartus_sta -t detailed_sta.tcl
quartus_sta -t ../tools/io_reports.tcl
cd ..
python3 tools/verify_timing.py build
```

O primeiro comando obtém a revisão fixa [86f89561 do MemTest_MiSTer](https://github.com/MiSTer-devel/MemTest_MiSTer/tree/86f89561b325d329ab96dfa6097d895e79ded36a), verifica o SHA-256 do arquivo e usa os ficheiros do sistema e dos PLL. Pode receber o arquivo local com `--archive CAMINHO`. Usar uma pasta nova com `--out DIRETÓRIO` em execuções posteriores. O projeto tem como alvo o Quartus Lite 20.1.1 Build 720 com suporte para Cyclone V. O ficheiro de projeto é `Memory_Lab.qpf`. A compilação de ensaio usa a seed 6.

### Critérios de validação antes de distribuir

- Rever a integração de `sys_top`, pinos e relógios. Confirmar a síntese, o mapeamento dos controladores e a saída HDMI na placa.
- Medir no TimeQuest as margens de setup, hold, recovery, removal e largura de impulso em todos os modelos. Guardar a versão do código, a seed, o relatório STA e o hash do RBF. Rever separadamente os atrasos externos dos dois barramentos, os caminhos entre domínios de relógio e as frequências programadas em execução. O SDC de origem não demonstra, por si, a validade desses tempos.
- Comparar os dois perfis SDRAM de frequência fixa e o modo MemTest com as referências na mesma placa e repetir com 32, 64, 128 e 2 × 128 MiB. Verificar também a recusa do modo Dual quando a interface está indisponível. Validar a medição do relógio e a margem máxima de cada módulo.
- Conservar o estatuto experimental até haver medições reais. Um resultado com dois módulos indica o comportamento do conjunto à frequência comum. Para isolar uma causa, repetir com módulos de referência.

## Código e créditos

O conjunto combina código com licenças GPL-2.0-or-later e GPL-3.0-or-later, mantendo os avisos originais. A distribuição deste protótipo em conjunto segue a GPLv3. Ver `COPYING`, `COPYING.v2` e [JT.md](JT.md).

- Sorgelig e colaboradores do [MiSTer MemTest](https://github.com/MiSTer-devel/MemTest_MiSTer) forneceram a base da interface, a tabela de frequências e a referência para o ensaio de escrita, leitura e comparação.
- José Tejada Gómez criou o [JTSDRAM](https://github.com/jotego/jtsdram) e JTFRAME. O verificador original foi integrado com o controlador correspondente. As versões, as adaptações e os hashes estão documentados em [JT.md](JT.md) e em `tools/fetch_jt.py`.
- [MemTest256](https://github.com/alijani1/MemTest256) foi consultado como referência para testes alternados. O modo Dual deste projeto utiliza duas instâncias independentes do motor de memória.
