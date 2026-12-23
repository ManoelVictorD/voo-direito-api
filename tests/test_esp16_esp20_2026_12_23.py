"""Gate ESP-16/ESP-20 (2026-12-23): cores forcadas
com cores do sistema e foco visivel, runbook de operacao completo.
Remover o bloco ou uma secao reprova a suite e o CI."""

from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


def test_forced_colors_esp16():
    css = (RAIZ / "demo/styles.css").read_text(encoding="utf-8")
    assert "@media (forced-colors: active)" in css
    bloco = css.split("@media (forced-colors: active)", 1)[1]
    for cor in (
        "Canvas",
        "CanvasText",
        "Highlight",
        "HighlightText",
        "ButtonFace",
        "ButtonText",
        "LinkText",
        "GrayText",
    ):
        assert cor in bloco, cor
    assert ":focus-visible" in bloco
    assert "outline: 3px solid Highlight" in bloco
    assert "forced-color-adjust: none" not in bloco


def test_runbook_esp20_secoes_e_queima():
    runbook = (RAIZ / "docs" / "RUNBOOK.md").read_text(encoding="utf-8")
    for secao in [
        "## Sintomas e primeiros sinais",
        "## Onde olhar: logs, métricas e health",
        "## Diagnóstico passo a passo",
        "## Mitigação",
        "## Rollback",
        "## Alerta por taxa de queima do orçamento de erro",
        "## Escalação",
        "## Pós-incidente",
    ]:
        assert secao in runbook, secao
    assert "docs/ROLLBACK.md" in runbook
    assert "docs/SLO.md" in runbook
    for limiar in ("14,4x", "6x", "1 h", "5 min", "6 h", "30 min"):
        assert limiar in runbook, limiar
    assert "\u2014" not in runbook
    especialistas = (RAIZ / "docs" / "ESPECIALISTAS.md").read_text(encoding="utf-8")
    assert "RUNBOOK.md" in especialistas
