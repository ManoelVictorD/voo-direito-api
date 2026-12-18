"""Núcleo de direitos do passageiro por hora de espera (regras ANAC).

Faixas vigentes desde 26/10/2026 (Resolução ANAC nº 813/2026, que
alterou a nº 400/2016): alimentação a partir de 2h de espera;
hospedagem e traslado a partir de 4h quando há pernoite; reembolso das
despesas comprovadas em até 7 dias quando a companhia não consegue
prestar a assistência. A comunicação gratuita após 1h, que existia na
regra antiga, não existe mais — a resposta diz isso com todas as
letras para ninguém cobrar o direito revogado. Informação ao
passageiro: Resolução nº 819/2026, desde 25/11/2026.

Determinístico e sem dado pessoal: entrada é só espera/situação/flags.
"""

from __future__ import annotations

import math
from datetime import date
from typing import Any

from .dados import buscar_norma, metadados, normas

AVISO = (
    "Conteúdo educativo sobre as regras da ANAC vigentes na data de referência; "
    "não é aconselhamento jurídico e não substitui a informação oficial da "
    "companhia aérea e da ANAC. Guarde comprovantes de tudo."
)
SITUACOES = ("atraso", "cancelamento", "embarque-negado")
BAGAGENS = ("nenhuma", "extraviada", "danificada", "atrasada")
ESPERA_MAXIMA_HORAS = 168.0
FAIXA_ALIMENTACAO_HORAS = 2.0
FAIXA_HOSPEDAGEM_HORAS = 4.0
PRAZO_REEMBOLSO_DESPESAS_DIAS = 7


def _horas(valor: float) -> str:
    """Horas em pt-BR: 3,5h (nunca 3.5h no texto para o passageiro)."""
    return f"{valor:g}h".replace(".", ",")


class EntradaInvalida(ValueError):
    """Entrada fora do domínio — a API traduz para 422 sem eco."""


def _fonte(norma_id: str) -> dict[str, Any]:
    norma = buscar_norma(norma_id)
    return {
        "norma": norma["nome"],
        "vigencia_desde": norma["vigencia_desde"],
        "fonte": norma["fonte"],
        "data_fonte": norma["data_fonte"],
    }


def _vigente(norma_id: str, referencia: date) -> bool:
    return referencia >= date.fromisoformat(buscar_norma(norma_id)["vigencia_desde"])


def _direito(
    direito_id: str,
    titulo: str,
    exigivel: bool,
    texto: str,
    norma_id: str,
    prazo: str | None = None,
) -> dict[str, Any]:
    return {
        "id": direito_id,
        "titulo": titulo,
        "exigivel_agora": exigivel,
        "o_que_exigir": texto,
        "prazo": prazo,
        **_fonte(norma_id),
    }


