"""CLI, demo estática, frescor, snapshot e higiene do repositório."""

import json
import re
import subprocess
import sys
from pathlib import Path

from voo_direito_api.cli import main

RAIZ = Path(__file__).resolve().parent.parent


def test_cli_regras(capsys):
    assert main(["regras"]) == 0
    saida = capsys.readouterr().out
    assert "813/2026" in saida and "819/2026" in saida


def test_cli_assistencia(capsys):
    assert (
        main(["assistencia", "--espera-horas", "6", "--pernoite", "--referencia", "2026-12-18"])
        == 0
    )
    saida = capsys.readouterr().out
    assert "EXIGÍVEL" in saida and "Hospedagem" in saida


def test_cli_assistencia_json(capsys):
    assert main(["assistencia", "--espera-horas", "3", "--json", "--referencia", "2026-12-18"]) == 0
    corpo = json.loads(capsys.readouterr().out)
    assert "alimentacao" in corpo["exigiveis_agora"]


def test_cli_metodologia_e_erro(capsys):
    assert main(["metodologia"]) == 0
    assert "faixas" in capsys.readouterr().out
    assert main(["assistencia", "--espera-horas", "999"]) == 2
    assert main([]) == 0


def test_demo_sem_innerhtml_console_ou_externo():
    html = (RAIZ / "demo/index.html").read_text(encoding="utf-8")
    js = (RAIZ / "demo/app.js").read_text(encoding="utf-8")
    css = (RAIZ / "demo/styles.css").read_text(encoding="utf-8")
    assert "innerHTML" not in js
    assert "console." not in js and "console." not in html
    assert "http://" not in html and 'src="http' not in html and 'href="http' not in html
    assert "Content-Security-Policy" in html
    assert "frame-ancestors" not in html
    # Identidade própria: azul petróleo + coral; nunca paleta Armadaine.
    assert "#073b4c" in css.lower() and "#ff7a59" in css.lower()
    for proibida in ("#0a1628", "#00d4b8", "#ffb020"):
        assert proibida not in css.lower()
    # UI enxuta (piso 694): arquivos da demo abaixo de 800 linhas.
    for texto in (html, js, css):
        assert len(texto.splitlines()) <= 800


def test_demo_mesmas_faixas_da_api():
    js = (RAIZ / "demo/app.js").read_text(encoding="utf-8")
    assert "espera >= 2" in js and "espera >= 4" in js
    assert "813/2026" in js and "819/2026" in js


def test_frescor_dentro_da_validade():
    resultado = subprocess.run(
        [sys.executable, "scripts/frescor_check.py"],
        cwd=RAIZ,
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    assert resultado.returncode == 0, resultado.stdout + resultado.stderr


def test_snapshot_resposta():
    from datetime import date

    from voo_direito_api.core.direitos import consultar_direitos

    esperado = json.loads((RAIZ / "tests/snapshots/assistencia.json").read_text(encoding="utf-8"))
    obtido = consultar_direitos(
        6,
        pernoite=True,
        pcd=True,
        situacao="cancelamento",
        assistencia_negada=True,
        bagagem="extraviada",
        referencia=date(2026, 12, 18),
    )
    assert obtido == esperado


def test_sem_residuo_do_modelo():
    padrao = re.compile(r"matricula|matrícula", re.IGNORECASE)
    for caminho in RAIZ.rglob("*"):
        if (
            caminho.is_file()
            and ".git" not in caminho.parts
            and caminho.name != "test_cli_demo.py"
            and caminho.suffix
            in (
                ".py",
                ".md",
                ".html",
                ".js",
                ".css",
                ".json",
                ".yml",
                ".toml",
                ".txt",
            )
        ):
            assert not padrao.search(caminho.read_text(encoding="utf-8", errors="ignore")), caminho


def test_performance_nucleo():
    import time
    from datetime import date

    from voo_direito_api.core.direitos import consultar_direitos

    tempos = []
    for _ in range(200):
        inicio = time.perf_counter()
        consultar_direitos(6, pernoite=True, referencia=date(2026, 12, 18))
        tempos.append((time.perf_counter() - inicio) * 1000)
    tempos.sort()
    p95 = tempos[int(len(tempos) * 0.95)]
    assert p95 < 50, f"p95 do núcleo {p95:.2f}ms acima do orçamento de 50ms"
