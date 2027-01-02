"""Testes da Fase 2: sincronização JSON/JS determinística, capas PNG e Node VM."""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest

from src.portfolio_catalog import construir_payload_portfolio
from src.sync_portfolio import (
    DEFAULT_OUT_JS,
    DEFAULT_OUT_JSON,
    exportar_catalogo_json_e_js,
    ler_cabecalho_png,
    validar_capas_presentes,
)

ROOT = Path(__file__).resolve().parent.parent


def test_sync_json_e_js_deterministico_e_identico(tmp_path: Path) -> None:
    assert DEFAULT_OUT_JSON.exists(), "outputs/portfolio_catalog.json ausente"
    assert DEFAULT_OUT_JS.exists(), "site/assets/js/catalog_data.js ausente"

    esperado = construir_payload_portfolio()
    disco_json = json.loads(DEFAULT_OUT_JSON.read_text(encoding="utf-8"))
    assert disco_json == esperado

    js_txt = DEFAULT_OUT_JS.read_text(encoding="utf-8")
    prefixo = "window.PORTFOLIO_DATA = Object.freeze("
    assert prefixo in js_txt
    inicio = js_txt.index(prefixo) + len(prefixo)
    fim = js_txt.rindex(");")
    assert json.loads(js_txt[inicio:fim]) == esperado

    tmp_json = tmp_path / "catalog.json"
    tmp_js = tmp_path / "catalog.js"
    exportar_catalogo_json_e_js(out_json=tmp_json, out_js=tmp_js)
    assert tmp_json.read_text(encoding="utf-8") == DEFAULT_OUT_JSON.read_text(encoding="utf-8")
    assert tmp_js.read_text(encoding="utf-8") == DEFAULT_OUT_JS.read_text(encoding="utf-8")


def test_todas_9_capas_png_1280x769_presentes_e_validas() -> None:
    payload = construir_payload_portfolio()
    capas = validar_capas_presentes(payload)
    assert len(capas) == 12
    for capa in capas:
        width, height, bit_depth, color_type = ler_cabecalho_png(capa)
        assert (width, height) == (1280, 769), (
            f"Dimensão inesperada em {capa.name}: {width}x{height}"
        )
        assert bit_depth == 8, f"bit_depth inesperado em {capa.name}: {bit_depth}"
        assert color_type in (2, 6), f"color_type inesperado em {capa.name}: {color_type}"
        assert capa.stat().st_size > 15_000, f"Capa suspeitamente pequena: {capa.name}"


def test_catalog_data_js_node_vm_frozen_e_contadores() -> None:
    if shutil.which("node") is None:
        pytest.skip("Node.js não disponível")

    node_script = r"""
const fs = require("fs");
const vm = require("vm");
const assert = require("assert");

const sandbox = { window: null };
sandbox.window = sandbox;
vm.createContext(sandbox);
vm.runInContext(fs.readFileSync("site/assets/js/catalog_data.js", "utf8"), sandbox);

const data = sandbox.window.PORTFOLIO_DATA;
assert.strictEqual(Object.isFrozen(data), true);
assert.strictEqual(data.resumo_contadores.total_projetos, 12);
assert.strictEqual(data.resumo_contadores.com_demo_ao_vivo, 9);
assert.strictEqual(data.resumo_contadores.por_categoria.dados_bi, 6);
assert.strictEqual(data.resumo_contadores.por_categoria.automacao_ia, 3);
assert.strictEqual(data.resumo_contadores.por_categoria.web_lp, 3);
assert.strictEqual(data.skills.length, 6);
assert.strictEqual(data.processo_trabalho.length, 4);
assert.strictEqual(data.canais_publicos.length, 4);
assert.strictEqual(data.projetos.length, 12);
console.log("CATALOG_JS_OK");
"""
    res = subprocess.run(
        ["node", "-e", node_script],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    assert res.returncode == 0, f"Node VM falhou: {res.stderr or res.stdout}"
    assert res.stdout.strip() == "CATALOG_JS_OK"
