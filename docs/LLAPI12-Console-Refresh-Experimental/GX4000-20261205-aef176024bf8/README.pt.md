# Consolas LLAPI 1.2 — builds experimentais

Destino: `_SNAC+LLAPI Enhanced/_Experimental`. Os clássicos e os builds anteriores permanecem disponíveis.

| Core | Variante | Compilação e timing | Fonte | Run |
| --- | --- | --- | --- | --- |
| GX4000 | gx4000-fork | passou | [f379c20d](https://github.com/MiSTer-LLAPI/GX4000_MiSTer/commit/f379c20de4630031ba55635d766306dd2891df76) | [47522102254](https://github.com/MiSTer-LLAPI/GX4000_MiSTer/actions/runs/47522102254) |

**Validação física de CDC e hardware pendente. Nenhum build deste pacote é declarado estável.** Os resultados de timing são os originais; um RBF gerado não representa aprovação de timing. Os ZIPs Actions, comprovativos API e fontes são preservados sem alterar os resultados. O manifest fixa SHA do core/upstream, variante, ferramenta, artefactos, hashes e limitações.

## GX4000

Este pacote fixa a revisão upstream `665977e7cb7304fe68ea62bdd758af6640b48573`, confirmada pela última verificação CI em 2026-12-05 às 13:02:43 UTC. Durante a compilação, o fork avançou três commits até `c35123770dce84742f628c3f91260860098c8e2d`; estes commits não estão incluídos. As correções posteriores abrangem cartuchos CRO válidos com preenchimento ou tamanho ímpar, limites de contentores malformados e avisos OSD, e ficam para uma atualização seguinte. A observação pós-build mantém `current_latest=false`; os recibos CI originais não foram alterados.

Abrir GX4000_LLAPI12_Experimental_20261205.mgl: aplica Hardware → Plus model → GX4000 depois da configuração guardada, durante o arranque com reset. Abrir diretamente o RBF usa a configuração guardada; sem configuração, Plus model fica Off/CPC.

O MGL e o RBF aparecem como itens selecionáveis distintos. Na apresentação normal do Main, o MGL conserva a data no nome e o RBF não; selecionar explicitamente o MGL para iniciar como GX4000.

O lançador mantém games/Amstrad para os jogos e usa a identidade de configuração GX4000_LLAPI12_Experimental, sem a data. O nome físico do CFG pode incluir o sufixo de versão do core.

A semântica do lançador foi revista no Main oficial 6e943e565776eef92f198bf2d60fae41c66c1cf7, sem exigir um fork. A versão instalada e o comportamento em hardware permanecem por verificar.

LLAPI 1.2 ativo por defeito, com «LLAPI 1.2 - Default On» no OSD. Perfis manuais em LLAPI Inputs (página 7); Guide informativo na página 8, sem alterar a seleção.

A compatibilidade CPC/Plus/GX4000 do fork permanece incompleta. A ordem física Fire 1/Fire 2 continua por confirmar; existe uma opção de troca. O perfil raw rejeita ID 0 (Atari 2600). CDC físico, comandos e adaptadores reais permanecem por validar.
