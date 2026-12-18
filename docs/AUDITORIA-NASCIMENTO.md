# Auditoria de nascimento — voo-direito-api (18/12/2026)

Checklist repassado item a item (regras do programa + baseline vigente +
template de nascimento completo) antes da declaração de publicado:

- Dor real e diferenciação: primeira alta temporada sob Res. 813/819-2026;
  responde "o que exigir quando já atrasou" (não é hora de chegar).
- Interface demo real testável, identidade split-flap própria, tokens +
  `docs/DESIGN.md`, estados completos, dados extremos sem quebrar layout.
- README pt-BR com exemplo real de chamada/resposta; MIT; aviso educativo.
- Testes: unidade, integração HTTP, contrato OpenAPI, adversariais, fuzz,
  snapshot, CLI, demo, performance p95; cobertura com limiar; mutação break.
- Axe + regressão visual 1440×900/768×1024/390×844 com baselines versionadas
  e screenshots olhados; console silencioso provado; frescor que falha ao
  vencer; sem HTML injetado com lint; UI ≤ 800 linhas.
- CI do padrão do programa: actions por SHA + lock, permissões mínimas,
  `persist-credentials: false`, timeouts, CodeQL, secret-scan, Scorecard,
  dependency-review, zizmor, agendados (fuzz, uptime, ZAP, atualiza-dados).
- Canário A49: plantado em 18/12/2026, URL https idêntica no README e no
  THREAT-MODEL, nunca acessada; `canary-trava` confere por leitura.
- Settings relidos após publicar: descrição, homepage, topics, Pages por
  workflow, PVR, Dependabot, secret scanning + push protection, branch
  protection estrita sem PR obrigatório, force-push bloqueado.
