# PC Engine / TurboGrafx-16 LLAPI 1.2 — ensaio físico pendente

Executar depois de existir um RBF experimental associado a um commit e a relatórios Quartus revistos. Estes passos ainda não foram ensaiados em hardware.

## Registo do equipamento

Registar modelo/revisão/firmware do adaptador LLAPI, cabo exato e comando físico, SDRAM, versão do MiSTer Main, nome e SHA-256 do RBF, commit e relatórios de compilação. PC Engine e TurboGrafx-16 usam cabos/conectores distintos; confirmar o conjunto realmente disponível antes do ensaio. A disponibilidade de um perfil no menu não confirma a posse desse comando ou cabo.

## Percursos principais

1. Começar com P1/P2 Input em USB, USER I/O em Off e Special em None. Confirmar os botões nativos e, com software apropriado, Turbo Tap e cinco comandos USB.
2. Escolher manualmente um perfil que corresponda ao comando ligado à porta 1. Manter a porta 2 em USB. Verificar I/II/Select/Run e cada direção, incluindo diagonais. Usar Controller → 2 Buttons ou 2 Turbo conforme o ensaio; confirmar que a deteção não altera esta opção nem o perfil físico.
3. Com PC Engine 6B disponível, selecionar manualmente o respetivo perfil e Controller → 6 Buttons. Verificar III/IV/V/VI separados e combinados. Alternar o Controller nativo entre seis e dois botões, verificando a correção upstream dessa transição. Repetir após abrir/fechar OSD e reset.
4. Nos perfis PC Engine, verificar o remap III Normal/Run/Select de P1. A função substituída deve responder a III, sem continuar a responder ao seu botão físico antigo. A função III fica libertada. Repetir em P2 e confirmar que a escolha de uma porta não muda a outra. Guardar/reabrir as definições.
5. Abrir Controller Guide. Confirmar a identidade observada antes da abertura do OSD. Escolher deliberadamente um perfil nomeado incompatível: o Guide mantém a identidade real, o perfil escolhido mantém-se e os comandos USB ficam disponíveis.
6. Testar cada perfil alternativo para o qual existam cabo e comando. Conferir o mapa publicado; em Saturn, verificar Select no bit bruto 9. Tratar Generic raw como mapa explícito, sem presumir compatibilidade integral de modelos não ensaiados.

## Duas portas, USB e recuperação

1. Com dois conjuntos disponíveis, escolher os perfis P1/P2 e manter direções/botões distintos simultaneamente. Confirmar jogadores independentes. Retirar P1: P2 deve continuar no jogador 2 e USB1 passar ao jogador 1. Retirar P2: os cinco USB regressam à ordem nativa.
2. Confirmar que um comando LLAPI ligado em repouso não deixa passar botões USB no mesmo jogador. Repetir com apenas P2 LLAPI, verificando a distribuição USB1/LLAPI2/USB2/USB3/USB4.
3. Retirar um comando enquanto mantém direção e botão. Confirmar libertação após timeout, sem input preso. Voltar a ligar e confirmar resposta apenas a relatórios novos. Repetir com OSD aberto, reset e passagem temporária do perfil para USB.
4. Verificar a combinação OSD herdada Down + bit bruto 5 + bit bruto 0; repetir com os remaps III, sem desencadear ações de CD/backup RAM.

## Periféricos e funções nativas

1. Com perfis LLAPI guardados, ativar USER I/O → SNAC. Confirmar o percurso SNAC e ausência de atividade LLAPI concorrente. Ao voltar a Off, confirmar recuperação com um relatório novo.
2. Ensaiar Mouse, Pachinko e XE-1AP apenas quando o periférico estiver disponível. Cada modo Special deve conservar o percurso nativo e suspender LLAPI; regressar a None conserva os perfis e recupera após dados novos.
3. Confirmar jogos HuCard e CD, áudio/VU Meter, carregamento, reset, backup RAM e Turbo Tap. Evitar formatação de backup RAM que contenha dados a preservar; este plano não exige essa ação.

Para cada passo, registar **passou / falhou / não ensaiado**, observação e reprodução. Resultados incompletos ou incorretos mantêm o candidato em `_SNAC+LLAPI Enhanced/_Experimental`; não existe promoção automática para `_Console`.
