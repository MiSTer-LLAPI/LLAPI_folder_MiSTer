# ColecoVision — candidato de fonte LLAPI 1.2 com upstream atualizado

A fonte revista está publicada na branch `feature/llapi12-upstream-refresh`, no [draft PR #1](https://github.com/MiSTer-LLAPI/ColecoVision_MiSTer/pull/1). O candidato integra o upstream oficial observado em 4 de dezembro de 2026 e mantém os perfis de comandos existentes, com escolha manual independente para P1 e P2.

**Estado:** 13 suites funcionais e 2 testes do bloqueio de compilação passaram. Ainda não houve compilação Quartus deste candidato, criação de RBF, aceitação de timing/CDC físico nem ensaio em hardware. O draft PR não altera o `master` e este pacote de documentação não acrescenta uma entrada ao Update All.

## Fonte e ancestralidade

| Referência | Identificador |
| --- | --- |
| [Commit publicado](https://github.com/MiSTer-LLAPI/ColecoVision_MiSTer/commit/4f95d7d00577f43ae6ff36de42c57f735cff897b) | `4f95d7d00577f43ae6ff36de42c57f735cff897b` |
| Árvore completa revista e publicada | `b2ec01a5942c4f75e72c3c8b35e5af0e7782f7c0` |
| Commit local usado na revisão | `cd352014545ebd51a855eface720d45e7bb0667d` |
| Primeiro pai: LLAPI 1.2 anterior | `01d9247c974dafd3d560962f8fb463d86b16430d` |
| Segundo pai: MiSTer-devel atual verificado | `af4d36f3440a2b77f75944ad931f8f58622d12a6` |

O commit remoto tem metadados diferentes do commit local. A árvore completa e a ordem dos dois pais são iguais. A leitura remota conferiu as 160 entradas de ficheiros por caminho, modo, tipo e objeto Git. Os quatro RBFs LLAPI históricos foram reutilizados pelos objetos já existentes; não foi enviado qualquer binário novo.

A revisão comparou as 131 entradas do upstream: 128 mantêm exatamente os mesmos objetos Git. As alterações às três restantes são a integração no topo `ColecoVision.sv`, a inclusão de ficheiros em `files.qip` e a documentação `README.md`. As fontes de emulação, savestates, framework, QSF e constraints nativas continuam iguais ao upstream.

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

## Próxima etapa

A receita antiga de compilação está explicitamente bloqueada. O QSF declara Quartus 17.0.2 Standard Edition, como no upstream. A próxima receita deve fixar e verificar o compilador efetivo, preservar as fontes/constraints nativas e avaliar os 102 bounds CDC desta integração de 48 bits, incluindo STA multicorner e retenção dos relatórios completos. Uma alteração de edição declarada terá de ser revista como alteração de fonte.

Se um futuro build for revisto para distribuição experimental, o nome previsto é `ColecoVision_Upstream_LLAPI12_Experimental_20261204.rbf`, com destino `_SNAC+LLAPI Enhanced/_Experimental`. O prefixo `Upstream` distingue-o do RBF Coleco experimental anterior do mesmo dia. Nenhum desses ficheiros existentes foi substituído.

