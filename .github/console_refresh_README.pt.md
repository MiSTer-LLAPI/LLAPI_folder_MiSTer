# Pacotes de atualização das consolas LLAPI 1.2

## SMS — pacote experimental verificado

O catálogo fixa o pacote [LLAPI12-Console-Refresh-SMS-Experimental-20261204.zip](LLAPI12-Console-Refresh-SMS-Experimental-20261204.zip), com **2 907 317 bytes** e SHA256 `f409f28d111ef10398b00c53eb2574381837da824d01381f89eb45bf5eb7d290`. Esta integração parte de `develop` em `d02f62854445c3836c39f87a8736458c32dbadc9` e passa a disponibilizar o pacote através do Update All quando for integrada na distribuição.

| Evidência | Resultado |
| --- | --- |
| Fonte compilada | [`b61fec67b3fb359f96d1980230220e3f63658da4`](https://github.com/MiSTer-LLAPI/SMS_MiSTer/commit/b61fec67b3fb359f96d1980230220e3f63658da4), árvore `56aab2fbc6fc801b36803d9d7f2cbd9ddc148331` |
| Upstream incorporado e verificado antes do build | [`bb77fbd8deca57e384d276e0ddb0454ee0242d32`](https://github.com/MiSTer-devel/SMS_MiSTer/commit/bb77fbd8deca57e384d276e0ddb0454ee0242d32) |
| GitHub Actions | [Run 47425547408](https://github.com/MiSTer-LLAPI/SMS_MiSTer/actions/runs/47425547408), validação e compilação concluídas com sucesso |
| Funcional e helpers | 10 suítes funcionais e 22 testes dos helpers PASS |
| Ferramenta | Quartus 17.0.2 Build 602 Lite Edition, imagem e versão verificadas |
| Constraints e síntese | SDC nativa e LLAPI OK nas duas análises; dois motores LLAPI sintetizados |
| Pior setup nativo / multicorner | +0,622 ns / +0,420 ns; cinco categorias aprovadas, quatro cantos multicorner completos |
| RBF instalado | `SMS_LLAPI12_Experimental_20261204.rbf`, 4 184 168 bytes |
| SHA256 do RBF | `52ad733cae3685a7a4edd116a88a2871d41e1d7c86d41aa856abea1c422e87f3` |
| Estado | `timing_passed_hardware_pending`; validação física de CDC e hardware pendente |

O pacote conserva os ZIPs Actions funcional e de build originais, os digests/API, os relatórios de Quartus e as fontes. A verificação local voltou a interpretar os relatórios originais e confirmou a árvore Git completa e os bytes das 196 fontes incluídas. `candidate_accepted`, `stable_accepted` e `physical_cdc_passed` continuam falsos; passar a compilação e timing não altera esses estados.

A primeira tentativa, [run 47413861152](https://github.com/MiSTer-LLAPI/SMS_MiSTer/actions/runs/47413861152), não gerou RBF. A segunda, [run 47417227582](https://github.com/MiSTer-LLAPI/SMS_MiSTer/actions/runs/47417227582), gerou um RBF que foi rejeitado: o router duplicou registos do mailbox, a leitura das constraints falhou e existiu setup multicorner negativo. O terceiro run acima recompilou a correção de preservação/anti-duplicação e é a única origem do binário deste catálogo. As tentativas anteriores ficam como evidência histórica.

O ficheiro `console_refresh_inputs_SMS.pending.json` continua a ser um template de preparação recusado pelo empacotador enquanto estiver incompleto. O manifest efetivo está dentro do pacote verificado.

## ColecoVision — pacote verificado e contrato específico

O empacotador também reconhece a receita Coleco publicada em
[`1525e351`](https://github.com/MiSTer-LLAPI/ColecoVision_MiSTer/commit/1525e35196f2dfbcb25159abe736af930f2d9dd1),
árvore `216bb0b1f717c5c880b0a194b15cfb3c6e6ceb73`. O nome do novo
binário é `ColecoVision_Upstream_LLAPI12_Experimental_20261204.rbf`, distinto
das entradas Coleco já existentes. O catálogo mantém o pacote SMS e acrescenta
[LLAPI12-Console-Refresh-ColecoVision-Upstream-Experimental-20261204.zip](LLAPI12-Console-Refresh-ColecoVision-Upstream-Experimental-20261204.zip),
com **2 038 306 bytes** e SHA256
`9b05aaf2e6b339e55ef6a66bab40e16bb930515557b28cb15c1d1d3c841ed888`.

| Evidência | Resultado |
| --- | --- |
| Upstream incorporado e verificado antes do build | [`af4d36f3440a2b77f75944ad931f8f58622d12a6`](https://github.com/MiSTer-devel/ColecoVision_MiSTer/commit/af4d36f3440a2b77f75944ad931f8f58622d12a6) |
| GitHub Actions | [Run 47428811699](https://github.com/MiSTer-LLAPI/ColecoVision_MiSTer/actions/runs/47428811699), job de validação e compilação concluído com sucesso |
| Funcional e helpers | 13 suítes funcionais, 35 hashes de fontes conferidos e 25 testes dos helpers PASS |
| Ferramenta | Quartus 17.0.2 Build 602 Lite Edition, imagem e versão verificadas |
| Constraints e síntese | SDC nativa e LLAPI OK nas duas análises; dois motores LLAPI sintetizados |
| Pior setup nativo / multicorner | +0,495 ns / +0,435 ns; cinco categorias aprovadas, quatro cantos multicorner completos |
| RBF | `ColecoVision_Upstream_LLAPI12_Experimental_20261204.rbf`, 2 856 988 bytes |
| SHA256 do RBF | `658e1ee1cf0ad0b6eb3e07a7b916a4a7acf6ca9e985b3d22066df8058382890e` |
| Estado | `timing_passed_hardware_pending`; validação física de CDC e hardware pendente |

O pacote inclui as 143 fontes ativas e preserva no inventário os 27 RBFs
históricos da árvore Git, sem os instalar. Os ZIPs funcional e de build
permanecem idênticos aos originais de Actions. A instalação simulada dos
pacotes SMS e Coleco adicionou 28 ficheiros sem colisões e preservou os
ficheiros anteriores. Esta publicação experimental não altera os estados
`candidate_accepted`, `stable_accepted` ou `physical_cdc_passed`.

O contrato SMS mantém os mesmos mirrors, nomes, outcomes e dois jobs. Coleco
tem uma política separada em `console_refresh_coleco.py`:

- Exige o único job `validate-and-compile`, ligado ao mesmo commit, run e
  attempt, com os passos de helpers, funcional e upstream concluídos com
  sucesso e pela ordem prevista antes da compilação. Um passo ausente,
  duplicado, omitido ou falhado é rejeitado.
- Exige exatamente os 13 casos funcionais e o inventário de 35 fontes da
  receita Coleco. A ausência dos campos específicos do schema SMS não é
  interpretada como aprovação genérica de qualquer relatório.
- Confere que o recibo funcional copiado dentro do ZIP de build é idêntico
  ao recibo do ZIP funcional original e ao seu SHA256 em `BUILD.json`.
  `functional_passed` participa na aceitação combinada; timing positivo não
  compensa uma validação funcional falhada.
- Preserva o contrato raw48, duas portas, 102 limites de 8 ns, o recibo de
  upstream anterior ao pull e a alteração explícita de QSF Standard para
  Lite. O QSF guardado antes e depois do build tem de coincidir com a fonte.
- Verifica as seis chaves de proveniência Coleco e o hash de todo o manifest,
  sem aceitar em seu lugar o schema de proveniência SMS.

Os ficheiros `evidence.py`, `quartus_runner.py`, `functional.py` e
`latest_upstream.py` em `console_refresh_coleco_helpers/` são cópias exatas
dos helpers compilados na receita Coleco. As fontes do build têm de conter
esses mesmos bytes. Não se executa código recebido dentro de um pacote:
usam-se apenas os mirrors revistos que acompanham o instalador.

Os percursos de arquivo, a verificação da árvore Git, os destinos permitidos
e a proteção dos ficheiros existentes são comuns. Os relatórios originais
continuam a determinar se o binário passou timing ou constitui apenas um
diagnóstico com timing negativo. Nenhum contrato altera para verdadeiro os
estados de aceitação física, de hardware ou estável.

## Astrocade — LLAPI ativo por defeito, pacote de 5 de dezembro

O catálogo acrescenta
[LLAPI12-Console-Refresh-Astrocade-Experimental-20261205.zip](LLAPI12-Console-Refresh-Astrocade-Experimental-20261205.zip),
com **1 858 011 bytes** e SHA256
`a79af1abed3dfe0623e006cf58b2002c008917c7068a6c0eb16a6b81e0a5dee2`.
O pacote usa o build seed 2 concluído em 4 de dezembro; a data de 5 de dezembro
identifica a publicação. O upstream oficial foi novamente consultado em
5 de dezembro e continua no commit incorporado abaixo.

| Evidência | Resultado |
| --- | --- |
| Fonte compilada | [`8eb049ed4a7aebf7331dc04c85e9e5c8906ca1d0`](https://github.com/MiSTer-LLAPI/Astrocade_MiSTer/commit/8eb049ed4a7aebf7331dc04c85e9e5c8906ca1d0), árvore `925912d68d968edb0b9796133fadfd133cab98f8` |
| Upstream oficial incorporado | [`5173e5078933769095813ce8edb7fd2f574755cf`](https://github.com/MiSTer-devel/Astrocade_MiSTer/commit/5173e5078933769095813ce8edb7fd2f574755cf) |
| GitHub Actions | [Run 47446201549](https://github.com/MiSTer-LLAPI/Astrocade_MiSTer/actions/runs/47446201549), seed 2, concluído com sucesso |
| Funcional | 12 casos aprovados; 105 hashes de fontes conferidos pelo gate do build |
| Ferramenta | Quartus 17.0.2 Build 602 Lite Edition, imagem e versão verificadas |
| Constraints e síntese | SDC nativa preservada; 66 limites LLAPI de 8 ns para duas portas; dois motores LLAPI sintetizados |
| RBF | `Astrocade_LLAPI12_Experimental_20261205.rbf`, 2 787 132 bytes |
| SHA256 do RBF | `2fe364f7159c775fa2c31b4b39aada6132c7ee40267a559ec1f78ce3ced9e946` |
| Estado | `timing_passed_hardware_pending`; CDC físico completo e hardware pendentes |

Os relatórios originais foram novamente interpretados durante o empacotamento.
As cinco categorias passaram, incluindo os quatro cantos da análise
multicorner. As margens mínimas são:

| Categoria | STA nativo | STA multicorner |
| --- | ---: | ---: |
| Setup | +0,807 ns | +0,685 ns |
| Hold | +0,210 ns | +0,102 ns |
| Recovery | +3,543 ns | +3,543 ns |
| Removal | +0,694 ns | +0,257 ns |
| Minimum pulse width | +1,091 ns | +1,091 ns |

Com uma configuração nova, as duas portas selecionam **Bally LLAPI** e o
OSD mostra **LLAPI 1.2 - Default On**. Existem perfis manuais Bally LLAPI,
Analog raw LLAPI, Digital raw LLAPI e USB. As configurações guardadas
continuam a ser respeitadas. O perfil Bally usa ID 42, gatilho e direções,
e preserva os 256 valores do byte do dial. O mapeamento foi confrontado com
o [DeviceBuddy](https://github.com/ulao/DeviceBuddy/tree/ebebde02951e61784d5d69d52e54f45d07fdb6ca),
incluindo `controllers/bally.layout` e a tabela de identidades. A direção,
o alcance e a calibração do dial no comando físico continuam por testar.
Os perfis raw têm exclusões explícitas de identidades e não representam
compatibilidade universal.

O novo contrato `astrocade-build-v1` conserva separadamente a referência
LLAPI Coleco `1525e35196f2dfbcb25159abe736af930f2d9dd1`; esta não é um
antepassado Git Astrocade. `legacy_llapi_commit` é explicitamente nulo
apenas nesta receita revista. Os ZIPs Actions de build, funcional e
consulta upstream são preservados sem recompressão interna. Os digests,
IDs, run/attempt, árvore Git completa e 119 ficheiros de fontes incluídos
são verificados; os 12 RBFs históricos permanecem no inventário sem serem
instalados. Os helpers revistos do Astrocade são cópias exatas dos usados
no build. Os contratos SMS e Coleco continuam separados.

A tentativa seed 1 permanece documentada como reprovada por hold negativo.
Apenas o RBF seed 2 acima integra este pacote. A publicação experimental
não transforma os estados `candidate_accepted`, `stable_accepted` ou
`physical_cdc_passed` em aprovação. A análise estática cobre os relógios
ajustados neste build; não demonstra todas as reconfigurações de relógio
durante execução nem substitui testes com comandos, adaptadores e jogos.

## Vectrex — pacote completo em pré-release

O pacote [LLAPI12-Console-Refresh-Vectrex-Experimental-20261205.zip](https://github.com/MiSTer-LLAPI/Vectrex_MiSTer/releases/download/llapi12-experimental-20261205/LLAPI12-Console-Refresh-Vectrex-Experimental-20261205.zip)
é distribuído como asset de uma **pré-release** no repositório do core,
ligada ao commit compilado. Tem **31 094 863 bytes** e SHA256
`04337001b0d75976b19f1a557c676cbc8e021cb373e71d1e26545fa025b8774d`.
O arquivo conserva o ZIP de overlays upstream, pelo que ultrapassa o limite
do upload de ficheiros no repositório. Os pacotes locais anteriores mantêm
o seu percurso e limite de 25 000 000 bytes.

| Evidência | Resultado |
| --- | --- |
| Fonte compilada | [`1c6f95dd0c83c9d7f04e769d5f9d7a0ab103fadd`](https://github.com/MiSTer-LLAPI/Vectrex_MiSTer/commit/1c6f95dd0c83c9d7f04e769d5f9d7a0ab103fadd), árvore `171450b722bbb1f77cbeda16ac8996a1ba636363` |
| Upstream oficial incorporado | [`33a82999e2ffaede20e50693db469bf9b0f57705`](https://github.com/MiSTer-devel/Vectrex_MiSTer/commit/33a82999e2ffaede20e50693db469bf9b0f57705) |
| GitHub Actions | [Run 47503534298](https://github.com/MiSTer-LLAPI/Vectrex_MiSTer/actions/runs/47503534298), attempt 1, job `145622639370`, concluído com sucesso |
| Funcional | 12 casos aprovados e 47 hashes de inputs conferidos |
| Ferramenta | Quartus 17.0.2 Build 602 Lite Edition, imagem e versão fixadas |
| Constraints e síntese | SDC nativa preservada; 70 limites LLAPI de 8 ns para duas portas; dois motores LLAPI sintetizados |
| RBF | `Vectrex_LLAPI12_Experimental_20261205.rbf`, 4 565 188 bytes |
| SHA256 do RBF | `780d032ac84abb79cf40ba560e898b0fd526d2c5887170555efbfe88945477be` |
| Estado | `timing_passed_hardware_pending`; CDC físico e hardware pendentes |

| Margem mínima | STA nativo | STA multicorner |
| --- | ---: | ---: |
| Setup | +0,098 ns | +0,098 ns |
| Hold | +0,199 ns | +0,100 ns |
| Recovery | +3,584 ns | +3,584 ns |
| Removal | +0,711 ns | +0,262 ns |
| Minimum pulse width | +1,000 ns | +1,000 ns |

As cinco categorias passaram nos quatro cenários multicorner. O build usa
seed 2 e duas transformações equivalentes verificadas no scaler: a comparação
do contador vertical e o cálculo modular horizontal. As provas cobrem
16 777 216 comparações uint12 e 481 036 337 152 combinações de inputs do
cálculo modular, preservando estados, prioridade e latência. As tentativas
anteriores reprovadas permanecem documentadas; apenas o run aprovado acima
é aceite por esta receita.

O pacote preserva os três ZIPs Actions originais, os recibos API e os
209 ficheiros de fontes/recursos, incluindo `overlays/overlays.zip` com os
seus 24 353 729 bytes originais. O inventário conserva os hashes, modos e
blobs dos 228 ficheiros da árvore completa; os 19 RBFs históricos de
`releases/` permanecem no inventário, conforme a regra dos pacotes anteriores.

LLAPI 1.2 está ativo por defeito e o OSD mostra **LLAPI 1.2 - Default On**.
Cada porta permite selecionar Vectrex LLAPI, USB, Analog raw LLAPI ou
Digital raw LLAPI. O Guide apresenta a presença do último report; o perfil
continua a ser escolhido manualmente. A seleção VecVoice conserva o caminho
nativo da segunda porta. Comandos, adaptadores, CDC físico e todas as
reconfigurações de relógio durante execução permanecem por validar.
`candidate_accepted`, `stable_accepted` e `physical_cdc_passed` continuam falsos.

O template `console_refresh_inputs_Vectrex.pending.json` regista os IDs e os
resultados observados, mas mantém os caminhos locais vazios e
`ready_for_experimental_handoff: false`. O manifest efetivo está dentro do
pacote selado. O template GX4000 conserva o mesmo bloqueio para caminhos locais incompletos.

## GX4000 — build revisto e lançador MGL

O catálogo inclui o pacote experimental GX4000 da fonte
[`f379c20de4630031ba55635d766306dd2891df76`](https://github.com/MiSTer-LLAPI/GX4000_MiSTer/commit/f379c20de4630031ba55635d766306dd2891df76),
árvore `ccf2fda765d3790d829057f2b32ced82d01aa136`, compilada pela
[execução automática 47522102254](https://github.com/MiSTer-LLAPI/GX4000_MiSTer/actions/runs/47522102254),
job `145680513048`. Os quatro ZIPs originais, recibos API, 427 fontes e modos,
13 casos funcionais sobre 50 hashes e nove testes nativos rápidos foram
verificados. As duas substituições combinacionais de vídeo passaram as provas
de equivalência e os testes lentos locais relevantes; clocks, restrições,
seed 2 e política normal de BUILD_ID foram preservados.

O RBF tem **3 245 368 bytes** e SHA256
`f60ce43db35ec22c7071d8cee177b7710b4b9c8847a1a6611be0cd9c72e80a3b`.
As cinco categorias passaram no relatório nativo e nos quatro cantos. Os
piores slacks originais, em nanossegundos, são:

| Categoria | Nativo | Multicorner |
| --- | ---: | ---: |
| Setup | 0,648 | 0,435 |
| Hold | 0,241 | 0,103 |
| Recovery | 4,645 | 4,645 |
| Removal | 0,956 | 0,396 |
| Minimum pulse width | 0,976 | 0,976 |

A release fixa upstream `665977e7cb7304fe68ea62bdd758af6640b48573`, confirmado
pela última verificação CI às **13:02:43 UTC de 2026-12-05**. Durante a
compilação foram publicados [três commits até `c3512377`](https://github.com/renaudguerin/Amstrad_MiSTer/compare/665977e7cb7304fe68ea62bdd758af6640b48573...c35123770dce84742f628c3f91260860098c8e2d),
que não estão incluídos: abrangem cartuchos CRO válidos com preenchimento ou
tamanho ímpar, limites de contentores malformados e avisos OSD. Estas correções
ficam para uma atualização seguinte. A observação pós-build conserva
`current_latest=false`; os checks CI históricos e os seus originais não foram
alterados nem apresentados como confirmação do HEAD atual.

A compilação anterior `47514361114`, fonte `7140587f`, mantém-se rejeitada.
A validação física de CDC, hardware e ordem dos botões continua pendente;
este pacote não é declarado estável. O template de handoff mantém
`ready_for_experimental_handoff: false` até receber os caminhos locais completos.

### Abrir o GX4000 pelo MGL

Abrir **`GX4000_LLAPI12_Experimental_20261205.mgl`** para iniciar como GX4000.
O lançador aplica **Hardware → Plus model → GX4000** depois de carregar a
configuração guardada, durante o arranque com reset. O RBF direto usa a
configuração guardada para esse lançamento; sem configuração, o modelo Plus
fica **Off/CPC**. Abrir o RBF não aplica a opção do MGL.

Os dois ficheiros ficam selecionáveis no menu. Na apresentação normal do
Main, o MGL aparece como `GX4000_LLAPI12_Experimental_20261205`; o RBF
aparece como `GX4000_LLAPI12_Experimental`, com a data tratada separadamente.
Mapeamentos de nomes personalizados podem alterar esta apresentação.

Os jogos continuam em **`games/Amstrad`**. O MGL usa a identidade própria de
configuração **`GX4000_LLAPI12_Experimental`**, sem data; o nome físico do
CFG pode incluir o sufixo de versão do core. O atributo `same_dir="1"`
conserva a pasta de jogos nativa e não torna relativo o caminho do RBF.

Este comportamento foi revisto no **Main oficial
`6e943e565776eef92f198bf2d60fae41c66c1cf7`**, sem necessidade de um fork:
[leitura do MGL e aplicação de opções](https://github.com/MiSTer-devel/Main_MiSTer/blob/6e943e565776eef92f198bf2d60fae41c66c1cf7/support/arcade/mra_loader.cpp),
[configuração, pasta de jogos e reset](https://github.com/MiSTer-devel/Main_MiSTer/blob/6e943e565776eef92f198bf2d60fae41c66c1cf7/user_io.cpp)
e [nomes apresentados pelo seletor](https://github.com/MiSTer-devel/Main_MiSTer/blob/6e943e565776eef92f198bf2d60fae41c66c1cf7/file_io.cpp).
A versão de Main instalada na MiSTer e o resultado em hardware não foram
verificados. O lançador distribuído só acrescenta a data ao alvo RBF; o
modelo e a identidade de configuração da fonte original permanecem intactos.

## Destino e preservação do catálogo

O destino público é **`_SNAC+LLAPI Enhanced/_Experimental`**, conforme pedido do utilizador. O updater monta temporariamente `_LLAPI Enhanced/_Experimental` e renomeia a pasta antes de gerar o índice. O novo instalador corre depois das renomeações SNES NTT e antes dessa mudança de pasta.

Os pacotes só acrescentam ficheiros nesses destinos e na documentação própria. Uma entrada já existente com bytes diferentes é recusada antes de qualquer escrita. Uma repetição com os mesmos bytes é permitida. Os scripts e contratos dos pacotes anteriores permanecem intactos, incluindo os clássicos e os nomes **SNES NTT**.

As entradas desta atualização são `SMS_LLAPI12_Experimental_20261204.rbf`, `ColecoVision_Upstream_LLAPI12_Experimental_20261204.rbf`, `Astrocade_LLAPI12_Experimental_20261205.rbf` e `Vectrex_LLAPI12_Experimental_20261205.rbf`. Futuras consolas/variantes exigem uma entrada explícita em `VALIDATORS`, com o seu contrato de testes, relatórios e nome; acrescentar um nome ao manifest não ativa um core sem revisão.

## Comprovativos necessários para selar um pacote

Para o **run final**, conservar os ficheiros originais:

- ZIP Actions funcional e ZIP Actions de build, sem recompressão interna ou edição; respetivas respostas API com ID, tamanho, digest SHA256 e associação ao run/source SHA.
- Respostas API do run concluído e dos jobs, demonstrando validação remota concluída com sucesso e o resultado real da compilação.
- Resposta Git API do commit e da árvore recursiva completa, mais uma cópia local de todos os ficheiros compilados. O empacotador confere o hash SHA256 e Git de cada ficheiro, reconstrói o SHA da árvore e gera o arquivo de fontes. Apenas os RBFs históricos em `releases/` podem ser omitidos do arquivo, mantendo-se no inventário completo.
- `BUILD.json`, relatórios nativos e multicorner, configuração original/compilada, inputs gerados, RBF e hashes, todos dentro do ZIP original de build.

A árvore SMS contém também `mist/mist-modules`, gitlink `9bf1ea25deffe35159cec8762a4f689c1db74a8b`. Pertence ao target alternativo MiST e não é selecionado por `SMS.qsf`, `files.qip` ou `sys/sys.qip` do MiSTer. Esta referência exata e `.gitmodules` são preservadas, e o gitlink participa no cálculo do SHA da árvore. O conteúdo do submódulo **não é expandido nem declarado como compilado**; qualquer outro gitlink requer revisão explícita. Os MRA/MGL em `releases/` continuam no arquivo de fontes.

O parser de evidência SMS foi copiado sem alterações de `llapi/build_helpers/evidence.py`, SHA256 `19e71166f6022c0db83dd12f6d47a7e59afbf6683a0267386d064941baad546f`. O instalador exige que o build tenha usado os mesmos bytes desse parser. Apenas a mensagem exata `Critical Warning (332148): Timing requirements not met` é classificada exclusivamente como timing: mantém a reprovação do timing, sem inventar uma falha de leitura SDC. Todos os outros erros e avisos críticos continuam fatais às constraints. As rotinas de arquivo/JSON e o empacotamento determinista são reutilizados dos scripts existentes, sem mudar os seus contratos.

O runner revisto `llapi/build_helpers/quartus_runner.py` também é preservado sem alterações, SHA256 `7e40d4d48485c319380c36e8f5e887ce2d788775a4c3eb6b0271b283de86afba`. O instalador exige a imagem `raetro/quartus@sha256:55442b161163dc7723e3d4917ce046fcb682478365fe9320756c9a4ae7d7d4ce`, o resultado original de `COMPILER-VERSION.json` e o log que demonstra **17.0.2 Build 602 Lite Edition**. `compiler_version_passed` integra a aceitação combinada. Uma falha alheia ao timing não é classificada como timing negativo.

Os testes funcionais devem abranger o core completo e os seus hashes devem corresponder às fontes compiladas. O motor 1.2 e o adapter são conferidos pelos hashes canónicos. A consulta ao último upstream é comprovada pelo recibo original do build; consultar novamente o upstream antes de compilar e antes da publicação final.

Um run **sem RBF** é evidência de falha e não produz entrada instalável. Um RBF com timing reprovado só pode ser apresentado como **diagnóstico experimental com timing reprovado**, preservando todos os resultados. A síntese dos dois motores LLAPI, a leitura das constraints, a origem do código e a integridade dos comprovativos têm de estar verificadas. CDC físico e hardware continuam pendentes; o instalador nunca converte esses estados em aprovação.

## Preparação e verificação

Preencher uma cópia do template apenas após a revisão dos resultados reais. Os caminhos dos inputs são caminhos locais explícitos; os ZIPs/API ficam preservados no pacote.

```bash
python3 .github/package_console_refresh.py \
  --inputs /caminho/SMS-handoff.json \
  --output .github/LLAPI12-Console-Refresh-SMS-Experimental-20261204.zip \
  --receipt /caminho/SMS-package-receipt.json
```

O recibo produzido contém o SHA256 real do pacote. Só então acrescentar a entrada correspondente ao catálogo:

```json
{
  "archive": "LLAPI12-Console-Refresh-SMS-Experimental-20261204.zip",
  "sha256": "SHA256_REAL_DO_PACOTE_VERIFICADO"
}
```

Verificar e instalar primeiro num diretório temporário. A instalação de todos os pacotes é validada antes de escrever ficheiros. Manter as limitações e os resultados originais no manifest e no resumo produzido.

```bash
python3 -B -m unittest discover -s .github/tests -p 'test_console_refresh*.py' -v
python3 .github/console_refresh_experimental.py verify \
  --catalog .github/console_refresh_packages.json
```

## Ficheiros de distribuição e publicação

Usar preferencialmente o mesmo percurso dos pacotes existentes: upload do ZIP em `.github/`, se ficar abaixo de 25 MB, seguido do catálogo com hash e do hook do updater no commit revisto. Publicar também os novos scripts, testes, documentação e template para permitir reproduzir a verificação. Não publicar o template como manifest nem acrescentar um hash provisório ao catálogo.

Conjunto de alterações desta integração: `console_refresh_experimental.py`, `console_refresh_evidence.py`, `console_refresh_quartus_runner.py`, `package_console_refresh.py`, `console_refresh_packages.json`, `console_refresh_inputs_SMS.pending.json`, `console_refresh_README.pt.md`, `tests/test_console_refresh_experimental.py`, o hook em `update_distribution.sh` e o ZIP real. Os pacotes antigos não são substituídos.

### Transporte Release revisto para o Vectrex

O transporte `github-release` é explícito no manifest e no catálogo. Está
limitado a 40 000 000 bytes e à identidade revista do pacote Vectrex acima,
no repositório `MiSTer-LLAPI/Vectrex_MiSTer`, tag
`llapi12-experimental-20261205`, resolvido para o commit compilado `1c6f95dd`.
O catálogo fixa os IDs reais de release e asset, o tamanho e o SHA256; os
mesmos bytes/tamanho estão fixados no módulo de transporte revisto.

Antes de transferir o arquivo, o instalador consulta os endpoints públicos
GitHub da release, do asset e do tag. Exige uma pré-release publicada,
asset `uploaded`, IDs/nome/tamanho/digest/URL exatos, associação do asset à
release e resolução do tag para a fonte compilada. Os IDs não são tratados
como uma garantia de que o GitHub tornou a release imutável: cada consulta
volta a conferir a identidade e os bytes esperados.

A transferência começa em HTTPS no repositório revisto e só permite os
redirecionamentos necessários para os CDN GitHub explícitos. As respostas
API têm um limite próprio; o download para no tamanho fixado mais um byte,
rejeitando respostas truncadas ou maiores. A verificação completa de fonte,
artefactos, testes e timing continua obrigatória. Nenhum pacote é instalado
antes de todos os pacotes do catálogo serem transferidos e verificados.

Para verificar uma cópia local deste asset, selecionar o transporte
explicitamente; sem a opção, mantém-se o limite local de 25 MB:

```bash
python3 .github/console_refresh_experimental.py verify \
  --archive /caminho/LLAPI12-Console-Refresh-Vectrex-Experimental-20261205.zip \
  --sha256 04337001b0d75976b19f1a557c676cbc8e021cb373e71d1e26545fa025b8774d \
  --transport github-release
```

O empacotador aceita a mesma opção `--transport github-release`. Apenas
este bundle Vectrex foi revisto para esse percurso. Nenhum ZIP original,
relatório ou recurso upstream é removido para reduzir o tamanho.
