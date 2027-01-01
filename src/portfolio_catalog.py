"""Leitor, validador e motor determinístico de filtro do catálogo declarativo."""

from __future__ import annotations

import json
import re
import unicodedata
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_PROJECTS_JSON = ROOT / "data" / "projects.json"

CATEGORIAS_VALIDAS: dict[str, str] = {
    "dados_bi": "Dados & BI",
    "automacao_ia": "Automação & IA",
    "web_lp": "Sites & Landing Pages",
}
CORES_SKILL_VALIDAS = {"mint", "gold", "coral", "magenta"}
_SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
_WS_RE = re.compile(r"\s+")


def normalizar_texto(texto: str) -> str:
    """Remove acentos, reduz para minúsculas e normaliza espaços para busca."""
    if not isinstance(texto, str):
        return ""
    sem_acento = "".join(
        ch for ch in unicodedata.normalize("NFKD", texto) if not unicodedata.combining(ch)
    )
    return _WS_RE.sub(" ", sem_acento.lower()).strip()


def _validar_url_https(url: Any, campo: str) -> None:
    if not isinstance(url, str) or not url.startswith("https://") or " " in url:
        raise ValueError(f"Campo '{campo}' deve ser uma URL HTTPS válida.")


def carregar_catalogo(path: Path = DEFAULT_PROJECTS_JSON) -> dict[str, Any]:
    """Carrega e valida o arquivo JSON declarativo do portfólio."""
    raw = json.loads(path.read_text(encoding="utf-8"))
    validar_catalogo(raw)
    return raw


def validar_catalogo(dados: dict[str, Any]) -> None:
    """Aplica as regras PF-01..PF-06 sobre o catálogo de projetos e perfil."""
    if not isinstance(dados, dict):
        raise ValueError("Catálogo deve ser um objeto JSON.")

    for chave in ("perfil", "skills", "trilhas_servico", "canais_publicos", "projetos"):
        if chave not in dados:
            raise ValueError(f"Chave obrigatória ausente no catálogo: {chave}")

    perfil = dados["perfil"]
    if perfil.get("modo_privacidade") != "public_links_only":
        raise ValueError("perfil.modo_privacidade deve ser 'public_links_only'.")

    skills = dados["skills"]
    if not isinstance(skills, list) or len(skills) < 1:
        raise ValueError("skills deve conter ao menos 1 item.")
    for sk in skills:
        nivel = sk.get("nivel")
        if isinstance(nivel, bool) or not isinstance(nivel, int) or not (0 <= nivel <= 100):
            raise ValueError(f"Nível inválido para skill '{sk.get('nome')}': {nivel}")
        if sk.get("cor") not in CORES_SKILL_VALIDAS:
            raise ValueError(f"Cor inválida para skill '{sk.get('nome')}': {sk.get('cor')}")

    trilhas = dados["trilhas_servico"]
    if not isinstance(trilhas, list) or len(trilhas) < 1:
        raise ValueError("trilhas_servico deve conter ao menos 1 trilha.")
    for trilha in trilhas:
        if trilha.get("categoria") not in CATEGORIAS_VALIDAS:
            raise ValueError(f"Categoria inválida na trilha: {trilha.get('categoria')}")

    canais = dados["canais_publicos"]
    if not isinstance(canais, list) or len(canais) < 1:
        raise ValueError("canais_publicos deve conter ao menos 1 canal.")
    ids_canais: set[str] = set()
    for canal in canais:
        cid = canal.get("id")
        if not isinstance(cid, str) or not cid or cid in ids_canais:
            raise ValueError(f"ID de canal público inválido ou duplicado: {cid}")
        ids_canais.add(cid)
        _validar_url_https(canal.get("url"), f"canais_publicos.{cid}.url")

    projetos = dados["projetos"]
    if not isinstance(projetos, list) or len(projetos) < 1:
        raise ValueError("projetos deve conter ao menos 1 projeto.")

    slugs_vistos: set[str] = set()
    ordens_vistas: set[int] = set()
    for proj in projetos:
        slug = proj.get("slug")
        if not isinstance(slug, str) or not _SLUG_RE.match(slug) or slug in slugs_vistos:
            raise ValueError(f"Slug inválido ou duplicado: {slug}")
        slugs_vistos.add(slug)

        cat = proj.get("categoria")
        if cat not in CATEGORIAS_VALIDAS:
            raise ValueError(f"Categoria inválida em '{slug}': {cat}")
        if proj.get("categoria_label") != CATEGORIAS_VALIDAS[cat]:
            raise ValueError(f"categoria_label inconsistente em '{slug}'.")

        ordem = proj.get("destaque_ordem")
        if isinstance(ordem, bool) or not isinstance(ordem, int) or ordem < 1:
            raise ValueError(f"destaque_ordem inválida em '{slug}': {ordem}")
        if ordem in ordens_vistas:
            raise ValueError(f"destaque_ordem duplicada em '{slug}': {ordem}")
        ordens_vistas.add(ordem)

        ano = proj.get("ano")
        if isinstance(ano, bool) or not isinstance(ano, int) or not (2024 <= ano <= 2035):
            raise ValueError(f"ano inválido em '{slug}': {ano}")

        _validar_url_https(proj.get("repo_url"), f"{slug}.repo_url")
        demo_url = proj.get("demo_url")
        if demo_url is not None:
            _validar_url_https(demo_url, f"{slug}.demo_url")

        capa = proj.get("capa_relativa")
        if not isinstance(capa, str) or not capa.startswith("assets/img/projects/"):
            raise ValueError(f"capa_relativa inválida em '{slug}': {capa}")

        if not isinstance(proj.get("destaques"), list) or len(proj["destaques"]) < 1:
            raise ValueError(f"destaques vazio em '{slug}'.")
        if not isinstance(proj.get("metricas"), list) or len(proj["metricas"]) < 1:
            raise ValueError(f"metricas vazio em '{slug}'.")
        if not isinstance(proj.get("stack"), list) or len(proj["stack"]) < 1:
            raise ValueError(f"stack vazio em '{slug}'.")


