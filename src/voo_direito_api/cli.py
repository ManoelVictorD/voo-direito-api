"""CLI do voo-direito-api: assistencia, regras, metodologia e servidor."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date

from .core.dados import metadados, normas
from .core.direitos import EntradaInvalida, consultar_direitos, metodologia


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="voo-direito-api",
        description="Direitos do passageiro por hora de espera sob as novas regras da ANAC.",
    )
    sub = parser.add_subparsers(dest="comando")
    sub.add_parser("regras", help="lista as normas ANAC embarcadas e a vigência de cada uma")
    sub.add_parser("metodologia", help="metodologia, faixas, fontes e versão dos dados")
    p = sub.add_parser("assistencia", help="consulta os direitos exigíveis para uma espera")
    p.add_argument("--espera-horas", type=float, required=True, help="horas de espera (ex.: 3.5)")
    p.add_argument("--pernoite", action="store_true", help="a espera exige pernoite")
    p.add_argument("--pcd", action="store_true", help="passageiro com deficiência")
    p.add_argument(
        "--situacao",
        default="atraso",
        choices=["atraso", "cancelamento", "embarque-negado"],
        help="situação do voo",
    )
    p.add_argument(
        "--assistencia-negada",
        action="store_true",
        help="a companhia não conseguiu prestar a assistência",
    )
    p.add_argument(
        "--bagagem",
        default="nenhuma",
        choices=["nenhuma", "extraviada", "danificada", "atrasada"],
        help="problema de bagagem, se houver",
    )
    p.add_argument("--referencia", default=None, help="hoje simulado AAAA-MM-DD")
    p.add_argument("--json", action="store_true", help="saída em JSON")
    p_srv = sub.add_parser("servidor", help="sobe a API HTTP")
    p_srv.add_argument("--porta", type=int, default=8000)
    args = parser.parse_args(argv)

    if args.comando == "regras":
        meta = metadados()
        print(f"Base embarcada {meta['versao_dados']} ({meta['atualizado_em']})")
        for norma in normas():
            print(f"{norma['nome']}  vigente desde {norma['vigencia_desde']}  {norma['assunto']}")
        return 0
    if args.comando == "metodologia":
        print(json.dumps(metodologia(), ensure_ascii=False, indent=2))
        return 0
    if args.comando == "assistencia":
        try:
            referencia = date.fromisoformat(args.referencia) if args.referencia else None
            resultado = consultar_direitos(
                espera_horas=args.espera_horas,
                pernoite=args.pernoite,
                pcd=args.pcd,
                situacao=args.situacao,
                assistencia_negada=args.assistencia_negada,
                bagagem=args.bagagem,
                referencia=referencia,
            )
        except (ValueError, EntradaInvalida) as exc:
            print(f"Erro: {exc}", file=sys.stderr)
            return 2
        if args.json:
            print(json.dumps(resultado, ensure_ascii=False, indent=2))
        else:
            print(resultado["resumo"])
            for direito in resultado["direitos"]:
                marca = "EXIGÍVEL" if direito["exigivel_agora"] else "ainda não"
                print(f"  [{marca}] {direito['titulo']} — {direito['norma']}")
                print(f"      {direito['o_que_exigir']}")
            print(resultado["aviso"])
        return 0
    if args.comando == "servidor":
        import uvicorn

        uvicorn.run(
            "voo_direito_api.app:create_app", factory=True, host="127.0.0.1", port=args.porta
        )
        return 0
    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
