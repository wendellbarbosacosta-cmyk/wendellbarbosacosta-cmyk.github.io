"""Testes da Fase 1: documentação, contratos PF-01..PF-07, catálogo e privacidade."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from src.portfolio_catalog import (
    CATEGORIAS_VALIDAS,
    DEFAULT_PROJECTS_JSON,
    carregar_catalogo,
    construir_payload_portfolio,
    filtrar_projetos,
    validar_catalogo,
)

ROOT = Path(__file__).resolve().parent.parent
DOC_ARQ = ROOT / "docs" / "F1_ARQUITETURA_E_GRAFO.md"
DOC_CON = ROOT / "docs" / "F1_CONTRATOS_CATALOGO_E_PRIVACIDADE.md"
ENV_EX = ROOT / ".env.example"


def test_documentacao_f1_grafos_e_env_parity() -> None:
    assert DOC_ARQ.exists()
    assert DOC_CON.exists()
    assert ENV_EX.exists()
    assert DEFAULT_PROJECTS_JSON.exists()

    arq_txt = DOC_ARQ.read_text(encoding="utf-8")
    con_txt = DOC_CON.read_text(encoding="utf-8")

    assert "```mermaid" in arq_txt
    assert "flowchart LR" in arq_txt
    assert "flowchart TD" in arq_txt
    assert "DAHfWrTvLiI" in arq_txt

    for codigo in ("PF-01", "PF-02", "PF-03", "PF-04", "PF-05", "PF-06", "PF-07"):
        assert codigo in con_txt

    chaves_env = [
        linha.split("=", 1)[0].strip()
        for linha in ENV_EX.read_text(encoding="utf-8").splitlines()
        if linha.strip() and not linha.startswith("#") and "=" in linha
    ]
    assert len(chaves_env) == 6
    for chave in chaves_env:
        assert chave in arq_txt, f"Variável {chave} ausente em F1_ARQUITETURA_E_GRAFO.md"


def test_catalogo_valido_9_projetos_e_filtros() -> None:
    payload = construir_payload_portfolio()
    cont = payload["resumo_contadores"]

    assert cont["total_projetos"] == 12
    assert cont["com_demo_ao_vivo"] == 9
    assert cont["por_categoria"] == {
        "dados_bi": 6,
        "automacao_ia": 3,
        "web_lp": 3,
    }
    assert len(payload["skills"]) == 6
    assert len(payload["trilhas_servico"]) == 3
    assert len(payload["processo_trabalho"]) == 4
    assert len(payload["canais_publicos"]) == 4
    assert set(payload["i18n_en"]["projetos"].keys()) == {p["slug"] for p in payload["projetos"]}

    projetos = payload["projetos"]
    assert len(filtrar_projetos(projetos, categoria="all")) == 12
    assert len(filtrar_projetos(projetos, categoria="dados_bi")) == 6
    assert len(filtrar_projetos(projetos, categoria="automacao_ia")) == 3
    assert len(filtrar_projetos(projetos, categoria="web_lp")) == 3
    assert len(filtrar_projetos(projetos, somente_demo=True)) == 9

    # Busca normalizada sem acento
    assert any(
        p["slug"] == "atende-ia-whatsapp-ops"
        for p in filtrar_projetos(projetos, busca="automacao whatsapp")
    )
    assert any(
        p["slug"] == "fluxo-bi-sql-ops"
        for p in filtrar_projetos(projetos, busca="star schema")
    )
    assert len(filtrar_projetos(projetos, categoria="dados_bi", somente_demo=True)) == 3
    assert filtrar_projetos(projetos, busca="termo-inexistente-xyz") == []

    # Categoria inválida deve falhar explicitamente
    with pytest.raises(ValueError):
        filtrar_projetos(projetos, categoria="invalida")

    # Validação rejeita HTTP inseguro e categoria desconhecida
    ruim = carregar_catalogo()
    ruim["projetos"][0]["repo_url"] = "http://inseguro.example/repo"
    with pytest.raises(ValueError):
        validar_catalogo(ruim)

    ruim2 = carregar_catalogo()
    ruim2["projetos"][0]["categoria"] = "outra"
    with pytest.raises(ValueError):
        validar_catalogo(ruim2)

    assert set(CATEGORIAS_VALIDAS.keys()) == {"dados_bi", "automacao_ia", "web_lp"}


def test_higiene_privacidade_no_repositorio() -> None:
    padroes_proibidos = (
        ("telefone celular BR", re.compile(r"(?:\+?55\s*)?(?:\(?\d{2}\)?\s*)?9\d{4}[-\s]?\d{4}")),
        ("CPF formatado", re.compile(r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b")),
        (
            "e-mail pessoal",
            re.compile(r"\b[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}\b"),
        ),
        ("URL Apps Script", re.compile(r"script\.google\.com" + r"/macros/")),
        ("termo de formacao incorreto", re.compile(r"\bbacha" + r"relado\b", re.I)),
    )
    ignorar = {".git", "__pycache__", ".pytest_cache", ".ruff_cache"}
    for arquivo in ROOT.rglob("*"):
        if not arquivo.is_file() or any(p in ignorar for p in arquivo.parts):
            continue
        if arquivo.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}:
            continue
        texto = arquivo.read_text(encoding="utf-8", errors="ignore")
        for rotulo, padrao in padroes_proibidos:
            assert not padrao.search(
                texto
            ), f"Dado proibido ({rotulo}) em {arquivo.relative_to(ROOT)}"