def consultar_direitos(
    espera_horas: float,
    pernoite: bool = False,
    pcd: bool = False,
    situacao: str = "atraso",
    assistencia_negada: bool = False,
    bagagem: str = "nenhuma",
    referencia: date | None = None,
) -> dict[str, Any]:
    """Direitos exigíveis para a espera/situação informadas."""
    if isinstance(espera_horas, bool) or not isinstance(espera_horas, (int, float)):
        raise EntradaInvalida("espera_horas deve ser um número de horas")
    espera = float(espera_horas)
    if not math.isfinite(espera) or espera < 0 or espera > ESPERA_MAXIMA_HORAS:
        raise EntradaInvalida("espera_horas deve estar entre 0 e 168")
    if situacao not in SITUACOES:
        raise EntradaInvalida("situacao deve ser atraso, cancelamento ou embarque-negado")
    if bagagem not in BAGAGENS:
        raise EntradaInvalida("bagagem deve ser nenhuma, extraviada, danificada ou atrasada")
    for nome, valor in (
        ("pernoite", pernoite),
        ("pcd", pcd),
        ("assistencia_negada", assistencia_negada),
    ):
        if not isinstance(valor, bool):
            raise EntradaInvalida(f"{nome} deve ser verdadeiro ou falso")
    ref = referencia or date.today()
    if not (date(2026, 1, 1) <= ref <= date(2028, 12, 31)):
        raise EntradaInvalida("referencia fora do intervalo suportado (2026-2028)")

    assistencia_vigente = _vigente("res-813-2026", ref)
    informacao_vigente = _vigente("res-819-2026", ref)
    direitos: list[dict[str, Any]] = []

    direitos.append(
        _direito(
            "informacao",
            "Informação clara sobre o voo e os seus direitos",
            informacao_vigente,
            "A companhia tem que informar o motivo e a previsão do atraso ou "
            "cancelamento e quais são os seus direitos, sem você precisar caçar "
            "essa informação. Peça a declaração de contingência por escrito."
            if informacao_vigente
            else "Na data de referência a regra nova de informação (25/11/2026) "
            "ainda não vigorava; valia o dever geral de informação da Resolução "
            "nº 400/2016.",
            "res-819-2026" if informacao_vigente else "res-400-2016",
        )
    )
    direitos.append(
        _direito(
            "comunicacao",
            "Comunicação gratuita após 1h — NÃO existe mais",
            False,
            "Na regra antiga, após 1h de espera a companhia oferecia comunicação "
            "gratuita (ligação/internet). Desde 26/10/2026 esse item saiu da "
            "assistência: não adianta cobrar no balcão; o que vale agora é "
            "alimentação a partir de 2h e hospedagem a partir de 4h com pernoite."
            if assistencia_vigente
            else "Na data de referência ainda valia a regra antiga da Resolução "
            "nº 400/2016, que previa comunicação gratuita após 1h de espera.",
            "res-813-2026" if assistencia_vigente else "res-400-2016",
        )
    )
    alimentacao = assistencia_vigente and espera >= FAIXA_ALIMENTACAO_HORAS
    direitos.append(
        _direito(
            "alimentacao",
            "Alimentação a partir de 2h de espera",
            alimentacao,
            "Com 2h ou mais de espera, a companhia deve oferecer alimentação "
            "(refeição ou voucher equivalente). Peça no balcão e guarde o "
            "comprovante do que for entregue."
            if alimentacao
            else f"Faltam {_horas(max(0.0, FAIXA_ALIMENTACAO_HORAS - espera))} para a "
            "faixa da alimentação (2h de espera), se a espera continuar.",
            "res-813-2026" if assistencia_vigente else "res-400-2016",
            prazo="a partir de 2h de espera",
        )
    )
    hospedagem = assistencia_vigente and espera >= FAIXA_HOSPEDAGEM_HORAS and pernoite
    if espera >= FAIXA_HOSPEDAGEM_HORAS and not pernoite:
        texto_hosp = (
            "A espera passou de 4h, mas hospedagem e traslado só são devidos "
            "quando a espera exige pernoite. Se o novo voo só sai amanhã, "
            "informe pernoite=sim e cobre hotel e traslado."
        )
    elif hospedagem:
        texto_hosp = (
            "Com 4h ou mais de espera e pernoite, a companhia deve oferecer "
            "hospedagem e o traslado de ida e volta entre aeroporto e hotel. "
            "Não aceite pagar do bolso sem antes registrar a negativa."
        )
    else:
        texto_hosp = (
            f"Faltam {_horas(max(0.0, FAIXA_HOSPEDAGEM_HORAS - espera))} para a faixa "
            "de hospedagem (4h de espera com pernoite), se a espera continuar."
        )
    direitos.append(
        _direito(
            "hospedagem-traslado",
            "Hospedagem e traslado a partir de 4h com pernoite",
            hospedagem,
            texto_hosp,
            "res-813-2026" if assistencia_vigente else "res-400-2016",
            prazo="a partir de 4h de espera, havendo pernoite",
        )
    )
    if assistencia_negada:
        direitos.append(
            _direito(
                "reembolso-despesas",
                "Reembolso das despesas comprovadas em até 7 dias",
                assistencia_vigente,
                "Se a companhia não conseguiu prestar a assistência devida, você "
                "pode gastar por conta própria (alimentação, hospedagem, "
                "traslado) e pedir o reembolso das despesas comprovadas: guarde "
                "notas e recibos e protocole o pedido; o pagamento deve sair em "
                "até 7 dias.",
                "res-813-2026" if assistencia_vigente else "res-400-2016",
                prazo="pagamento em até 7 dias do pedido com comprovantes",
            )
        )
    if situacao in ("cancelamento", "embarque-negado") or espera >= FAIXA_HOSPEDAGEM_HORAS:
        direitos.append(
            _direito(
                "reacomodacao-reembolso",
                "Reacomodação ou reembolso do bilhete — a escolha é sua",
                True,
                "Em cancelamento, embarque negado ou atraso longo, você escolhe: "
                "ser reacomodado no próximo voo disponível (da mesma companhia "
                "ou de outra) ou receber o reembolso do trecho não voado. A "
                "companhia não pode impor a opção que sai mais barata para ela.",
                "res-400-2016",
            )
        )
    if pcd:
        direitos.append(
            _direito(
                "assistencia-prioritaria",
                "Assistência prioritária (passageiro com deficiência)",
                True,
                "Passageiro com necessidade de assistência especial tem prioridade "
                "na assistência, na reacomodação e no embarque, incluindo o "
                "acompanhante quando aplicável. Avise a companhia e peça o "
                "registro do atendimento prioritário.",
                "res-280-2013",
            )
        )
    if bagagem != "nenhuma":
        rotulo = {
            "extraviada": "bagagem extraviada",
            "danificada": "bagagem danificada",
            "atrasada": "bagagem atrasada",
        }[bagagem]
        direitos.append(
            _direito(
                "bagagem",
                f"Registro imediato: {rotulo}",
                True,
                "Registre a ocorrência ainda no aeroporto, no balcão da companhia, "
                "e guarde o comprovante do registro (RIB) e a etiqueta da "
                "bagagem. Sem esse registro na hora, provar o problema depois "
                "fica muito mais difícil; a companhia deve localizar e devolver "
                "a bagagem ou indenizar conforme a Resolução nº 400/2016.",
                "res-400-2016",
                prazo="registrar imediatamente, ainda no aeroporto",
            )
        )

    exigiveis = [d["id"] for d in direitos if d["exigivel_agora"]]
    if exigiveis:
        resumo = (
            f"Com {_horas(espera)} de espera ({situacao}), você já pode exigir: "
            + ", ".join(d["titulo"] for d in direitos if d["exigivel_agora"])
            + "."
        )
    else:
        resumo = (
            f"Com {_horas(espera)} de espera ({situacao}), nenhuma faixa de "
            "assistência foi atingida ainda; acompanhe o relógio — alimentação "
            "a partir de 2h, hospedagem a partir de 4h com pernoite."
        )
    meta = metadados()
    return {
        "consulta": {
            "espera_horas": espera,
            "pernoite": pernoite,
            "pcd": pcd,
            "situacao": situacao,
            "assistencia_negada": assistencia_negada,
            "bagagem": bagagem,
            "referencia": ref.isoformat(),
        },
        "resumo": resumo,
        "direitos": direitos,
        "exigiveis_agora": exigiveis,
        "regras_vigentes_na_referencia": {
            "assistencia_res_813_2026": assistencia_vigente,
            "informacao_res_819_2026": informacao_vigente,
        },
        "versao_dados": meta["versao_dados"],
        "aviso": AVISO,
    }


def metodologia() -> dict[str, Any]:
    meta = metadados()
    return {
        "metodologia": meta["metodologia_resumo"],
        "natureza": meta["natureza"],
        "fonte_dor": meta["fonte_dor"],
        "faixas": [
            {"a_partir_de_horas": 0, "direito": "informação ao passageiro (Res. 819/2026)"},
            {"a_partir_de_horas": 2, "direito": "alimentação (Res. 813/2026)"},
            {
                "a_partir_de_horas": 4,
                "direito": "hospedagem e traslado com pernoite (Res. 813/2026)",
            },
        ],
        "reembolso_despesas_dias": PRAZO_REEMBOLSO_DESPESAS_DIAS,
        "normas": [
            {
                "id": n["id"],
                "nome": n["nome"],
                "assunto": n["assunto"],
                "vigencia_desde": n["vigencia_desde"],
                "fonte": n["fonte"],
                "data_fonte": n["data_fonte"],
            }
            for n in normas()
        ],
        "versao_dados": meta["versao_dados"],
        "atualizado_em": meta["atualizado_em"],
        "aviso": AVISO,
    }
