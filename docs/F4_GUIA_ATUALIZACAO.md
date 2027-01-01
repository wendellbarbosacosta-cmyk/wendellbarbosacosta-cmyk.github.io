# F4 — Guia de Atualização Contínua do Portfólio

Projeto: **`wendellbarbosacosta-cmyk.github.io`**

Este site foi arquitetado para você adicionar, editar ou reordenar projetos em poucos minutos sem
precisar mexer em HTML, CSS ou JavaScript. A única fonte da verdade é **`data/projects.json`**.

---

## 1. Como Adicionar um Novo Projeto (Passo a Passo)

1. Abra [`data/projects.json`](../data/projects.json) e adicione um novo objeto na lista `projetos`
   usando o template abaixo:

```json
{
  "slug": "meu-novo-projeto",
  "titulo": "Nome do Projeto",
  "subtitulo": "Resumo curto em uma linha",
  "categoria": "dados_bi",
  "categoria_label": "Dados & BI",
  "resumo": "Descrição clara do problema, arquitetura e resultado entregue.",
  "destaques": [
    "Destaque técnico 1",
    "Destaque técnico 2",
    "Destaque técnico 3"
  ],
  "metricas": [
    { "label": "KPI 1", "valor": "100%" },
    { "label": "KPI 2", "valor": "R$ 50 mil" },
    { "label": "KPI 3", "valor": "0 erros" }
  ],
  "stack": ["Python", "SQL", "Power BI"],
  "capa_relativa": "assets/img/projects/meu-novo-projeto.png",
  "demo_url": "https://wendellbarbosacosta-cmyk.github.io/meu-novo-projeto/",
  "repo_url": "https://github.com/wendellbarbosacosta-cmyk/meu-novo-projeto",
  "ano": 2027,
  "destaque_ordem": 10
}
```

   - **Categorias aceitas (`PF-02`):** `dados_bi` (`Dados & BI`), `automacao_ia`
     (`Automação & IA`) ou `web_lp` (`Sites & Landing Pages`).
   - Se o projeto ainda não tiver GitHub Pages, defina `"demo_url": null`.

2. **Capa `1280×769` PNG:**
   - Se o repositório irmão existir em `scratch/<slug>/`, o script `src/sync_portfolio.py` busca
     automaticamente na ordem `outputs/capa_*_1280x769.png`, `site/assets/img/og-*.png` e
     `outputs/capa_*.png`.
   - Caso contrário, salve manualmente a imagem PNG `1280×769` em
     `site/assets/img/projects/<slug>.png`.

3. **Sincronize, regenere a capa OG (opcional) e valide:**

```bash
python -m src.sync_portfolio
# Se quiser atualizar também os contadores na capa Open Graph (requer Pillow):
pip install -e ".[cover]"
python -m src.generate_cover
# Validação completa antes do push:
ruff check src tests
python -m pytest -v
```

4. Abra um PR (ou commit em `main`) — o **GitHub Actions** executa CI + deploy automático no
   **GitHub Pages** em `https://wendellbarbosacosta-cmyk.github.io/`.

---

## 2. Como Atualizar Skills, Trilhas ou Canais Públicos

- **`skills`:** ajuste `nome`, `nivel` (`0`–`100`) e `cor` (`mint`, `gold`, `coral` ou `magenta`).
- **`trilhas_servico`:** altere títulos, descrições e CTAs (cada trilha filtra a categoria ligada).
- **`canais_publicos`:** mantenha apenas URLs `https://` públicas (modo `public_links_only`).
- **SEO estático (`site/index.html`):** ao mudar a contagem total de projetos/demos ou os canais
  públicos, atualize também `twitter:description` e `sameAs` no JSON-LD em `site/index.html`.

---

## 3. Checklist Rápido de Segurança & Contratos (`PF-01`–`PF-07`)

- [ ] `slug` e `destaque_ordem` únicos;
- [ ] `categoria` e `categoria_label` consistentes;
- [ ] Todas as URLs começam com `https://` (sem espaços);
- [ ] Capa `1280×769` PNG presente em `site/assets/img/projects/<slug>.png`;
- [ ] Zero telefone pessoal, CPF, RG ou e-mail pessoal no arquivo JSON;
- [ ] `outputs/portfolio_catalog.json` e `site/assets/js/catalog_data.js` atualizados via
      `python -m src.sync_portfolio`.
