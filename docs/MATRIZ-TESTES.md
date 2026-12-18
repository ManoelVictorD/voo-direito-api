# Matriz de testes — voo-direito-api

| Camada | Onde | O que prova |
|---|---|---|
| Unidade | `tests/test_direitos.py` | Faixas 2h/4h nas bordas exatas, pernoite, reembolso 7 dias, cancelamento/embarque negado, PCD, bagagem, vigências 813/819, entrada inválida |
| Integração HTTP | `tests/test_api.py` | App real via TestClient: rotas, ETag/304, headers, rate limit 429, API key, webhook assinado/validado, corpo gigante 413 |
| Contrato | `test_openapi_contrato` | OpenAPI lista todas as rotas e parâmetros de `/assistencia` |
| Adversarial | parametrizados 422 | NaN/inf, negativo, texto hostil sem eco, data inválida, tipos errados |
| Fuzz | `fuzz/fuzz_target.py` (Atheris, workflow agendado) | Entrada arbitrária nunca quebra o núcleo nem devolve direito sem fonte |
| Snapshot | `tests/snapshots/assistencia.json` | Resposta completa travada byte a byte (dict) |
| CLI | `tests/test_cli_demo.py` | `regras`, `assistencia` texto/JSON, `metodologia`, erro com código 2 |
| Demo estática | `tests/test_cli_demo.py` + CI | Sem HTML injetado, sem console, sem recurso externo, CSP, identidade própria, UI ≤ 800 linhas |
| Cobertura | pytest-cov, `fail_under` no `pyproject.toml` | Limiar medido no nascimento (ratchet) |
| Mutação | `scripts/mutation_check.py` + `mutation.config.json` | 4 mutantes dirigidos, break 100 |
| Acessibilidade | axe via `scripts/visual_regression.py` e `scripts/qa-visual.mjs` | 0 violações critical/serious nos 3 viewports |
| Regressão visual | baselines em `tests/visual-baselines/` | 1440×900, 768×1024, 390×844 dentro do teto de diff; screenshots olhados |
| Console silencioso | `scripts/console_check.py` | 0 mensagens no Chromium real, com interação |
| Performance | `test_performance_nucleo` | p95 do núcleo < 50 ms (orçamento) |
| Frescor | `scripts/frescor_check.py` | Falha quando a validade dos dados vence |
| Segurança (CI) | CodeQL, Semgrep, Trivy, Gitleaks, pip-audit, Scorecard, dependency-review, zizmor, SBOM, ZAP, secret-scan | Bloqueante em achado |
| N/A por superfície inexistente | — | Banco, pagamento, upload, e-mail, hardware/HIL: não existem neste projeto |

Comandos: `python -m pytest -q --cov=src`, `python scripts/mutation_check.py`,
`python scripts/frescor_check.py`, `python scripts/console_check.py`,
`python scripts/visual_regression.py`, `node scripts/qa-visual.mjs`.
