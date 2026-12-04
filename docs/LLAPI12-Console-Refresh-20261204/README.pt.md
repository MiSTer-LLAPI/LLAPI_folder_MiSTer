# Migração das consolas LLAPI — plano central

**Auditoria: 4 de dezembro de 2026. Âmbito: 17 projetos, 20 variantes regulares.** O objetivo é integrar o upstream atual de cada core e o transporte LLAPI 1.2, preservando perfis, periféricos e variantes existentes. [inventory.json](inventory.json) contém SHAs completos, ramos, URLs, cabos, proveniência e estado de validação.

Os documentos de candidatos e os recibos de fases anteriores são registos históricos; as indicações de trabalho «em curso» nesses documentos referem-se à respetiva fase, e o estado atual está neste plano e nos recibos em `publication/` ligados abaixo.

## Estado verificado — builds concluídos em 4 de dezembro de 2026

**SMS já está disponível no Update All em `_SNAC+LLAPI Enhanced/_Experimental`, com upstream atual e LLAPI 1.2.** O head [b61fec67](https://github.com/MiSTer-LLAPI/SMS_MiSTer/commit/b61fec67b3fb359f96d1980230220e3f63658da4) tem a árvore `56aab2fbc6fc801b36803d9d7f2cbd9ddc148331`, idêntica à fonte revista. O histórico LLAPI original foi preservado pelo [merge 0b7a08a3](https://github.com/MiSTer-LLAPI/SMS_MiSTer/commit/0b7a08a3d9370e1b4ca01bcfdc0b1ec75abbed17); o [draft PR #3](https://github.com/MiSTer-LLAPI/SMS_MiSTer/pull/3) permanece aberto.

**O terceiro run terminou com sucesso: dez suites funcionais, 22 testes dos helpers, compilação, timing nativo/multicorner e constraints passaram.** Os testes incluem a distinção entre Start Mega Drive e Pause SMS, a comunicação série real simulada, os dois jogadores, mailboxes coerentes e encaminhamento nativo USB gun/paddle. A correção acrescenta a reprodução das duplicações do router, mantendo as verificações estritas das constraints. Os resultados são ligados ao commit remoto e aos ZIPs originais de validação.

O primeiro build não gerou RBF: Quartus 20 selecionou um QIP inexistente. A [correção #4](https://github.com/MiSTer-LLAPI/SMS_MiSTer/pull/4) fixa **Quartus 17.0.2 Build 602 Lite**, cuja versão real foi confirmada no segundo run. Esse [segundo run 47417227582](https://github.com/MiSTer-LLAPI/SMS_MiSTer/actions/runs/47417227582) gerou um RBF, mas foi rejeitado: o router duplicou registos do mailbox e o SDC recusou endpoints ambíguos; um cenário de temperatura teve ainda setup HDMI de **−0,146 ns**. O RBF fica preservado como evidência e não foi publicado no Update All.

A [correção #5](https://github.com/MiSTer-LLAPI/SMS_MiSTer/pull/5) preserva os registos apenas dentro do mailbox LLAPI, mantém todos os limites de 8 ns e separa falhas de timing de erros de leitura SDC. O [terceiro run 47425547408](https://github.com/MiSTer-LLAPI/SMS_MiSTer/actions/runs/47425547408) confirmou os resultados e gerou o novo RBF. **A observação anterior da UI às 21:32 UTC estava desatualizada:** o [log final do job](https://github.com/MiSTer-LLAPI/SMS_MiSTer/actions/runs/47425547408/job/145366000664) mostra que a descarga Docker terminou às **21:11:25**, a compilação decorreu entre **21:11:26 e 21:37:36** e o STA multicorner terminou às **21:39:31 UTC**. O timing dos clocks implementados passou; CDC físico, todas as reconfigurações de clocks e hardware continuam pendentes.

**ColecoVision também já está disponível no Update All em `_SNAC+LLAPI Enhanced/_Experimental`:** [draft PR #1](https://github.com/MiSTer-LLAPI/ColecoVision_MiSTer/pull/1), commit [`1525e351`](https://github.com/MiSTer-LLAPI/ColecoVision_MiSTer/commit/1525e35196f2dfbcb25159abe736af930f2d9dd1), com os quatro commits upstream integrados. Conserva oito slots de save states, teclado numérico, perfis manuais e Guide informativo. Os 25 testes dos helpers, as 13 suites funcionais e o gate de upstream passaram no [run 47428811699](https://github.com/MiSTer-LLAPI/ColecoVision_MiSTer/actions/runs/47428811699). O [job 145376344071](https://github.com/MiSTer-LLAPI/ColecoVision_MiSTer/actions/runs/47428811699/job/145376344071) terminou com **success**, incluindo compilação, STA nativo/multicorner e constraints; o RBF foi gerado. Os recibos funcionais dos dois artefactos são byte a byte iguais, com os 35 hashes de fonte verificados. A distribuição terminou com sucesso e o RBF servido pelo Update All foi descarregado e conferido contra o hash do build. CDC físico e hardware permanecem pendentes. [Fontes e recibos Coleco](candidates/ColecoVision/README.pt.md).

**MegaCD e TurboGrafx16 já têm a implementação de fontes revista, com 11 grupos de testes aprovados em cada core.** Cada candidato integra os cinco commits upstream auditados, mantém perfis manuais/Guide informativo e preserva as funções nativas. O conector recusou a escrita nos respetivos repositórios; as fontes estão publicadas como patches reproduzíveis no repositório central: [MegaCD](candidates/MegaCD/README.pt.md) e [TurboGrafx16](candidates/TurboGrafx16/README.pt.md). A reaplicação dos patches reconstrói as árvores completas revistas, incluindo os objetos históricos herdados. Não foi criado um ramo/PR remoto desses cores, não foi executado Quartus e não existem RBFs novos dessas duas migrações.

## Resultados finais dos dois builds

Ambos usaram **Quartus 17.0.2 Build 602 SJ Lite Edition**, com versão real verificada, fontes inalteradas durante a compilação e ZIPs originais Actions conservados e ligados aos digests/tamanhos da API. As cinco categorias passaram nos quatro corners obrigatórios.

| Pior slack (ns) | SMS nativo | SMS multicorner | Coleco nativo | Coleco multicorner |
| --- | ---: | ---: | ---: | ---: |
| Setup | +0,622 | +0,420 | +0,495 | +0,435 |
| Hold | +0,246 | +0,109 | +0,205 | +0,031 |
| Recovery | +3,346 | +3,346 | +4,226 | +4,226 |
| Removal | +0,747 | +0,302 | +0,625 | +0,237 |
| Minimum pulse width | +1,122 | +1,122 | +1,122 | +1,122 |

| RBF gerado | Bytes | SHA256 |
| --- | ---: | --- |
| SMS — fonte `b61fec67`, run `47425547408` | 4 184 168 | `52ad733cae3685a7a4edd116a88a2871d41e1d7c86d41aa856abea1c422e87f3` |
| ColecoVision — fonte `1525e351`, run `47428811699` | 2 856 988 | `658e1ee1cf0ad0b6eb3e07a7b916a4a7acf6ca9e985b3d22066df8058382890e` |

Os manifests preservam `compile_and_timing_passed=true`, `physical_cdc_passed=false`, `candidate_accepted=false`, `stable_accepted=false` e `hardware_validation=pending`. Os limites de atraso dos mailboxes e o STA dos clocks implementados não concluem a validação física CDC nem a compatibilidade de adaptadores/comandos.

### Publicações SMS e Coleco verificadas

**SMS está confirmado no endpoint exato do Update All.** O [run de distribuição 47432876481](https://github.com/MiSTer-LLAPI/LLAPI_folder_MiSTer/actions/runs/47432876481) terminou com sucesso a partir do [commit de empacotamento `f1f64daa`](https://github.com/MiSTer-LLAPI/LLAPI_folder_MiSTer/commit/f1f64daa16204e509fc85e79430a30608728a674). A publicação ficou verificada em `main` no [commit `db8c969b`](https://github.com/MiSTer-LLAPI/LLAPI_folder_MiSTer/commit/db8c969bd87641aeeccbbb831c69d1672100ba5e), com payload `b1524db640a4bbabf527c97f88f33815812b01c3`. O catálogo passou de **1 236 para 1 250 entradas: 14 adições, nenhuma alteração ou remoção de entradas anteriores e 162 RBFs antigos preservados**. A base servida teve SHA256 `ce130468c93d7bff143a870a484e1d9e01666676ce509abff0dc7c39a6460c5e`; o RBF descarregado pelo endereço indicado na base corresponde ao SHA256 `52ad733c…` da tabela. Uma resposta antiga da CDN atrasou a confirmação inicial; o mesmo endpoint, incluindo um GET normal, passou depois a servir a nova base.

O [recibo da publicação SMS](publication/publication-SMS.json) conserva o URL exato, SHAs, catálogo antes/depois e downloads conferidos. O ZIP do pacote tem SHA256 `f409f28d111ef10398b00c53eb2574381837da824d01381f89eb45bf5eb7d290`; a fonte compilada continua `b61fec67`, separada dos commits da distribuição.

**Coleco está confirmado no mesmo destino, com o nome distinto `ColecoVision_Upstream_LLAPI12_Experimental_20261204.rbf`.** O pacote foi carregado e verificado no [commit `9ddb13b0`](https://github.com/MiSTer-LLAPI/LLAPI_folder_MiSTer/commit/9ddb13b050ecf1ef3b8956861e2d75e4e3ba5e48), árvore `94755b66b986f9914fd91c36bff41b1d74ee0282`; o ZIP tem SHA256 `9b05aaf2e6b339e55ef6a66bab40e16bb930515557b28cb15c1d1d3c841ed888`. O [run de distribuição 47434193695](https://github.com/MiSTer-LLAPI/LLAPI_folder_MiSTer/actions/runs/47434193695) terminou com **success**. A publicação ficou verificada em `main` no [commit `906bb1d6`](https://github.com/MiSTer-LLAPI/LLAPI_folder_MiSTer/commit/906bb1d6d69946040b7e1fe27d373da0aea9dde4), com payload `e72227c4d2355fc8096807e55f196b5adb93de41`.

O [recibo da publicação Coleco](publication/ColecoVision/publication-ColecoVision.json) confirma o endpoint exato, a base com **43 595 bytes** e SHA256 **`4ee14f7b51fbdf14f96d4d92250dea684010dbd72dd856c81f89ff6791213708`**, e o download do RBF de **2 856 988 bytes**, cujo SHA256 coincide com `658e1ee1…` na tabela. A fonte compilada permanece `1525e351`. O catálogo passou de **1 250 para 1 264 entradas: 14 adições, nenhuma alteração ou remoção de entradas anteriores e 163 RBFs já existentes preservados**, incluindo o SMS desta ronda.

Os dois recibos conservam os snapshots de cada publicação; a base Coleco posterior inclui também o SMS. No conjunto, foram acrescentadas **28 entradas**, incluindo os dois RBFs e respetivas evidências, sem substituir os ficheiros anteriores. Ambos ficam experimentais com validação física pendente. **MegaCD, TurboGrafx16 e Vectrex continuam publicados como candidatos de fontes, sem novos RBFs.**

O [resumo das publicações](publication/PUBLICATION-SUMMARY.json) e o [script de verificação utilizado](publication/verify_live_publication.py) foram conservados como cópias exatas, juntamente com os dois recibos. O script documenta a conferência do catálogo e dos downloads que sustentou este fecho.

## Destino no Update All

**Todos os novos builds desta migração e das novas consolas ficam em `_SNAC+LLAPI Enhanced`**, conforme a preferência explícita do utilizador. Os caminhos foram confirmados na [distribuição b6999563](https://github.com/MiSTer-LLAPI/LLAPI_folder_MiSTer/tree/b699956320ded6c2061752d6ba15348889826cac/_SNAC%2BLLAPI%20Enhanced).

| Estado do build | Destino |
| --- | --- |
| Experimental, incluindo validação física pendente | `_SNAC+LLAPI Enhanced/_Experimental` |
| Consola validada e aprovada para promoção | `_SNAC+LLAPI Enhanced/_Console` |

Identificar **LLAPI12 e a variante** no ficheiro/manifest, incluindo 80MHz, Accuracy, Single/Dual SDRAM ou rumble quando aplicável. O padrão proposto é `{Core}[_Variante]_LLAPI12_Experimental_YYYYMMDD.rbf`; o manifest explicita também a variante normal. Manter **SNES NTT** no nome da variante NTT. Os clássicos em `_LLAPI` permanecem disponíveis; esta migração acrescenta os builds em Enhanced. Esta revisão do plano não executa a distribuição; as duas publicações verificadas estão registadas acima.

## Versão do driver e atualização do core são verificações separadas

**LLAPI 1.2 não significa que o core contém os últimos commits MiSTer-devel.** Por exemplo, os perfis 1.2 NES/SNES publicados mantêm 25/60 commits exclusivos do upstream auditado. No sentido inverso, NeoGeo Enhanced já contém o upstream atual, embora algumas etiquetas da documentação sejam antigas. Verificar código, ancestralidade e diferenças efetivas; o nome ou a data de um RBF não provam a sua origem.

Antes de integrar, **antes de cada build e antes de publicar**, consultar novamente os últimos commits dos ramos upstream pertinentes. Fixar no manifest o SHA realmente usado, variante, fonte LLAPI, hash do driver, ferramentas, resultados e hash do RBF. Se chegarem novos commits durante o trabalho, avaliá-los e atualizar a base. Para GBA Accuracy e N64 Turbo, rever também as alterações do master/main sem perder as características das variantes.

## Inventário e bases a reaproveitar

As 20 variantes são os RBFs de consola diretamente em `_LLAPI`: 17 projetos mais **GBA Accuracy, N64 80MHz e Saturn Dual SDRAM**. PSX Dual/Single Diagnostic experimentais são referências adicionais e não entram novamente nessa contagem. Os SHAs abaixo foram verificados na auditoria; exigem nova consulta antes do build. A coluna final conta commits exclusivos do upstream face à base indicada, não bugs nem funcionalidades.

| Projeto | Variantes regulares | Upstream auditado | Base de integração | Commits a rever |
| --- | --- | --- | --- | --- |
| SMS | normal | [bb77fbd8](https://github.com/MiSTer-devel/SMS_MiSTer/tree/bb77fbd8deca57e384d276e0ddb0454ee0242d32) | piloto publicado; integração dos 76 commits | 0 na base auditada |
| MegaCD | normal | [a3a3da81](https://github.com/MiSTer-devel/MegaCD_MiSTer/tree/a3a3da81d04b22533def34f26eb9d748be9d2d0c) | candidato em patch `0b803de2`, 11 grupos PASS | 0 na base auditada |
| TurboGrafx16 | normal | [827d45f4](https://github.com/MiSTer-devel/TurboGrafx16_MiSTer/tree/827d45f45799b8ab3a536510847f2108a92e81bd) | candidato em patch `767defc3`, 11 grupos PASS | 0 na base auditada |
| ColecoVision | normal | [af4d36f3](https://github.com/MiSTer-devel/ColecoVision_MiSTer/tree/af4d36f3440a2b77f75944ad931f8f58622d12a6) | publicado `1525e351`, build/timing PASS | 0 na base auditada |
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

**Produto listado não equivale a posse ou stock físico confirmado.** A confirmação explícita do utilizador aplica-se ao **cabo Vectrex e ao BlisSTer para esse ensaio**. Revisão e firmware do BlisSTer continuam por registar. Os restantes produtos abaixo foram encontrados e lidos no catálogo; a disponibilidade para os ensaios permanece a confirmar.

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

**Vectrex é a primeira nova integração**, com cabo Vectrex e **BlisSTer confirmados pelo utilizador**. A [ficha de ensaio](candidates/Vectrex/HARDWARE-TEST.pt.md) já identifica esse conjunto; firmware, revisão e resultados continuam pendentes. [VEC=5 na API](https://docs.google.com/document/d/12XpxrmKYx_jgfEPyw-O2zex1kTQZZ-NSBdLO2RQPRzM/edit); [botões físicos 1–4→HID1–4](https://cdn.shopify.com/s/files/1/0674/4742/3196/files/vec_480x480.png?v=1712172889). O [relatório LLAPI](https://bliss-box.com/pages/integration) transporta X/Y nos bytes 4/5. Usar analógico contínuo e verificar centro, escala/polaridade e quatro botões, primeiro numa porta e depois em duas quando existir um segundo conjunto de ensaio. Preservar P2 VecVoice. O [upstream auditado](https://github.com/MiSTer-devel/Vectrex_MiSTer/tree/33a82999e2ffaede20e50693db469bf9b0f57705) exige SDRAM ≥ 32 MB. O [candidato-fonte Vectrex](candidates/Vectrex/README.pt.md) conserva o patch completo, a prova de reaplicação e os 10 testes funcionais aprovados. Ainda não houve compilação Quartus, geração de RBF ou publicação deste port no Update All.

| Candidato | Condição para avançar |
| --- | --- |
| **Channel F** | [Firmware suporta o joystick](https://docs.google.com/spreadsheets/d/1oMFpFBTok4IsV2DBt48HlUafx2qMWoTxGjpKMFjfSDM/edit), mas confirmar cabo/modelo, ID e mapa completo antes de anunciar suporte nativo. Comando alternativo continua possível. |
| **Odyssey2/Videopac** | Comandos alternativos e keypads partilhados; conservar teclado completo. Cabo nativo não confirmado. |
| **Pokémon Mini** | Controlos integrados: usar comando alternativo e mapear C/shock/Power. Rumble é uma integração separada. |
| **WonderSwan** | Comando alternativo com os dois grupos direcionais; preservar rotação e arbitrar USER I/O com a ligação série. |
| **SuperVision** | Comando alternativo; arbitrar USER I/O com os sinais link. |

Estes seis candidatos constam da [lista oficial de consolas](https://mister-devel.github.io/MkDocs_MiSTer/cores/console/) e não têm entrada no catálogo LLAPI consultado nem repositório público homónimo na organização. Isto não prova ausência de todos os forks de terceiros. Cabos link dos portáteis não são cabos de comandos.

## Sequência e critérios

1. **Validar SMS em hardware**: a publicação experimental e o build/timing estão aprovados; seguem CDC físico e ensaio com cabo DB9/BlisSTer ou GPA. Usar SMS ID22 e Mega Drive ID20/21 com o cabo DB9 documentado; verificar Pause/Start, USB, gun/paddle e os modos SNAC/Gear2Gear. Registar o modelo e firmware do adaptador usado.
2. **Migrações menores**: ensaiar o Coleco já publicado após o build/timing aprovados, e preparar os builds dos candidatos MegaCD/TurboGrafx16 já revistos; depois Gameboy/GBA, conforme material de ensaio disponível. Coleco reutiliza 1.2 e a família DB9; o cabo PCE/TG16 depende do conector do comando. GBA Accuracy mantém validação própria.
3. **Integrações intermédias**: MegaDrive, 32X, SGB e NES; rever clocks e periféricos.
4. **Validação dedicada**: SNES NTT, Lynx/ComLynx, Atari7800, N64 rumble/80MHz, Saturn Single/Dual e PSX rumble. Rever NeoGeo Enhanced em paralelo sem refazer o port.
5. **Novos cores**: Vectrex primeiro; Channel F condicionado ao cabo; restantes com comandos alternativos explicitamente identificados.

Em cada core, preservar snapshots coerentes, libertação de botões em reset/OSD/desconexão e um único proprietário de USER I/O. Guide informa o que está ligado; deteção não altera automaticamente a escolha de perfil emulado do utilizador. Registar no manifest adaptador/firmware, comando/cabo, variante, SHA upstream, testes, limitações e hash do RBF. Os novos RBFs experimentais seguem para **`_SNAC+LLAPI Enhanced/_Experimental`**, identificados como **LLAPI12**, com estado real de validação; a existência de um RBF não transforma uma falha de timing numa aprovação.
