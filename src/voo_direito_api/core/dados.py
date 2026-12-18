"""Dados embarcados das normas (``data/regras-anac.json``).

Cada norma carrega nome, assunto, vigência, fonte https e data da fonte.
Editar o JSON atualiza a base sem tocar no código; a versão dos dados
vai em toda resposta. A leitura usa descritor aberto + fstat (sem
TOCTOU entre conferir e ler o arquivo).
"""

from __future__ import annotations

import json
import os
import stat
from datetime import date
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

_CACHE: dict[str, Any] | None = None
_TAMANHO_MAXIMO = 1_048_576


def _caminho_dados() -> Path:
    explicito = os.environ.get("VOO_DADOS", "").strip()
    if explicito:
        return Path(explicito)
    return Path(__file__).resolve().parents[3] / "data" / "regras-anac.json"


def _ler_sem_toctou(caminho: Path) -> bytes:
    fd = os.open(caminho, os.O_RDONLY)
    try:
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode) or info.st_size > _TAMANHO_MAXIMO:
            raise ValueError("arquivo de dados inválido ou grande demais")
        partes: list[bytes] = []
        restante = info.st_size
        while restante > 0:
            pedaco = os.read(fd, min(65_536, restante))
            if not pedaco:
                break
            partes.append(pedaco)
            restante -= len(pedaco)
        return b"".join(partes)
    finally:
        os.close(fd)


def _validar_norma(norma: Any) -> None:
    if not isinstance(norma, dict):
        raise ValueError("norma não é um objeto")
    for campo in ("id", "nome", "assunto", "vigencia_desde", "fonte", "data_fonte"):
        if not isinstance(norma.get(campo), str) or not norma[campo].strip():
            raise ValueError(f"norma {norma.get('id')} sem {campo}")
    urls = [t.strip("()[]<>\"',;") for t in norma["fonte"].split() if "://" in t]
    if not any(
        (u := urlparse(t)).scheme == "https" and bool(u.hostname) and "." in u.hostname
        for t in urls
    ):
        raise ValueError(f"norma {norma['id']} sem URL https na fonte")
    date.fromisoformat(norma["vigencia_desde"])
    date.fromisoformat(norma["data_fonte"])


def carregar_dados() -> dict[str, Any]:
    """Lê e valida o arquivo de dados (cache em memória)."""
    global _CACHE
    if _CACHE is None:
        bruto = json.loads(_ler_sem_toctou(_caminho_dados()).decode("utf-8"))
        if not isinstance(bruto, dict) or not isinstance(bruto.get("normas"), list):
            raise ValueError("data/regras-anac.json inválido: falta a lista 'normas'")
        if not bruto["normas"] or not isinstance(bruto.get("faixas"), list) or not bruto["faixas"]:
            raise ValueError("data/regras-anac.json inválido: faltam normas ou faixas")
        vistos: set[str] = set()
        for norma in bruto["normas"]:
            _validar_norma(norma)
            if norma["id"] in vistos:
                raise ValueError(f"norma duplicada: {norma['id']!r}")
            vistos.add(norma["id"])
        for faixa in bruto["faixas"]:
            if not isinstance(faixa, dict) or faixa.get("norma") not in vistos:
                raise ValueError("faixa sem norma conhecida")
            if not isinstance(faixa.get("a_partir_de_horas"), (int, float)):
                raise ValueError("faixa sem a_partir_de_horas numérico")
        _CACHE = bruto
    return _CACHE


def normas() -> list[dict[str, Any]]:
    return list(carregar_dados()["normas"])


def buscar_norma(norma_id: str) -> dict[str, Any]:
    for norma in normas():
        if norma["id"] == norma_id:
            return norma
    raise KeyError(norma_id)


def faixas() -> list[dict[str, Any]]:
    return list(carregar_dados()["faixas"])


def metadados() -> dict[str, Any]:
    dados = carregar_dados()
    return {
        "versao_dados": dados.get("versao_dados"),
        "atualizado_em": dados.get("atualizado_em"),
        "natureza": dados.get("natureza"),
        "fonte_dor": dados.get("fonte_dor"),
        "metodologia_resumo": dados.get("metodologia_resumo"),
        "total_normas": len(normas()),
        "normas": [n["id"] for n in normas()],
    }
