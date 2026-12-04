# PC Engine / TurboGrafx-16: candidato LLAPI 1.2

Este candidato integra o [upstream `827d45f`](https://github.com/MiSTer-devel/TurboGrafx16_MiSTer/tree/827d45f45799b8ab3a536510847f2108a92e81bd) com o [port LLAPI original `28c46a2`](https://github.com/MiSTer-LLAPI/TurboGrafx16_MiSTer/tree/28c46a2550f4268bc61d009af12a96b8f2955181). A atualização incorpora os cinco commits posteriores à base comum: a correção da mudança de comando de seis para dois botões, a correção do VU Meter, a release 20260603 e duas atualizações do framework `sys`.

**Estado: fontes com 11 grupos de testes funcionais aprovados. Ainda não existe um RBF desta atualização nem validação Quartus, de temporização física ou de hardware.** O destino previsto para um binário experimental revisto é `_SNAC+LLAPI Enhanced/_Experimental/TurboGrafx16_LLAPI12_Experimental_20261204.rbf`. A publicação destas fontes não instala esse ficheiro no Update All.

## Perfis manuais

O menu **LLAPI Controller Inputs** permite escolher o modelo físico para cada porta. O perfil selecionado só aceita relatórios dos IDs correspondentes; a identificação recebida nunca altera a escolha. **Controller → 2 Buttons / 2 Turbo / 6 Buttons** continua a ser uma opção nativa independente: deve ser selecionada de acordo com o jogo e o comando emulado pretendido.

| Perfil físico | IDs LLAPI aceites | Utilização |
|---|---|---|
| USB | Nenhum | Entrada USB nativa. |
| PC Engine 2B | 23 | Mapa PC Engine herdado do port original. |
| PC Engine 6B | 54 | Mesmo mapa, incluindo III–VI. |
| Mega Drive | 20 e 21 | Mapa Mega Drive herdado. |
| Saturn | 3 e 8 | Mapa digital Saturn herdado; Select usa o bit bruto 9. |
| Generic raw | IDs válidos, diferentes de 0 e 255 | Fallback histórico, agora escolhido explicitamente. |

Valores de perfil guardados fora destas opções regressam ao percurso USB. `Generic raw` não cria mapeamentos específicos de teclados numéricos ou conversões de analógicos em direções. Um relatório válido, só por si, não demonstra que todos os botões de um comando alternativo tenham equivalência útil neste core.

### Mapa de botões

Os números representam índices de bits brutos LLAPI. As direções vêm do HAT validado pelo adapter canónico; valores fora de 0–7 ficam neutros.

| Mapa | I | II | Select | Run | III | IV | V | VI |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| PC Engine | 1 | 0 | 4 | 5 | 7 | 6 | 2 | 3 |
| Mega Drive | 7 | 1 | 4 | 5 | 0 | 2 | 3 | 6 |
| Saturn | 7 | 1 | 9 | 5 | 0 | 2 | 3 | 6 |
| Generic raw | 1 | 0 | 4 | 5 | 2 | 6 | 3 | 7 |

**P1/P2 PCE Button III** oferece `Normal`, `Run` e `Select`, apenas nos perfis PC Engine. A opção Run substitui Run pelo botão III e liberta III; Select faz o equivalente para Select. Conserva-se a semântica antiga: o botão Run/Select físico original deixa de alimentar a função substituída. O remap de P1 mantém os bits 63:62 usados pelo port LLAPI anterior; P2 tem uma escolha independente nos bits 47:46. O valor reservado 3 comporta-se como Normal.

A combinação OSD herdada é HAT Down + bit bruto 5 + bit bruto 0. É calculada antes do remap III e não cria atalhos para CD, backup RAM ou outras ações nativas.

## Controller Guide

O Guide informa a última identidade coerente observada antes de abrir o OSD. Distingue USB selecionado, ausência de relatório e as famílias PC Engine, PC Engine 6B, Mega Drive, Saturn e Other LLAPI. Um comando incompatível com o perfil escolhido continua a ser identificado no Guide, mas não substitui a entrada USB.

A abertura do OSD suspende o transporte e conserva a observação anterior. Se o cabo for retirado enquanto o menu está aberto, essa linha retida não representa uma deteção atual. Os bits 0–6 da máscara de menu mantêm as funções nativas; o Guide ocupa 7–12. As 49 combinações de estados dos dois jogadores foram verificadas contra as condições reais do menu.

## USB, SNAC e periféricos nativos

LLAPI funciona com **USER I/O → Off** e **Special → None**. SNAC tem prioridade exclusiva no USER I/O. Os modos Mouse, Pachinko e XE-1AP conservam integralmente as entradas USB e os seus percursos nativos; suspendem LLAPI sem modificar os perfis guardados. Ao regressar a None, o transporte precisa de um relatório novo.

Há uma única atribuição final a `USER_OUT`. O circuito e a expressão de pinos SNAC são os do upstream. A opção Turbo Tap, a conversão nativa de dois/seis botões e as restantes funções de entrada permanecem no core original.

| Relatórios LLAPI válidos e compatíveis | Jogadores 1 a 5 |
|---|---|
| Nenhum | USB1, USB2, USB3, USB4, USB5 |
| Só porta 1 | LLAPI1, USB1, USB2, USB3, USB4 |
| Só porta 2 | USB1, LLAPI2, USB2, USB3, USB4 |
| Duas portas | LLAPI1, LLAPI2, USB1, USB2, USB3 |

Uma porta física 2 isolada mantém-se no jogador 2. Esta regra é uma mudança intencional em relação à compactação automática antiga. Os USB conservam a ordem relativa, incluindo os cinco jogadores quando LLAPI está ausente, inválido ou desativado. Um relatório LLAPI neutro e válido continua a ocupar a sua porta: não deixa passar botões USB sobre o mesmo jogador.

## Preservação e transporte

O motor Enhanced LLAPI 1.2, o adapter e o mailbox são cópias sem alterações dos componentes canónicos cujos hashes constam de `UPSTREAM.json`. Cada uma das duas portas usa o relógio de 50 MHz. Identidade, dez botões e quatro direções atravessam juntos um mailbox de 22 bits, acompanhado da validade. A seleção de perfil e o remap são aplicados no relógio do core.

Reset, OSD, SNAC, modos Special e desativação limpam a ligação. A saída do reset é sincronizada nos dois domínios. Relatórios incompletos não substituem os completos; timeout/desconexão liberta o jogador e uma reconexão exige dados novos.

O guard de origem reconstitui integralmente `TurboGrafx16.sv` upstream após remover as alterações LLAPI revistas, e verifica 106 outros ficheiros ativos. A única exceção nativa conservada é a correção histórica do caminho MIF em `rtl/HUC6280/psg.vhd`, de `HUC6280/voltab.mif` para `rtl/HUC6280/voltab.mif`. CD, áudio, reset, vídeo, relógios, PLLs e constraints nativas permanecem preservados. O antigo `rtl/llapi.sv` sai do projeto ativo; o histórico mantém-no.

As constraints LLAPI exigem 50 limites de atraso de rede de 8 ns com endpoints únicos. Os assignments contra duplicação e retiming estão limitados ao mailbox. A fixture Tcl rejeita endpoints ausentes ou ambíguos, incluindo as cópias `~DUPLICATE` que `get_registers` pode incluir implicitamente. Estes testes não demonstram os atrasos dos caminhos completos após o fit; falta verificar muxes, todos os cantos relevantes e os relatórios finais.

## Testes reproduzíveis

```sh
python3 -B llapi/tests/run_tests.py \
  --iverilog /caminho/iverilog \
  --output /caminho/novo-diretorio-de-relatorios
```

O runner precisa de Python 3, Tcl e `vvp` ao lado de `iverilog`. O diretório de saída tem de estar vazio. Guarda logs, 123 hashes de fontes e `VALIDATION.json`, e devolve erro perante qualquer falha.

A série completa passou 11 grupos: preservação das fontes, 49 estados do Guide, 245 763 verificações de perfis/IDs/remaps, 12 288 fixtures dos percursos nativos, mailbox com dois relógios, transporte serial completo com dois relógios do core, ACK0/ACK1 e inventário CDC. Os peers de teste comunicam pelos pinos do motor e exercitam duas portas, mudança de identidade, P2 isolado, USB5, truncação, timeout, OSD, reset e reativação. Os testes não simulam a máquina completa de CD/áudio e não substituem um ensaio físico.

## Compilação seguinte

O contrato nativo mantém QPF 17.0, QSF **17.0.2 Standard Edition**, temperaturas −40 a 100 °C e seleção `sys/pll_q17.qip`. Ainda não foi escolhido nem acrescentado um workflow de compilação para este candidato. O QSF desativa multicorner automático; a futura receita terá de o executar separadamente e conservar os relatórios originais de `sys/sys_top.sdc`, `TurboGrafx16.sdc` e `llapi/constraints.sdc`.

Antes da compilação/publicação, deve voltar a verificar-se o último commit oficial. O plano físico está em [HARDWARE-TEST.pt.md](HARDWARE-TEST.pt.md). Só relatórios reais permitem classificar um RBF; o presente candidato não tem aprovação física nem está promovido para a pasta validada.
