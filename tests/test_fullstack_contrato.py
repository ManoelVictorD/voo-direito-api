"""AUD-07: contrato ponta a ponta demo (front) ↔ API (back).

A demo estática consome os mesmos campos que a API publica; este teste
amarra os dois lados: campo lido em demo/app.js tem de existir na
resposta real de /v1/assistencia, o fluxo de erro tem forma estável e
a consulta é idempotente (mesma resposta, ETag/304).
"""

import re
from pathlib import Path

from fastapi.testclient import TestClient

from voo_direito_api.app import create_app
from voo_direito_api.config import Config

RAIZ = Path(__file__).resolve().parent.parent
CAMPOS_TOPO = {"aviso", "consulta", "direitos", "exigiveis_agora", "resumo"}


def _cliente():
    return TestClient(create_app(Config()))


def test_contrato_campos_consumidos_pela_demo_existem_na_api():
    app_js = (RAIZ / "demo" / "app.js").read_text(encoding="utf-8")
    r = _cliente().get(
        "/v1/assistencia", params={"espera_horas": 6, "pernoite": "true"}
    )
    assert r.status_code == 200
    corpo = r.json()
    assert CAMPOS_TOPO <= set(corpo)
    # Cada campo de topo que a demo lê (resultado.<campo> / dados.<campo>)
    # existe na resposta real — renomear campo no back quebra aqui.
    lidos = set(re.findall(r"\b(?:resultado|dados|resposta)\.(\w+)", app_js))
    assert lidos <= set(corpo) | {"length"}, lidos - set(corpo)
    direito = corpo["direitos"][0]
    for campo in ("norma", "fonte", "exigivel_agora"):
        assert campo in direito


def test_contrato_fluxo_de_erro_estavel_sem_eco():
    c = _cliente()
    r = c.get("/v1/assistencia", params={"espera_horas": "lixo<script>"})
    assert r.status_code == 422
    assert set(r.json()) == {"detail"}
    assert "<script>" not in r.text  # erro nunca ecoa a entrada hostil
    r = c.get("/v1/assistencia", params={"espera_horas": -1})
    assert r.status_code == 422


def test_contrato_consulta_idempotente_com_etag():
    c = _cliente()
    params = {"espera_horas": 6, "pernoite": "true"}
    r1 = c.get("/v1/assistencia", params=params)
    r2 = c.get("/v1/assistencia", params=params)
    assert r1.status_code == r2.status_code == 200
    assert r1.json() == r2.json()
    etag = r1.headers["etag"]
    r3 = c.get("/v1/assistencia", params=params, headers={"If-None-Match": etag})
    assert r3.status_code == 304
