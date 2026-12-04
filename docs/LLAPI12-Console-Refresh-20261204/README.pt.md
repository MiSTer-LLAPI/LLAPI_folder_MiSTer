# Migração das consolas LLAPI — plano central

**Auditoria: 4 de dezembro de 2026. Âmbito: 17 projetos, 20 variantes regulares.** O objetivo é integrar o upstream atual de cada core e o transporte LLAPI 1.2, preservando perfis, periféricos e variantes existentes. [inventory.json](inventory.json) contém SHAs completos, ramos, URLs, cabos, proveniência e estado de validação.

## Estado atual

**SMS é o piloto em desenvolvimento, com fontes em publicação.** O driver RTL e os helpers já foram publicados no ramo `feature/llapi12-upstream-refresh`; a integração, os testes e o workflow estão a ser enviados e revistos. Existe o [draft PR #3](https://github.com/MiSTer-LLAPI/SMS_MiSTer/pull/3).

**Nove suites de base passaram** no snapshot das 19:41 UTC/Lisboa de 4 de dezembro. A revisão da integração continua em curso, incluindo verificações adicionais do encaminhamento USB/periféricos. Esse resultado de base não constitui aprovação final da revisão que está a ser publicada.

**Ainda não houve compilação Quartus, aprovação de timing/CDC físico, teste em hardware, geração ou publicação de um novo RBF deste piloto. O Update All não foi atualizado por esta ronda.** Os RBFs experimentais já existentes pertencem ao trabalho anterior.

## Versão do driver e atualização do core são verificações separadas

**LLAPI 1.2 não significa que o core contém os últimos commits MiSTer-devel.** Por exemplo, os perfis 1.2 NES/SNES publicados mantêm 25/60 commits exclusivos do upstream auditado. No sentido inverso, NeoGeo Enhanced já contém o upstream atual, embora algumas etiquetas da documentação sejam antigas. Verificar código, ancestralidade e diferenças efetivas; o nome ou a data de um RBF não provam a sua origem.

Antes de integrar, **antes de cada build e antes de publicar**, consultar novamente os últimos commits dos ramos upstream pertinentes. Fixar no manifest o SHA realmente usado, variante, fonte LLAPI, hash do driver, ferramentas, resultados e hash do RBF. Se chegarem novos commits durante o trabalho, avaliá-los e atualizar a base. Para GBA Accuracy e N64 Turbo, rever também as alterações do master/main sem perder as características das variantes.

## Inventário e bases a reaproveitar

As 20 variantes são os RBFs de consola diretamente em `_LLAPI`: 17 projetos mais **GBA Accuracy, N64 80MHz e Saturn Dual SDRAM**. PSX Dual/Single Diagnostic experimentais são referências adicionais e não entram novamente nessa contagem. Os SHAs abaixo foram verificados na auditoria; exigem nova consulta antes do build. A coluna final conta commits exclusivos do upstream face à base indicada, não bugs nem funcionalidades.

| Projeto | Variantes regulares | Upstream auditado | Base de integração | Commits a rever |
| --- | --- | --- | --- | --- |
| SMS | normal | [bb77fbd8](https://github.com/MiSTer-devel/SMS_MiSTer/tree/bb77fbd8deca57e384d276e0ddb0454ee0242d32) | piloto local; integração dos 76 commits | 0 na base local auditada |
| MegaCD | normal | [a3a3da81](https://github.com/MiSTer-devel/MegaCD_MiSTer/tree/a3a3da81d04b22533def34f26eb9d748be9d2d0c) | legado `9ab86b18` | 5 |
| TurboGrafx16 | normal | [827d45f4](https://github.com/MiSTer-devel/TurboGrafx16_MiSTer/tree/827d45f45799b8ab3a536510847f2108a92e81bd) | legado `28c46a25` | 5 |
| ColecoVision | normal | [af4d36f3](https://github.com/MiSTer-devel/ColecoVision_MiSTer/tree/af4d36f3440a2b77f75944ad931f8f58622d12a6) | perfis 1.2 `01d9247c` | 4 |
| Gameboy | normal | [f6796f3a](https://github.com/MiSTer-devel/Gameboy_MiSTer/tree/f6796f3a021db61f804c3151678941ce4d74a3b9) | legado `3cc0566c` | 11 |
| GBA | normal, Accuracy | [93790a02](https://github.com/MiSTer-devel/GBA_MiSTer/tree/93790a023395bbd90e5eaf4dfb2cb5910afd55f5) | legado normal/Accuracy | 6 / 0 no accuracy; rever 16 do master |
| MegaDrive | normal | [1b3f21f4](https://github.com/MiSTer-devel/MegaDrive_MiSTer/tree/1b3f21f4dc958a3e133c40e1828ba531b87a56f9) | legado `9d00b8c6` | 14 |
| S32X | normal | [28ab9a4b](https://github.com/MiSTer-devel/S32X_MiSTer/tree/28ab9a4b5e6807d339f5996fe9acc069a0879989) | legado `d6fe3b43` | 20 |
| SGB | normal | [128954b1](https://github.com/MiSTer-devel/SGB_MiSTer/tree/128954b1756d47c592e162abf3d9e24c500ed374) | legado `d910bf9c` | 14 |
| NES | normal | [cf7fe6c3](https://github.com/MiSTer-devel/NES_MiSTer/tree/cf7fe6c394b9568896b903c62b38aa4ee58491f2) | perfis 1.2 `75f68000` | 25 |
| SNES / SNES NTT | normal | [3ac236af](https://github.com/MiSTer-devel/SNES_MiSTer/tree/3ac236af3013a4c96bdaf11b5a917a117f25dff6) | perfis 1.2 `5ab70f6d` | 60 |
| AtariLynx | normal | [3708e457](https://github.com/MiSTer-devel/AtariLynx_MiSTer/tree/3708e457e413aa7a33f8bec8fcd79eba45ce4702) | legado `3cff3fe9` | 6 |
| Atari7800 | normal | [7bd1fde6](https://github.com/MiSTer-devel/Atari7800_MiSTer/tree/7bd1fde6a0c17afcbff4c6a22536432bd16d7a29) | perfis 1.2 `4d78ed9e` | 84 |
| N64 | normal, 80MHz | [57253817](https://github.com/MiSTer-devel/N64_MiSTer/tree/5725381706e0710c1eb6d38b46f6675fc05a12ce) | 1.2+rumble normal/80MHz | 15 / 0 no turbo; rever 26 do main |
| Saturn | Single SDRAM, Dual SDRAM | [964714a0](https://github.com/MiSTer-devel/Saturn_MiSTer/tree/964714a0655ca10321c735da2dfb7d828d9966e0) | outubro 2026 `6c8abf6b` | 5 |
| PSX | normal | [4708b476](https://github.com/MiSTer-devel/PSX_MiSTer/tree/4708b476acc9d4e3049b52285fb48c8e79299bcc) | rumble legado `c16632f9` | 11 |
| NeoGeo | normal | [ffaab14c](https://github.com/MiSTer-devel/NeoGeo_MiSTer/tree/ffaab14cd6cc8683bcf88b710cb7d52934f0ec68) | Enhanced + SNAC + Turbo `bdd19ada` | 0 |

Reutilizar em especial:

- **PSX:** [rumble c16632f9](https://github.com/MiSTer-LLAPI/PSX_MiSTer/tree/c16632f952811a60b66c6cbf1b54a23bd14bd112), já com upstream integrado até `cd17b5a0`; faltam 11 commits auditados. O transporte continua legado+rumble. A variante Dual tem timing documentado aprovado por margem curta; Single Diagnostic tem falhas explícitas. Ambos mantêm ensaio físico pendente. [Estados publicados](https://github.com/MiSTer-LLAPI/LLAPI_folder_MiSTer/blob/main/docs/PSX-LLAPI-Experimental/AVAILABLE-BUILDS.md).
- **Saturn:** [update-official-20261024, 6c8abf6b](https://github.com/MiSTer-LLAPI/Saturn_MiSTer/tree/6c8abf6be366075eb8a999f3dcf38c1a90c5c53e), com 5 commits restantes. Preservar Single/Dual, gatilhos e protocolo 3D; o trabalho existente requer 128 MB de SDRAM primária e tem limitações de periféricos por espaço FPGA.
- **NeoGeo:** [Enhanced bdd19ada](https://github.com/MiSTer-LLAPI/NeoGeo_MiSTer/tree/bdd19adae4355ed38e49578ba0b17581adda6e33), com 0 commits upstream restantes no snapshot. Reaproveitar LLAPI/SNAC/autofire/Turbo; rever documentação e ligação fonte-binário. O transporte tem diferenças intencionais de wrapper/REPOLL/diagnóstico face ao módulo canónico.
- **NES, SNES NTT, Atari7800, Coleco e N64:** manter perfis/CDC 1.2 e rumble N64 já implementados. Atualizar upstream não justifica regressar ao driver original. O adapter apenas de leitura não conserva rumble sem uma rota de comandos de saída.

## Cabos e material de ensaio

**Produto listado não equivale a posse ou stock físico confirmado.** A confirmação explícita do utilizador aplica-se ao **cabo Vectrex**. Os restantes produtos abaixo foram encontrados e lidos no catálogo; a disponibilidade para os ensaios permanece a confirmar.

| Família | Cores ou uso | Cabo UltimateMiSTer verificado |
| --- | --- | --- |
| SEGA/Atari/Coleco DB9 | SMS, MegaDrive, MegaCD, 32X, Atari7800, Coleco/SAC | [DB9 14506](https://ultimatemister.com/product/hdmi-sega-atari-amiga-db9/) |
| NES | NES | [NES 16012](https://ultimatemister.com/product/hdmi-nintendo-nes/) |
| SNES/SFC | SNES, SGB; alternativo para GB/GBA/Lynx | [SNES 14063](https://ultimatemister.com/product/hdmi-nintendo-snes-sfc/) |
| PCE / TG16 | TurboGrafx16; escolher o conector do comando | [mini-DIN 14086](https://ultimatemister.com/product/hdmi-nec-pcengine/) / [DIN 14507](https://ultimatemister.com/product/hdmi-nec-turbografx-16/) |
| PlayStation | PSX e comandos alternativos | [PSX 14084](https://ultimatemister.com/product/hdmi-playstation-cable/) |
| N64 | N64 normal/80MHz | [N64 18450](https://ultimatemister.com/product/hdmi-nintendo-n64/) |
| Saturn | Saturn Single/Dual | [Saturn 14079](https://ultimatemister.com/product/hdmi-sega-saturn/) |
| NeoGeo DB15 | NeoGeo | [DB15 14069](https://ultimatemister.com/product/hdmi-neogeo-db15-cable/) |
| Vectrex específico | Nova integração prioritária | [Vectrex 21226](https://ultimatemister.com/product/hdmi-vectrex-gce/) — **disponível por confirmação do utilizador** |

**SNAC e LLAPI são caminhos distintos.** SNAC liga sinais do comando diretamente ao core; LLAPI recebe relatórios de um adaptador. O formato HDMI/DB9/DB15 do conector não garante cablagem ou suporte. Para GPA, usar comando→cabo correspondente→GPA→[Level Shifter LLAPI](https://ultimatemister.com/product/gamerpro-level-shifter/)→USER I/O. BlisSTer tem a sua ligação LLAPI. O [Triple Daemon](https://ultimatemister.com/product/ultimate-triple-core-sega-nes-snes/) usa USB/HPS. Segundo o [manual GPA](https://bliss-box.com/pages/manual_gpa), 4-Play Advanced só disponibiliza LLAPI no modo de um jogador.

## Prioridade das novas consolas

**Vectrex é a primeira nova integração**, porque o cabo está confirmado e o comando é documentado. [VEC=5 na API](https://docs.google.com/document/d/12XpxrmKYx_jgfEPyw-O2zex1kTQZZ-NSBdLO2RQPRzM/edit); [botões físicos 1–4→HID1–4](https://cdn.shopify.com/s/files/1/0674/4742/3196/files/vec_480x480.png?v=1712172889). O [relatório LLAPI](https://bliss-box.com/pages/integration) transporta X/Y nos bytes 4/5. Usar analógico contínuo e verificar centro, escala/polaridade e dois jogadores; preservar P2 VecVoice. O upstream atual exige SDRAM ≥ 32 MB.

| Candidato | Condição para avançar |
| --- | --- |
| **Channel F** | [Firmware suporta o joystick](https://docs.google.com/spreadsheets/d/1oMFpFBTok4IsV2DBt48HlUafx2qMWoTxGjpKMFjfSDM/edit), mas confirmar cabo/modelo, ID e mapa completo antes de anunciar suporte nativo. Comando alternativo continua possível. |
| **Odyssey2/Videopac** | Comandos alternativos e keypads partilhados; conservar teclado completo. Cabo nativo não confirmado. |
| **Pokémon Mini** | Controlos integrados: usar comando alternativo e mapear C/shock/Power. Rumble é uma integração separada. |
| **WonderSwan** | Comando alternativo com os dois grupos direcionais; preservar rotação e arbitrar USER I/O com a ligação série. |
| **SuperVision** | Comando alternativo; arbitrar USER I/O com os sinais link. |

Estes seis candidatos constam da [lista oficial de consolas](https://mister-devel.github.io/MkDocs_MiSTer/cores/console/) e não têm entrada no catálogo LLAPI consultado nem repositório público homónimo na organização. Isto não prova ausência de todos os forks de terceiros. Cabos link dos portáteis não são cabos de comandos.

## Sequência e critérios

1. **Concluir SMS**: terminar a publicação e revisão de integração/testes/workflow, validar o commit publicado por CI, depois build, timing/CDC físico e ensaio com cabo DB9/BlisSTer ou GPA. Preservar USB e os modos SNAC/Gear2Gear.
2. **Migrações menores**: MegaCD, TurboGrafx16, Coleco e Gameboy/GBA, conforme material de ensaio disponível. Coleco reutiliza 1.2; GBA Accuracy mantém validação própria.
3. **Integrações intermédias**: MegaDrive, 32X, SGB e NES; rever clocks e periféricos.
4. **Validação dedicada**: SNES NTT, Lynx/ComLynx, Atari7800, N64 rumble/80MHz, Saturn Single/Dual e PSX rumble. Rever NeoGeo Enhanced em paralelo sem refazer o port.
5. **Novos cores**: Vectrex primeiro; Channel F condicionado ao cabo; restantes com comandos alternativos explicitamente identificados.

Em cada core, preservar snapshots coerentes, libertação de botões em reset/OSD/desconexão e um único proprietário de USER I/O. Guide informa o que está ligado; deteção não altera automaticamente a escolha de perfil emulado do utilizador. Os novos RBFs seguem para experimental identificados como LLAPI 1.2, com manifest e estado real de validação; a existência de um RBF não transforma uma falha de timing numa aprovação. Manter a designação **SNES NTT** para a variante correspondente.
