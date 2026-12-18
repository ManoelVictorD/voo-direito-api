# Especialistas — voo-direito-api (ESP-01 a ESP-21)

Parecer por disciplina no nascimento (18/12/2026). Nos projetos seguintes os
especialistas aplicam automaticamente; aqui fica o registro do nascimento.

| ID | Disciplina | Aplicação neste projeto |
|---|---|---|
| ESP-01 | Arquitetura de software | Núcleo puro + API fina + demo com mesmo núcleo; `docs/architecture.md` |
| ESP-02 | Engenharia de APIs | OpenAPI completo, versionamento `/v1`, ETag, erro sem eco |
| ESP-03 | Segurança de aplicação | Validação estrita, rate limit, CSP, HMAC anti-replay |
| ESP-04 | Cybersecurity / supply chain | SHA + actions.lock, Scorecard, SBOM, Trivy, zizmor |
| ESP-05 | Privacidade e LGPD | Zero dado pessoal; auditoria sem query/IP |
| ESP-06 | Direito do consumidor (domínio) | Faixas e vigências ANAC com fonte/data; aviso educativo |
| ESP-07 | UX e linguagem simples | Texto "o que exigir" em pt-BR, resumo direto |
| ESP-08 | UI e design system | Tokens split-flap versionados, `docs/DESIGN.md` |
| ESP-09 | Acessibilidade | Axe 0 critical/serious, foco visível, `aria-busy`/status |
| ESP-10 | Frontend | Sem HTML injetado, sem recurso externo, estados completos |
| ESP-11 | Backend Python | FastAPI tipado, mypy, ruff, fail-closed de ambiente |
| ESP-12 | Testes e qualidade | Unidade/integração/contrato/adversarial/fuzz/snapshot |
| ESP-13 | Mutação e cobertura | Break 100, limiar medido (ratchet) |
| ESP-14 | Performance | p95 do núcleo orçado e testado; rate limit O(1) |
| ESP-15 | DevOps e CI/CD | CI bloqueante, Pages com gate de testes+console, uptime |
| ESP-16 | Containers | Alpine por digest, usuário sem privilégio, read-only |
| ESP-17 | Dados e frescor | JSON versionado validado, validade que falha no CI |
| ESP-18 | Observabilidade | Auditoria JSON estruturada sem dado pessoal, `/health` |
| ESP-19 | Documentação | README com exemplo real, matriz, threat model |
| ESP-20 | Acessibilidade de conteúdo | Contraste AA, tipografia legível, mobile primeiro |
| ESP-21 | Revisão cética | AUD-09: resíduo, paleta, vigência e canário conferidos |
