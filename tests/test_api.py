"""Integração HTTP contra a app real + contrato OpenAPI + adversariais."""

import json
import time

import pytest
from fastapi.testclient import TestClient

from voo_direito_api.app import RateLimit, create_app
from voo_direito_api.config import Config


@pytest.fixture()
def client():
    return TestClient(create_app(Config(webhook_secret="segredo-teste")))


def test_raiz_e_health(client):
    assert client.get("/health").json()["status"] == "ok"
    raiz = client.get("/").json()
    assert raiz["nome"] == "voo-direito-api"
    assert any("/assistencia" in e for e in raiz["endpoints"])


def test_assistencia_exemplo_do_readme(client):
    r = client.get(
        "/assistencia",
        params={"espera_horas": "3.5", "pernoite": "sim", "pcd": "nao", "referencia": "2026-12-18"},
    )
    assert r.status_code == 200
    corpo = r.json()
    assert "alimentacao" in corpo["exigiveis_agora"]
    assert "hospedagem-traslado" not in corpo["exigiveis_agora"]
    assert corpo["consulta"]["espera_horas"] == 3.5


def test_assistencia_v1_e_virgula_decimal(client):
    r = client.get("/v1/assistencia", params={"espera_horas": "6,5", "pernoite": "sim"})
    assert r.status_code == 200
    assert "hospedagem-traslado" in r.json()["exigiveis_agora"]


def test_etag_304(client):
    r = client.get("/v1/regras")
    etag = r.headers["etag"]
    assert r.headers["cache-control"] == "public, max-age=300"
    r2 = client.get("/v1/regras", headers={"If-None-Match": etag})
    assert r2.status_code == 304
    assert len(r.json()["normas"]) == 4


def test_metodologia(client):
    corpo = client.get("/v1/metodologia").json()
    assert corpo["reembolso_despesas_dias"] == 7


def test_openapi_contrato(client):
    spec = client.get("/openapi.json").json()
    for caminho in (
        "/assistencia",
        "/v1/assistencia",
        "/v1/regras",
        "/v1/metodologia",
        "/v1/webhook/regras",
        "/v1/webhook/validar",
        "/health",
    ):
        assert caminho in spec["paths"], caminho
    params = {p["name"] for p in spec["paths"]["/assistencia"]["get"]["parameters"]}
    assert {"espera_horas", "pernoite", "pcd", "situacao", "bagagem"} <= params


@pytest.mark.parametrize(
    "params",
    [
        {},
        {"espera_horas": "abc"},
        {"espera_horas": "-2"},
        {"espera_horas": "9999"},
        {"espera_horas": "3", "pernoite": "talvez"},
        {"espera_horas": "3", "situacao": "<script>"},
        {"espera_horas": "3", "bagagem": "sumiu"},
        {"espera_horas": "3", "referencia": "18/12/2026"},
        {"espera_horas": "3", "referencia": "2020-01-01"},
        {"espera_horas": "nan"},
        {"espera_horas": "inf"},
    ],
)
def test_adversarial_422_sem_eco(client, params):
    r = client.get("/assistencia", params=params)
    assert r.status_code == 422
    assert "<script>" not in r.text


def test_headers_seguranca(client):
    r = client.get("/health")
    assert r.headers["x-content-type-options"] == "nosniff"
    assert r.headers["x-frame-options"] == "DENY"
    assert "frame-ancestors 'none'" in r.headers["content-security-policy"]


def test_webhook_assinado_e_validacao(client):
    r = client.post("/v1/webhook/regras", json={"referencia": "2026-09-01"})
    assert r.status_code == 200
    corpo = r.json()
    assert corpo["assinado"] is True and corpo["eventos"]
    item = corpo["eventos"][0]
    v = client.post(
        "/v1/webhook/validar",
        json={"corpo": item["corpo_canonico"], "assinatura": item["cabecalho_x_voo_assinatura"]},
    )
    assert v.json() == {"valido": True}
    adulterado = client.post(
        "/v1/webhook/validar",
        json={
            "corpo": item["corpo_canonico"] + " ",
            "assinatura": item["cabecalho_x_voo_assinatura"],
        },
    )
    assert adulterado.json() == {"valido": False}


def test_webhook_erros(client):
    assert (
        client.post(
            "/v1/webhook/regras", content=b"{quebrado", headers={"Content-Type": "application/json"}
        ).status_code
        == 422
    )
    assert client.post("/v1/webhook/regras", json=[1, 2]).status_code == 422
    assert client.post("/v1/webhook/regras", json={"referencia": 5}).status_code == 422
    assert client.post("/v1/webhook/validar", json={"corpo": 1}).status_code == 422
    grande = client.post(
        "/v1/webhook/regras", content=b"x" * 70_000, headers={"Content-Type": "application/json"}
    )
    assert grande.status_code == 413


def test_webhook_sem_segredo_503():
    c = TestClient(create_app(Config()))
    assert (
        c.post("/v1/webhook/validar", json={"corpo": "x", "assinatura": "t=1,v1=2"}).status_code
        == 503
    )
    # Antes devolvia eventos com assinado: false (ESP-05); agora recusa.
    r = c.post("/v1/webhook/regras", json={"referencia": "2026-09-01"})
    assert r.status_code == 503


def test_api_key_exigida_quando_configurada():
    c = TestClient(create_app(Config(api_key="chave-teste", webhook_secret="s")))
    assert c.post("/v1/webhook/regras", json={}).status_code == 401
    assert (
        c.post("/v1/webhook/regras", json={}, headers={"X-Api-Key": "chave-teste"}).status_code
        == 200
    )


def test_rate_limit_429():
    c = TestClient(create_app(Config(rate_limit_por_minuto=3)))
    codigos = [c.get("/v1/regras").status_code for _ in range(5)]
    assert 429 in codigos
    assert c.get("/health").status_code == 200


def test_rate_limit_unidade():
    limite = RateLimit(2, max_baldes=2)
    agora = time.monotonic()
    assert limite.permitir("a", agora)
    assert limite.permitir("a", agora)
    assert not limite.permitir("a", agora)
    assert limite.permitir("b", agora)
    assert limite.permitir("c", agora)  # transbordo coletivo
    assert limite.permitir("a", agora + 61)


def test_config_fail_closed():
    with pytest.raises(RuntimeError):
        Config(ambiente="producao-sem-chave")
    with pytest.raises(RuntimeError):
        Config(ambiente="prod")
    assert (
        Config(ambiente="prod", api_key="chave-teste", webhook_secret="segredo-teste").producao
        is True
    )


def test_auditoria_sem_query(caplog):
    import logging

    with caplog.at_level(logging.INFO, logger="voo_direito_api.auditoria"):
        c = TestClient(create_app(Config()))
        c.get("/assistencia", params={"espera_horas": "3", "pcd": "sim"})
        c.get("/rota-secreta-de-terceiro")
    texto = " ".join(r.message for r in caplog.records)
    assert "espera_horas" not in texto
    assert "rota-secreta" not in texto
    assert json.loads(caplog.records[-1].message)["rota"] == "outra"


def test_webhook_regras_sem_segredo_recusa_503():
    # Sem segredo a rota recusa (503), igual a /validar — nunca devolve
    # evento não assinado como se fosse o canal oficial.
    c = TestClient(create_app(Config()))
    r = c.post("/v1/webhook/regras", json={"referencia": "2026-09-01"})
    assert r.status_code == 503
