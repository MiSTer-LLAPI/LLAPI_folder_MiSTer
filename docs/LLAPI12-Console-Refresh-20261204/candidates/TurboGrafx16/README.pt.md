# TurboGrafx16 — fontes da atualização LLAPI 1.2

**Candidato de fontes com upstream atualizado e 11 grupos funcionais aprovados. Sem novo RBF, compilação Quartus ou ensaio físico.** A fonte está publicada como patch reproduzível neste diretório. O conector recusou a escrita no repositório do core; ainda não foi criado um ramo ou PR remoto dessa integração.

## Bases e conteúdo

- Upstream oficial: [`827d45f4`](https://github.com/MiSTer-devel/TurboGrafx16_MiSTer/tree/827d45f45799b8ab3a536510847f2108a92e81bd), cinco commits integrados, incluindo a correção da transição de seis para dois botões e o VU Meter.
- Port LLAPI anterior: [`28c46a25`](https://github.com/MiSTer-LLAPI/TurboGrafx16_MiSTer/tree/28c46a2550f4268bc61d009af12a96b8f2955181).
- Merge local: `767defc31e1e90fa0ebe7b327ba451d59df97702`, pais `28c46a2550f4268bc61d009af12a96b8f2955181` e `827d45f45799b8ab3a536510847f2108a92e81bd`.
- Árvore completa revista: `37da343d0b9e7e03380e38c3a8d431c836ae2a72`.
- [Patch de fontes](TurboGrafx16_LLAPI12_source.patch): 176096 bytes; SHA-256 `3af53617b9f4eb133dcb88f843217f286fbabfd2ec8928b369d5fefb0ece59d6`.

Os perfis USB, PC Engine 2B/6B, Mega Drive, Saturn e Generic raw são escolhidos manualmente por porta. O Controller Guide só informa. Conservam-se os cinco lugares USB, o remap III de P1 e uma seleção independente de P2. SNAC, Mouse, Pachinko e XE-1AP mantêm os percursos nativos. A escolha física LLAPI e o Controller nativo de dois/seis botões são independentes.

Ver [integração e mapas](INTEGRATION.pt.md), [proveniência](UPSTREAM.json), [revisão e prova de reaplicação](SOURCE-REVIEW.json), [recibo funcional](validation/functional-first/VALIDATION.json), [revisão independente](validation/INDEPENDENT_REVIEW.json) e [plano de ensaio](HARDWARE-TEST.pt.md). A revisão independente identifica um limite específico: o cenário serial não remapeia III em P2; a ligação P2 foi inspecionada e o decoder comum foi testado com todos os valores.

## Reproduzir a árvore

Num checkout descartável do repositório LLAPI, obter ambos os commits e guardar o patch fora do checkout. Os comandos abaixo não devem ser usados sobre trabalho não guardado. Substituir `/caminho/TurboGrafx16_LLAPI12_source.patch` pelo ficheiro descarregado.

```sh
git clone https://github.com/MiSTer-LLAPI/TurboGrafx16_MiSTer.git tg16-review
cd tg16-review
git fetch https://github.com/MiSTer-devel/TurboGrafx16_MiSTer.git 827d45f45799b8ab3a536510847f2108a92e81bd
git checkout -b review-llapi12 28c46a2550f4268bc61d009af12a96b8f2955181
git apply --index --binary /caminho/TurboGrafx16_LLAPI12_source.patch
git checkout 827d45f45799b8ab3a536510847f2108a92e81bd -- releases/TurboGrafx16_20260603.rbf
git write-tree
```

O último comando deve devolver `37da343d0b9e7e03380e38c3a8d431c836ae2a72`. A release 20260603 acrescentada pelo último checkout é um objeto **oficial já existente**, de blob `99e9c67d15fe58737377a95820887b26ef5efbd5`; não é um novo build LLAPI. Os RBFs históricos do legado são mantidos. A prova automatizada em índice temporário confirmou esta árvore completa sem incluir dados binários no patch.

Para materializar os dois pais como um merge local, depois da verificação pode usar `git commit-tree` com `-p 28c46a2550f4268bc61d009af12a96b8f2955181 -p 827d45f45799b8ab3a536510847f2108a92e81bd` e a árvore acima. A identidade/timestamp do commit local podem diferir; o conteúdo é identificado pela árvore.

Os binários novos desta migração, quando existirem e forem revistos, destinam-se a `_SNAC+LLAPI Enhanced/_Experimental`. Este diretório de documentação não adiciona entradas ao Update All.
