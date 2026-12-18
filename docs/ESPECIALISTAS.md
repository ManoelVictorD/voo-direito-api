# Especialistas — voo-direito-api (ESP-01 a ESP-21)

Parecer por disciplina no nascimento (18/12/2026), veredito PASSA por
especialista com a evidência citada na própria linha; reauditoria da
recorrente de 18/12/2026 confirmou ESP-01 a ESP-21 aplicáveis (nenhum
N/A: todas as disciplinas têm superfície neste projeto). Nos projetos seguintes os
especialistas aplicam automaticamente; aqui fica o registro do nascimento.

| ID | Disciplina | Aplicação neste projeto |
|---|---|---|
| ESP-01 | Arquitetura de software | Núcleo puro + API fina + demo com mesmo núcleo; `docs/architecture.md` — PASSA (evidência na aplicação citada) |
| ESP-02 | Engenharia de APIs | OpenAPI completo, versionamento `/v1`, ETag, erro sem eco — PASSA (evidência na aplicação citada) |
| ESP-03 | Segurança de aplicação | Validação estrita, rate limit, CSP, HMAC anti-replay — PASSA (evidência na aplicação citada) |
| ESP-04 | Cybersecurity / supply chain | SHA + actions.lock, Scorecard, SBOM, Trivy, zizmor — PASSA (evidência na aplicação citada) |
| ESP-05 | Privacidade e LGPD | Zero dado pessoal; auditoria sem query/IP — PASSA (evidência na aplicação citada) |
| ESP-06 | Direito do consumidor (domínio) | Faixas e vigências ANAC com fonte/data; aviso educativo — PASSA (evidência na aplicação citada) |
| ESP-07 | UX e linguagem simples | Texto "o que exigir" em pt-BR, resumo direto — PASSA (evidência na aplicação citada) |
| ESP-08 | UI e design system | Tokens split-flap versionados, `docs/DESIGN.md` — PASSA (evidência na aplicação citada) |
| ESP-09 | Acessibilidade | Axe 0 critical/serious, foco visível, `aria-busy`/status — PASSA (evidência na aplicação citada) |
| ESP-10 | Frontend | Sem HTML injetado, sem recurso externo, estados completos — PASSA (evidência na aplicação citada) |
| ESP-11 | Backend Python | FastAPI tipado, mypy, ruff, fail-closed de ambiente — PASSA (evidência na aplicação citada) |
| ESP-12 | Testes e qualidade | Unidade/integração/contrato/adversarial/fuzz/snapshot — PASSA (evidência na aplicação citada) |
| ESP-13 | Mutação e cobertura | Break 100, limiar medido (ratchet) — PASSA (evidência na aplicação citada) |
| ESP-14 | Performance | p95 do núcleo orçado e testado; rate limit O(1) — PASSA (evidência na aplicação citada) |
| ESP-15 | DevOps e CI/CD | CI bloqueante, Pages com gate de testes+console, uptime — PASSA (evidência na aplicação citada) |
| ESP-16 | Containers | Alpine por digest, usuário sem privilégio, read-only — PASSA (evidência na aplicação citada) |
| ESP-17 | Dados e frescor | JSON versionado validado, validade que falha no CI — PASSA (evidência na aplicação citada) |
| ESP-18 | Observabilidade | Auditoria JSON estruturada sem dado pessoal, `/health` — PASSA (evidência na aplicação citada) |
| ESP-19 | Documentação | README com exemplo real, matriz, threat model — PASSA (evidência na aplicação citada) |
| ESP-20 | Acessibilidade de conteúdo | Contraste AA, tipografia legível, mobile primeiro — PASSA (evidência na aplicação citada) |
| ESP-21 | Revisão cética | AUD-09: resíduo, paleta, vigência e canário conferidos — PASSA (evidência na aplicação citada) |
