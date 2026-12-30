# Consolas LLAPI 1.2 — builds experimentais

Destino: `_SNAC+LLAPI Enhanced/_Experimental`. Os clássicos e os builds anteriores permanecem disponíveis.

| Core | Variante | Compilação e timing | Fonte | Run |
| --- | --- | --- | --- | --- |
| Vectrex | normal | passou | [1c6f95dd](https://github.com/MiSTer-LLAPI/Vectrex_MiSTer/commit/1c6f95dd0c83c9d7f04e769d5f9d7a0ab103fadd) | [47503534298](https://github.com/MiSTer-LLAPI/Vectrex_MiSTer/actions/runs/47503534298) |

**Validação física de CDC e hardware pendente. Nenhum build deste pacote é declarado estável.** Os resultados de timing são os originais; um RBF gerado não representa aprovação de timing. Os ZIPs Actions, comprovativos API e fontes são preservados sem alterar os resultados. O manifest fixa SHA do core/upstream, variante, ferramenta, artefactos, hashes e limitações.

## Vectrex

LLAPI 1.2 ativo por defeito, com a indicação «LLAPI 1.2 - Default On» no OSD.

Build com seed 2 e duas transformações equivalentes verificadas no scaler: comparação do contador vertical e cálculo modular horizontal. Os 12 casos funcionais e as cinco categorias de timing nativo/multicorner passaram.

Cada porta permite selecionar Vectrex LLAPI, USB, Analog raw LLAPI ou Digital raw LLAPI. O Guide apresenta a presença do último report; não altera o perfil manual.

A seleção VecVoice conserva o caminho nativo da segunda porta. CDC físico, comandos e adaptadores reais permanecem por validar.
