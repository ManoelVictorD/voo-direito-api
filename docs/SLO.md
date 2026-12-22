# SLO do voo-direito-api

Serviço medido: a demonstração pública no GitHub Pages
(https://manoelvictord.github.io/voo-direito-api/, painel de embarque
que roda no navegador) e a API auto-hospedada (`GET /health`,
`GET /v1/assistencia`) com os direitos do passageiro pelas regras
vigentes da ANAC.

## Alvos (SLO)

- **Disponibilidade da demonstração: 99,5%** das verificações horárias
  do workflow `uptime.yml` em janela móvel de 30 dias.
- **Resposta da API correta e rápida: 99,9%** das consultas válidas a
  `/v1/assistencia` respondem com a assistência da regra vigente para
  as horas de espera informadas, com p95 de até 800 ms na hospedagem
  do operador. Responder pela regra antiga é erro de correção e conta
  contra este alvo, mesmo com HTTP 200.
- **Frescor da regra:** o workflow `atualiza-dados.yml` vigia a base de
  regras; dado vencido falha alto e bloqueia release, porque direito
  desatualizado apresentado como vigente é o defeito central que este
  projeto existe para evitar.

## Error budget

Error budget de disponibilidade: 0,5% da janela, no máximo 3 sondas
horárias falhas em 30 dias (cerca de 3,6 h). Error budget de correção:
0,1% das consultas válidas. Metade de qualquer um queimada em 7 dias
congela funcionalidade nova; estourar, ou publicar regra errada, aciona
o procedimento de ROLLBACK de `docs/ROLLBACK.md`: reverter para a
release anterior boa, republicar o Pages, conferir a demonstração e
uma consulta conhecida de `/v1/assistencia` antes de liberar de novo.

## Medição e revisão

Disponibilidade pelo histórico do `uptime.yml`; correção e frescor,
pela suíte e pelo `atualiza-dados.yml`. Mês sem sonda é SLO não
comprovado. Revisão a cada mudança de regra da ANAC e a cada release
maior.
