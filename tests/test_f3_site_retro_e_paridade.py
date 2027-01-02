"""Testes da Fase 3: CSP, segurança DOM/CSS, estrutura retrô pixel e paridade Python ↔ JS."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from src.portfolio_catalog import construir_payload_portfolio, filtrar_projetos

ROOT = Path(__file__).resolve().parent.parent
INDEX_HTML = ROOT / "site" / "index.html"
STYLES_CSS = ROOT / "site" / "assets" / "css" / "styles.css"
CATALOG_JS = ROOT / "site" / "assets" / "js" / "catalog_data.js"
SCENE_JS = ROOT / "site" / "assets" / "js" / "pixel_scene.js"
APP_JS = ROOT / "site" / "assets" / "js" / "portfolio_app.js"

FORBIDDEN_JS_PATTERNS = (
    ".style.",
    ".innerHTML",
    ".outerHTML",
    "insertAdjacentHTML",
    "document.write",
    "new Function",
    "eval(",
)


def test_html_csp_secoes_e_seguranca_estatica() -> None:
    for path in (INDEX_HTML, STYLES_CSS, CATALOG_JS, SCENE_JS, APP_JS):
        assert path.exists(), f"Arquivo ausente: {path}"

    html_txt = INDEX_HTML.read_text(encoding="utf-8")
    css_txt = STYLES_CSS.read_text(encoding="utf-8")

    # CSP estrita
    for directive in (
        "default-src 'self'",
        "img-src 'self' data:",
        "style-src 'self'",
        "script-src 'self'",
        "connect-src 'self'",
        "form-action 'self'",
        "base-uri 'self'",
        "object-src 'none'",
    ):
        assert directive in html_txt, f"Diretiva CSP ausente: {directive}"
    assert "unsafe-inline" not in html_txt
    assert "unsafe-eval" not in html_txt
    assert "application/ld+json" in html_txt

    # Sem CSS inline nem handlers inline
    assert re.search(r'\sstyle="', html_txt, re.I) is None
    assert re.search(r"\son[a-z]+=", html_txt, re.I) is None
    assert "@import" not in css_txt.lower()
    assert "url(" not in css_txt.lower()

    # Sem APIs perigosas nos scripts do site
    for js_path in (CATALOG_JS, SCENE_JS, APP_JS):
        src = js_path.read_text(encoding="utf-8")
        for forbidden in FORBIDDEN_JS_PATTERNS:
            assert forbidden not in src, f"{forbidden} encontrado em {js_path.name}"

    # Seções e controles obrigatórios
    for marker in (
        'id="inicio"',
        'id="sobre"',
        'id="projetos"',
        'id="servicos"',
        'id="processo"',
        'id="process-steps-grid"',
        'id="contato"',
        'id="btn-lang-toggle"',
        'id="btn-copy-portfolio-link"',
        'id="pixel-stage"',
        'id="stage-explored-label"',
        'src="assets/img/favicon.svg"',
        'id="btn-move-left"',
        'id="btn-jump"',
        'id="btn-move-right"',
        'id="btn-stage-filter"',
        'id="category-filters"',
        'assets/img/favicon.svg',
        'assets/img/favicon-32.png',
        'assets/img/apple-touch-icon.png',
        'id="modal-contact-cta"',
        'class="btn btn-blue"',
        'id="project-search"',
        'id="projects-grid"',
        'id="project-modal"',
    ):
        assert marker in html_txt, f"Marcador ausente em index.html: {marker}"
    assert 'id="only-demo-toggle"' not in html_txt

    # Ordem exata dos scripts
    order = [
        "assets/js/catalog_data.js",
        "assets/js/pixel_scene.js",
        "assets/js/portfolio_app.js",
    ]
    positions = [html_txt.index(item) for item in order]
    assert positions == sorted(positions)


def test_paridade_exata_filtros_python_vs_js_node_vm() -> None:
    if shutil.which("node") is None:
        pytest.skip("Node.js não disponível")

    payload = construir_payload_portfolio()
    projetos = payload["projetos"]

    casos = [
        ("all", "", False),
        ("all", "", True),
        ("dados_bi", "", False),
        ("dados_bi", "", True),
        ("automacao_ia", "", False),
        ("automacao_ia", "", True),
        ("web_lp", "", False),
        ("all", "automacao whatsapp", False),
        ("all", "star schema", False),
        ("all", "lgpd n8n", False),
        ("web_lp", "price sac", True),
        ("all", "inexistente-xyz", False),
    ]

    esperado = [
        {
            "categoria": cat,
            "busca": busca,
            "somente_demo": only_demo,
            "slugs": [
                p["slug"]
                for p in filtrar_projetos(
                    projetos,
                    categoria=cat,
                    busca=busca,
                    somente_demo=only_demo,
                )
            ],
        }
        for cat, busca, only_demo in casos
    ]

    stdin_data = json.dumps({"casos": esperado}, ensure_ascii=False)
    node_script = r"""
const fs = require("fs");
const vm = require("vm");
const assert = require("assert");

const input = JSON.parse(fs.readFileSync(0, "utf8"));
const sandbox = { window: null };
sandbox.window = sandbox;
vm.createContext(sandbox);
vm.runInContext(fs.readFileSync("site/assets/js/catalog_data.js", "utf8"), sandbox);
vm.runInContext(fs.readFileSync("site/assets/js/portfolio_app.js", "utf8"), sandbox);

const data = sandbox.window.PORTFOLIO_DATA;
const eng = sandbox.window.PortfolioEngine;

for (const c of input.casos) {
  const got = JSON.parse(
    JSON.stringify(
      eng
        .filtrarProjetos(data.projetos, c.categoria, c.busca, c.somente_demo)
        .map((p) => p.slug)
    )
  );
  assert.deepStrictEqual(got, c.slugs, JSON.stringify(c));
}

assert.throws(() => eng.filtrarProjetos(data.projetos, "invalida", "", false));
console.log("FILTER_PARITY_OK");
"""
    res = subprocess.run(
        ["node", "-e", node_script],
        cwd=ROOT,
        input=stdin_data,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    assert res.returncode == 0, f"Node VM falhou: {res.stderr or res.stdout}"
    assert res.stdout.strip() == "FILTER_PARITY_OK"
