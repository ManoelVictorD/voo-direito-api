# Arquitetura — voo-direito-api

```
demo/ (Pages, mesmo núcleo em JS) ─┐
CLI (voo-direito-api) ─────────────┼─> core/direitos.py (faixas e vigências)
API FastAPI (app.py) ──────────────┘        │
                                     core/dados.py -> data/regras-anac.json
                                     core/webhook.py (eventos assinados)
```

- Núcleo puro e determinístico, sem I/O além dos dados embarcados validados
  na carga (fonte https obrigatória, vigências parseadas, faixas ligadas a
  normas conhecidas).
- API fina: validação estrita, ETag, rate limit, auditoria sem dado pessoal;
  nenhuma regra de negócio fora do núcleo.
- Webhook sem persistência e sem chamada externa: evento + assinatura para o
  integrador agendar (anti-SSRF por desenho).
- Demo estática sem backend e sem coleta; a consulta equivalente da API é
  mostrada na tela para o integrador copiar.
- Docker Alpine por digest, usuário sem privilégio, somente leitura.
