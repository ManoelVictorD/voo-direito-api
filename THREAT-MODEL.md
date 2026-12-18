# Modelo de ameaças — voo-direito-api

Superfície: API HTTP local (FastAPI) + demo estática no GitHub Pages. Sem
conta, sem dado pessoal, sem persistência, sem chamada a URL de terceiro.

## Ativos e fronteiras

- Respostas de direitos (integridade da regra e da fonte citada).
- Segredos de ambiente: `VOO_API_KEY`, `VOO_WEBHOOK_SECRET` (nunca no código,
  nunca na imagem, nunca em log).
- Disponibilidade local do processo; reputação do repositório/Pages.

## Ameaças e controles

| Ameaça | Controle | Evidência |
|---|---|---|
| Entrada hostil (tipos, faixas, NaN/inf, texto longo) | Validação estrita no núcleo + teto de tamanho por parâmetro; 422 sem eco | `tests/test_api.py`, `tests/test_direitos.py`, fuzz A46 |
| Corpo gigante / chunked (DoS) | Teto em fluxo (`VOO_MAX_BODY_BYTES`), 413 | teste adversarial de corpo |
| Abuso por volume | Rate limit token bucket O(1), balde coletivo anti-rotação de IP, `/health` fora do limite | testes de rate limit |
| XSS na demo | Sem HTML injetado (só `textContent`), CSP `default-src 'self'`, lint no CI | `tests/test_cli_demo.py`, CI |
| Clickjacking | `X-Frame-Options: DENY` + CSP `frame-ancestors 'none'` na API; frame-buster na demo (Pages não aceita header) | testes de headers |
| SSRF pelo webhook | A API nunca chama URL de terceiro; devolve evento assinado para o integrador agendar | `core/webhook.py` |
| Replay/adulteração de webhook | HMAC-SHA256 sobre `t.corpo`, tolerância de 5 min, comparação em tempo constante | testes de assinatura |
| Webhook servido sem assinatura em produção (integrador agenda evento não assinado achando que é o canal oficial) | Produção exige `VOO_WEBHOOK_SECRET` para subir (mesma trava da chave) e rota de webhook sem segredo recusa 503 em qualquer ambiente | `config.py`, `app.py`, testes de fail-closed/503 |
| Vazamento em log | Auditoria só com método/rota conhecida/status/duração; sem query, corpo ou IP | teste de auditoria |
| Segredo no repositório | Gitleaks + TruffleHog/secret-scan, push protection, `.env` fora do git | CI |
| Dependência vulnerável | Lock pinado, pip-audit, Trivy, dependency-review, Dependabot, Scorecard | CI |
| Workflow comprometido | Actions por SHA + `actions.lock`, permissões mínimas, `persist-credentials: false`, zizmor | CI |
| Regra vencida/desatualizada | Frescor com validade que falha no CI; vigência comparada à referência | `scripts/frescor_check.py` |
| TOCTOU na leitura dos dados | Descritor aberto + `fstat` + leitura pelo descritor, teto de tamanho | `core/dados.py` |
| Ambiente de produção inseguro | Fail-closed: apelido de produção exige chave e nasce sem `/docs`; ambiente desconhecido não sobe | `config.py`, testes |
| Informação errada ao passageiro | Cada direito com norma/vigência/fonte/data; regra não vigente nunca aplicada; aviso educativo | testes de vigência |

## Cobertura por catálogo (A57–A64)

- **A57 catálogo de ameaças:** superfície = API HTTP sem conta/dado pessoal
  + demo estática no Pages. Linhas aplicáveis na tabela acima (entrada
  hostil, DoS, XSS, SSRF, replay, log, supply chain, workflow, frescor,
  TOCTOU, ambiente); linhas de banco/autenticação de usuário/pagamento/
  upload = N/A por superfície inexistente (seção final). Cobertura
  absoluta não é declarada; gap nomeado vira correção na mesma passada.
- **A58 ASVS:** L1 aplicável a API pública sem autenticação de usuário
  final nem dado sensível (validação, headers, rate limit, erro sem eco);
  L2/L3 de sessão/conta = N/A por superfície inexistente. A chave de API
  opcional e o HMAC de webhook seguem a mesma régua de segredo de ambiente.
- **A59 LLM/agente/MCP:** N/A — sem IA, agente ou MCP; a resposta é regra
  determinística sobre dados versionados, auditável linha a linha.
- **A60 KEV ∩ inventário:** lock pinado + pip-audit, Trivy, Dependabot e
  dependency-review no CI cobrem o inventário; cruzamento diário com o
  feed KEV é rotina da conta, e alerta aberto reprova a auditoria.
- **A61 SLSA/proveniência:** sem release binária pública (API roda do
  código-fonte; demo via Pages a partir do commit); SBOM gerado no CI.
  Proveniência de release = N/A enquanto não houver release.
- **A62 cloud/K8s/IoT/mobile/desktop:** N/A — só HTTP + web estática;
  o Dockerfile é empacotamento local com usuário sem privilégio e
  filesystem read-only, sem orquestrador nem superfície nativa.
- **A63 humano:** passageiro sob pressão no aeroporto — linguagem simples
  ("o que exigir"), aviso educativo em toda resposta, nenhum pedido de
  senha/documento; engenharia social contra o mantenedor entra no plano
  de incidentes (`docs/INCIDENT-RESPONSE.md`).
- **A64 detecção/resposta exercitada:** `docs/INCIDENT-RESPONSE.md`,
  uptime agendado, canário A49 plantado com trava de leitura e frescor
  que falha no CI; regra vencida aplicada ao passageiro é o cenário
  exercitado número 1 (testes de vigência nas bordas).

## Canário A49 — plantado

Token de detecção plantado em 18/12/2026 pela rota padrão do programa
(geração web do canarytokens.org, sem navegador):
https://canarytokens.com/terms/quv0pll7yc301xdp9v0ydyx8l/index.html
A mesma URL https está no README. Nunca acesse: o acesso dispara o alarme.
A trava `canary-trava` confere só por leitura dos arquivos.

## Fora de escopo (superfície inexistente)

Banco de dados, autenticação de usuário final, pagamento, upload, e-mail e
integração com companhias aéreas não existem neste projeto — controles dessas
superfícies são N/A por inexistência, não por improbabilidade.
