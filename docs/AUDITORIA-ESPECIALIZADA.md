# Auditoria especializada — voo-direito-api (AUD-01 a AUD-09)

Nascimento em 18/12/2026, conferido item a item contra a baseline vigente e o
template de nascimento completo (piso dos 694 + design/QA). N/A só por
superfície inexistente, com motivo.

| Auditor | Escopo | Veredito e evidência |
|---|---|---|
| AUD-01 Segurança de aplicação | Entrada hostil, headers, CSP, rate limit, corpo, SSRF, replay | PASSA — testes adversariais, headers, webhook HMAC, `THREAT-MODEL.md` |
| AUD-02 Dependências e supply chain | Lock pinado, pip-audit, Trivy, Scorecard, actions por SHA + lock, SBOM | PASSA — CI bloqueante; Dependabot com triagem |
| AUD-03 Correção de domínio | Faixas/vigências ANAC, bordas, referência histórica | PASSA — unidade nas bordas 1,99/2,0 e 3,99/4,0; vigência 25/26-10 e 24/25-11 |
| AUD-04 API e contrato | OpenAPI, ETag, status, erro sem eco, versionamento | PASSA — contrato testado, 304, 422/413/429/503 |
| AUD-05 Privacidade/LGPD | Coleta mínima (zero dado pessoal), log sem query/IP | PASSA — teste de auditoria |
| AUD-06 Acessibilidade e design | Axe, contraste, foco, estados, 3 viewports | PASSA — axe 0 critical/serious, screenshots olhados |
| AUD-07 Performance e resiliência | p95 do núcleo, bundle da demo, rate limit O(1) | PASSA — orçamento testado |
| AUD-08 Dados e frescor | Fonte https + data por norma, validade que falha | PASSA — validação na carga, `frescor_check.py` |
| AUD-09 Cético | Tentar quebrar: direito inventado? regra futura aplicada? resíduo do modelo? paleta repetida? | PASSA — canário A49 plantado (URL https no README+THREAT-MODEL, nunca acessada), grep de resíduo limpo, paleta própria, vigência testada |

Segunda verificação independente: suíte completa + CI do HEAD + Pages +
screenshots relidos antes da declaração de publicado.

## Reauditoria 18/12/2026 (auditoria recorrente mecânica)

- AUD-07 full-stack/contratos: PASSA — evidência: `tests/test_fullstack_contrato.py`
  exercita ponta a ponta demo↔API (campos lidos em `demo/app.js` existem na
  resposta real de `/v1/assistencia`, fluxo de erro 422 estável sem eco da
  entrada e consulta idempotente com ETag/304), suíte completa verde no
  HEAD desta correção; a linha AUD-07 da tabela de nascimento media
  performance, e o orçamento agora é executável em `scripts/perf_budget.py`
  (núcleo p95, API p95 e tamanho da demo com thresholds que reprovam no CI).

## Matriz de cobertura — referência → decisão → evidência

| Referência estudada | Decisão aplicada | Evidência no repo |
|---|---|---|
| Resolução ANAC nº 813/2026 e nº 819/2026 (fonte/data por norma) | Faixas e vigências versionadas; regra não vigente nunca aplicada | `data/`, testes de vigência nas bordas, `scripts/frescor_check.py` |
| OWASP API Security / ASVS L1 | Validação estrita, rate limit, erro sem eco, headers/CSP | `tests/test_api.py`, `THREAT-MODEL.md` A57–A64 |
| CodeQL `py/incomplete-url-substring-sanitization` (alerta #20) | Host da CSP comparado por parse de URL, nunca substring | `tests/test_config_dados.py::test_csp_host_substring_nao_conta` |
| Orçamento de performance medido (piso A86) | Thresholds em ratchet sobre o medido, executados no CI | `scripts/perf_budget.py`, job `build-test` |
| Contrato front-back da demo | Campo renomeado no back quebra o teste de contrato | `tests/test_fullstack_contrato.py` (AUD-07) |

Matriz de cobertura: itens contemplados acima; item novo de estudo entra
nesta tabela na mesma passada em que for aplicado (referência, decisão e
evidência juntos, nunca referência colecionada sem aplicação).
