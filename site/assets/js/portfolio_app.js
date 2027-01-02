/* Motor de filtro (paridade 1:1 com src/portfolio_catalog.py) e UI segura com PT/EN */
(function (root) {
  "use strict";

  const CATEGORIAS_VALIDAS = Object.freeze({
    dados_bi: "Dados & BI",
    automacao_ia: "Automação & IA",
    web_lp: "Sites & Landing Pages"
  });

  function normalizarTexto(texto) {
    if (typeof texto !== "string") {
      return "";
    }
    return texto
      .normalize("NFKD")
      .replace(/\p{M}/gu, "")
      .toLowerCase()
      .replace(/\s+/g, " ")
      .trim();
  }

  function filtrarProjetos(projetos, categoria, busca, somenteDemo) {
    const cat = categoria === undefined ? "all" : categoria;
    const termo = normalizarTexto(busca === undefined ? "" : busca);
    const onlyDemo = Boolean(somenteDemo);

    if (cat !== "all" && !Object.prototype.hasOwnProperty.call(CATEGORIAS_VALIDAS, cat)) {
      throw new Error("Categoria de filtro inválida: " + cat);
    }

    const tokensBusca = termo ? termo.split(" ") : [];
    const ordenados = projetos.slice().sort(function (a, b) {
      return a.destaque_ordem - b.destaque_ordem;
    });

    return ordenados.filter(function (proj) {
      if (cat !== "all" && proj.categoria !== cat) {
        return false;
      }
      if (onlyDemo && !proj.demo_url) {
        return false;
      }
      if (tokensBusca.length > 0) {
        const blob = [
          proj.titulo,
          proj.subtitulo,
          proj.categoria_label,
          proj.resumo,
          proj.stack.join(" "),
          proj.destaques.join(" ")
        ].join(" ");
        const blobNorm = normalizarTexto(blob);
        for (let i = 0; i < tokensBusca.length; i += 1) {
          if (blobNorm.indexOf(tokensBusca[i]) === -1) {
            return false;
          }
        }
      }
      return true;
    });
  }

  const engine = Object.freeze({
    CATEGORIAS_VALIDAS: CATEGORIAS_VALIDAS,
    normalizarTexto: normalizarTexto,
    filtrarProjetos: filtrarProjetos
  });

  root.PortfolioEngine = engine;
  if (typeof module !== "undefined" && module.exports) {
    module.exports = engine;
  }

  /* Inicialização da UI somente em navegador */
  if (typeof document === "undefined" || !root.PORTFOLIO_DATA) {
    return;
  }

  const DATA = root.PORTFOLIO_DATA;
  const EN = DATA.i18n_en || { ui: {}, projetos: {} };
  const PORTFOLIO_URL = "https://wendellbarbosacosta-cmyk.github.io/";
  const LANG_STORAGE_KEY = "wendell_ops_lang";

  const PT_UI = {
    brand_sub: "Dados · IA · Web",
    nav_home: "Início",
    nav_about: "Sobre",
    nav_projects: "Projetos",
    nav_tracks: "Trilhas",
    nav_process: "Processo",
    nav_contact: "Contato",
    status_pill: "ONLINE · 2026",
    hero_kicker: "PORTFÓLIO DE PROJETOS",
    hero_lead:
      "Ciência de Dados, BI Executivo, Machine Learning, Automação WhatsApp + n8n com guardrails LGPD e Landing Pages responsivas. Clique no cenário ou use as setas para explorar.",
    hero_cta_start: "▶ PRESS START",
    hero_cta_links: "Links Públicos",
    stage_topbar: "STAGE 01 · WORLD MAP",
    btn_left: "◀ Esq",
    btn_jump: "▲ Pular",
    btn_right: "Dir ▶",
    about_kicker: "PLAYER PROFILE",
    about_title: "SOBRE MIM",
    stat_projects: "Projetos reais",
    stat_demos: "Demos ao vivo",
    stat_privacy: "Auditável & LGPD",
    skills_title: "PLAYER STATS",
    projects_kicker: "SELECT STAGE",
    projects_title: "VITRINE DE PROJETOS",
    search_placeholder: "Buscar (ex.: sql, ml, whatsapp, n8n...)",
    search_sr: "Buscar projetos",
    empty_title: "Nenhuma fase encontrada!",
    empty_desc: "Tente outro termo de busca ou limpe os filtros para ver todos os projetos.",
    btn_reset: "Limpar Filtros",
    badge_demo: "Demo ao Vivo",
    badge_arch: "ML & Repo",
    btn_details: "Detalhes",
    btn_open_demo: "Abrir Demo",
    btn_github: "GitHub",
    tracks_kicker: "CHOOSE YOUR PATH",
    tracks_title: "TRILHAS & SOLUÇÕES",
    tracks_desc:
      "Escolha uma trilha abaixo para filtrar imediatamente os projetos correspondentes na vitrine.",
    process_kicker: "COMO EU TRABALHO",
    process_title: "PROCESSO DE ENTREGA",
    process_desc: "Fluxo transparente do levantamento até a entrega testada e documentada.",
    contact_kicker: "PRESS START TO CONNECT",
    contact_title: "OBRIGADO PELA VISITA!",
    btn_copy_link: "Copiar link do portfólio",
    copy_ok: "Link copiado!",
    copy_err: "Não foi possível copiar — selecione o endereço manualmente.",
    modal_highlights: "Destaques técnicos",
    modal_stack: "Stack utilizada",
    modal_demo: "▶ Abrir Demo ao Vivo",
    modal_repo: "Ver Código no GitHub",
    modal_contact_cta: "Quero um projeto parecido",
    updated_prefix: "Atualizado em ",
    showing_prefix: "Exibindo ",
    showing_of: " de ",
    showing_suffix: " projetos"
  };

  function readSavedLang() {
    try {
      const saved = root.localStorage && root.localStorage.getItem(LANG_STORAGE_KEY);
      return saved === "en" ? "en" : "pt";
    } catch (_err) {
      return "pt";
    }
  }

  function saveLang(lang) {
    try {
      if (root.localStorage) {
        root.localStorage.setItem(LANG_STORAGE_KEY, lang);
      }
    } catch (_err) {
      /* Storage indisponível */
    }
  }

  const uiState = {
    categoria: "all",
    busca: "",
    somenteDemo: false,
    lang: readSavedLang()
  };

  function el(id) {
    return document.getElementById(id);
  }

  function t(key) {
    if (uiState.lang === "en" && EN.ui && typeof EN.ui[key] === "string") {
      return EN.ui[key];
    }
    return PT_UI[key] || "";
  }

  function localizedProject(proj) {
    if (uiState.lang === "en" && EN.projetos && EN.projetos[proj.slug]) {
      const tr = EN.projetos[proj.slug];
      return {
        slug: proj.slug,
        titulo: tr.titulo || proj.titulo,
        subtitulo: tr.subtitulo || proj.subtitulo,
        categoria: proj.categoria,
        categoria_label: tr.categoria_label || proj.categoria_label,
        resumo: tr.resumo || proj.resumo,
        destaques: Array.isArray(tr.destaques) ? tr.destaques : proj.destaques,
        metricas: Array.isArray(tr.metricas) ? tr.metricas : proj.metricas,
        stack: proj.stack,
        capa_relativa: proj.capa_relativa,
        demo_url: proj.demo_url,
        repo_url: proj.repo_url,
        ano: proj.ano,
        destaque_ordem: proj.destaque_ordem
      };
    }
    return proj;
  }

  function catBadgeClass(cat) {
    if (cat === "automacao_ia") {
      return "badge-mini badge-magenta";
    }
    if (cat === "web_lp") {
      return "badge-mini badge-gold";
    }
    return "badge-mini badge-mint";
  }

  function skillBarClass(cor) {
    if (cor === "gold") {
      return "skill-bar bar-gold";
    }
    if (cor === "coral") {
      return "skill-bar bar-coral";
    }
    if (cor === "magenta") {
      return "skill-bar bar-magenta";
    }
    return "skill-bar";
  }

  function applyStaticTranslations() {
    const isEn = uiState.lang === "en";
    document.documentElement.lang = isEn ? "en" : "pt-BR";

    const nodes = document.querySelectorAll("[data-i18n]");
    nodes.forEach(function (node) {
      const key = node.getAttribute("data-i18n");
      const val = t(key);
      if (val) {
        node.textContent = val;
      }
    });

    const searchInput = el("project-search");
    if (searchInput) {
      searchInput.setAttribute("placeholder", t("search_placeholder"));
    }

    const langBtn = el("btn-lang-toggle");
    if (langBtn) {
      langBtn.textContent = isEn ? "EN | PT" : "PT | EN";
      langBtn.setAttribute("aria-pressed", String(isEn));
    }

    const footerNote = el("footer-note-text");
    if (footerNote) {
      footerNote.textContent = "";
      const brandStrong = document.createElement("strong");
      brandStrong.textContent = "WENDELL.OPS";
      footerNote.appendChild(brandStrong);
      footerNote.appendChild(
        document.createTextNode(
          isEn
            ? " · Interactive retro pixel-art portfolio · Declarative updates via "
            : " · Portfólio interativo retrô pixel art · Atualização declarativa via "
        )
      );
    }
  }

  function renderProfileAndSkills() {
    const p = DATA.perfil;
    const enPerfil = uiState.lang === "en" && EN.perfil ? EN.perfil : null;
    const summary = el("profile-summary");
    const edu = el("profile-education");
    const status = el("profile-status");
    const total = el("stat-total");
    const demos = el("stat-demos");
    const updated = el("footer-updated");

    if (summary) {
      summary.textContent = (enPerfil && enPerfil.resumo) || p.resumo;
    }
    if (edu) {
      const formacao = (enPerfil && enPerfil.formacao) || p.formacao;
      const periodo = (enPerfil && enPerfil.periodo_formacao) || p.periodo_formacao;
      edu.textContent = formacao + " · " + p.instituicao + " (" + periodo + ")";
    }
    if (status) {
      status.textContent = (enPerfil && enPerfil.status) || p.status;
    }
    if (total) {
      total.textContent = String(DATA.resumo_contadores.total_projetos);
    }
    if (demos) {
      demos.textContent = String(DATA.resumo_contadores.com_demo_ao_vivo);
    }
    if (updated) {
      updated.textContent = t("updated_prefix") + DATA.atualizado_em;
    }

    const list = el("skills-list");
    if (!list) {
      return;
    }
    const enSkills = uiState.lang === "en" && Array.isArray(EN.skills) ? EN.skills : [];
    const frag = document.createDocumentFragment();
    DATA.skills.forEach(function (sk, idx) {
      const row = document.createElement("div");
      row.className = "skill-row";

      const meta = document.createElement("div");
      meta.className = "skill-meta";

      const skillName = enSkills[idx] || sk.nome;
      const name = document.createElement("span");
      name.textContent = skillName;

      const pct = document.createElement("span");
      pct.className = "skill-pct tabular";
      pct.textContent = "LV." + sk.nivel;

      meta.appendChild(name);
      meta.appendChild(pct);

      const prog = document.createElement("progress");
      prog.className = skillBarClass(sk.cor);
      prog.max = 100;
      prog.value = sk.nivel;
      prog.setAttribute("aria-label", skillName + ": " + sk.nivel + " / 100");

      row.appendChild(meta);
      row.appendChild(prog);
      frag.appendChild(row);
    });
    list.replaceChildren(frag);
  }

  function renderCategoryFilters() {
    const wrap = el("category-filters");
    if (!wrap) {
      return;
    }
    const enCats = uiState.lang === "en" && EN.categorias ? EN.categorias : {};
    const frag = document.createDocumentFragment();
    DATA.categorias.forEach(function (cat) {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = cat.id === uiState.categoria ? "filter-btn is-active" : "filter-btn";
      btn.setAttribute("data-filter-cat", cat.id);
      btn.setAttribute("aria-pressed", String(cat.id === uiState.categoria));
      const label = enCats[cat.id] || cat.label;
      btn.textContent = label + " (" + cat.total + ")";
      btn.addEventListener("click", function () {
        applyCategoryFilter(cat.id, false);
      });
      frag.appendChild(btn);
    });
    wrap.replaceChildren(frag);
  }

  function safeHttpsUrl(url) {
    if (typeof url === "string" && url.startsWith("https://") && url.indexOf(" ") === -1) {
      return url;
    }
    return "#";
  }

  function safeLocalImage(relPath) {
    if (
      typeof relPath === "string" &&
      relPath.startsWith("assets/img/projects/") &&
      relPath.endsWith(".png") &&
      relPath.split("/").indexOf("..") === -1
    ) {
      return relPath;
    }
    return "";
  }

  function openProjectModal(projRaw) {
    const modal = el("project-modal");
    if (!modal || !projRaw) {
      return;
    }
    const proj = localizedProject(projRaw);
    const cat = el("modal-category");
    const title = el("modal-title");
    const sub = el("modal-subtitle");
    const cover = el("modal-cover");
    const summary = el("modal-summary");
    const metrics = el("modal-metrics");
    const highlights = el("modal-highlights");
    const stack = el("modal-stack");
    const demoLink = el("modal-demo-link");
    const repoLink = el("modal-repo-link");

    if (cat) {
      cat.className = catBadgeClass(proj.categoria);
      cat.textContent = proj.categoria_label + " · " + proj.ano;
    }
    if (title) {
      title.textContent = proj.titulo;
    }
    if (sub) {
      sub.textContent = proj.subtitulo;
    }
    if (cover) {
      const safeSrc = safeLocalImage(proj.capa_relativa);
      if (safeSrc) {
        cover.setAttribute("src", safeSrc);
        cover.setAttribute("alt", proj.titulo);
      } else {
        cover.removeAttribute("src");
        cover.setAttribute("alt", "");
      }
    }
    if (summary) {
      summary.textContent = proj.resumo;
    }

    if (metrics) {
      const mFrag = document.createDocumentFragment();
      (Array.isArray(proj.metricas) ? proj.metricas : []).forEach(function (m) {
        const box = document.createElement("div");
        box.className = "metric-box";
        const val = document.createElement("strong");
        val.className = "metric-val tabular";
        val.textContent = m.valor;
        const lbl = document.createElement("span");
        lbl.className = "metric-lbl";
        lbl.textContent = m.label;
        box.appendChild(val);
        box.appendChild(lbl);
        mFrag.appendChild(box);
      });
      metrics.replaceChildren(mFrag);
    }

    if (highlights) {
      const hFrag = document.createDocumentFragment();
      (Array.isArray(proj.destaques) ? proj.destaques : []).forEach(function (item) {
        const li = document.createElement("li");
        li.textContent = item;
        hFrag.appendChild(li);
      });
      highlights.replaceChildren(hFrag);
    }

    if (stack) {
      const sFrag = document.createDocumentFragment();
      (Array.isArray(proj.stack) ? proj.stack : []).forEach(function (tag) {
        const sp = document.createElement("span");
        sp.className = "stack-tag";
        sp.textContent = tag;
        sFrag.appendChild(sp);
      });
      stack.replaceChildren(sFrag);
    }

    if (demoLink) {
      if (proj.demo_url) {
        demoLink.classList.remove("is-hidden");
        demoLink.setAttribute("href", safeHttpsUrl(proj.demo_url));
      } else {
        demoLink.classList.add("is-hidden");
        demoLink.setAttribute("href", "#");
      }
    }
    if (repoLink) {
      repoLink.setAttribute("href", safeHttpsUrl(proj.repo_url));
    }

    if (typeof modal.showModal === "function") {
      modal.showModal();
    } else {
      modal.setAttribute("open", "");
    }
  }

  function renderProjects() {
    const grid = el("projects-grid");
    const countLabel = el("projects-count-label");
    const emptyState = el("empty-state");
    if (!grid) {
      return;
    }

    const filtered = filtrarProjetos(
      DATA.projetos,
      uiState.categoria,
      uiState.busca,
      uiState.somenteDemo
    );

    if (countLabel) {
      countLabel.textContent =
        t("showing_prefix") +
        filtered.length +
        t("showing_of") +
        DATA.resumo_contadores.total_projetos +
        t("showing_suffix");
    }

    if (filtered.length === 0) {
      grid.replaceChildren();
      if (emptyState) {
        emptyState.classList.remove("is-hidden");
      }
      return;
    }

    if (emptyState) {
      emptyState.classList.add("is-hidden");
    }

    const frag = document.createDocumentFragment();
    filtered.forEach(function (projRaw) {
      const proj = localizedProject(projRaw);
      const card = document.createElement("article");
      card.className = "project-card";
      card.setAttribute("data-slug", proj.slug);

      const coverWrap = document.createElement("div");
      coverWrap.className = "card-cover-wrap";
      const img = document.createElement("img");
      img.className = "card-cover";
      img.setAttribute("src", proj.capa_relativa);
      img.setAttribute("alt", proj.titulo);
      img.setAttribute("loading", "lazy");
      coverWrap.appendChild(img);

      const body = document.createElement("div");
      body.className = "card-body";

      const badges = document.createElement("div");
      badges.className = "card-badges";
      const catBadge = document.createElement("span");
      catBadge.className = catBadgeClass(proj.categoria);
      catBadge.textContent = proj.categoria_label;
      badges.appendChild(catBadge);

      const liveBadge = document.createElement("span");
      liveBadge.className = proj.demo_url ? "badge-mini badge-mint" : "badge-mini";
      liveBadge.textContent = proj.demo_url ? t("badge_demo") : t("badge_arch");
      badges.appendChild(liveBadge);

      const title = document.createElement("h3");
      title.className = "card-title";
      title.textContent = proj.titulo;

      const sub = document.createElement("p");
      sub.className = "card-sub";
      sub.textContent = proj.subtitulo;

      const metricsRow = document.createElement("div");
      metricsRow.className = "card-metrics";
      proj.metricas.slice(0, 3).forEach(function (m) {
        const box = document.createElement("div");
        box.className = "metric-box";
        const mv = document.createElement("strong");
        mv.className = "metric-val tabular";
        mv.textContent = m.valor;
        const ml = document.createElement("span");
        ml.className = "metric-lbl";
        ml.textContent = m.label;
        box.appendChild(mv);
        box.appendChild(ml);
        metricsRow.appendChild(box);
      });

      const tagsRow = document.createElement("div");
      tagsRow.className = "tags-row";
      proj.stack.slice(0, 5).forEach(function (tag) {
        const sp = document.createElement("span");
        sp.className = "stack-tag";
        sp.textContent = tag;
        tagsRow.appendChild(sp);
      });

      const actions = document.createElement("div");
      actions.className = "card-actions";

      const detailsBtn = document.createElement("button");
      detailsBtn.type = "button";
      detailsBtn.className = "btn btn-ghost";
      detailsBtn.textContent = t("btn_details");
      detailsBtn.addEventListener("click", function () {
        openProjectModal(projRaw);
      });
      actions.appendChild(detailsBtn);

      if (proj.demo_url) {
        const demoA = document.createElement("a");
        demoA.className = "btn btn-mint";
        demoA.setAttribute("href", safeHttpsUrl(proj.demo_url));
        demoA.setAttribute("target", "_blank");
        demoA.setAttribute("rel", "noopener noreferrer");
        demoA.textContent = t("btn_open_demo");
        actions.appendChild(demoA);
      } else {
        const repoA = document.createElement("a");
        repoA.className = "btn btn-coral";
        repoA.setAttribute("href", safeHttpsUrl(proj.repo_url));
        repoA.setAttribute("target", "_blank");
        repoA.setAttribute("rel", "noopener noreferrer");
        repoA.textContent = t("btn_github");
        actions.appendChild(repoA);
      }

      body.appendChild(badges);
      body.appendChild(title);
      body.appendChild(sub);
      body.appendChild(metricsRow);
      body.appendChild(tagsRow);
      body.appendChild(actions);

      card.appendChild(coverWrap);
      card.appendChild(body);
      frag.appendChild(card);
    });

    grid.replaceChildren(frag);
  }

  function applyCategoryFilter(cat, shouldScroll) {
    uiState.categoria = cat;
    renderCategoryFilters();
    renderProjects();
    if (shouldScroll) {
      const target = el("projetos");
      if (target && typeof target.scrollIntoView === "function") {
        target.scrollIntoView({ behavior: "smooth" });
      }
    }
  }

  function renderServiceTracks() {
    const grid = el("service-tracks-grid");
    if (!grid) {
      return;
    }
    const list =
      uiState.lang === "en" && Array.isArray(EN.trilhas_servico)
        ? EN.trilhas_servico
        : DATA.trilhas_servico;
    const frag = document.createDocumentFragment();
    list.forEach(function (tr) {
      const card = document.createElement("article");
      card.className = "pixel-frame track-card";

      const h3 = document.createElement("h3");
      h3.textContent = tr.titulo;

      const p = document.createElement("p");
      p.textContent = tr.descricao;

      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "btn btn-coral";
      btn.textContent = tr.cta;
      btn.addEventListener("click", function () {
        applyCategoryFilter(tr.categoria, true);
      });

      card.appendChild(h3);
      card.appendChild(p);
      card.appendChild(btn);
      frag.appendChild(card);
    });
    grid.replaceChildren(frag);
  }

  function renderProcessSteps() {
    const grid = el("process-steps-grid");
    if (!grid) {
      return;
    }
    const list =
      uiState.lang === "en" && Array.isArray(EN.processo_trabalho)
        ? EN.processo_trabalho
        : Array.isArray(DATA.processo_trabalho)
          ? DATA.processo_trabalho
          : [];
    const frag = document.createDocumentFragment();
    list.forEach(function (step) {
      const card = document.createElement("article");
      card.className = "pixel-frame process-card";

      const badge = document.createElement("span");
      badge.className = "process-step-num tabular";
      badge.textContent = step.numero;

      const h3 = document.createElement("h3");
      h3.textContent = step.titulo;

      const p = document.createElement("p");
      p.textContent = step.descricao;

      card.appendChild(badge);
      card.appendChild(h3);
      card.appendChild(p);
      frag.appendChild(card);
    });
    grid.replaceChildren(frag);
  }

  function renderPublicChannels() {
    const grid = el("channels-grid");
    if (!grid) {
      return;
    }
    const enChannels = uiState.lang === "en" && EN.canais_publicos ? EN.canais_publicos : {};
    const frag = document.createDocumentFragment();
    DATA.canais_publicos.forEach(function (ch) {
      const tr = enChannels[ch.id] || {};
      const a = document.createElement("a");
      a.className = "channel-card";
      a.setAttribute("href", safeHttpsUrl(ch.url));
      a.setAttribute("target", "_blank");
      a.setAttribute("rel", "noopener noreferrer");

      const name = document.createElement("span");
      name.className = "channel-name";
      name.textContent = ch.nome;

      const user = document.createElement("span");
      user.className = "channel-user";
      user.textContent = tr.usuario || ch.usuario;

      const desc = document.createElement("span");
      desc.className = "channel-desc";
      desc.textContent = tr.descricao || ch.descricao;

      a.appendChild(name);
      a.appendChild(user);
      a.appendChild(desc);
      frag.appendChild(a);
    });
    grid.replaceChildren(frag);
  }

  function renderAll() {
    applyStaticTranslations();
    renderProfileAndSkills();
    renderCategoryFilters();
    renderProjects();
    renderServiceTracks();
    renderProcessSteps();
    renderPublicChannels();
    if (typeof root.dispatchEvent === "function" && typeof root.CustomEvent === "function") {
      root.dispatchEvent(new root.CustomEvent("portfolio:langchange", { detail: { lang: uiState.lang } }));
    }
  }

  function fallbackCopyText(text) {
    const ta = document.createElement("textarea");
    ta.value = text;
    ta.className = "sr-only";
    ta.setAttribute("readonly", "");
    document.body.appendChild(ta);
    ta.select();
    let ok = false;
    try {
      ok = Boolean(document.execCommand && document.execCommand("copy"));
    } catch (_err) {
      ok = false;
    }
    document.body.removeChild(ta);
    return ok;
  }

  function bindEvents() {
    const searchInput = el("project-search");
    const resetBtn = el("btn-reset-filters");
    const stageFilterBtn = el("btn-stage-filter");
    const modal = el("project-modal");
    const modalClose = el("modal-close");
    const langBtn = el("btn-lang-toggle");
    const copyBtn = el("btn-copy-portfolio-link");
    const copyFeedback = el("copy-link-feedback");
    let copyTimer = 0;

    if (langBtn) {
      langBtn.addEventListener("click", function () {
        uiState.lang = uiState.lang === "pt" ? "en" : "pt";
        saveLang(uiState.lang);
        renderAll();
      });
    }

    if (copyBtn) {
      copyBtn.addEventListener("click", function () {
        function showResult(ok) {
          if (!copyFeedback) {
            return;
          }
          copyFeedback.textContent = ok ? t("copy_ok") : t("copy_err");
          if (copyTimer) {
            root.clearTimeout(copyTimer);
          }
          copyTimer = root.setTimeout(function () {
            copyFeedback.textContent = "";
          }, 2600);
        }

        if (navigator.clipboard && typeof navigator.clipboard.writeText === "function") {
          navigator.clipboard
            .writeText(PORTFOLIO_URL)
            .then(function () {
              showResult(true);
            })
            .catch(function () {
              showResult(fallbackCopyText(PORTFOLIO_URL));
            });
        } else {
          showResult(fallbackCopyText(PORTFOLIO_URL));
        }
      });
    }

    if (searchInput) {
      searchInput.addEventListener("input", function () {
        uiState.busca = searchInput.value || "";
        renderProjects();
      });
    }

    if (resetBtn) {
      resetBtn.addEventListener("click", function () {
        uiState.categoria = "all";
        uiState.busca = "";
        uiState.somenteDemo = false;
        if (searchInput) {
          searchInput.value = "";
        }
        renderCategoryFilters();
        renderProjects();
      });
    }

    if (stageFilterBtn) {
      stageFilterBtn.addEventListener("click", function () {
        const cat = stageFilterBtn.getAttribute("data-zone-cat") || "all";
        applyCategoryFilter(cat, true);
      });
    }

    if (modal && modalClose) {
      function closeProjectModal() {
        const cover = el("modal-cover");
        if (cover) {
          cover.removeAttribute("src");
        }
        if (typeof modal.close === "function") {
          modal.close();
        } else {
          modal.removeAttribute("open");
        }
      }
      modalClose.addEventListener("click", closeProjectModal);
      const modalContactCta = el("modal-contact-cta");
      if (modalContactCta) {
        modalContactCta.addEventListener("click", function () {
          closeProjectModal();
          const target = el("contato");
          if (target && typeof target.scrollIntoView === "function") {
            target.scrollIntoView({ behavior: "smooth" });
          }
        });
      }
      modal.addEventListener("click", function (ev) {
        if (ev.target === modal) {
          closeProjectModal();
        }
      });
      modal.addEventListener("close", function () {
        const cover = el("modal-cover");
        if (cover) {
          cover.removeAttribute("src");
        }
      });
    }
  }

  function init() {
    renderAll();
    bindEvents();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})(typeof window !== "undefined" ? window : globalThis);
