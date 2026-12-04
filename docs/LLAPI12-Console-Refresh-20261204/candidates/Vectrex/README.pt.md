# Vectrex LLAPI 1.2 — candidato de fonte

Este pacote conserva a integração preparada para revisão. **Ainda não foi
compilado em Quartus, não gerou RBF e não foi acrescentado ao Update All.**
O cabo Vectrex foi confirmado pelo utilizador; modelo/revisão do adaptador,
firmware e resultados físicos continuam pendentes.

## Base e conteúdo

- Upstream: [MiSTer-devel/Vectrex_MiSTer, `33a82999`](https://github.com/MiSTer-devel/Vectrex_MiSTer/tree/33a82999e2ffaede20e50693db469bf9b0f57705), confirmado como master em 4 de dezembro de 2026 antes desta publicação documental.
- Commit local do candidato: `d8612f8538111d60fedd66938c3c47a67ccfccf2`.
- Árvore completa do candidato: `dea65aa020024d2752409f06d2c9aa87222e2b38`.
- [Patch completo](Vectrex-LLAPI12-candidate.patch), com o commit base explícito, e [proveniência/revisão](SOURCE-REVIEW.json).
- [Resultado funcional](validation/functional-final/VALIDATION.json) e [plano de ensaio físico](HARDWARE-TEST.pt.md).

A comparação de todas as entradas Git existentes conserva **191 entradas
nativas idênticas**. Só `Vectrex.sv` e `files.qip` mudam entre os ficheiros
nativos; são acrescentados 18 ficheiros em `llapi/`, incluindo RTL, testes,
constraints e documentação. Máquina, renderizador, VecVoice, resolução das
definições, clocks e SDC/QSF nativos permanecem na base fixada.

## Comportamento implementado

A escolha é manual e independente para os dois jogadores; a deteção não
muda o perfil. Ambos começam em USB.

| Perfil | Movimento | Quatro botões |
| --- | --- | --- |
| USB | Percurso nativo | Mapa USB nativo |
| Vectrex LLAPI | X/Y contínuos; exige ID 5 | Botões físicos 1–4, bits raw 0–3 |
| Analog raw LLAPI | X/Y contínuos do relatório | Primeiros quatro bits raw, sem promessa de mapa específico de outro modelo |
| Digital raw LLAPI | Apenas HAT estrito | Primeiros quatro bits raw; não converte os eixos em direções |

Os bytes X/Y 4/5 usam a convenção centro 128, convertida para signed; a
inversão Y permanece apenas na expressão nativa. A resposta física e os
limites mecânicos ainda precisam de ensaio. Há snapshots atómicos por porta,
fallback para o mesmo jogador USB e preservação de Pause/View USB. VecVoice
mantém o percurso nativo de P2. Um único mux controla USER I/O.

O Guide informa sobre o relatório recebido **antes de abrir o OSD**, quando
a comunicação fica em pausa; não apresenta essa observação como deteção ao
vivo ou prova de compatibilidade. As escolhas de input persistem nos bits
52–53/116–117, com um teste que rejeita alterações upstream que ocupem esses
bits.

## Aplicação reproduzível

Numa checkout limpa de `MiSTer-devel/Vectrex_MiSTer`, com o patch guardado
fora da checkout:

```sh
git switch -c feature/llapi12-vectrex-candidate 33a82999e2ffaede20e50693db469bf9b0f57705
git am /caminho/Vectrex-LLAPI12-candidate.patch
git rev-parse HEAD^{tree}
```

A árvore deve ser `dea65aa020024d2752409f06d2c9aa87222e2b38`. O SHA do novo
commit pode diferir por causa dos metadados do committer. A reaplicação foi
verificada num índice Git isolado: `read-tree` da base, `apply --cached
--check`, aplicação e comparação exata da árvore inteira. Não depende de
copiar ficheiros soltos nem de obter um binário antigo.

Com Icarus Verilog e Tcl disponíveis:

```sh
python3 llapi/tests/run_tests.py --output /caminho/relatorio-novo
```

O argumento `--iverilog /caminho/iverilog` permite indicar o simulador.
**Passaram 10 suites/guards**, incluindo os 256 valores de cada eixo, ordem
dos botões, centro/polaridade Y nativos, persistência de ambos os perfis,
duas relações de clocks, comunicação série completa, atomicidade, timeout,
reconexão, OSD/Guide, USB e VecVoice. O JSON conserva os hashes das fontes
ensaiadas; estes foram reconfirmados contra o commit final.

## Limites e próximo passo

Não há workflow de build neste candidato. O projeto nativo declara Quartus
**17.0.2 Lite Edition**. Antes de compilar, consultar novamente o master
oficial e integrar qualquer alteração nova, depois escolher a toolchain
correta e conservar logs, relatórios e proveniência. As 70 restrições de
rede CDC não constituem aprovação física completa; timing, CDC físico e
hardware permanecem por validar.

O destino de um futuro RBF experimental é
`_SNAC+LLAPI Enhanced/_Experimental`. Esta publicação contém apenas fontes
e documentação: não muda catálogos, instaladores nem cores existentes.
O plano físico começa com uma porta e só passa a duas quando houver dois
conjuntos de comando/cabo/adaptador disponíveis.
