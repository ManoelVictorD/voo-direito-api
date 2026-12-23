# Runbook de operação: voo-direito-api

Superfície: API local e livre dos direitos do passageiro por hora de espera, com demonstração pública no GitHub Pages e serviço auto-hospedado por Docker ou CLI (`voo-direito-api servidor --porta 8000`). Saúde em `GET /health` e consulta em `GET /v1/assistencia`. Regras versionadas em `data/regras-anac.json` com norma, vigência, fonte e data.

Este runbook é o procedimento de incidente deste projeto (ESP-20,
observabilidade e incidente), derivado do README, dos workflows, de
`docs/SLO.md`, de `docs/ROLLBACK.md` e da resposta a incidente do
próprio repositório. O objetivo de disponibilidade e o orçamento de
erro estão em `docs/SLO.md`. Canário A49: nunca acessar.

## Sintomas e primeiros sinais

- Demo fora do ar ou API sem responder em `/health`.
- Direito errado para a hora de espera, por exemplo regra antiga aplicada no lugar da vigente.
- Frescor vencido no CI ou webhook de mudança de regra sem assinatura conferível.

## Onde olhar: logs, métricas e health

- Actions: `uptime.yml` de hora em hora, `pages.yml`, `ci.yml`, `atualiza-dados.yml` e `zap.yml`.
- Saúde: `GET /health` fica fora do limite de requisições para o healthcheck do orquestrador.
- Local: `python -m pytest -q` e a CLI sem servidor para conferir o mesmo caso.
- Alerta nunca fecha por silêncio: só fecha com a recuperação
  verificada ao vivo, do mesmo jeito que quem usa veria.

## Diagnóstico passo a passo

1. Confira o caso pela CLI e pela API: divergência isola transporte; igualdade com erro isola regra ou dado.
2. Confira `data/regras-anac.json` e `data/frescor.json` contra a norma vigente citada com fonte e data.
3. Se a demo falha, compare o ultimo `pages.yml` verde com o HEAD publicado.
4. Registre HEAD, espera em horas, pernoite, resposta obtida e esperada.

## Mitigação

- Regra mudou: atualize `data/regras-anac.json`, `data/frescor.json`, o nucleo se a faixa mudar, testes de borda e snapshot; publique e confira CI e Pages, como manda `docs/INCIDENT-RESPONSE.md`.
- Publicação quebrada: rollback para a última versão boa.
- Nunca ajuste faixa sem norma, vigência e fonte registradas.
- Contenha antes de corrigir a causa: serviço de pé com a última
  versão boa vale mais que diagnóstico rápido com o serviço fora.

## Rollback

O procedimento completo está em `docs/ROLLBACK.md`. Resumo de
incidente: identifique a última release ou tag boa, restaure o
artefato dela sem tocar dado de usuário, verifique a superfície ao
vivo e a suíte verde, e só entao investigue a versão quebrada fora
do ar. Rollback não é correção: a causa volta como item rastreado
com teste de regressão antes de republicar.

## Alerta por taxa de queima do orçamento de erro

O orçamento de erro mensal é o de `docs/SLO.md`. Taxa de queima de
14,4x em janela de 1 h com confirmação de 5 min é página imediata:
o orçamento do mês acaba em cerca de 2 dias nesse ritmo. Taxa de
6x em janela de 6 h com confirmação de 30 min é alerta no mesmo
dia: o orçamento acaba em cerca de 5 dias. Queima lenta abaixo
disso entra como item rastreado com dono e prazo, nunca como ruído
ignorado.

## Escalação

Mantenedor Manoel Victor Duarte. Problema por issue com template; segurança pelo relato privado do GitHub em `SECURITY.md`, nunca issue pública com detalhe explorável.

## Pós-incidente

Registre linha do tempo, causa raiz, impacto e a correção com teste
de regressão que reprova sem ela. Atualize `CHANGELOG.md` quando o
comportamento publicado mudou e este runbook quando o procedimento
aprendido for diferente do escrito. Feche só com a recuperação
verificada ao vivo e a suíte verde no HEAD final.
