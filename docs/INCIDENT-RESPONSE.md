# Resposta a incidentes — voo-direito-api

1. **Regra ANAC mudou**: atualizar `data/regras-anac.json` (norma, vigência,
   fonte, data), `data/frescor.json`, núcleo se a faixa mudar, testes de borda
   e snapshot; publicar e conferir CI/Pages.
2. **Frescor vencido no CI**: revisar a fonte oficial, registrar nova data —
   nunca só empurrar a validade sem conferir a norma.
3. **Vulnerabilidade reportada**: reproduzir com teste, corrigir, rodar a
   suíte completa e o CI, registrar no `CHANGELOG.md` (ver `SECURITY.md`).
4. **Pages fora do ar**: workflow de uptime abre issue; checar o deploy e o
   gate de console antes de republicar.
5. **Segredo vazado**: rotacionar `VOO_API_KEY`/`VOO_WEBHOOK_SECRET` no
   ambiente (nunca no repositório) e auditar o histórico com Gitleaks.
