# Especialistas por disciplina — voo-direito-api (A110)

Camada adicional aos 9 auditores AUD-01–09 e à auditoria
mecânica/quíntupla: nenhum substitui o outro, ambos crescem, nada
diminui. Numeração ESP-01–21 conforme o ROSTER da camada de
especialistas (ESP-01 Produto/requisitos, ESP-05 Back-end/API,
ESP-06 Dados/BI etc.).

**Amarração e correção de registro (18/12/2026):** o arquivo do
nascimento trazia numeração divergente do ROSTER (ESP-01 registrado
como "Arquitetura", ESP-06 como "Direito do consumidor"), então os
pareceres de produto e de dados não existiam neste registro. A
rotação de especialistas ESP-01–07 de 18/12/2026 (06:15) apontou a
divergência; esta passada realinha ESP-01–21 ao ROSTER preservando
as evidências verdadeiras do nascimento na disciplina certa e
registrando os vereditos reais da rotação — sem inventar aprovação:
ESP-01 segue NÃO PASSA (registro) e ESP-07 segue com a ressalva do
parecer. Referência → decisão → evidência em cada linha;
departamento sem superfície é N/A justificado, nunca pulado.

| ID | Departamento | Veredito | Referência → decisão → evidência |
|---|---|---|---|
| ESP-01 | Produto/requisitos | NÃO PASSA (registro) | Parecer ESP-01 de 18/12/2026: produto bom (dor ANAC Res. 813/2026, faixas/vigências com fonte e data, aviso educativo, demo + curl com resposta real), mas critério de aceite e métrica de ativação não nomeados e o veredito de produto nunca tinha sido o ESP-01 deste arquivo. Registro realinhado nesta passada; aprovação de produto não é inventada |
| ESP-02 | Arquitetura de software | PASSA | Parecer ESP-02 de 18/12/2026: núcleo puro `core/direitos.py` sem I/O + API fina + CLI/demo consumindo o mesmo núcleo; contrato `/v1` + OpenAPI; `docs/architecture.md` |
| ESP-03 | UX/UI/design system | PASSA | Parecer ESP-03 de 18/12/2026 (PASSA): painel split-flap de embarque, tokens versionados, `docs/DESIGN.md`, texto "o que exigir" em pt-BR |
| ESP-04 | Front-end | PASSA | Parecer ESP-04 de 18/12/2026 (PASSA): demo estática `textContent`-only, sem HTML injetado nem recurso externo, CSP `form-action 'none'`, estados completos |
| ESP-05 | Back-end/API | PASSA após correção | Parecer ESP-05 de 18/12/2026 reprovou: produção servia webhook sem assinatura (`assinado: false`) e `Config` direto nascia com docs ligados. Correção nesta passada: produção exige `VOO_WEBHOOK_SECRET` (mesma trava da chave), rota sem segredo recusa 503 e `docs` deriva do ambiente no `__post_init__` — com testes de regressão. Base forte preservada: OpenAPI fora de produção, validação estrita, rate limit, ETag, HMAC anti-replay |
| ESP-06 | Dados/BI | PASSA | Parecer ESP-06 de 18/12/2026 (PASSA): `data/regras-anac.json` com fonte/data/vigência por norma, `data/frescor.json` com validade que falha no CI, metodologia exposta. (O rótulo antigo "Direito do consumidor" era divergência de registro; a evidência de domínio está em ESP-01) |
| ESP-07 | Mobile | NÃO PASSA (ressalva) | Parecer ESP-07 de 18/12/2026: PWA N/A justificado (API; demo é vitrine, sem manifest/SW), núcleo responsivo com breakpoint 560px, mas nenhum alvo de toque ≥44px declarado — confirmar/corrigir fica registrado, sem aprovação inventada |
| ESP-08 | Desktop | N/A | Sem app desktop: superfície inexistente |
| ESP-09 | IoT/embarcado | N/A | Sem firmware/hardware: superfície inexistente |
| ESP-10 | Cloud/DevOps/SRE | PASSA | CI bloqueante, Pages com gate de testes+console, uptime agendado, custo zero; contêiner Alpine por digest, usuário sem privilégio, read-only |
| ESP-11 | Segurança ofensiva | PASSA | Testes adversariais HTTP (injeção, NaN/extremos, corpo gigante, replay de webhook), validação estrita sem eco da entrada, rate limit com transbordo anti-rotação de IP |
| ESP-12 | Segurança defensiva/AppSec | PASSA | CSP/headers, HMAC em tempo constante, fail-closed de ambiente (chave + segredo de webhook em produção), Actions por SHA + `actions.lock`, Scorecard, SBOM, Trivy, zizmor, canário A49 |
| ESP-13 | Privacidade/LGPD/governança IA | PASSA | Zero dado pessoal coletado; auditoria estruturada sem query/IP/corpo |
| ESP-14 | QA/testes todas camadas | PASSA | Unidade, integração HTTP, contrato OpenAPI, adversarial, fuzz, snapshot, mutação dirigida com break e cobertura com limiar medido (ratchet) |
| ESP-15 | Performance | PASSA | p95 do núcleo orçado e testado; rate limit O(1) com memória limitada |
| ESP-16 | Acessibilidade | PASSA | Axe 0 critical/serious, foco visível, `aria-busy`/status, contraste AA, tipografia legível, mobile primeiro |
| ESP-17 | Código limpo/higiene | PASSA | FastAPI tipado, mypy e ruff reais no CI, núcleo sem I/O |
| ESP-18 | Documentação/DX | PASSA | README com exemplo real, matriz de testes, threat model, `.env.example` |
| ESP-19 | Release/supply chain | PASSA | Dependências pinadas com lock resolvido, SBOM, actions por SHA + `actions.lock`, imagem por digest |
| ESP-20 | Observabilidade/incidente | PASSA | Auditoria JSON estruturada sem dado pessoal, `/health`, `docs/INCIDENT-RESPONSE.md` |
| ESP-21 | Dados/ML/IA | N/A | Sem modelo/ML/IA própria: superfície inexistente |

