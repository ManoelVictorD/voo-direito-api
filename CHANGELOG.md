# Changelog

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
