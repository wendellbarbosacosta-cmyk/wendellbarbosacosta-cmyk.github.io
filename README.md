# wendellbarbosacosta-cmyk.github.io — Portfólio Interativo Retrô Pixel Art

> Vitrine oficial de projetos de **Wendell Barbosa Costa** (`Tecnólogo em Ciência de Dados e Inteligência Artificial — Instituto Infnet`), inspirada no design retrô pixel art azul-violeta do Canva (`DAHfWrTvLiI`), com **fonte única declarativa** em [`data/projects.json`](data/projects.json) para atualizações contínuas.

## Projetos na Vitrine (12 projetos · 9 com Demo ao Vivo + 3 de ML)

| # | Projeto | Categoria | Demo ao Vivo | Repositório |
|---|---|---|---|---|
| 1 | **Vértice Varejo & Fluxo** | Dados & BI | [Demo](https://wendellbarbosacosta-cmyk.github.io/fluxo-bi-sql-ops/) | [GitHub](https://github.com/wendellbarbosacosta-cmyk/fluxo-bi-sql-ops) |
| 2 | **AtendeIA WhatsApp Ops** | Automação & IA | [Demo](https://wendellbarbosacosta-cmyk.github.io/atende-ia-whatsapp-ops/) | [GitHub](https://github.com/wendellbarbosacosta-cmyk/atende-ia-whatsapp-ops) |
| 3 | **Pulso Dados & BI** | Dados & BI | [Demo](https://wendellbarbosacosta-cmyk.github.io/pulso-dados-bi-ops/) | [GitHub](https://github.com/wendellbarbosacosta-cmyk/pulso-dados-bi-ops) |
| 4 | **Veritas Gestão & Consultoria** | Sites & Landing Pages | [Demo](https://wendellbarbosacosta-cmyk.github.io/veritas-consultoria-b2b-ops/) | [GitHub](https://github.com/wendellbarbosacosta-cmyk/veritas-consultoria-b2b-ops) |
| 5 | **Horizonte Prime Imóveis** | Sites & Landing Pages | [Demo](https://wendellbarbosacosta-cmyk.github.io/horizonte-prime-imoveis-ops/) | [GitHub](https://github.com/wendellbarbosacosta-cmyk/horizonte-prime-imoveis-ops) |
| 6 | **Lumina Saúde Integrada** | Sites & Landing Pages | [Demo](https://wendellbarbosacosta-cmyk.github.io/lumina-saude-landing-ops/) | [GitHub](https://github.com/wendellbarbosacosta-cmyk/lumina-saude-landing-ops) |
| 7 | **EventosOps** | Dados & BI | [Demo](https://wendellbarbosacosta-cmyk.github.io/eventos-ops-dados-ia/) | [GitHub](https://github.com/wendellbarbosacosta-cmyk/eventos-ops-dados-ia) |
| 8 | **AgendaOps AI** | Automação & IA | [Demo](https://wendellbarbosacosta-cmyk.github.io/agenda-ops-ai-n8n/) | [GitHub](https://github.com/wendellbarbosacosta-cmyk/agenda-ops-ai-n8n) |
| 9 | **FrotaLead Ops** | Automação & IA | [Demo](https://wendellbarbosacosta-cmyk.github.io/frota-lead-ops-n8n/) | [GitHub](https://github.com/wendellbarbosacosta-cmyk/frota-lead-ops-n8n) |
| 10 | **Healthcare No-Show & ML** | Dados & BI | ML & Pipeline | [GitHub](https://github.com/wendellbarbosacosta-cmyk/healthcare-patient-no-show) |
| 11 | **Credit Risk Scoring & Basileia** | Dados & BI | ML & Pipeline | [GitHub](https://github.com/wendellbarbosacosta-cmyk/credit-risk-scoring) |
| 12 | **E-Commerce Churn & RFM** | Dados & BI | ML & Pipeline | [GitHub](https://github.com/wendellbarbosacosta-cmyk/ecommerce-analytics-churn) |

## Roadmap em Fases (F1–F5)

- **F1: (Concluída)** Arquitetura em grafos Mermaid, Design System Canva `DAHfWrTvLiI`, contratos `PF-01`–`PF-07`, catálogo declarativo `data/projects.json`, validador/filtro `src/portfolio_catalog.py`, testes e CI.
- **F2: (Concluída)** Script `src/sync_portfolio.py` empacotando as 9 capas reais em `site/assets/img/projects/` + gerando `outputs/portfolio_catalog.json` e `site/assets/js/catalog_data.js` sincronizados.
- **F3: (Concluída)** Site responsivo retrô pixel art (`site/index.html`, `styles.css`, `pixel_scene.js` com personagem nas setas `←` `→`, `portfolio_app.js` com filtros/busca/modal e paridade Python ↔ JS).
- **F4: (Concluída)** Capa Open Graph `1280×769`, metadados SEO/JSON-LD e guia prático de atualização contínua (`docs/F4_GUIA_ATUALIZACAO.md`).
- **F5: (Concluída)** Auditoria independente, endurecimento de segurança/acessibilidade, testes E2E (Node VM + navegador real) e deploy GitHub Pages via Actions em [`https://wendellbarbosacosta-cmyk.github.io/`](https://wendellbarbosacosta-cmyk.github.io/).

## Documentação

- [Arquitetura, Grafos & Design System](docs/F1_ARQUITETURA_E_GRAFO.md)
- [Contratos do Catálogo, Atualização & Privacidade](docs/F1_CONTRATOS_CATALOGO_E_PRIVACIDADE.md)
- [Guia de Atualização Contínua (F4)](docs/F4_GUIA_ATUALIZACAO.md)

## Como atualizar projetos (3 passos)

1. Adicione ou edite um item em `projetos` no arquivo [`data/projects.json`](data/projects.json).
2. Rode `python -m src.sync_portfolio` (valida regras `PF-01`–`PF-06`, copia a capa `1280×769` para `site/assets/img/projects/<slug>.png` e atualiza `outputs/portfolio_catalog.json` + `site/assets/js/catalog_data.js`).
3. Valide com `ruff check src tests && python -m pytest -v` e faça push em `main`.

## Como executar sincronização, capa, lint e testes

```bash
python -m src.sync_portfolio
# Geração da capa Open Graph e PNGs do favicon requer extra opcional: pip install -e ".[cover]"
python -m src.generate_cover
python -m src.generate_favicon
python -m src.generate_ml_covers
ruff check src tests
python -m pytest -v
```

## Privacidade

- Modo **`public_links_only`**: apenas links públicos profissionais (**GitHub**, **LinkedIn**, **Softdex**, **Workana**). Zero telefone, CPF ou e-mail pessoal exposto no repositório.