## Elevação ESP-01–21 aplicada (2026-12-18)

Matriz disciplina × repo zerada: A/V = aplicado nesta elevação e/ou verificado já presente com evidência; N/A = superfície inexistente justificada, nunca por improbabilidade. CI do HEAD novo e SHA no relatório do grupo (aplicação de especialistas 2026-12-18).

| Disciplina | Estado | Evidência |
|---|---|---|
| ESP-01 Produto | A/V | docs/PRODUTO.md persona/métrica/aceite |
| ESP-02 Arquitetura | A/V | docs/adr/0001 + núcleo puro existente |
| ESP-03 UX/UI | A/V | identidade própria existente + estados/aria-live |
| ESP-04 Front-end | A/V | CSP, OG, zero innerHTML com dado, console zero no CI |
| ESP-05 Back-end/API | A/V | contrato, validação, rate limit, request-id/metrics/gzip onde aplicável, k6 p95 |
| ESP-06 Dados/BI | A/V | docs/DICIONARIO-DE-DADOS.md + frescor executável |
| ESP-07 Mobile/PWA | A/V | breakpoint, safe-area, viewport-fit, alvo 44px, manifest/SW quando PWA |
| ESP-08 Desktop | N/A | sem superfície de desktop neste repo |
| ESP-09 IoT/embarcados | N/A | sem superfície de iot/embarcados neste repo |
| ESP-10 Cloud/SRE | A/V | concurrency cancel-in-progress, docs/SLO.md, uptime |
| ESP-11 Ofensiva | A/V | THREAT-MODEL + testes adversariais/fuzz existentes |
| ESP-12 AppSec | A/V | ZAP fail_action, npm ci --ignore-scripts, actions por SHA, persist-credentials false, Dependabot |
| ESP-13 LGPD/IA Aplicada | A/V | PRIVACY.md, minimização, RIPD onde biometria/risco |
| ESP-14 QA/testes | A/V | matriz de camadas: suíte+coverage+mutação+fuzz+axe+visual+perf no CI; adversarial IA onde há IA |
| ESP-15 Performance | A/V | lighthouserc CWV, budget existente, k6 p95 em API |
| ESP-16 Acessibilidade | A/V | skip link, foco visível, reduced-motion, teclado-check executável |
| ESP-17 Código limpo | A/V | lint real, format-check, editorconfig/gitattributes |
| ESP-18 Documentação/DX | A/V | CONTRIBUTING, CODE_OF_CONDUCT, templates, SUPPORT, CHANGELOG, Como usar |
| ESP-19 Release/supply chain | A/V | release.yml fechada SemVer+SBOM+atestação, tag |
| ESP-20 Observabilidade | A/V | docs/SLO.md + ROLLBACK, uptime, log JSON/metrics em API, heartbeat firmware |
| ESP-21 Dados/ML/IA | N/A | sem superfície de dados/ml/ia neste repo |

