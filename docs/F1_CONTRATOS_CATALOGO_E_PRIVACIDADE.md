# F1 — Contratos do Catálogo, Atualização Contínua & Privacidade (LGPD)

Projeto: **`wendellbarbosacosta-cmyk.github.io`** (*Portfólio Interativo Retrô Pixel Art*)

---

## 1. Regras de Governança (`PF-01` a `PF-07`)

| Código | Regra | Critério Obrigatório |
|---|---|---|
| **PF-01** | Fonte única declarativa | Todos os projetos, skills, trilhas e canais públicos vivem em `data/projects.json` |
| **PF-02** | Categorias fechadas | Todo projeto pertence a `dados_bi`, `automacao_ia` ou `web_lp` |
| **PF-03** | URLs HTTPS válidas | `repo_url` e `demo_url` (quando não `null`) e canais públicos devem usar `https://` |
| **PF-04** | Integridade do catálogo | `slug` único, `destaque_ordem` inteiro positivo único, `ano` entre `2024`–`2035`, `skills` entre `0`–`100` |
| **PF-05** | CSP estrita & DOM seguro | Sem scripts/estilos inline, sem CDNs externos, sem `.style.` nem `innerHTML` |
| **PF-06** | Privacidade & LGPD | Zero telefone pessoal, CPF, RG ou e-mail pessoal no código, JSON, docs ou HTML (`public_links_only`) |
| **PF-07** | Sincronização determinística | `outputs/portfolio_catalog.json` e `site/assets/js/catalog_data.js` (F2) são espelhos idênticos de `data/projects.json` |

---

## 2. Schemas JSON

### `ProjectItem`
```json
{
  "slug": "atende-ia-whatsapp-ops",
  "titulo": "AtendeIA WhatsApp Ops",
  "subtitulo": "Atendimento WhatsApp com IA Aterrada, LGPD & HITL",
  "categoria": "automacao_ia",
  "categoria_label": "Automação & IA",
  "resumo": "Descrição objetiva do problema e da solução entregue.",
  "destaques": ["Bullet 1", "Bullet 2", "Bullet 3"],
  "metricas": [{ "label": "Resolução IA", "valor": "80,2%" }],
  "stack": ["Python", "n8n", "JavaScript", "LGPD"],
  "capa_relativa": "assets/img/projects/atende-ia-whatsapp-ops.png",
  "demo_url": "https://wendellbarbosacosta-cmyk.github.io/atende-ia-whatsapp-ops/",
  "repo_url": "https://github.com/wendellbarbosacosta-cmyk/atende-ia-whatsapp-ops",
  "ano": 2026,
  "destaque_ordem": 1
}
```

### `SkillStat`
```json
{ "nome": "Python & Dados", "nivel": 92, "cor": "mint" }
```

### `ServiceTrack`
```json
{
  "categoria": "dados_bi",
  "titulo": "Dados, SQL & BI",
  "descricao": "Modelagem Star Schema, ETL auditável, Excel vivo e dashboards executivos.",
  "cta": "Ver projetos de Dados & BI"
}
```

### `PublicChannel`
```json
{
  "id": "github",
  "nome": "GitHub",
  "usuario": "@wendellbarbosacosta-cmyk",
  "descricao": "Repositórios, código limpo, testes e CI/CD.",
  "url": "https://github.com/wendellbarbosacosta-cmyk"
}
```

---

## 3. Como Adicionar um Novo Projeto no Futuro (Fluxo de Atualização)

1. Adicione um novo objeto em `projetos` no arquivo `data/projects.json` (com `slug` único, `categoria` válida, `repo_url` HTTPS e `demo_url` ou `null`).
2. Na **F2**, execute `python -m src.sync_portfolio` para validar o catálogo, copiar/otimizar a capa `1280×769` para `site/assets/img/projects/<slug>.png` e regenerar `outputs/portfolio_catalog.json` + `site/assets/js/catalog_data.js`.
3. Rode `ruff check src tests && python -m pytest -v`.
4. Faça push em `main` (via PR) e o **GitHub Pages** publica automaticamente em `https://wendellbarbosacosta-cmyk.github.io/`.
