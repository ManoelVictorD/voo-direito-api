# voo-direito-api

**Seu voo atrasou. O que você pode exigir — pela regra nova, não pela antiga?**

API livre e local dos direitos do passageiro por hora de espera sob as novas
regras da ANAC. Desde **26/10/2026** (Resolução ANAC nº 813/2026, que alterou a
nº 400/2016): **alimentação a partir de 2h** de espera, **hospedagem e traslado
a partir de 4h com pernoite** e **reembolso das despesas comprovadas em até
7 dias** quando a companhia não consegue prestar a assistência. A comunicação
gratuita após 1h, da regra antiga, **não existe mais** — e esta API diz isso com
todas as letras. Informação ao passageiro: Resolução nº 819/2026, desde
25/11/2026. Dezembro de 2026 é a primeira alta temporada sob as novas regras, e
muito aplicativo ainda informa o direito antigo.

Demonstração interativa (painel de embarque, roda só no navegador):
https://manoelvictord.github.io/voo-direito-api/

> Conteúdo educativo sobre as regras da ANAC vigentes na data de referência;
> não é aconselhamento jurídico e não substitui a informação oficial da
> companhia aérea e da ANAC. Guarde comprovantes de tudo.

## Captura de tela

![Captura de tela da interface do projeto](tests/visual-baselines/desktop.png)

## Uso rápido

```bash
pip install -r requirements.txt
pip install --no-deps -e .
voo-direito-api servidor --porta 8000
curl "http://127.0.0.1:8000/assistencia?espera_horas=3.5&pernoite=sim&pcd=nao"
```

Resposta (trecho real, referência 18/12/2026):

```json
{
  "consulta": {"espera_horas": 3.5, "pernoite": true, "pcd": false,
               "situacao": "atraso", "referencia": "2026-12-18"},
  "resumo": "Com 3,5h de espera (atraso), você já pode exigir: Informação clara sobre o voo e os seus direitos, Alimentação a partir de 2h de espera.",
  "exigiveis_agora": ["informacao", "alimentacao"],
  "direitos": [
    {"id": "alimentacao", "titulo": "Alimentação a partir de 2h de espera",
     "exigivel_agora": true, "prazo": "a partir de 2h de espera",
     "norma": "Resolução ANAC nº 813/2026", "vigencia_desde": "2026-10-26",
     "fonte": "ANAC — Resolução nº 813/2026 ... https://www.anac.gov.br/",
     "data_fonte": "2026-12-18"}
  ]
}
```

Sem servidor, pela linha de comando:

```bash
voo-direito-api assistencia --espera-horas 6 --pernoite --referencia 2026-12-18
voo-direito-api regras
voo-direito-api metodologia
```

## Endpoints

| Método e rota | O que devolve |
|---|---|
| `GET /assistencia?espera_horas=&pernoite=&pcd=` | Direitos exigíveis, prazos, texto em linguagem simples, norma + vigência + fonte + data em cada direito |
| `GET /v1/assistencia` | O mesmo, versionado |
| `GET /v1/regras` | Normas embarcadas (400/2016, 813/2026, 819/2026, 280/2013) |
| `GET /v1/metodologia` | Faixas, metodologia, fontes e versão dos dados |
| `POST /v1/webhook/regras` | Eventos assinados de vigência de norma (30/7/1/0 dias antes) |
| `POST /v1/webhook/validar` | Valida a assinatura `X-Voo-Assinatura` |
| `GET /openapi.json` · `GET /docs` | Contrato OpenAPI completo (fora de produção) |
| `GET /health` | Saúde do processo |

Parâmetros de `/assistencia`: `espera_horas` (0–168, aceita `3,5`), `pernoite`
(`sim`/`nao`), `pcd` (`sim`/`nao`), `situacao`
(`atraso`/`cancelamento`/`embarque-negado`), `assistencia_negada` (`sim`/`nao`),
`bagagem` (`nenhuma`/`extraviada`/`danificada`/`atrasada`) e `referencia`
(`AAAA-MM-DD`, para consultar a regra vigente numa data). Validação estrita:
valor fora do domínio é `422` sem eco da entrada.

## Como funciona

- **Núcleo determinístico** (`src/voo_direito_api/core/direitos.py`): faixas de
  2h/4h, pernoite, reembolso de despesas, reacomodação/reembolso, assistência
  prioritária e bagagem — cada direito com norma, vigência, fonte e data.
  Referência anterior à vigência nunca aplica a regra nova.
- **Dados versionados** (`data/regras-anac.json`): normas com fonte https e
  data; frescor com validade que faz o CI falhar quando vence
  (`data/frescor.json` + `scripts/frescor_check.py`).
- **Cache com ETag** nos GET públicos, **rate limit** por IP, teto de corpo em
  fluxo, headers de segurança e **auditoria** em JSON sem query, sem corpo, sem
  IP e sem dado pessoal. Nenhum dado pessoal é coletado: a consulta é só
  espera/situação/flags.
- **Webhook de mudança de regra** local e testável: eventos de vigência
  assinados com HMAC-SHA256 (`t=<unix>,v1=<hmac>`, tolerância de 5 minutos),
  sem persistência e sem chamar URL de terceiro (sem SSRF por desenho).
- **Demo/Pages** com o mesmo núcleo de regras no navegador, para testar sem
  servidor. Identidade própria de painel de embarque split-flap
  (`docs/DESIGN.md`).

## Configuração

Variáveis de ambiente (ver `.env.example`): `VOO_ENV`, `VOO_API_KEY` e
`VOO_WEBHOOK_SECRET` (ambas exigidas em produção — fail-closed; sem segredo
as rotas de webhook recusam com 503, nunca servem evento não assinado),
`VOO_RATE_LIMIT_PER_MINUTE`,
`VOO_MAX_BODY_BYTES`, `VOO_DOCS`, `VOO_DADOS`. Docker: `docker compose up`
(usuário sem privilégio, somente leitura, sem capabilities).

## Qualidade e segurança

Testes de unidade, integração HTTP, contrato OpenAPI, adversariais, fuzz,
snapshot, performance (p95 do núcleo), cobertura com limiar medido, mutação
dirigida com break, axe + regressão visual em 3 viewports, console silencioso
provado e CI bloqueante completo (CodeQL, Semgrep, Trivy, Gitleaks, Scorecard,
dependency-review, zizmor, SBOM, ZAP). Detalhes em `docs/MATRIZ-TESTES.md`,
`THREAT-MODEL.md`, `docs/AUDITORIA-ESPECIALIZADA.md` e `docs/ESPECIALISTAS.md`.

Canário de segurança (A49): token de detecção plantado em 18/12/2026 —
https://canarytokens.com/terms/quv0pll7yc301xdp9v0ydyx8l/index.html
Nunca acesse essa URL: ela é um tripwire e o acesso dispara o alarme.

## Licença

MIT — ver `LICENSE`. Autor: Manoel Victor Duarte.
