"""Sincronizador determinístico do catálogo declarativo (JSON -> JSON/JS + capas PNG)."""

from __future__ import annotations

import json
import shutil
import struct
from pathlib import Path
from typing import Any

from src.portfolio_catalog import DEFAULT_PROJECTS_JSON, ROOT, construir_payload_portfolio

DEFAULT_OUT_JSON = ROOT / "outputs" / "portfolio_catalog.json"
DEFAULT_OUT_JS = ROOT / "site" / "assets" / "js" / "catalog_data.js"
PROJECTS_IMG_DIR = ROOT / "site" / "assets" / "img" / "projects"

_PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def ler_cabecalho_png(path: Path) -> tuple[int, int, int, int]:
    """Lê largura, altura, bit_depth e color_type de um PNG via stdlib (sem Pillow)."""
    with path.open("rb") as fh:
        data = fh.read(26)
    if (
        len(data) < 26
        or data[:8] != _PNG_SIGNATURE
        or data[8:12] != b"\x00\x00\x00\r"
        or data[12:16] != b"IHDR"
    ):
        raise ValueError(f"Arquivo PNG inválido: {path}")
    return struct.unpack(">IIBB", data[16:26])


def encontrar_capa_projeto(slug: str, scratch_root: Path) -> Path | None:
    """Encontra automaticamente a capa 1280x769 de um projeto irmão no workspace local."""
    repo_dir = scratch_root / slug
    if not repo_dir.exists():
        return None

    padroes = [
        repo_dir / "outputs",
        repo_dir / "site" / "assets" / "img",
    ]
    for pasta, glob_expr in (
        (padroes[0], "capa_*_1280x769.png"),
        (padroes[1], "og-*.png"),
        (padroes[0], "capa_*.png"),
    ):
        if pasta.exists():
            candidatos = sorted(pasta.glob(glob_expr))
            if candidatos:
                return candidatos[0]
    return None


def sincronizar_capas(
    payload: dict[str, Any],
    scratch_root: Path | None = None,
    dest_dir: Path = PROJECTS_IMG_DIR,
) -> list[Path]:
    """Copia capas encontradas localmente para site/assets/img/projects/<slug>.png."""
    base_scratch = scratch_root if scratch_root is not None else ROOT.parent
    dest_dir.mkdir(parents=True, exist_ok=True)
    copiadas: list[Path] = []
    for proj in payload["projetos"]:
        slug = str(proj["slug"])
        origem = encontrar_capa_projeto(slug, base_scratch)
        if origem is None:
            continue
        destino = dest_dir / f"{slug}.png"
        shutil.copy2(origem, destino)
        copiadas.append(destino)
    return copiadas


def validar_capas_presentes(
    payload: dict[str, Any],
    site_dir: Path = ROOT / "site",
) -> list[Path]:
    """Confirma que todas as capas declaradas no catálogo existem e são PNGs válidos."""
    validadas: list[Path] = []
    for proj in payload["projetos"]:
        rel = str(proj["capa_relativa"])
        if ".." in rel.split("/"):
            raise ValueError(f"Caminho de capa inválido para '{proj['slug']}': {rel}")
        caminho = site_dir / rel
        if not caminho.exists():
            raise FileNotFoundError(f"Capa ausente para '{proj['slug']}': {caminho}")
        ler_cabecalho_png(caminho)
        validadas.append(caminho)
    return validadas


def exportar_catalogo_json_e_js(
    projects_json: Path = DEFAULT_PROJECTS_JSON,
    out_json: Path = DEFAULT_OUT_JSON,
    out_js: Path = DEFAULT_OUT_JS,
) -> dict[str, Any]:
    """Exporta payload validado para outputs/portfolio_catalog.json e catalog_data.js."""
    payload = construir_payload_portfolio(projects_json)
    texto_json = json.dumps(payload, ensure_ascii=False, indent=2)

    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(texto_json + "\n", encoding="utf-8")

    out_js.parent.mkdir(parents=True, exist_ok=True)
    texto_js = (
        "/* Catalogo sincronizado automaticamente de data/projects.json (F2) */\n"
        "window.PORTFOLIO_DATA = Object.freeze("
        + texto_json
        + ");\n"
    )
    out_js.write_text(texto_js, encoding="utf-8")
    return payload


def main() -> None:
    payload = exportar_catalogo_json_e_js()
    copiadas = sincronizar_capas(payload)
    validadas = validar_capas_presentes(payload)
    cont = payload["resumo_contadores"]
    print(
        f"SYNC OK | projetos={cont['total_projetos']} | demos={cont['com_demo_ao_vivo']} | "
        f"capas_copiadas={len(copiadas)} | capas_validadas={len(validadas)}"
    )


if __name__ == "__main__":
    main()
