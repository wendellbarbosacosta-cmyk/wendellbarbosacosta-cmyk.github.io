"""Testes da Fase 4: capa Open Graph 1280x769, meta tags OG/Twitter e guia de atualização."""

from __future__ import annotations

from pathlib import Path

from src.sync_portfolio import ler_cabecalho_png

ROOT = Path(__file__).resolve().parent.parent
COVER_PNG = ROOT / "outputs" / "capa_portfolio_pixel_1280x769.png"
OG_PNG = ROOT / "site" / "assets" / "img" / "og-portfolio-pixel.png"
INDEX_HTML = ROOT / "site" / "index.html"
GUIDE_MD = ROOT / "docs" / "F4_GUIA_ATUALIZACAO.md"
GEN_COVER_PY = ROOT / "src" / "generate_cover.py"


def test_capa_e_og_image_png_1280x769_rgb_identicos() -> None:
    assert COVER_PNG.exists(), "outputs/capa_portfolio_pixel_1280x769.png ausente"
    assert OG_PNG.exists(), "site/assets/img/og-portfolio-pixel.png ausente"

    cover_bytes = COVER_PNG.read_bytes()
    og_bytes = OG_PNG.read_bytes()
    assert cover_bytes == og_bytes, "og-portfolio-pixel.png diverge de outputs/"
    assert len(cover_bytes) > 20_000, "Capa PNG suspeitamente pequena"

    width, height, bit_depth, color_type = ler_cabecalho_png(COVER_PNG)
    assert (width, height) == (1280, 769)
    assert bit_depth == 8
    assert color_type == 2  # RGB

    gen_src = GEN_COVER_PY.read_text(encoding="utf-8")
    assert "construir_payload_portfolio" in gen_src


def test_index_html_open_graph_e_twitter_card() -> None:
    html_txt = INDEX_HTML.read_text(encoding="utf-8")
    og_url = "https://wendellbarbosacosta-cmyk.github.io/assets/img/og-portfolio-pixel.png"
    for marker in (
        'property="og:type" content="website"',
        'property="og:url" content="https://wendellbarbosacosta-cmyk.github.io/"',
        'property="og:title"',
        'property="og:description"',
        f'property="og:image" content="{og_url}"',
        'property="og:image:width" content="1280"',
        'property="og:image:height" content="769"',
        'name="twitter:card" content="summary_large_image"',
        'name="twitter:title"',
        'name="twitter:description"',
        f'name="twitter:image" content="{og_url}"',
    ):
        assert marker in html_txt, f"Meta tag ausente em index.html: {marker}"

    # CSP permanece estrita
    assert "default-src 'self'" in html_txt
    assert "img-src 'self' data:" in html_txt


def test_guia_atualizacao_continua_completo() -> None:
    assert GUIDE_MD.exists(), "docs/F4_GUIA_ATUALIZACAO.md ausente"
    txt = GUIDE_MD.read_text(encoding="utf-8")
    for marker in (
        "data/projects.json",
        "python -m src.sync_portfolio",
        "python -m src.generate_cover",
        "public_links_only",
        "dados_bi",
        "automacao_ia",
        "web_lp",
        "PF-01",
        "PF-07",
        "1280×769",
    ):
        assert marker in txt, f"Marcador ausente no guia F4: {marker}"
