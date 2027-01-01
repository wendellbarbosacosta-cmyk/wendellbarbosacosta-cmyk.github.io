/* Motor de filtro (paridade 1:1 com src/portfolio_catalog.py) e UI segura sem DOM perigoso */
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
  const uiState = {
    categoria: "all",
    busca: "",
    somenteDemo: false
  };

  function el(id) {
    return document.getElementById(id);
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

  function renderProfileAndSkills() {
    const p = DATA.perfil;
    const summary = el("profile-summary");
    const edu = el("profile-education");
    const status = el("profile-status");
    const total = el("stat-total");
    const demos = el("stat-demos");
    const updated = el("footer-updated");

    if (summary) {
      summary.textContent = p.resumo;
    }
    if (edu) {
      edu.textContent = p.formacao + " · " + p.instituicao + " (" + p.periodo_formacao + ")";
    }
    if (status) {
      status.textContent = p.status;
    }
    if (total) {
      total.textContent = String(DATA.resumo_contadores.total_projetos);
    }
    if (demos) {
      demos.textContent = String(DATA.resumo_contadores.com_demo_ao_vivo);
    }
    if (updated) {
      updated.textContent = "Atualizado em " + DATA.atualizado_em;
    }

    const list = el("skills-list");
    if (!list) {
      return;
    }
    const frag = document.createDocumentFragment();
    DATA.skills.forEach(function (sk) {
      const row = document.createElement("div");
      row.className = "skill-row";

      const meta = document.createElement("div");
      meta.className = "skill-meta";

      const name = document.createElement("span");
      name.textContent = sk.nome;

      const pct = document.createElement("span");
      pct.className = "skill-pct tabular";
      pct.textContent = "LV." + sk.nivel;

      meta.appendChild(name);
      meta.appendChild(pct);

      const prog = document.createElement("progress");
      prog.className = skillBarClass(sk.cor);
      prog.max = 100;
      prog.value = sk.nivel;
      prog.setAttribute("aria-label", sk.nome + ": " + sk.nivel + " de 100");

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
    const frag = document.createDocumentFragment();
    DATA.categorias.forEach(function (cat) {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = cat.id === uiState.categoria ? "filter-btn is-active" : "filter-btn";
      btn.setAttribute("data-filter-cat", cat.id);
      btn.setAttribute("aria-pressed", String(cat.id === uiState.categoria));
      btn.textContent = cat.label + " (" + cat.total + ")";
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

  function openProjectModal(proj) {
    const modal = el("project-modal");
    if (!modal || !proj) {
      return;
    }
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
        cover.setAttribute("alt", "Capa do projeto " + proj.titulo);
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
        "Exibindo " + filtered.length + " de " + DATA.resumo_contadores.total_projetos + " projetos";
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
    filtered.forEach(function (proj) {
      const card = document.createElement("article");
      card.className = "project-card";
      card.setAttribute("data-slug", proj.slug);

      const coverWrap = document.createElement("div");
      coverWrap.className = "card-cover-wrap";
      const img = document.createElement("img");
      img.className = "card-cover";
      img.setAttribute("src", proj.capa_relativa);
      img.setAttribute("alt", "Capa do projeto " + proj.titulo);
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
      liveBadge.textContent = proj.demo_url ? "Demo ao Vivo" : "Arquitetura";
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
      detailsBtn.textContent = "Detalhes";
      detailsBtn.addEventListener("click", function () {
        openProjectModal(proj);
      });
      actions.appendChild(detailsBtn);

      if (proj.demo_url) {
        const demoA = document.createElement("a");
        demoA.className = "btn btn-mint";
        demoA.setAttribute("href", proj.demo_url);
        demoA.setAttribute("target", "_blank");
        demoA.setAttribute("rel", "noopener noreferrer");
        demoA.textContent = "Abrir Demo";
        actions.appendChild(demoA);
      } else {
        const repoA = document.createElement("a");
        repoA.className = "btn btn-coral";
        repoA.setAttribute("href", proj.repo_url);
        repoA.setAttribute("target", "_blank");
        repoA.setAttribute("rel", "noopener noreferrer");
        repoA.textContent = "GitHub";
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
    const frag = document.createDocumentFragment();
    DATA.trilhas_servico.forEach(function (tr) {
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

  function renderPublicChannels() {
    const grid = el("channels-grid");
    if (!grid) {
      return;
    }
    const frag = document.createDocumentFragment();
    DATA.canais_publicos.forEach(function (ch) {
      const a = document.createElement("a");
      a.className = "channel-card";
      a.setAttribute("href", ch.url);
      a.setAttribute("target", "_blank");
      a.setAttribute("rel", "noopener noreferrer");

      const name = document.createElement("span");
      name.className = "channel-name";
      name.textContent = ch.nome;

      const user = document.createElement("span");
      user.className = "channel-user";
      user.textContent = ch.usuario;

      const desc = document.createElement("span");
      desc.className = "channel-desc";
      desc.textContent = ch.descricao;

      a.appendChild(name);
      a.appendChild(user);
      a.appendChild(desc);
      frag.appendChild(a);
    });
    grid.replaceChildren(frag);
  }

  function bindEvents() {
    const searchInput = el("project-search");
    const resetBtn = el("btn-reset-filters");
    const stageFilterBtn = el("btn-stage-filter");
    const modal = el("project-modal");
    const modalClose = el("modal-close");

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
    renderProfileAndSkills();
    renderCategoryFilters();
    renderProjects();
    renderServiceTracks();
    renderPublicChannels();
    bindEvents();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})(typeof window !== "undefined" ? window : globalThis);
