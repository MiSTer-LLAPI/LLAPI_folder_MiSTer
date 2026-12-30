# Controladores LLAPI 1.2 — atualização experimental 20261204

Este pacote atualiza **ColecoVision, Atari 7800/2600, SNES e NES** para o driver
**LLAPI Enhanced 1.2**, mantendo os perfis de comandos alternativos.
As versões anteriores continuam disponíveis na mesma pasta do Update All:

`_SNAC+LLAPI Enhanced/_Experimental`

## Distinguir as duas versões

| Core | Versão anterior preservada | Nova versão com driver 1.2 |
|---|---|---|
| ColecoVision | `ColecoVision_LLAPI_Experimental_20261203.rbf` | `ColecoVision_LLAPI12_Experimental_20261204.rbf` |
| Atari 7800/2600 | `Atari7800_LLAPI_Experimental_20261203.rbf` | `Atari7800_LLAPI12_Experimental_20261204.rbf` |
| SNES | `SNES_LLAPI_Experimental_20261203.rbf` | `SNES_LLAPI12_Experimental_20261204.rbf` |
| NES | `NES_LLAPI_Experimental_20261203.rbf` | `NES_LLAPI12_Experimental_20261204.rbf` |

Executa o Update All com a fonte LLAPI ativa e escolhe o ficheiro com **LLAPI12**
para testar a atualização. Os ficheiros anteriores conservam os seus nomes e
conteúdos, permitindo comparar as duas implementações.

## O que muda

Os quatro cores passam a usar o mesmo motor de comunicação Enhanced 1.2
identificado nas fontes de Jaguar, Intellivision e Atari 5200. O ficheiro canónico
`llapi/rtl/llapi_protocol.sv` tem SHA256
`e25b23648bab350b452ddf95bc0c02bc0d53407a7751d3ca95de125f6c5de88a`.
O pacote confere esse hash, o driver usado nas simulações e os dois motores
presentes na hierarquia sintetizada de cada compilação.

O driver exige amostras consecutivas para reconhecer o início das respostas,
faz novas consultas imediatamente após relatórios válidos e inclui recuperação
por timeout. Um relatório parcial conserva o último estado completo até à
conclusão da receção ou à deteção de falha. Os IDs inválidos `0`, `F1`, `FE` e
`FF` libertam a contribuição LLAPI, permitindo o retorno à entrada USB.

Os perfis físicos continuam a ser identificados automaticamente: Coleco,
Atari 7800, Atari 5200, Jaguar, Intellivision, Coleco SAC, Atari keypad e SNES NTT.
Os teclados, os botões e os eixos são aproveitados conforme as capacidades do
sistema emulado. Um comando USB do mesmo jogador pode complementar funções
em falta, antes de Swap. As regras de HAT neutro são preservadas.

No SNES, `LLAPI Peripheral: SNES pad / NTT keypad` escolhe o periférico emulado;
o modo NTT exige software compatível e mantém a prioridade de mouse e multitap.
No NES, o teclado numérico NTT continua sem destino nativo; a leitura rápida do
Zapper é verificada nas simulações do novo transporte. O Atari keypad, por si
só, não fornece direções nem botões de gamepad. Nos jogos Atari 2600, o teclado
depende do periférico selecionado e do suporte do jogo.

## Estado experimental e evidência

| Core | Transporte | Timing de cinco categorias | CDC físico | Fonte | Build |
|---|---|---|---|---|---|
| ColecoVision | 1.2 | passou | incompleto | [01d9247c](https://github.com/MiSTer-LLAPI/ColecoVision_MiSTer/commit/01d9247c974dafd3d560962f8fb463d86b16430d) | [47301317918](https://github.com/MiSTer-LLAPI/ColecoVision_MiSTer/actions/runs/47301317918) |
| Atari 7800 / 2600 | 1.2 | passou | incompleto | [4d78ed9e](https://github.com/MiSTer-LLAPI/Atari7800_MiSTer/commit/4d78ed9e2694b654391ef22dcf025c03ebeb7562) | [47301441889](https://github.com/MiSTer-LLAPI/Atari7800_MiSTer/actions/runs/47301441889) |
| SNES | 1.2 | não passou | incompleto | [5ab70f6d](https://github.com/MiSTer-LLAPI/SNES_MiSTer/commit/5ab70f6d6a86ef5614d9fa6147847639dc31c4d0) | [47301782918](https://github.com/MiSTer-LLAPI/SNES_MiSTer/actions/runs/47301782918) |
| NES | 1.2 | passou | incompleto | [75f68000](https://github.com/MiSTer-LLAPI/NES_MiSTer/commit/75f6800023152d1d52ab9ae38adfca64ff403f2d) | [47301808488](https://github.com/MiSTer-LLAPI/NES_MiSTer/actions/runs/47301808488) |

As quatro compilações terminaram sem erros de compilação ou de carregamento
das constraints SDC. ColecoVision, Atari 7800/2600 e NES passaram as cinco
categorias de timing reportadas. No SNES, o pior *hold slack* é **−0,125 ns**
(setup: +0,034 ns); por isso, o job de CI falhou no critério de timing,
apesar de ter produzido um RBF válido. Esse resultado permanece registado
como falha, e esta variante é disponibilizada apenas para teste experimental.

Os testes com adaptadores e comandos físicos e a validação física completa de
CDC continuam pendentes. Os resultados de timing, os modos de relógio cobertos
e as limitações são conservados nos relatórios originais de cada build.
`stable_accepted` permanece falso. O driver 1.2, por si só, não certifica
funcionamento em hardware nem ativa rumble nestes cores.

O **Controller Guide ainda não está incluído**. O **spinner/rotary do Coleco SAC
não está implementado** nesta integração. A calibração analógica física
continua pendente.

`MANIFEST.json` liga cada RBF ao commit, à compilação e aos hashes exatos,
incluindo os quatro RBFs anteriores preservados. Cada subpasta `cores/<core>`
inclui os ZIPs originais de compilação e testes, recibos, fontes e inventário.
Os campos `publication: not_performed` nos recibos originais descrevem o momento
da compilação; não são reescritos depois de publicar.

A publicação anterior está documentada em
[`LLAPI-Controller-Profiles-Experimental`](../LLAPI-Controller-Profiles-Experimental/README.pt.md).
Os Jaguar Single/Dual, Intellivision e Atari 5200 já publicados conservam os
seus RBFs. Esta atualização acrescenta quatro variantes com o nome LLAPI12.
