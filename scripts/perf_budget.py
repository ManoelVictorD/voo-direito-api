"""Orçamento de performance que reprova (A86/F65) — medido, com ratchet.

Medido em 18/12/2026 neste repositório: núcleo p95 0,02 ms (500
iterações), API via TestClient p95 60 ms (100 requisições, inclui o
overhead do cliente de teste) e demo estática com 20.974 bytes.
Os thresholds abaixo ficam acima do medido só para absorver variação
de runner; apertar quando o medido cair (ratchet), nunca afrouxar sem
registrar o novo medido. Roda no CI (job build-test) e reprova o build.
"""

import os
import sys
import time
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "src"))

# performance budget (thresholds que reprovam)
THRESHOLDS = {
    "nucleo_p95_ms": 10.0,
    "api_p95_ms": 250.0,
    "demo_maxSize_bytes": 65_536,
}


def _p95(tempos):
    ordenados = sorted(tempos)
    return ordenados[int(len(ordenados) * 0.95)]


def main():
    from voo_direito_api.core.direitos import consultar_direitos

    tempos = []
    for _ in range(500):
        inicio = time.perf_counter()
        consultar_direitos(6, pernoite=True, referencia=date(2026, 12, 18))
        tempos.append((time.perf_counter() - inicio) * 1000)
    nucleo = _p95(tempos)

    from fastapi.testclient import TestClient

    from voo_direito_api.app import create_app
    from voo_direito_api.config import Config

    cliente = TestClient(create_app(Config()))
    tempos = []
    for _ in range(100):
        inicio = time.perf_counter()
        resposta = cliente.get("/v1/assistencia", params={"espera_horas": 6})
        if resposta.status_code != 200:
            raise SystemExit(f'API respondeu {resposta.status_code} na medição')
        tempos.append((time.perf_counter() - inicio) * 1000)
    api = _p95(tempos)

    demo = sum(
        os.path.getsize(RAIZ / "demo" / nome)
        for nome in os.listdir(RAIZ / "demo")
    )
    medido = {
        "nucleo_p95_ms": round(nucleo, 3),
        "api_p95_ms": round(api, 2),
        "demo_maxSize_bytes": demo,
    }
    falhas = [
        f"{chave}: medido {medido[chave]} acima do budget {limite}"
        for chave, limite in THRESHOLDS.items()
        if medido[chave] > limite
    ]
    print(f"performance budget medido={medido} thresholds={THRESHOLDS}")
    if falhas:
        print("REPROVA: " + "; ".join(falhas))
        return 1
    print("performance budget PASSA")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
