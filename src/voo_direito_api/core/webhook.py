"""Webhook de mudança de regra: evento pronto, assinado e validável.

A API não persiste nada nem chama URL de terceiro (sem SSRF por
desenho): ela monta os eventos de vigência/revisão de cada norma
(30, 7, 1 e 0 dias antes da vigência e da data de revisão de frescor),
assina o payload com HMAC-SHA256 quando há segredo configurado e
oferece a validação da assinatura com tolerância anti-replay. Quem
integra agenda o disparo no próprio sistema.
"""

from __future__ import annotations

import hashlib
import hmac
import json
from datetime import date, timedelta
from typing import Any

MARCOS_DIAS = (30, 7, 1, 0)
TOLERANCIA_REPLAY_SEGUNDOS = 300


def _chave_idempotencia(norma_id: str, tipo: str, data_evento: str, marco: int) -> str:
    bruto = f"{norma_id}|{tipo}|{data_evento}|{marco}"
    return hashlib.sha256(bruto.encode("utf-8")).hexdigest()


def montar_eventos(normas: list[dict[str, Any]], referencia: date) -> list[dict[str, Any]]:
    """Eventos futuros de vigência de norma, em ordem de disparo."""
    eventos: list[dict[str, Any]] = []
    for norma in normas:
        bruto = norma["vigencia_desde"]
        data_evento = date.fromisoformat(bruto)
        for marco in MARCOS_DIAS:
            disparar_em = data_evento - timedelta(days=marco)
            if disparar_em < referencia:
                continue
            eventos.append(
                {
                    "evento": "voo.regra.vigencia" if marco else "voo.regra.vigente",
                    "versao": "1",
                    "idempotencia": _chave_idempotencia(norma["id"], "vigencia", bruto, marco),
                    "disparar_em": disparar_em.isoformat(),
                    "dias_para_o_evento": marco,
                    "norma_id": norma["id"],
                    "norma": norma["nome"],
                    "assunto": norma["assunto"],
                    "data_evento": bruto,
                    "fonte": norma["fonte"],
                    "data_fonte": norma["data_fonte"],
                    "acao": (
                        f"{norma['nome']} entra em vigor hoje; atualize as respostas "
                        "de direitos do passageiro."
                        if marco == 0
                        else f"Faltam {marco} dia(s) para {norma['nome']} vigorar; "
                        "prepare a atualização das regras."
                    ),
                }
            )
    eventos.sort(key=lambda e: (e["disparar_em"], e["norma_id"], e["evento"]))
    return eventos


def serializar(payload: dict[str, Any]) -> bytes:
    return json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode(
        "utf-8"
    )


def assinar(payload: dict[str, Any], segredo: str, timestamp: int) -> str:
    """Cabeçalho ``t=<unix>,v1=<hmac-sha256 hex>`` sobre ``t.payload``."""
    corpo = serializar(payload)
    mac = hmac.new(
        segredo.encode("utf-8"), f"{timestamp}.".encode() + corpo, hashlib.sha256
    ).hexdigest()
    return f"t={timestamp},v1={mac}"


def validar_assinatura(
    corpo: bytes,
    cabecalho: str,
    segredo: str,
    agora: int,
    tolerancia: int = TOLERANCIA_REPLAY_SEGUNDOS,
) -> bool:
    """Valida HMAC + tolerância de tempo (anti-replay), em tempo constante."""
    if not segredo or not cabecalho or len(cabecalho) > 200:
        return False
    partes: dict[str, str] = {}
    for pedaco in cabecalho.split(","):
        if "=" not in pedaco:
            return False
        chave, valor = pedaco.split("=", 1)
        partes[chave.strip()] = valor.strip()
    try:
        timestamp = int(partes.get("t", ""))
    except ValueError:
        return False
    recebido = partes.get("v1", "")
    if not recebido or abs(agora - timestamp) > tolerancia:
        return False
    esperado = hmac.new(
        segredo.encode("utf-8"), f"{timestamp}.".encode() + corpo, hashlib.sha256
    ).hexdigest()
    return hmac.compare_digest(recebido, esperado)
