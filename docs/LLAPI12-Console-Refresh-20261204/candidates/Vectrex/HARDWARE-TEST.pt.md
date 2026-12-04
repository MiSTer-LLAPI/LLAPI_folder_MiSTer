# Vectrex LLAPI 1.2 — ensaio físico pendente

Este plano só se aplica depois de existir um RBF experimental ligado a um
commit e a relatórios Quartus revistos. A simulação não concluiu estes ensaios.
O cabo Vectrex foi confirmado pelo utilizador; modelo do adaptador e firmware
ainda devem constar da ficha do ensaio.

## Identificação a registar

| Campo | Resultado |
|---|---|
| Adaptador, revisão e ligação (BlisSTer ou GPA/level shifter) | Pendente |
| Firmware do adaptador | Pendente |
| Cabo e comando Vectrex, um ou dois exemplares disponíveis | Pendente |
| SDRAM instalada, pelo menos 32 MB segundo upstream | Pendente |
| MiSTer Main e nome/SHA-256 do RBF experimental | Pendente |
| Commit de fonte e referência dos relatórios de compilação | Pendente |
| Programa/jogo usado para observar resposta analógica | Pendente |

## Uma porta

1. Começar com ambos os Inputs em USB e registar o funcionamento nativo de
   botões, analógicos, Pause e View disponíveis por USB. Escolher manualmente
   **P1 Input → Vectrex LLAPI**, mantendo P2 em USB.
2. No comando P1, mover apenas X: extremo esquerdo, posições intermédias,
   centro e extremo direito. Confirmar resposta contínua e ausência de
   movimento em Y. Repetir apenas Y para baixo/centro/cima, confirmando a
   polaridade no jogo com orientação de vídeo Normal.
3. Soltar o joystick após cada extremo. Confirmar centro estável, sem uma
   direção digital extrema. Registar mínimos, máximos e centro se o programa
   de teste os expuser; não pressupor que o curso mecânico ocupa 0–255.
4. Verificar os quatro botões separadamente e combinações conhecidas. Cada
   botão deve manter a função 1–4; a integração não acrescenta atalhos entre
   esses botões. Confirmar Pause/View USB enquanto LLAPI está ativo.
5. Abrir o OSD: o Guide deve mostrar a observação **anterior à abertura**,
   sem alterar o perfil. Fechar o menu e confirmar recuperação após um novo
   relatório. Se o comando for retirado durante o menu, não interpretar o
   Guide retido como deteção atual.
6. Com o USB em repouso, retirar o comando enquanto um eixo e um botão estão
   ativos. Confirmar libertação após o timeout e fallback USB sem input preso.
   Voltar a ligar e confirmar ambos os eixos e botões. Repetir após OSD e
   reset do core; mudar temporariamente o Input para USB e de novo para
   Vectrex, sem reutilização de um relatório invalidado.

## Duas portas

1. Quando houver dois conjuntos disponíveis, escolher Vectrex LLAPI para
   P1/P2. Repetir centro, extremos, polaridade e quatro botões em cada porta.
   Manter direções opostas e botões distintos simultaneamente para confirmar
   independência e ausência de troca de jogadores/eixos.
2. Retirar e voltar a ligar primeiro P1 e depois P2, deixando o outro comando
   em movimento. O outro jogador deve continuar a funcionar e os Inputs
   escolhidos devem permanecer iguais.
3. Com software compatível, selecionar **System → Port 2 → VecVoice**.
   Confirmar fala e P1 operacional; LLAPI P2 deixa de substituir o joystick
   virtual enquanto VecVoice está selecionado. Pause/View USB continuam
   disponíveis. Regressar a Joystick e confirmar recuperação de P2 com o
   perfil anteriormente escolhido.
4. Gravar/reabrir as definições. Alterar e copiar os perfis visuais Custom 1/2
   através dos controlos nativos e confirmar que os dois Inputs escolhidos
   e as definições visuais permanecem independentes.

Registar **passou / falhou / não ensaiado**, resultado observado e reprodução
para cada passo. Centro, polaridade, independência, recuperação ou fala
incorretos mantêm o candidato experimental. O destino previsto é
`_SNAC+LLAPI Enhanced/_Experimental`; estes resultados não autorizam promoção
automática para a pasta validada.