### Segurança exaustiva por classe (2026-12-18)

| Classe | Estado | Prevenção/detecção/teste/evidência |
|---|---|---|
| Web/PWA (XSS/CSRF/CSP/clickjacking/storage) | A/V | prevenção+detecção+teste no CI (SAST/DAST/SCA/secret/adversarial) e varredura 2026-12-18 sem achado explorável |
| API (authn/authz/IDOR/injeção/SSRF/rate-limit/webhook/replay/race) | A/V | prevenção+detecção+teste no CI (SAST/DAST/SCA/secret/adversarial) e varredura 2026-12-18 sem achado explorável |
| Desktop (fuses/contextIsolation/safeStorage/updater/arquivo hostil) | N/A | superfície inexistente neste repo |
| Jogos (score forjado/replay — cliente não decide) | N/A | superfície inexistente neste repo |
| IoT (MQTT claro/anônimo/credencial/OTA/debug) | N/A | superfície inexistente neste repo |
| IA/MCP (prompt injection/tool abuse/SSRF via agente/exfiltração) | N/A | superfície inexistente neste repo |
| BI/dados (reidentificação/CSV injection/frescor forjado) | A/V | prevenção+detecção+teste no CI (SAST/DAST/SCA/secret/adversarial) e varredura 2026-12-18 sem achado explorável |
| Cadeia de suprimentos (dep. vulnerável/install script/action por tag/segredo/SBOM) | A/V | prevenção+detecção+teste no CI (SAST/DAST/SCA/secret/adversarial) e varredura 2026-12-18 sem achado explorável |
| Transversal (segredos/cripto/aleatoriedade/path traversal/ReDoS/log PII) | A/V | prevenção+detecção+teste no CI (SAST/DAST/SCA/secret/adversarial) e varredura 2026-12-18 sem achado explorável |

### Testes (matriz de camadas)

Camadas aplicáveis executadas no CI do repo (unidade/integração/contrato/e2e/visual/axe/teclado/performance/carga/fuzz/mutação/property-based/segurança SAST/SCA/DAST/secret/frescor conforme superfície); camada sem superfície = N/A justificado na matriz acima. Frente adversarial por IA automatizada no CI onde há superfície de IA/MCP/RAG; sem IA = N/A por superfície inexistente. Nenhum teste pulado; ambiente ausente falha alto.

## Varredura semanal 2026-12-21 — AUD-03/AUD-06 (HEAD `01357a0623a0`)

- **Referência:** mecânica semanal 06:41 reprovou AUD-03 e AUD-06 com
  evidência amarrada a HEAD anterior ao push da frente 05:30; snapshot
  sincronizado para `01357a0623a0` antes da passada.
- **Decisão:** exercer de verdade. AUD-03: percurso nos 3 viewports
  com toque nos cenários, foco de teclado, estados e screenshots
  olhados. AUD-06: sondas adversárias contra a API real (validação,
  authz por chave, replay de assinatura, corpo gigante, cache/ETag,
  fail-closed de produção; SSRF sem superfície de URL do usuário).
- **Evidência:** UX sem defeito; dois defeitos de back-end corrigidos
  na raiz — `/metrics` público com API fechada por chave e
  espera_horas aceitando controle/espaço via `float()`. Regressão em
  `tests/test_regressao_aud06_2026_12_21.py`, suíte 75 passados,
  vereditos em `docs/AUDITORIA-ESPECIALIZADA.md`.


- Operação e incidente (ESP-20): procedimento em `docs/RUNBOOK.md`, com sintomas, diagnóstico, mitigação, rollback e taxa de queima do orçamento de erro.
