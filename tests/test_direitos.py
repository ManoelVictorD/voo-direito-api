"""Unidade do núcleo de direitos: faixas, vigências e bordas exatas."""

from datetime import date

import pytest

from voo_direito_api.core.dados import normas
from voo_direito_api.core.direitos import EntradaInvalida, consultar_direitos, metodologia
from voo_direito_api.core.webhook import assinar, montar_eventos, serializar, validar_assinatura

REF = date(2026, 12, 18)


def direito(resultado, direito_id):
    return next(d for d in resultado["direitos"] if d["id"] == direito_id)


def test_espera_curta_so_informacao():
    r = consultar_direitos(1.5, referencia=REF)
    assert r["exigiveis_agora"] == ["informacao"]
    assert direito(r, "alimentacao")["exigivel_agora"] is False
    assert direito(r, "comunicacao")["exigivel_agora"] is False
    assert "NÃO existe mais" in direito(r, "comunicacao")["titulo"]


def test_faixa_alimentacao_borda_exata():
    assert (
        direito(consultar_direitos(1.99, referencia=REF), "alimentacao")["exigivel_agora"] is False
    )
    assert direito(consultar_direitos(2.0, referencia=REF), "alimentacao")["exigivel_agora"] is True


def test_faixa_hospedagem_exige_pernoite():
    sem = consultar_direitos(6, pernoite=False, referencia=REF)
    assert direito(sem, "hospedagem-traslado")["exigivel_agora"] is False
    assert "pernoite" in direito(sem, "hospedagem-traslado")["o_que_exigir"]
    com = consultar_direitos(4.0, pernoite=True, referencia=REF)
    assert direito(com, "hospedagem-traslado")["exigivel_agora"] is True
    antes = consultar_direitos(3.99, pernoite=True, referencia=REF)
    assert direito(antes, "hospedagem-traslado")["exigivel_agora"] is False


def test_reembolso_despesas_sete_dias():
    r = consultar_direitos(5, pernoite=True, assistencia_negada=True, referencia=REF)
    d = direito(r, "reembolso-despesas")
    assert d["exigivel_agora"] is True
    assert "7 dias" in d["prazo"]
    sem = consultar_direitos(5, pernoite=True, referencia=REF)
    assert all(x["id"] != "reembolso-despesas" for x in sem["direitos"])


def test_cancelamento_e_embarque_negado_reacomodacao():
    for situacao in ("cancelamento", "embarque-negado"):
        r = consultar_direitos(0.5, situacao=situacao, referencia=REF)
        assert direito(r, "reacomodacao-reembolso")["exigivel_agora"] is True
    r = consultar_direitos(0.5, situacao="atraso", referencia=REF)
    assert all(x["id"] != "reacomodacao-reembolso" for x in r["direitos"])


def test_pcd_e_bagagem():
    r = consultar_direitos(3, pcd=True, bagagem="extraviada", referencia=REF)
    assert direito(r, "assistencia-prioritaria")["norma"] == "Resolução ANAC nº 280/2013"
    assert direito(r, "bagagem")["exigivel_agora"] is True
    for bagagem in ("danificada", "atrasada"):
        r = consultar_direitos(1, bagagem=bagagem, referencia=REF)
        assert direito(r, "bagagem")["exigivel_agora"] is True


def test_todo_direito_tem_norma_fonte_e_data():
    r = consultar_direitos(
        8,
        pernoite=True,
        pcd=True,
        situacao="cancelamento",
        assistencia_negada=True,
        bagagem="danificada",
        referencia=REF,
    )
    assert len(r["direitos"]) == 8
    for d in r["direitos"]:
        assert d["norma"] and d["vigencia_desde"] and "https://" in d["fonte"] and d["data_fonte"]
    assert r["versao_dados"] == "2026.12.18"
    assert "educativo" in r["aviso"]


def test_antes_da_vigencia_nao_aplica_regra_nova():
    r = consultar_direitos(6, pernoite=True, referencia=date(2026, 10, 25))
    assert r["regras_vigentes_na_referencia"]["assistencia_res_813_2026"] is False
    assert direito(r, "alimentacao")["exigivel_agora"] is False
    assert "regra antiga" in direito(r, "comunicacao")["o_que_exigir"]
    r2 = consultar_direitos(6, pernoite=True, referencia=date(2026, 10, 26))
    assert r2["regras_vigentes_na_referencia"]["assistencia_res_813_2026"] is True
    assert direito(r2, "alimentacao")["exigivel_agora"] is True
    r3 = consultar_direitos(1, referencia=date(2026, 11, 24))
    assert r3["regras_vigentes_na_referencia"]["informacao_res_819_2026"] is False
    r4 = consultar_direitos(1, referencia=date(2026, 11, 25))
    assert r4["regras_vigentes_na_referencia"]["informacao_res_819_2026"] is True


@pytest.mark.parametrize(
    "kwargs",
    [
        {"espera_horas": -1},
        {"espera_horas": 169},
        {"espera_horas": float("nan")},
        {"espera_horas": float("inf")},
        {"espera_horas": True},
        {"espera_horas": "3"},
        {"espera_horas": 3, "situacao": "greve"},
        {"espera_horas": 3, "bagagem": "perdida"},
        {"espera_horas": 3, "pernoite": "sim"},
        {"espera_horas": 3, "referencia": date(2025, 12, 31)},
        {"espera_horas": 3, "referencia": date(2029, 1, 1)},
    ],
)
def test_entrada_invalida(kwargs):
    with pytest.raises(EntradaInvalida):
        consultar_direitos(**kwargs)


def test_metodologia_completa():
    m = metodologia()
    assert m["reembolso_despesas_dias"] == 7
    assert [f["a_partir_de_horas"] for f in m["faixas"]] == [0, 2, 4]
    assert len(m["normas"]) == 4


def test_webhook_eventos_e_assinatura():
    eventos = montar_eventos(normas(), date(2026, 9, 1))
    assert eventos
    assert all(e["evento"].startswith("voo.regra.") for e in eventos)
    assert {e["dias_para_o_evento"] for e in eventos} == {30, 7, 1, 0}
    assert montar_eventos(normas(), date(2027, 6, 1)) == []
    evento = eventos[0]
    assinatura = assinar(evento, "segredo-teste", 1_700_000_000)
    corpo = serializar(evento)
    assert validar_assinatura(corpo, assinatura, "segredo-teste", 1_700_000_100)
    assert not validar_assinatura(corpo, assinatura, "outro", 1_700_000_100)
    assert not validar_assinatura(corpo, assinatura, "segredo-teste", 1_700_001_000)
    assert not validar_assinatura(corpo, "lixo", "segredo-teste", 1_700_000_100)
    assert not validar_assinatura(corpo, "", "segredo-teste", 1_700_000_100)
