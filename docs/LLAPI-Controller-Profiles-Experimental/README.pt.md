# Controladores LLAPI — cores experimentais 20261203

Este pacote contém ColecoVision, Atari 7800/2600, Intellivision, Atari 5200,
SNES e NES com os perfis de comandos alternativos. Os RBF aparecem em
`_SNAC+LLAPI Enhanced/_Experimental` depois de executar o Update All.

São versões experimentais: os testes físicos dos comandos e do hardware ainda
estão pendentes. Os resultados originais de timing e CDC estão na tabela e nos
recibos de cada core. Um resultado de simulação não confirma funcionamento no
adaptador físico. Os Jaguar Single/Dual são distribuídos no seu pacote próprio.

## Utilização

1. Liga o comando ao adaptador LLAPI e abre o RBF experimental do sistema.
2. O perfil físico é identificado automaticamente pelo ID recebido do adaptador.
   Não existe seletor manual de perfil neste pacote.
3. Usa as opções de periférico do core quando o jogo exigir um periférico
   específico. Estas opções escolhem o dispositivo emulado pelo jogo.

O **Controller Guide ainda não está incluído** nestes seis builds. A deteção dos
perfis funciona sem essa página informativa. Um comando USB do mesmo jogador
pode complementar as funções em falta; a combinação é aplicada antes de Swap.

| Comando físico | ID recebido |
|---|---:|
| ColecoVision | 1 |
| Atari 7800 | 4 |
| Atari 5200 | 6 |
| Jaguar | 11 |
| Intellivision | 14 |
| Coleco Super Action Controller (SAC) | 34 |
| Atari keypad | 43 |
| SNES NTT | 47 |

O Atari 7800 não tem teclado numérico. O Atari keypad é apenas um teclado: não
fornece direções nem os botões de um gamepad. Cada core aproveita as funções que
o seu sistema emulado pode utilizar.

## Opções e limites por sistema

| Core | Utilização e limites |
|---|---|
| ColecoVision | Teclado e botões dos perfis alternativos; o spinner do SAC não está implementado. |
| Atari 7800/2600 | O teclado Atari em jogos 2600 depende do periférico selecionado para a porta e do suporte do próprio jogo. A deteção física não muda essa opção. |
| Intellivision | Teclado, botões e entradas de movimento. A calibração física do disco/eixos continua pendente. |
| Atari 5200 | Teclado, botões e entradas de movimento. A calibração dos comandos analógicos físicos continua pendente. |
| SNES | `LLAPI Peripheral: SNES pad / NTT keypad` escolhe o periférico SNES emulado, com `SNES pad` por defeito. `NTT keypad` exige software compatível; mouse e multitap mantêm prioridade. |
| NES | Aproveita A/B/Select/Start/direções; ignora os números e extras NTT. Um Atari keypad isolado não fornece direções nem se transforma num periférico numérico NES. |

No modo SNES NTT, os seis outros perfis físicos com teclado podem fornecer as
12 teclas comuns. Só o perfil SNES NTT fornece também `.`, `C` e
`End communication`; estes três extras não têm função nativa nos outros destinos
deste pacote. Atari 7800 e comandos SNES comuns, Saturn ou genéricos mantêm o pad
normal. A opção de periférico não seleciona o perfil físico ligado.

O spinner SAC não está implementado nestes seis cores. A calibração analógica
continua sem validação física. O transporte **LLAPI 1.2** existe
nos Jaguar, Intellivision e Atari 5200; ColecoVision, Atari 7800, SNES e NES
mantêm o transporte **legacy**, com os relatórios/perfis alargados. A pasta
comum `Enhanced/_Experimental` não altera esta distinção.

## Builds e evidência

| Core | Transporte | Timing de cinco categorias | CDC físico | Fonte | Build |
|---|---|---|---|---|---|
| ColecoVision | legacy | passou | incompleto | [5a4bbe57](https://github.com/MiSTer-LLAPI/ColecoVision_MiSTer/commit/5a4bbe57649de22e2c7466b55b72bf3dbecdfc40) | [47189075959](https://github.com/MiSTer-LLAPI/ColecoVision_MiSTer/actions/runs/47189075959) |
| Atari 7800 / 2600 | legacy | passou | incompleto | [9a233ba0](https://github.com/MiSTer-LLAPI/Atari7800_MiSTer/commit/9a233ba0ab9508c7d8611882ab7228f533bd9492) | [47194013246](https://github.com/MiSTer-LLAPI/Atari7800_MiSTer/actions/runs/47194013246) |
| SNES | legacy | não passou | incompleto | [b6c987d8](https://github.com/MiSTer-LLAPI/SNES_MiSTer/commit/b6c987d8ddee81c3188d8ec08baf7f9cd0b07f9f) | [47191531939](https://github.com/MiSTer-LLAPI/SNES_MiSTer/actions/runs/47191531939) |
| NES | legacy | passou | incompleto | [6a535b98](https://github.com/MiSTer-LLAPI/NES_MiSTer/commit/6a535b98f34990088b25867ca01c55ba1e2d1a11) | [47195041730](https://github.com/MiSTer-LLAPI/NES_MiSTer/actions/runs/47195041730) |
| Intellivision | 1.2 | passou | incompleto | [6c973094](https://github.com/MiSTer-LLAPI/Intv_MiSTer/commit/6c973094f73e5472239ed70ef658b050a56aab91) | [47193160122](https://github.com/MiSTer-LLAPI/Intv_MiSTer/actions/runs/47193160122) |
| Atari 5200 | 1.2 | passou | incompleto | [bb3181f4](https://github.com/MiSTer-LLAPI/Atari800_MiSTer/commit/bb3181f40ffea3da94f3931116894a9cdd24c772) | [47193176080](https://github.com/MiSTer-LLAPI/Atari800_MiSTer/actions/runs/47193176080) |

Cada subpasta `cores/<core>` conserva o ZIP original do GitHub Actions, o ZIP de
testes funcionais, os recibos da API, a verificação externa, as fontes e o seu
inventário SHA256. `BUILD.json`, `TIMING.json` e, quando existente, `CDC.json`
também ficam disponíveis diretamente. Os ZIPs originais incluem todos os logs,
relatórios e settings produzidos pelo build.

Os recibos originais não são reescritos: campos como `publication: not_performed`
descrevem o momento em que o CI os gerou. O `MANIFEST.json` deste pacote liga os
ficheiros distribuídos à fonte e ao run exatos. `stable_accepted` continua falso.
Os clocks/corners efetivamente verificados e as limitações dos modos em runtime
permanecem documentados nos recibos de cada core.

As fontes incluídas correspondem ao commit indicado. Apenas os ficheiros
de `releases/` declarados no manifesto foram omitidos dos snapshots
leves; os hashes desses ficheiros continuam no inventário completo. Esses RBF
históricos não são usados como resultado das novas compilações.
