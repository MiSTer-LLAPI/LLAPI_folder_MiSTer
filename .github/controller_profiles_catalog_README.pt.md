# Perfis de comandos LLAPI — catálogo atual e SNES NTT

Atualização de apresentação de **4 de dezembro de 2026**.

As duas variantes SNES com suporte ao periférico NTT passam a chamar-se
**SNES NTT** no conjunto experimental do Update All:

| Variante | Nome atual na pasta `_SNAC+LLAPI Enhanced/_Experimental` |
|---|---|
| SNES NTT — transporte anterior | `SNES NTT_LLAPI_Experimental_20261203.rbf` |
| SNES NTT — driver LLAPI 1.2 | `SNES NTT_LLAPI12_Experimental_20261204.rbf` |

Os dois RBFs mantêm os mesmos bytes, versões e resultados das compilações já
publicadas. `CATALOG-NAMES.json` liga os nomes atuais aos nomes originais,
hashes, commits e builds. Os pacotes e manifestos arquivados conservam os nomes
que tinham quando foram produzidos.

## Cobertura da lista de comandos

Os oito perfis físicos são partilhados pelos cores publicados: **ColecoVision
(ID 1), Atari 7800 (4), Atari 5200 (6), Jaguar (11), Intellivision (14), Coleco
Super Action Controller/SAC (34), Atari keypad (43) e SNES NTT (47)**.
Cada destino usa as funções disponíveis no comando que o sistema emulado pode
receber. A identificação física é automática; um comando USB do mesmo jogador
pode complementar funções em falta, antes de Swap.

| Core publicado | Utilização dos perfis partilhados |
|---|---|
| Jaguar Single / Dual SDRAM | Teclado, direções e botões; Atari 7800 fornece direções e dois botões, com as restantes funções disponíveis por USB. |
| ColecoVision | Teclado e botões; inclui o perfil Coleco SAC, cujo spinner continua pendente. |
| Atari 7800 / 2600 | Gamepad e, no modo 2600, teclado quando o jogo e o periférico selecionado o permitem. |
| Intellivision | Teclado, botões e movimento; calibração física do disco/eixos pendente. |
| Atari 5200 | Teclado, botões e movimento; calibração física dos eixos pendente. |
| SNES NTT | Pad SNES e emulação do periférico NTT, incluindo teclado com software compatível. |
| NES | Direções, A, B, Select e Start; não tem destino nativo para as teclas numéricas NTT. |

**Não falta um core correspondente à lista original.** Coleco SAC é um tipo de
comando do ColecoVision; Atari keypad é um periférico, suportado também pelo modo
2600 do core Atari 7800. Os perfis físicos não exigem um core separado para cada
comando. As funções completas do spinner SAC continuam por implementar.

A cobertura foi conferida nas fontes publicadas: [Jaguar](https://github.com/MiSTer-LLAPI/Jaguar_MiSTer/blob/243a28de9dd2d75f96528f3336bac78291ad2e0d/llapi/CONTROLLER_PROFILES.md), [ColecoVision](https://github.com/MiSTer-LLAPI/ColecoVision_MiSTer/blob/01d9247c974dafd3d560962f8fb463d86b16430d/llapi/CONTROLLER_PROFILES.md), [Atari 7800/2600](https://github.com/MiSTer-LLAPI/Atari7800_MiSTer/blob/4d78ed9e2694b654391ef22dcf025c03ebeb7562/llapi/CONTROLLER_PROFILES.md), [Intellivision](https://github.com/MiSTer-LLAPI/Intv_MiSTer/blob/6c973094f73e5472239ed70ef658b050a56aab91/llapi/README.md), [Atari 5200](https://github.com/MiSTer-LLAPI/Atari800_MiSTer/blob/bb3181f40ffea3da94f3931116894a9cdd24c772/llapi/README.md), [SNES](https://github.com/MiSTer-LLAPI/SNES_MiSTer/blob/5ab70f6d6a86ef5614d9fa6147847639dc31c4d0/llapi/CONTROLLER_PROFILES.md) e [NES](https://github.com/MiSTer-LLAPI/NES_MiSTer/blob/75f6800023152d1d52ab9ae38adfca64ff403f2d/rtl/nes_llapi_profile.sv).

## SNES NTT: utilização

No menu do core, escolhe **`LLAPI Peripheral: NTT keypad`** quando o software
exigir o periférico NTT. O nome novo do ficheiro identifica a variante com esse
suporte; a escolha do periférico emulado continua no menu. O modo normal
`SNES pad`, os jogos e a configuração SNES continuam disponíveis.

Os perfis Jaguar, Coleco, Coleco SAC, Intellivision, Atari 5200 e Atari keypad
podem fornecer as 12 teclas comuns no modo NTT. Só um comando SNES NTT fornece
também `.`, `C` e `End communication`. A prioridade de mouse e multitap mantém-se.

## Porque o NES permanece no catálogo

O NES **utiliza o comando físico SNES NTT, ID 47**, através de A, B, Select,
Start e direções. Os testes publicados verificam essa ligação e o funcionamento
pelos pinos reais do transporte LLAPI. O teclado numérico e os restantes botões
NTT não têm função nativa neste destino.

Por isso, as duas variantes NES experimentais permanecem disponíveis. A
condição de retirar o core se não utilizasse este comando não se verifica.

## Estado experimental e documentação original

A alteração de nomes não altera os resultados de timing. O SNES NTT com LLAPI
1.2 continua com *hold slack* de **−0,125 ns** e setup **+0,034 ns**; o job falhou
no critério de timing apesar de a compilação ter concluído e produzido o RBF.
Os testes físicos dos comandos e a validação física completa de CDC continuam
pendentes. O Controller Guide não foi acrescentado nesta atualização.

- [Pacote anterior: perfis, fontes, builds e limites](../LLAPI-Controller-Profiles-Experimental/README.pt.md)
- [Atualização LLAPI 1.2: fontes, builds e resultados](../LLAPI12-Controller-Profiles-Experimental/README.pt.md)
- [Jaguar: documentação e variantes publicadas](../Jaguar-LLAPI-Experimental/README.md)

O novo catálogo contém os nomes SNES NTT e deixa de anunciar os dois nomes
SNES anteriores. A remoção de ficheiros antigos já instalados depende das opções
de remoção do Downloader; cópias manuais podem continuar no cartão.
