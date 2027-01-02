"""Testes da Fase 5: workflow Pages, auditoria endurecida, sync final PF-07 e E2E Node VM."""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest

from src.portfolio_catalog import (
    carregar_catalogo,
    construir_payload_portfolio,
    normalizar_texto,
    validar_catalogo,
)
from src.sync_portfolio import (
    DEFAULT_OUT_JS,
    DEFAULT_OUT_JSON,
    ler_cabecalho_png,
    validar_capas_presentes,
)

ROOT = Path(__file__).resolve().parent.parent
PAGES_YML = ROOT / ".github" / "workflows" / "pages.yml"
COVER_PNG = ROOT / "outputs" / "capa_portfolio_pixel_1280x769.png"
OG_PNG = ROOT / "site" / "assets" / "img" / "og-portfolio-pixel.png"


def test_workflow_pages_yml_configurado() -> None:
    assert PAGES_YML.exists(), ".github/workflows/pages.yml ausente"
    txt = PAGES_YML.read_text(encoding="utf-8")
    for marker in (
        "workflow_dispatch:",
        "contents: read",
        "pages: write",
        "id-token: write",
        "actions/checkout@v4",
        "actions/configure-pages@v5",
        "actions/upload-pages-artifact@v3",
        "path: site",
        "actions/deploy-pages@v4",
        "github-pages",
    ):
        assert marker in txt, f"Marcador ausente em pages.yml: {marker}"


def test_sincronizacao_final_pf07_e_capas() -> None:
    payload = construir_payload_portfolio()
    out_json = json.loads(DEFAULT_OUT_JSON.read_text(encoding="utf-8"))
    assert out_json == payload, "outputs/portfolio_catalog.json fora de sincronia"

    js_txt = DEFAULT_OUT_JS.read_text(encoding="utf-8")
    prefix = "window.PORTFOLIO_DATA = Object.freeze("
    start = js_txt.index(prefix) + len(prefix)
    end = js_txt.rindex(");")
    js_payload = json.loads(js_txt[start:end])
    assert js_payload == payload, "site/assets/js/catalog_data.js fora de sincronia"

    assert COVER_PNG.read_bytes() == OG_PNG.read_bytes()
    validadas = validar_capas_presentes(payload)
    assert len(validadas) == 12
    for img_path in (*validadas, COVER_PNG, OG_PNG):
        width, height, bit_depth, color_type = ler_cabecalho_png(img_path)
        assert (width, height, bit_depth, color_type) == (1280, 769, 8, 2), str(img_path)


def test_validacao_catalogo_regras_endurecidas_f5() -> None:
    for missing_key in ("versao_schema", "atualizado_em"):
        dados = carregar_catalogo()
        del dados[missing_key]
        with pytest.raises(ValueError):
            validar_catalogo(dados)

    traversal = carregar_catalogo()
    traversal["projetos"][0]["capa_relativa"] = "assets/img/projects/../og-portfolio-pixel.png"
    with pytest.raises(ValueError):
        validar_catalogo(traversal)

    bad_ext = carregar_catalogo()
    bad_ext["projetos"][0]["capa_relativa"] = "assets/img/projects/fluxo-bi-sql-ops.jpg"
    with pytest.raises(ValueError):
        validar_catalogo(bad_ext)

    bad_metric = carregar_catalogo()
    bad_metric["projetos"][0]["metricas"] = [{"label": "Receita"}]
    with pytest.raises(ValueError):
        validar_catalogo(bad_metric)

    bad_pii = carregar_catalogo()
    bad_pii["perfil"]["resumo"] = "Contato " + "teste" + "@" + "example.com"
    with pytest.raises(ValueError):
        validar_catalogo(bad_pii)


def test_e2e_node_vm_trilhas_urls_e_normalizacao() -> None:
    if shutil.which("node") is None:
        pytest.skip("Node.js não disponível")

    edge_inputs = [
        "Automação & IA — São Paulo",
        "   Múltiplos   Espaços\tE\nQuebras   ",
        "a\u036f\u0370\u1ab0\u20d0\ufe20",
        "SQL / Star Schema",
    ]
    expected_norm = [normalizar_texto(s) for s in edge_inputs]
    stdin_data = json.dumps(
        {"edge_inputs": edge_inputs, "expected_norm": expected_norm},
        ensure_ascii=False,
    )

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

// 3 trilhas de serviço mapeiam para categorias válidas (6 + 3 + 3 = 12)
assert.strictEqual(data.trilhas_servico.length, 3);
assert.strictEqual(
  eng.filtrarProjetos(data.projetos, "dados_bi", "", false).length,
  6
);
assert.strictEqual(
  eng.filtrarProjetos(data.projetos, "automacao_ia", "", false).length,
  3
);
assert.strictEqual(
  eng.filtrarProjetos(data.projetos, "web_lp", "", false).length,
  3
);

// 12 repos e 9 demos ao vivo HTTPS válidos
assert.strictEqual(data.projetos.length, 12);
const demos = data.projetos.filter((p) => p.demo_url !== null);
assert.strictEqual(demos.length, 9);
for (const p of data.projetos) {
  assert.ok(
    p.repo_url.startsWith("https://github.com/wendellbarbosacosta-cmyk/"),
    "repo_url invalido: " + p.repo_url
  );
  if (p.demo_url !== null) {
    assert.ok(
      p.demo_url.startsWith("https://wendellbarbosacosta-cmyk.github.io/"),
      "demo_url invalido: " + p.demo_url
    );
  }
}

// Paridade de normalizarTexto incluindo marcas combinantes Unicode (\p{M})
assert.strictEqual(eng.normalizarTexto(null), "");
assert.strictEqual(eng.normalizarTexto(undefined), "");
for (let i = 0; i < input.edge_inputs.length; i += 1) {
  assert.strictEqual(eng.normalizarTexto(input.edge_inputs[i]), input.expected_norm[i]);
}

// Categoria inválida ou nula falha explicitamente
assert.throws(() => eng.filtrarProjetos(data.projetos, "invalida", "", false));
assert.throws(() => eng.filtrarProjetos(data.projetos, null, "", false));

console.log("F5_E2E_VM_OK");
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
    assert res.returncode == 0, f"Node VM E2E falhou: {res.stderr or res.stdout}"
    assert res.stdout.strip() == "F5_E2E_VM_OK"


def test_favicon_pixel_svg_e_png() -> None:
    svg_path = ROOT / "site" / "assets" / "img" / "favicon.svg"
    png_32 = ROOT / "site" / "assets" / "img" / "favicon-32.png"
    apple_icon = ROOT / "site" / "assets" / "img" / "apple-touch-icon.png"

    assert svg_path.exists(), "site/assets/img/favicon.svg ausente"
    svg_txt = svg_path.read_text(encoding="utf-8")
    assert 'shape-rendering="crispEdges"' in svg_txt
    assert "<script" not in svg_txt.lower()

    assert png_32.exists(), "site/assets/img/favicon-32.png ausente"
    assert ler_cabecalho_png(png_32)[:2] == (32, 32)

    assert apple_icon.exists(), "site/assets/img/apple-touch-icon.png ausente"
    assert ler_cabecalho_png(apple_icon)[:2] == (180, 180)
