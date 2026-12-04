# ColecoVision — candidato de fonte LLAPI 1.2 com upstream atualizado

A fonte revista está publicada na branch `feature/llapi12-upstream-refresh`, no [draft PR #1](https://github.com/MiSTer-LLAPI/ColecoVision_MiSTer/pull/1). O candidato integra o upstream oficial observado em 4 de dezembro de 2026 e mantém os perfis de comandos existentes, com escolha manual independente para P1 e P2.

**Estado às 21:36 UTC de 4 de dezembro:** a nova receita está publicada em [`1525e351`](https://github.com/MiSTer-LLAPI/ColecoVision_MiSTer/commit/1525e35196f2dfbcb25159abe736af930f2d9dd1), árvore `216bb0b1f717c5c880b0a194b15cfb3c6e6ceb73`. No [run 47428811699](https://github.com/MiSTer-LLAPI/ColecoVision_MiSTer/actions/runs/47428811699), passaram os 25 testes dos helpers, as 13 suites funcionais e a verificação do upstream. A etapa agrupada de preparação/compilação/STA está em curso; falta observar a versão do compilador e os relatórios finais. Ainda não está confirmado um novo RBF ou aprovado timing/CDC físico/hardware. O PR continua draft, o `master` permanece intacto e esta revisão documental não acrescenta entradas ao Update All.

## Integração inicial e ancestralidade

| Referência | Identificador |
| --- | --- |
| [Commit publicado](https://github.com/MiSTer-LLAPI/ColecoVision_MiSTer/commit/4f95d7d00577f43ae6ff36de42c57f735cff897b) | `4f95d7d00577f43ae6ff36de42c57f735cff897b` |
| Árvore completa revista e publicada | `b2ec01a5942c4f75e72c3c8b35e5af0e7782f7c0` |
| Commit local usado na revisão | `cd352014545ebd51a855eface720d45e7bb0667d` |
| Primeiro pai: LLAPI 1.2 anterior | `01d9247c974dafd3d560962f8fb463d86b16430d` |
| Segundo pai: MiSTer-devel atual verificado | `af4d36f3440a2b77f75944ad931f8f58622d12a6` |

O commit remoto tem metadados diferentes do commit local. A árvore completa e a ordem dos dois pais são iguais. A leitura remota conferiu as 160 entradas de ficheiros por caminho, modo, tipo e objeto Git. Os quatro RBFs LLAPI históricos foram reutilizados pelos objetos já existentes; não foi enviado qualquer binário novo.

A revisão comparou as 131 entradas do upstream: 128 mantêm exatamente os mesmos objetos Git. As alterações às três restantes são a integração no topo `ColecoVision.sv`, a inclusão de ficheiros em `files.qip` e a documentação `README.md`. Na integração inicial, as fontes de emulação, savestates, framework, QSF e constraints nativas continuavam iguais ao upstream. A receita seguinte altera explicitamente a indicação de edição do QSF de Standard para Lite; não altera HDL, PLLs ou constraints nativas.

## Comportamento do candidato

P1 e P2 têm escolha manual entre USB, Coleco, Coleco SAC, Jaguar, SNES NTT, Atari 5200, Intellivision, Atari keypad, Atari 7800 e Generic raw. A identidade recebida valida a compatibilidade de um mapa com nome; nunca altera a escolha do utilizador. Generic raw é uma opção explícita e não constitui uma promessa de suporte específico a modelos adicionais.

O Controller Guide apresenta o último tipo identificado por porta, incluindo nome/ID dos oito mapas, Outro LLAPI, ausência de relatório ou USB selecionado. Durante o OSD, conserva o relatório anterior à pausa do protocolo; não representa deteção contínua. Um perfil incorreto pode mostrar a identidade recebida e manter a entrada USB.

O transporte e o adaptador LLAPI 1.2 canónicos foram preservados. O snapshot atómico tem 48 bits por porta e é descodificado no relógio do core. A integração mantém teclado/keypad nativo, troca de jogadores, oito slots de savestate e o bit USB 20. Ao usar esse modificador de savestates, o pacote USB completo do respetivo jogador, incluindo as direções, segue a rota nativa.

Os [perfis e limites](https://github.com/MiSTer-LLAPI/ColecoVision_MiSTer/blob/4f95d7d00577f43ae6ff36de42c57f735cff897b/llapi/CONTROLLER_PROFILES.md), a [proveniência](https://github.com/MiSTer-LLAPI/ColecoVision_MiSTer/blob/4f95d7d00577f43ae6ff36de42c57f735cff897b/llapi/UPSTREAM.json) e o [plano de ensaio físico](https://github.com/MiSTer-LLAPI/ColecoVision_MiSTer/blob/4f95d7d00577f43ae6ff36de42c57f735cff897b/llapi/HARDWARE-TEST.pt.md) estão fixados ao commit publicado.

## Evidência guardada

- [SOURCE-REVIEW.json](SOURCE-REVIEW.json): revisão local, equivalência das fontes, ancestralidade, hashes e reaplicação do patch local.
- [VALIDATION.json](validation/functional-final/VALIDATION.json): 13 suites, incluindo mapas manuais, Guide, teclado, rotas nativas/savestates, comunicação serial real, mailbox e inventário CDC.
- [BLOCKED-BUILD-VALIDATION.json](BLOCKED-BUILD-VALIDATION.json): dois testes que confirmam que os pontos de entrada herdados não executam Quartus/Docker nem produzem artefactos.
- [PUBLICATION-RECEIPT.json](PUBLICATION-RECEIPT.json): verificação da branch remota, árvore, dois pais, draft PR e `master` intacto.

Os três recibos anteriores à publicação mantêm os seus bytes originais. O campo `publication: not_performed` regista o estado no instante desses testes; o recibo de publicação separado regista a etapa posterior. O patch referido na revisão era um artefacto local de preparação; não integra este pacote de recibos. A fonte completa está no commit publicado.

## Receita atual e próxima verificação

A receita nova substitui o bloqueio da etapa inicial. O commit `1525e35196f2dfbcb25159abe736af930f2d9dd1` tem como pai a integração `4f95d7d0`; a sua árvore completa coincide com o commit local revisto `ecaec98ebdd063955317a5230c63525b8e071a0f`. A leitura remota confirmou 170 entradas por caminho, modo, tipo e objeto Git.

A imagem Quartus 17.0.2 é fixada por digest. O wrapper exige a versão real, o commit limpo, os hashes canónicos, o upstream atual e um recibo funcional completo com 13 grupos e 35 hashes atuais antes de usar Docker. O QSF muda apenas Standard para Lite; os 102 bounds CDC permanecem estritos. Conservam-se os logs originais e relatórios nativos/multicorner, mesmo perante falha. Os gates de build não aprovam hardware nem os caminhos CDC completos.

- [Revisão da receita](build-recipe/BUILD-RECIPE-REVIEW.json).
- [Revisão independente](build-recipe/INDEPENDENT_REVIEW.json).
- [Recibo de publicação e run único](build-recipe/PUBLICATION-RECEIPT.json).
- [Contrato da receita no commit publicado](https://github.com/MiSTer-LLAPI/ColecoVision_MiSTer/blob/1525e35196f2dfbcb25159abe736af930f2d9dd1/llapi/BUILD-RECIPE.md).

`BLOCKED-BUILD-VALIDATION.json` mantém a prova histórica de que os pontos de entrada antigos estavam bloqueados na integração inicial; não descreve a receita atual. A próxima decisão depende dos artefactos reais do run em curso.

Se um futuro build for revisto para distribuição experimental, o nome previsto é `ColecoVision_Upstream_LLAPI12_Experimental_20261204.rbf`, com destino `_SNAC+LLAPI Enhanced/_Experimental`. O prefixo `Upstream` distingue-o do RBF Coleco experimental anterior do mesmo dia. Nenhum desses ficheiros existentes foi substituído.

