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
