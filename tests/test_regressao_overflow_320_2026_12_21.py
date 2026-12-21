"""Regressão 2026-12-21 (AUD-02/A149).

Em 320px o <code> da consulta GET /assistencia?... ia até 376px
(overflow 56) por não quebrar. Código longo quebra no próprio bloco.
"""

from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


def test_code_longo_quebra_em_320():
    css = (RAIZ / "demo" / "styles.css").read_text(encoding="utf-8")
    bloco = css.split("code {", 1)[1].split("}", 1)[0]
    assert "overflow-wrap: anywhere" in bloco
