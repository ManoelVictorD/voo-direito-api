"""Regressão 2026-12-21 (AUD-06, varredura semanal): /metrics era
público mesmo com a API fechada por chave, e float() aceitava
espera_horas com controle/espaço ("3\\n", "1_0")."""

from fastapi.testclient import TestClient

from voo_direito_api.app import create_app
from voo_direito_api.config import Config

CHAVE = "chave-teste-regressao-123456"


def _cliente() -> TestClient:
    return TestClient(create_app(Config(api_key=CHAVE)), raise_server_exceptions=False)


def test_metrics_exige_chave_quando_configurada() -> None:
    cliente = _cliente()
    assert cliente.get("/metrics").status_code == 401
    assert cliente.get("/metrics", headers={"x-api-key": "errada"}).status_code == 401
    assert cliente.get("/metrics", headers={"x-api-key": CHAVE}).status_code == 200


def test_espera_horas_estrita() -> None:
    cliente = _cliente()
    for valor in ("3%0a", "1_0", "nan", "inf", "-1", "1e2"):
        resposta = cliente.get(f"/v1/assistencia?espera_horas={valor}")
        assert resposta.status_code == 422, valor
    assert cliente.get("/v1/assistencia?espera_horas=2,5").status_code == 200
    assert cliente.get("/v1/assistencia?espera_horas=168").status_code == 200
