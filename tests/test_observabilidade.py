"""Observabilidade (ESP-05/20): request-id, métricas e gzip."""

from fastapi.testclient import TestClient

from voo_direito_api.app import create_app
from voo_direito_api.config import Config


def test_request_id_e_metrics() -> None:
    cliente = TestClient(create_app(Config()))
    resposta = cliente.get("/health", headers={"X-Request-ID": "teste123"})
    assert resposta.status_code == 200
    assert resposta.headers["X-Request-ID"] == "teste123"
    metricas = cliente.get("/metrics")
    assert metricas.status_code == 200
    assert metricas.json()["requisicoes"] >= 1
    assert "X-Request-ID" in metricas.headers
