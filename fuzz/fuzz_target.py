"""Fuzzing (A46): entrada arbitrária nunca quebra o motor de direitos."""

import sys
from datetime import date, timedelta

import atheris

sys.path.insert(0, "src")

from voo_direito_api.core.direitos import EntradaInvalida, consultar_direitos  # noqa: E402

SITUACOES = ["atraso", "cancelamento", "embarque-negado", "greve", ""]
BAGAGENS = ["nenhuma", "extraviada", "danificada", "atrasada", "sumiu"]


def testar(dados: bytes) -> None:
    if len(dados) < 8:
        return
    espera = (int.from_bytes(dados[0:2], "big") % 20000) / 100.0
    referencia = date(2026, 1, 1) + timedelta(days=int.from_bytes(dados[2:4], "big") % 1200)
    try:
        resultado = consultar_direitos(
            espera_horas=espera,
            pernoite=bool(dados[4] & 1),
            pcd=bool(dados[4] & 2),
            situacao=SITUACOES[dados[5] % len(SITUACOES)],
            assistencia_negada=bool(dados[4] & 4),
            bagagem=BAGAGENS[dados[6] % len(BAGAGENS)],
            referencia=referencia,
        )
    except EntradaInvalida:
        return
    assert resultado["direitos"]
    for direito in resultado["direitos"]:
        assert direito["norma"] and direito["fonte"]


if __name__ == "__main__":
    atheris.Setup(sys.argv, testar)
    atheris.Fuzz()