def filtrar_projetos(
    projetos: list[dict[str, Any]],
    categoria: str = "all",
    busca: str = "",
    somente_demo: bool = False,
) -> list[dict[str, Any]]:
    """Filtra projetos de forma determinística (paridade com o frontend JS na F3)."""
    if categoria != "all" and categoria not in CATEGORIAS_VALIDAS:
        raise ValueError(f"Categoria de filtro inválida: {categoria}")

    termo = normalizar_texto(busca)
    tokens_busca = termo.split()
    resultado: list[dict[str, Any]] = []
    for proj in sorted(projetos, key=lambda p: p["destaque_ordem"]):
        if categoria != "all" and proj["categoria"] != categoria:
            continue
        if somente_demo and not proj.get("demo_url"):
            continue
        if tokens_busca:
            blob = " ".join(
                [
                    proj["titulo"],
                    proj["subtitulo"],
                    proj["categoria_label"],
                    proj["resumo"],
                    " ".join(proj["stack"]),
                    " ".join(proj["destaques"]),
                ]
            )
            blob_norm = normalizar_texto(blob)
            if not all(tok in blob_norm for tok in tokens_busca):
                continue
        resultado.append(proj)
    return resultado


def construir_payload_portfolio(path: Path = DEFAULT_PROJECTS_JSON) -> dict[str, Any]:
    """Monta o payload consolidado com contadores por categoria para F2/F3."""
    dados = carregar_catalogo(path)
    projetos = sorted(dados["projetos"], key=lambda p: p["destaque_ordem"])
    contagem_cat = {cat: 0 for cat in CATEGORIAS_VALIDAS}
    total_demo = 0
    for proj in projetos:
        contagem_cat[proj["categoria"]] += 1
        if proj.get("demo_url"):
            total_demo += 1

    return {
        "versao_schema": dados["versao_schema"],
        "atualizado_em": dados["atualizado_em"],
        "perfil": dados["perfil"],
        "resumo_contadores": {
            "total_projetos": len(projetos),
            "com_demo_ao_vivo": total_demo,
            "por_categoria": contagem_cat,
        },
        "categorias": [
            {"id": "all", "label": "Todos", "total": len(projetos)},
            *[
                {"id": cat_id, "label": label, "total": contagem_cat[cat_id]}
                for cat_id, label in CATEGORIAS_VALIDAS.items()
            ],
        ],
        "skills": dados["skills"],
        "trilhas_servico": dados["trilhas_servico"],
        "canais_publicos": dados["canais_publicos"],
        "projetos": projetos,
    }
