# Changelog

## [Não lançado]

### Adicionado
- Elevações ESP-01–21 aplicadas (2026-12-18): molde universal de especialistas, catálogo de boas práticas por disciplina, release fechada com SBOM/atestação, acessibilidade de teclado e transversal de repositório.

## Correções — 2026-12-18 (fechamento ESP-01–07)

- **Produção não serve mais webhook sem assinatura**: `VOO_WEBHOOK_SECRET`
  passou a ser exigido em produção (mesma trava fail-closed da
  `VOO_API_KEY`) e as rotas `/v1/webhook/regras` e `/v1/webhook/validar`
  recusam com 503 sem segredo em qualquer ambiente — antes `/regras`
  devolvia eventos com `assinado: false`.
- **`Config` construído direto deriva `docs` do ambiente**: produção e
  homologação nascem sem `/docs`/OpenAPI por padrão também fora de
  `Config.do_ambiente()`; explícito do operador continua mandando.
- **`docs/ESPECIALISTAS.md` realinhado ao ROSTER ESP-01–21** (estava com
  ESP-01="Arquitetura" e ESP-06="Direito do consumidor"): evidências do
  nascimento preservadas na disciplina certa, vereditos reais da rotação
  ESP-01–07 de 18/12/2026 registrados sem inventar aprovação (ESP-01
  segue NÃO PASSA de registro; ESP-07 com ressalva de alvo de toque).

## 1.0.0 — 2026-12-18 (nascimento)

- API livre dos direitos do passageiro por hora de espera sob as novas regras
  da ANAC (Res. 400/2016 + 813/2026 + 819/2026 + 280/2013): informação,
  alimentação a partir de 2h, hospedagem/traslado a partir de 4h com pernoite,
  reembolso de despesas comprovadas em até 7 dias, reacomodação/reembolso,
  assistência prioritária e bagagem — cada direito com norma, vigência, fonte
  e data; comunicação gratuita após 1h marcada como direito extinto.
- OpenAPI completo, cache com ETag, rate limit, validação estrita, auditoria
  sem dado pessoal, webhook de mudança de regra assinado e validável.
- Demo/Pages interativa em painel de embarque split-flap (azul petróleo +
  coral de amanhecer), mesmo núcleo de regras no navegador.
- Nascimento completo: testes (unidade, integração HTTP, contrato,
  adversariais, fuzz, snapshot, performance), cobertura com limiar, mutação
  dirigida, axe, regressão visual 3 viewports, console silencioso, frescor de
  dados e CI bloqueante completo. Canário A49 plantado (ver `THREAT-MODEL.md`).
