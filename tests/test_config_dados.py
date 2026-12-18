"""Configuração por ambiente, validação dos dados e ramos da API."""

import json

import pytest
from fastapi.testclient import TestClient

from voo_direito_api.app import create_app
from voo_direito_api.config import Config
from voo_direito_api.core import dados


def test_config_do_ambiente(monkeypatch):
    monkeypatch.setenv("VOO_ENV", "production")
    monkeypatch.setenv("VOO_API_KEY", "chave")
    monkeypatch.setenv("VOO_WEBHOOK_SECRET", "segredo")
    monkeypatch.setenv("VOO_RATE_LIMIT_PER_MINUTE", "999999")
    monkeypatch.setenv("VOO_MAX_BODY_BYTES", "lixo")
    cfg = Config.do_ambiente()
    assert cfg.producao is True
    assert cfg.docs is False
    assert cfg.rate_limit_por_minuto == 10_000
    assert cfg.max_body_bytes == 65_536


def test_config_docs_explicito(monkeypatch):
    monkeypatch.setenv("VOO_ENV", "dev")
    monkeypatch.setenv("VOO_DOCS", "false")
    assert Config.do_ambiente().docs is False
    monkeypatch.setenv("VOO_DOCS", "true")
    assert Config.do_ambiente().docs is True


def test_dados_validacao(tmp_path, monkeypatch):
    base = json.loads((dados._caminho_dados()).read_text(encoding="utf-8"))

    def carregar(mutacao):
        copia = json.loads(json.dumps(base))
        mutacao(copia)
        caminho = tmp_path / "regras.json"
        caminho.write_text(json.dumps(copia), encoding="utf-8")
        monkeypatch.setenv("VOO_DADOS", str(caminho))
        dados._CACHE = None
        try:
            return dados.carregar_dados()
        finally:
            dados._CACHE = None
            monkeypatch.delenv("VOO_DADOS", raising=False)

    assert carregar(lambda c: None)["versao_dados"] == base["versao_dados"]
    with pytest.raises(ValueError):
        carregar(lambda c: c.update(normas=[]))
    with pytest.raises(ValueError):
        carregar(lambda c: c["normas"][0].update(fonte="sem url"))
    with pytest.raises(ValueError):
        carregar(lambda c: c["normas"][0].update(nome=""))
    with pytest.raises(ValueError):
        carregar(lambda c: c["normas"].append(dict(c["normas"][0])))
    with pytest.raises(ValueError):
        carregar(lambda c: c["faixas"][0].update(norma="inexistente"))
    with pytest.raises(ValueError):
        carregar(lambda c: c["faixas"][0].update(a_partir_de_horas="dois"))
    with pytest.raises(ValueError):
        carregar(lambda c: c.update(normas=["texto"]))
    with pytest.raises(KeyError):
        dados.buscar_norma("nao-existe")
    assert dados.buscar_norma("res-813-2026")["vigencia_desde"] == "2026-10-26"
    assert dados.faixas() and dados.metadados()["total_normas"] == 4


def test_app_sem_docs_e_erro_interno(monkeypatch):
    c = TestClient(create_app(Config(docs=False)), raise_server_exceptions=False)
    assert c.get("/openapi.json").status_code == 404
    assert "openapi" not in c.get("/").text

    from voo_direito_api import app as modulo_app

    def explodir():
        raise RuntimeError("falha simulada")

    monkeypatch.setattr(modulo_app, "metodologia", explodir)
    c2 = TestClient(create_app(Config()), raise_server_exceptions=False)
    r = c2.get("/v1/metodologia")
    assert r.status_code == 500
    assert "falha simulada" not in r.text


def _hosts_da_csp(csp):
    """Hosts exatos das fontes da CSP, por parse de URL (nunca substring)."""
    from urllib.parse import urlparse

    hosts = set()
    for diretiva in csp.split(";"):
        for fonte in diretiva.split()[1:]:
            host = urlparse(fonte).hostname
            if host:
                hosts.add(host)
    return hosts


def test_docs_csp_propria():
    c = TestClient(create_app(Config(docs=True)))
    r = c.get("/docs")
    assert r.status_code == 200
    # Comparação de hostname exato após parse: substring aceitaria
    # cdn.jsdelivr.net.evil.example ou evil.example/cdn.jsdelivr.net
    # (CodeQL py/incomplete-url-substring-sanitization, alerta #20).
    assert _hosts_da_csp(r.headers["content-security-policy"]) == {
        "cdn.jsdelivr.net",  # script/style do Swagger UI
        "fastapi.tiangolo.com",  # favicon do Swagger UI (img-src)
    }


def test_csp_host_substring_nao_conta():
    # Regressão do alerta #20: o nome permitido em posição arbitrária
    # da URL não pode ser aceito como o host permitido.
    for csp_maliciosa in (
        "script-src https://cdn.jsdelivr.net.evil.example",
        "script-src https://evil.example/cdn.jsdelivr.net",
        "script-src https://evilcdn.jsdelivr.net.example",
    ):
        assert "cdn.jsdelivr.net" not in _hosts_da_csp(csp_maliciosa)


def test_prod_sem_webhook_secret_nao_sobe(monkeypatch):
    # ESP-05 (18/12/2026): produção servia webhook sem assinatura
    # (assinado: false). Mesma trava da api_key: sem segredo, não sobe.
    with pytest.raises(RuntimeError, match="VOO_WEBHOOK_SECRET"):
        Config(ambiente="prod", api_key="chave-teste")
    monkeypatch.setenv("VOO_ENV", "production")
    monkeypatch.setenv("VOO_API_KEY", "chave-teste")
    monkeypatch.delenv("VOO_WEBHOOK_SECRET", raising=False)
    with pytest.raises(RuntimeError, match="VOO_WEBHOOK_SECRET"):
        Config.do_ambiente()


def test_config_direto_deriva_docs_do_ambiente():
    # ESP-05: Config(ambiente="prod", ...) construído direto nascia com
    # docs=True; só do_ambiente() desligava. Derivar no __post_init__.
    prod = Config(ambiente="prod", api_key="chave-teste", webhook_secret="segredo-teste")
    assert prod.docs is False
    assert Config(ambiente="staging").docs is False
    assert Config(ambiente="dev").docs is True
    # Explícito do operador continua mandando.
    assert (
        Config(
            ambiente="prod", api_key="chave-teste", webhook_secret="segredo-teste", docs=True
        ).docs
        is True
    )
    assert Config(ambiente="dev", docs=False).docs is False
