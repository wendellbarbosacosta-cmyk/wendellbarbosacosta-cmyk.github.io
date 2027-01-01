# F1 — Arquitetura, Grafos & Design System Retrô Pixel Art

Projeto: **`wendellbarbosacosta-cmyk.github.io`** (*Site Portfólio Interativo — Wendell Barbosa Costa*)

Referência visual declarada: design Canva **`DAHfWrTvLiI`** (*Blue Retro Pixel Illustration Nostalgic Game Presentation*).

---

## 1. Grafo da Jornada Interativa & Atualização Contínua

```mermaid
flowchart LR
    DEV["Atualizar data/projects.json"] --> SYNC["python -m src.sync_portfolio (F2)"]
    SYNC --> DATA_JS["site/assets/js/catalog_data.js"]
    SYNC --> CI["CI: ruff + pytest + Node VM"]
    CI --> PAGES["GitHub Pages raiz (/)"]
    PAGES --> HERO["Hero Pixel Art (Canvas + setas ← →)"]
    HERO --> SOBRE["Sobre & Player Stats (Skills)"]
    SOBRE --> VITRINE["Vitrine Select Stage (Filtros + Busca + Modal)"]
    VITRINE --> SERV["Trilhas & Stack Matcher"]
    SERV --> CONTATO["Contato Seguro (Links Públicos)"]
```

---

## 2. Grafo de Módulos e Dependências (F1–F5)

Direção uniforme das arestas: *alimenta / gera / testa*.

```mermaid
flowchart TD
    PROJ_JSON["data/projects.json"] --> CAT_PY["src/portfolio_catalog.py"]
    CAT_PY --> T1["tests/test_f1_arquitetura_e_catalogo.py"]
    DOC_ARQ["docs/F1_ARQUITETURA_E_GRAFO.md"] --> T1
    DOC_CON["docs/F1_CONTRATOS_CATALOGO_E_PRIVACIDADE.md"] --> T1
    ENV[".env.example"] --> T1
    CAT_PY --> SYNC_PY["src/sync_portfolio.py (F2)"]
    COVERS["Capas 1280x769 dos 9 projetos"] --> SYNC_PY
    SYNC_PY --> OUT_JSON["outputs/portfolio_catalog.json (F2)"]
    SYNC_PY --> CAT_JS["site/assets/js/catalog_data.js (F2)"]
    SYNC_PY --> IMG_DIR["site/assets/img/projects/*.png (F2)"]
    CAT_JS --> APP_JS["site/assets/js/portfolio_app.js (F3)"]
    SCENE_JS["site/assets/js/pixel_scene.js (F3)"] --> INDEX["site/index.html (F3)"]
    APP_JS --> INDEX
    CSS["site/assets/css/styles.css (F3)"] --> INDEX
    INDEX --> PAGES_YML[".github/workflows/pages.yml (F5)"]
```

---

## 3. Wireframe das 6 Seções (`site/index.html`)

| # | Seção | Objetivo | Elementos Principais |
|---|---|---|---|
| 1 | **Header Pixel** | Navegação limpa | Marca `WENDELL.OPS`, âncoras (`Início`, `Sobre`, `Projetos`, `Trilhas`, `Contato`), status `● ONLINE` |
| 2 | **Hero Interativo (`#inicio`)** | Impacto retrô fiel ao Canva | Título pixel branco com sombra `#FF7EB6`, subtítulo claro, CTAs (`Start: Ver Projetos`, `Links Públicos`), cenário 16-bit em `<canvas>` com nuvens, montanhas, prédios, sol listrado, personagem andando com setas `←` `→` (teclado + botões táteis no mobile) |
| 3 | **Sobre & Player Stats (`#sobre`)** | Apresentação executiva | Moldura translúcida com borda branca `2px`, resumo de formação (`Tecnólogo em Ciência de Dados e Inteligência Artificial — Instituto Infnet`), 6 barras `<progress>` estilizadas em bloco pixel (`0–100`) e 3 counters (`9` projetos, `6` demos ao vivo, `100%` dados sintéticos) |
| 4 | **Vitrine Select Stage (`#projetos`)** | Explorar todos os projetos | Filtros (`Todos`, `Dados & BI`, `Automação & IA`, `Sites & Landing Pages`), toggle `Apenas Demo ao Vivo`, busca em tempo real (sem acento), grid de cards com capas `1280×769`, métricas reais e modal detalhado com destaques + links Demo/GitHub |
| 5 | **Trilhas & Stack Matcher (`#servicos`)** | Direcionar visitantes | 3 trilhas interativas (`Dados & BI`, `Automação & IA`, `Sites & Landing Pages`) que filtram e rolam direto para a vitrine correspondente |
| 6 | **Contato Seguro & Footer (`#contato`)** | `Press Start to Connect` | Botões para **GitHub**, **LinkedIn**, **Softdex** e **Workana** (zero telefone, CPF ou e-mail exposto no código) + rodapé retrô |

---

## 4. Design System (Extraído do Canva `DAHfWrTvLiI`)

| Token | Hex | Uso |
|---|---|---|
| `--color-sky-top` | `#5046FF` | Topo do céu azul-violeta |
| `--color-sky-bottom` | `#5F8CFF` | Horizonte azul vibrante |
| `--color-shadow-pink` | `#FF7EB6` | Sombra deslocada dos títulos pixel |
| `--color-sun-gold` | `#FFD000` | Sol listrado, selos de destaque e hovers |
| `--color-arrow-coral` | `#FF6B4A` | Setas `←` `→`, CTAs primários e badges quentes |
| `--color-mint` | `#3BE8B0` | Status online, demos ao vivo e barras de skill |
| `--color-arcade-magenta` | `#FF4D8D` | Janelas, detalhes neon e categoria IA |
| `--color-night` | `#1E164B` | Contraste de botões, modal e footer |
| `--color-frame-border` | `#FFFFFF` | Molduras translúcidas `2px solid` estilo Canva |

### Regras Técnicas & CSP Estrita
- **CSP:** `default-src 'self'; img-src 'self' data:; style-src 'self'; script-src 'self'; connect-src 'self'; form-action 'self'; base-uri 'self'; object-src 'none'`
- **Zero CDN/fontes externas:** tipografia pixel em CSS/sistema + fallback geométrico legível em `tabular-nums`.
- **Zero APIs perigosas:** zero `.style.`, zero `innerHTML`/`outerHTML`/`insertAdjacentHTML`/`eval`/`new Function`/`document.write`, zero `@import`/`url()` em CSS.
- **Responsividade:** `375px`, `500px`, `768px`, `1280px` e `1440px` sem overflow horizontal.

---

## 5. Variáveis de Configuração (`.env.example`)

- `SITE_ENV`
- `BRAND_NAME`
- `SITE_BASE_URL`
- `DEFAULT_CATEGORY`
- `ENABLE_RETRO_CANVAS`
- `PRIVACY_MODE`
