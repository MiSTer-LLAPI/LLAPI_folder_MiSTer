# MegaCD — candidato de fonte reproduzível LLAPI 1.2

Este dossier preserva o candidato revisto como **patch público e prova de reaplicação exata**. Não foi criado nenhum ramo ou PR remoto no repositório `MiSTer-LLAPI/MegaCD_MiSTer`: a tentativa de criar a árvore pelo conector recebeu HTTP 403 antes de qualquer commit ou ramo. O `master` do core permanece intacto. A publicação deste dossier não executa CI, não compila Quartus e não disponibiliza um RBF novo no Update All.

## Origem e estado

| Elemento | Referência |
| --- | --- |
| Último upstream verificado | [`a3a3da81d04b22533def34f26eb9d748be9d2d0c`](https://github.com/MiSTer-devel/MegaCD_MiSTer/commit/a3a3da81d04b22533def34f26eb9d748be9d2d0c) |
| LLAPI original preservado | [`9ab86b1829721938e30cc1b9a448c43ae9881b7e`](https://github.com/MiSTer-LLAPI/MegaCD_MiSTer/commit/9ab86b1829721938e30cc1b9a448c43ae9881b7e) |
| Merge local congelado | `0b803de2b8f5cb912e291b6e57bc72438e1ae4ce`, com os dois commits anteriores como pais, nessa ordem |
| Árvore completa revista e reconstruída | `e4fee7b15a2d6210a2ede30a08ea8d9e4dd12946` |
| Validação funcional | 11 suítes PASS; recibo [VALIDATION.json](VALIDATION.json) |
| Revisão independente | [INDEPENDENT_REVIEW-sega.json](INDEPENDENT_REVIEW-sega.json) e [ROOT_SOURCE_REVIEW.json](ROOT_SOURCE_REVIEW.json) |
| Quartus, timing, CDC físico e hardware | Pendentes |
| Destino de um futuro binário aceite | `_SNAC+LLAPI Enhanced/_Experimental` |

Os heads upstream e LLAPI foram novamente consultados antes da preparação do dossier. O futuro build deve repetir a verificação de upstream atual: ter o driver 1.2 não demonstra que a fonte continue atualizada nessa data.

## Reaplicar e verificar a árvore completa

O [patch](MegaCD_LLAPI12_source.patch) contém as alterações de fonte relativamente ao LLAPI original, incluindo a remoção de `sys/audio_out.v`. Os binários históricos não são embutidos no patch. A única adição de release entre essa base e a árvore revista é `releases/MegaCD_20260603.rbf`, um objeto **já publicado no upstream**; a receita abaixo recupera-o desse commit. Todos os 26 releases LLAPI anteriores permanecem na árvore.

Guarda o patch ao lado do novo diretório de clone e executa:

```sh
git clone --no-checkout https://github.com/MiSTer-LLAPI/MegaCD_MiSTer.git MegaCD-repro
cd MegaCD-repro
git fetch https://github.com/MiSTer-devel/MegaCD_MiSTer.git master
git switch --detach 9ab86b1829721938e30cc1b9a448c43ae9881b7e
git apply --index ../MegaCD_LLAPI12_source.patch
git restore --source a3a3da81d04b22533def34f26eb9d748be9d2d0c --staged --worktree -- releases/MegaCD_20260603.rbf
git write-tree
```

O último comando tem de devolver `e4fee7b15a2d6210a2ede30a08ea8d9e4dd12946`. A reconstrução foi executada com um índice temporário, sem alterar a checkout congelada; o resultado consta de [SOURCE-REVIEW.json](SOURCE-REVIEW.json). A aplicação conserva os bytes originais, incluindo o espaçamento herdado do driver canónico. O commit de merge local mantém ambos os pais; um novo commit terá outro identificador se os seus metadados forem diferentes, mas a árvore deve coincidir.

[SOURCE-PROVENANCE.json](SOURCE-PROVENANCE.json) regista as origens, hashes de fonte e limites da validação. Os recibos de testes conservam os caminhos originais do ambiente de execução; são evidência dessa execução, não instruções para depender desses caminhos.

## Implementação e plano de hardware

Segue a documentação incluída na fonte congelada. Os perfis são manuais; a deteção é apenas informativa e não muda automaticamente o perfil escolhido.

# MegaCD: candidato LLAPI 1.2 com upstream atualizado

Este candidato junta o upstream `MiSTer-devel/MegaCD_MiSTer` em **`a3a3da81d04b22533def34f26eb9d748be9d2d0c`** ao histórico LLAPI original em **`9ab86b1829721938e30cc1b9a448c43ae9881b7e`**. Os dois heads foram conferidos pela API GitHub durante a preparação. Antes de compilar ou publicar, é necessário verificar novamente o último upstream.

A atualização incorpora os cinco commits upstream posteriores à base comum: correção do áudio, duas atualizações de `sys`, release 20260603 e preservação de SP no warm reset do T80. A integração mantém o CD, BRAM, reset/eject, áudio, relógios PAL/NTSC, vídeo, mouse, pistola, multitap e os modos de três/seis botões do código upstream. O teste de origem reconstitui o top original após remover as alterações de entrada e confere os outros 208 ficheiros nativos ativos por bytes.

**Estado: candidato de fontes com testes funcionais. Ainda sem compilação Quartus, RBF novo, análise física CDC ou teste de hardware.** O destino previsto, depois da revisão dos artefactos reais, é `_SNAC+LLAPI Enhanced/_Experimental`; esta pasta de fontes não acrescenta entradas ao Update All.

## Escolha dos comandos

Em **LLAPI Inputs**, escolha um perfil para cada porta física. O perfil fica guardado nos bits 64–66 e 67–69 do status. A rotina de mudança de região preserva estes campos. A opção nativa **6 Buttons Mode** continua a controlar o comando emulado pela consola, separadamente do modelo físico ligado.

| Perfil | IDs LLAPI aceites | Disposição de botões |
|---|---|---|
| USB | Nenhum | Mantém as entradas USB nativas. |
| Mega Drive 3 | 20 | Mapa Sega do port LLAPI original. |
| Mega Drive 6 | 21 | Mesmo mapa Sega, com os botões adicionais. |
| Saturn | 3 e 8 | Mapa Sega originalmente usado por esses IDs; apenas entradas digitais. |
| Jaguar | 11 | Mapa Sega originalmente usado pelo Jaguar. |
| PC Engine 6 | 54 | Mapa Avenue Pad 6 do port original. |
| Generic raw | IDs de relatório válidos | Mapa genérico antigo, escolhido explicitamente. |

O ID recebido valida um perfil nomeado e alimenta o **Controller Guide**. Uma identidade incompatível deixa a entrada USB disponível. O Guide conserva a última observação anterior à abertura do OSD e identifica as famílias Mega Drive, Saturn, Jaguar e PC Engine 6; outros IDs válidos aparecem como **Other LLAPI**. Os seis bits superiores da máscara do menu são usados pelo Guide; os dez bits nativos continuam com a mesma função.

`Generic raw` reproduz o fallback histórico. Não acrescenta conversões de teclados numéricos nem de eixos analógicos para direções. Assim, a presença de um ID válido não constitui prova de que todos os botões de um comando alternativo estejam mapeados. A integração só consome oito botões e o HAT digital que o adapter canónico valida.

### Referência dos três mapas

Os números abaixo são índices dos bits brutos LLAPI, conservados do código original. R/L/D/U vêm dos bits HAT 24/25/26/27, respetivamente.

| Mapa | A | B | C | Start | Mode | X | Y | Z |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Sega | 0 | 1 | 7 | 5 | 4 | 2 | 3 | 6 |
| Avenue 6 | 7 | 0 | 1 | 5 | 4 | 6 | 2 | 3 |
| Generic raw | 2 | 0 | 1 | 5 | 4 | 6 | 3 | 7 |

A combinação OSD herdada é HAT Down + bit bruto 5 + bit bruto 0. Não são criadas combinações para ações do CD ou BRAM. O botão nativo de recarregar BRAM permanece independente dessa combinação.

## USB, SNAC e periféricos

**Serial: SNAC** tem prioridade exclusiva no `USER_IO`, mesmo com perfis LLAPI guardados. As duas instâncias LLAPI ficam desativadas e as entradas USB seguem os percursos nativos. Com Serial desligado, um perfil LLAPI ativo seleciona a ligação LLAPI. Existe uma única atribuição final a `USER_OUT`; o circuito SNAC mantém a amostragem e a permutação de pinos do upstream.

As entradas USB conservam a ordem dentro dos cinco lugares disponíveis:

| Relatórios LLAPI válidos e compatíveis | Jogadores 1 a 5 antes do Swap nativo |
|---|---|
| Nenhum | USB1, USB2, USB3, USB4, USB5 |
| Só porta 1 | LLAPI1, USB1, USB2, USB3, USB4 |
| Só porta 2 | USB1, LLAPI2, USB2, USB3, USB4 |
| Duas portas | LLAPI1, LLAPI2, USB1, USB2, USB3 |

Há uma mudança intencional em relação ao seletor LLAPI antigo: uma porta física 2 isolada mantém-se no jogador 2, em coerência com o novo SMS. O caso sem LLAPI válido restaura explicitamente os cinco USB. A opção nativa de Swap, o XOR associado ao SNAC e o multitap permanecem no upstream.

A pistola continua a usar os eixos **e os botões** do mesmo comando USB original. A compactação dos lugares de jogo não muda a origem do gatilho. Mouse e restantes funções nativas mantêm as suas ligações.

O cabo [SEGA/Atari/Amiga DB9 do catálogo UltimateMiSTer](https://ultimatemister.com/product/hdmi-sega-atari-amiga-db9/) inclui a família de comandos SMS/Mega Drive. Essa listagem não confirma stock físico nem valida esta compilação. LLAPI requer o percurso de hardware LLAPI compatível, incluindo o adaptador/conversão elétrica correspondente; um cabo SNAC por si só usa outro protocolo.

## Transporte e travessia de relógios

O motor Enhanced LLAPI 1.2, o adapter de relatórios e o mailbox são cópias sem alterações dos componentes canónicos identificados em `UPSTREAM.json`. Cada porta usa o relógio de 50 MHz. Identidade, oito botões e quatro direções atravessam juntos um mailbox de 20 bits, acompanhado da validade. O perfil manual é aplicado no relógio do core.

Reset, abertura do OSD, SNAC e desativação da porta limpam as duas extremidades; a saída do reset é sincronizada em cada domínio. Um relatório incompleto não substitui um relatório completo. Timeout/desconexão liberta a entrada; a reativação requer dados novos.

As constraints acrescentam 46 limites de atraso de rede e exigem endpoints únicos. Os assignments de preservação e de bloqueio de duplicação/retiming estão limitados a `llapi_snapshot_cdc`. A fixture Tcl reproduz a expansão automática de `get_registers` para cópias `~DUPLICATE` e verifica que estas continuam rejeitadas. As constraints nativas permanecem intactas.

Estas verificações não substituem uma análise dos caminhos CDC completos após o fit. É necessário conferir os SDC realmente lidos, endpoints finais, atrasos com muxes, todos os cantos aplicáveis e os modos de relógio PAL/NTSC antes de qualquer aceitação física.

## Testes e próximo build

```sh
python3 -B llapi/tests/run_tests.py \
  --iverilog /caminho/iverilog \
  --output /caminho/novo-diretorio-de-relatorios
```

`vvp` deve estar ao lado de `iverilog`; o runner também precisa de Python 3 e Tcl. O diretório de saída tem de estar vazio. A execução guarda logs, os hashes das fontes e `VALIDATION.json`; uma falha devolve código diferente de zero. `--quick` limita a execução ao decoder, percursos nativos e guards e não emite aprovação funcional completa.

A série completa cobre os três mapas com todas as combinações de oito botões/HAT, todos os IDs e opções manuais; 8192 combinações de percursos nativos; todos os estados do Guide; os dois ACKs do transporte; mailbox com dois relógios; e dois adaptadores sintéticos que comunicam pelos pinos reais do motor, com mudança de identidade, P2 isolado, USB5, truncação, timeout, SNAC, OSD e reset. Não força registos internos da produção. O CD e o áudio completos não são simulados: a sua preservação é conferida pela identidade do código nativo.

O contrato nativo tem QPF 17.0, QSF **17.0.2 Standard Edition**, temperaturas −40 a 100 °C e seleção dinâmica `pll_q17.qip` em `sys/sys.qip`. A versão escrita no QPF não demonstra, por si só, compatibilidade de uma imagem de compilação. O QSF desativa a análise multicorner automática; o próximo wrapper terá de a executar e guardar separadamente. Os relatórios terão de comprovar a leitura de `sys/sys_top.sdc`, `MegaCD.sdc` e `llapi/constraints.sdc`. Não foi acrescentado workflow de compilação neste candidato.

## Proveniência

- [Upstream fixado](https://github.com/MiSTer-devel/MegaCD_MiSTer/tree/a3a3da81d04b22533def34f26eb9d748be9d2d0c).
- [Mapas do port LLAPI original](https://github.com/MiSTer-LLAPI/MegaCD_MiSTer/blob/9ab86b1829721938e30cc1b9a448c43ae9881b7e/MegaCD.sv).
- [Documentação original dos IDs/API Bliss-Box](https://docs.google.com/document/d/12XpxrmKYx_jgfEPyw-O2zex1kTQZZ-NSBdLO2RQPRzM/edit).
- [Parser oficial do menu, commit fixado](https://github.com/MiSTer-devel/Main_MiSTer/blob/5aed6c86986fb84eb2087ac7958750b94d952c8c/menu.cpp).
