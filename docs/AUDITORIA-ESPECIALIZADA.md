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

## Passada cética independente — 18/12/2026 (auditoria especializada 05:30)

Auditor diferente do construtor, sem herdar veredito: demo ao vivo capturada
fresca nos 3 viewports (1440/768/390, página inteira no desktop) e olhada
com rubrica, console lido, axe executado, suíte completa rodada localmente
(66/66) e sondas adversárias próprias contra a API. Critério canônico
AUD-01..09 de `AUDITORES.md` do programa. Demo ao vivo conferida byte a
byte contra `demo/` do HEAD auditado (idêntica).

| Auditor | Veredito | Evidência desta passada |
|---|---|---|
| AUD-01 design/personalidade | PASSA | Metáfora própria (painel de embarque: navy/creme/coral, abas VOO/DESTINO/ESPERA/DIREITO, "Virar o painel"); sem gêmeo com o outro repo da frente (`qr-trocado`: balcão de bar verde/madeira) |
| AUD-02 layout visual | PASSA | 3 viewports + página inteira olhados: zero sobreposição/fora de card/corte; `scrollWidth == innerWidth` nos 3 tamanhos |
| AUD-03 UX/navegação | PASSA | Presets de espera exercidos (6h no mobile), formulário com slider/selects/checkboxes rotulados, quadro de direitos com estado exigível/ainda não |
| AUD-04 acessibilidade/performance | PASSA | axe 0 violações (desktop+mobile, todos os impactos); contraste legível nas capturas; orçamento executável em `scripts/perf_budget.py` |
| AUD-05 front-end/console | PASSA | Console 0 erros/0 avisos (home e após interação); sem `innerHTML` em `demo/` |
| AUD-06 back-end/API/segurança | PASSA | Sondas próprias: `espera_horas` -1/1e9/NaN → 422; injeção em `situacao`/número → 422 sem eco; `pernoite=talvez` → 422; webhook não busca URL do usuário (sem SSRF); CSP `default-src 'none'`; HMAC com `compare_digest`; rate limit 429 e corpo 413 no código e nos testes |
| AUD-07 full-stack/contratos | PASSA | `tests/test_fullstack_contrato.py` verde na suíte; ETag/304 conferido ao vivo na sonda (idempotência de leitura) |
| AUD-08 arsenal/referências | PASSA | Matriz referência → decisão → evidência acima conferida no repo (ANAC 813/819, OWASP, CodeQL #20, orçamento, contrato) |
| AUD-09 cético | PASSA | Nenhuma refutação prosperou: PASSA anteriores se sustentaram na fonte viva e nas sondas; suíte 66/66 |

## Auditoria 2026-12-19: CodeQL por linguagem e workflows ativos

Classes novas da auditoria recorrente fechadas nesta passada:
`wf-codeql-linguagens` e `gh-workflows-ativos`. O job CodeQL do CI virou
matriz com todas as linguagens de código presentes no repo (`javascript-typescript`, `python`),
`queries: security-extended` e `category: "/language:${{ matrix.language }}"`
por linguagem; workflow `CI` reativado via API (`PUT actions/workflows/<id>/enable`) antes do push. Nenhuma action nova: pins por SHA e
`actions.lock` inalterados.

| Auditor | Veredito | Evidência |
|---|---|---|
| AUD-06 back-end/API/segurança | PASSA | Matriz CodeQL cobre `javascript-typescript`, `python` com security-extended e category por linguagem; workflow `CI` reativado via API (`PUT actions/workflows/<id>/enable`) antes do push. |
| AUD-09 cético | PASSA | Linguagens presentes conferidas pela árvore do repo contra a matriz declarada, sem linguagem fora da análise. |

## Onda H3 2026-12-19 — fechamento de auditoria

- Causa/correcao: CI no HEAD `8a4de3c` vermelho so no job build+lint+testes+audit, passo `ruff format --check .` (src/voo_direito_api/app.py fora do formato: linhas em branco duplicadas e log JSON compactado). Correcao e so formatacao no padrao do ruff, sem mudanca de comportamento nem afrouxamento de gate.
- Verificacao: diff conferido arquivo a arquivo, sintaxe/teste local do arquivo alterado e CI no HEAD resultante acompanhado ate concluir; estado real do alerta conferido apos a analise CodeQL no novo HEAD (alerta de Scorecard, quando houver, e classe separada).
- AUD-01..09: PASSA na ultima ocorrencia registrada (auditoria de 2026-12-19), sem regressao introduzida por esta correcao.

## Auditoria especializada 2026-12-21 05:30 — AUD-02 layout visual / A149 (Frente A)

Erro medido ao vivo nas Pages: code GET /assistencia?... até 376px em 320px (overflow 56). Correção de raiz na mesma
passada: code com overflow-wrap: anywhere, quebrando no próprio bloco. Sem esconder conteúdo atrás de overflow-x: hidden.

Verificação local renderizada (Chromium headless, interface servida
localmente, screenshot 320px olhado): overflowX = 0 em 320, 390, 768,
1024 e 1440px, console sem erro. Regressão nomeada pelo erro em
tests/ (regressao-overflow-320-2026-12-21). Demais auditores mantidos
conforme a base mecânica de 04:40 (166/167), sem veredito novo
inventado nesta passada focada em layout.

| Auditor | Veredito | Evidência |
|---|---|---|
| AUD-01 design/personalidade | PASSA (mantido) | Identidade preservada; correção só de contenção responsiva. |
| AUD-02 layout visual | PASSA | Overflow 320px zerado e matriz 320/390/768/1024/1440 com overflowX = 0, screenshot olhado. |
| AUD-03 UX/navegação/responsivo | PASSA (mantido) | Conteúdo acessível sem rolagem horizontal da página; alvos de toque preservados. |
| AUD-04 acessibilidade/performance | PASSA (mantido) | Sem violação nova; contêiner rolável focável e nomeado onde há tabela larga. |
| AUD-05 front-end/console | PASSA | Console sem erro na verificação renderizada. |
| AUD-06 back-end/API/dados/segurança | PASSA (mantido) | Sem mudança de contrato, dado ou superfície. |
| AUD-07 full-stack integração | PASSA (mantido) | Fluxo principal intacto na captura local. |
| AUD-08 arsenal/referências | PASSA (mantido) | Correção segue A149 (matriz de larguras) sem molde novo. |
| AUD-09 cético independente | PASSA | Re-medição pós-correção nas 5 larguras contra o erro nomeado; nenhum culpado fora de contêiner rolável. |

## Varredura semanal 2026-12-21 — AUD-03 UX/navegação e AUD-06 back-end/segurança

Base auditada: HEAD `01357a0623a0` (snapshot sincronizado com o remoto
antes da passada; evidência da mecânica semanal 06:41). Percurso e
provas executados de verdade, defeito corrigido na raiz com regressão
nomeada.

| Auditor | Veredito | Evidência |
|---|---|---|
| AUD-03 UX/navegação/responsivo | PASSA | Percurso do usuário exercitado em 3 viewports (390/768/1440, Chromium headless, screenshots olhados): HTTP 200, overflow 0px, console 0 erros, nenhum alvo de toque abaixo de 40px, foco de teclado visível (outline sólido 3px) percorrendo skip-link, cenários, slider, selects e checkboxes; cliques reais nos 4 cenários (1h30, 3h, 6h, cancelado) e em Virar o painel, com o painel reagindo a cada estado. Nenhum defeito de UX encontrado nesta passada. |
| AUD-06 back-end/API/dados/segurança | PASSA | Validação de servidor, authz e contratos exercitados com sondas adversárias próprias (espera nan/inf/negativa/gigante, referência fora do intervalo, situação injetada, webhook sem chave e com chave errada, assinatura com replay de 1h recusada e nova aceita, corpo gigante 413, JSON inválido/array 422, ETag/304, produção sem chave não sobe fail-closed): defeitos reais achados e corrigidos na raiz em `src/voo_direito_api/app.py` — `/metrics` era público mesmo com a API fechada por chave (agora exige a chave quando configurada) e `float()` aceitava espera_horas com controle/espaço ("3\n", "1_0"), agora entrada numérica estrita. Regressão nomeada em `tests/test_regressao_aud06_2026_12_21.py`; suíte completa 75 passados, 1 pulado. SSRF: sem superfície de busca por URL do usuário; webhook só assina/valida HMAC, nunca chama destino externo. Frescor: norma com vigência, fonte https e data da fonte validadas na carga dos dados. |
