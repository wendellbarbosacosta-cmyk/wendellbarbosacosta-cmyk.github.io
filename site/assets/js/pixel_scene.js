/* Cenário retrô pixel art 16-bit inspirado no Canva DAHfWrTvLiI (canvas puro, sem CDN) */
(function () {
  "use strict";

  const canvas = document.getElementById("pixel-stage");
  if (!canvas || !canvas.getContext) {
    return;
  }
  const ctx = canvas.getContext("2d");
  if (!ctx) {
    return;
  }
  ctx.imageSmoothingEnabled = false;

  const W = canvas.width;
  const H = canvas.height;
  const GROUND_Y = 186;

  const ZONES = [
    {
      minX: 0,
      maxX: 215,
      cat: "dados_bi",
      labelPt: "ZONA: DADOS & BI",
      btnPt: "Ver zona: Dados & BI",
      labelEn: "ZONE: DATA, BI & ML",
      btnEn: "View zone: Data & ML",
      signPt: "DADOS & BI",
      signEn: "DATA & ML"
    },
    {
      minX: 216,
      maxX: 430,
      cat: "automacao_ia",
      labelPt: "ZONA: AUTOMAÇÃO & IA",
      btnPt: "Ver zona: Automação & IA",
      labelEn: "ZONE: AUTOMATION & AI",
      btnEn: "View zone: AI & n8n",
      signPt: "IA & N8N",
      signEn: "AI & N8N"
    },
    {
      minX: 431,
      maxX: 640,
      cat: "web_lp",
      labelPt: "ZONA: SITES & LPS",
      btnPt: "Ver zona: Sites & LPs",
      labelEn: "ZONE: SITES & LPS",
      btnEn: "View zone: Sites & LPs",
      signPt: "SITES & LPS",
      signEn: "SITES & LPS"
    }
  ];

  const STARS = [
    [34, 24], [88, 16], [142, 42], [204, 22], [276, 30], [338, 18],
    [402, 34], [472, 20], [536, 38], [598, 22], [116, 58], [304, 54], [492, 56]
  ];

  const prefersReducedMotion =
    typeof window.matchMedia === "function" &&
    window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  const state = {
    animating: !prefersReducedMotion,
    tick: 0,
    playerX: 112,
    playerY: 0,
    velY: 0,
    targetX: null,
    facing: 1,
    stepPhase: 0,
    moveLeft: false,
    moveRight: false,
    zoneCat: "dados_bi",
    visited: { dados_bi: true },
    lang: "pt",
    rafId: 0
  };

  function rect(x, y, w, h, color) {
    ctx.fillStyle = color;
    ctx.fillRect(Math.round(x), Math.round(y), Math.round(w), Math.round(h));
  }

  function drawSkyAndSun(t) {
    const grad = ctx.createLinearGradient(0, 0, 0, GROUND_Y);
    grad.addColorStop(0, "#5046FF");
    grad.addColorStop(0.6, "#5C6CFF");
    grad.addColorStop(1, "#6EA2FF");
    ctx.fillStyle = grad;
    ctx.fillRect(0, 0, W, GROUND_Y);

    STARS.forEach(function (pair, i) {
      const blink = Math.sin(t * 0.06 + i * 1.4) > 0.25;
      rect(pair[0], pair[1], blink ? 4 : 2, blink ? 4 : 2, blink ? "#FFFFFF" : "#C7D2FE");
    });

    const sx = 548;
    const sy = 128;
    const r = 46;
    const bands = [
      { dy: -46, h: 12, color: "#FFE033" },
      { dy: -34, h: 12, color: "#FFD000" },
      { dy: -22, h: 10, color: "#FFB020" },
      { dy: -12, h: 10, color: "#FF8533" },
      { dy: -2, h: 10, color: "#FF6B4A" },
      { dy: 12, h: 8, color: "#FF4D8D" },
      { dy: 24, h: 8, color: "#FF4D8D" },
      { dy: 36, h: 6, color: "#D93A7A" }
    ];
    bands.forEach(function (b) {
      for (let yy = b.dy; yy < b.dy + b.h; yy += 2) {
        const inside = r * r - yy * yy;
        if (inside <= 0) {
          continue;
        }
        const half = Math.floor(Math.sqrt(inside) / 2) * 2;
        rect(sx - half, sy + yy, half * 2, 2, b.color);
      }
    });
  }

  function drawCloud(x, y) {
    rect(x + 12, y, 36, 10, "#FF9EB5");
    rect(x + 4, y + 6, 56, 10, "#FFB86C");
    rect(x, y + 12, 68, 8, "#7C67C8");
    rect(x + 18, y + 2, 20, 6, "#FFE0A3");
  }

  function drawMountain(cx, baseW, height, dark, light) {
    for (let i = 0; i < height; i += 6) {
      const ratio = 1 - i / height;
      const w = Math.max(12, Math.round(baseW * ratio));
      rect(cx - w / 2, GROUND_Y - i - 6, w, 6, dark);
      rect(cx - w / 2, GROUND_Y - i - 6, Math.max(6, w * 0.42), 6, light);
    }
  }

  function drawTree(x) {
    rect(x + 12, GROUND_Y - 38, 10, 38, "#3B1E4E");
    rect(x + 14, GROUND_Y - 38, 4, 34, "#5A2F6E");
    rect(x - 2, GROUND_Y - 66, 38, 30, "#0E6B47");
    rect(x + 4, GROUND_Y - 74, 26, 28, "#16A366");
    rect(x + 10, GROUND_Y - 70, 14, 14, "#3BE8B0");
    rect(x + 4, GROUND_Y - 56, 4, 4, "#FF7EB6");
    rect(x + 26, GROUND_Y - 62, 4, 4, "#FFD000");
  }

  function drawShop() {
    const x = 198;
    rect(x, GROUND_Y - 90, 92, 90, "#4B268C");
    rect(x + 4, GROUND_Y - 98, 84, 12, "#FF4D8D");
    rect(x + 8, GROUND_Y - 94, 76, 4, "#3BE8B0");
    for (let i = 0; i < 6; i += 1) {
      rect(x - 4 + i * 16, GROUND_Y - 74, 16, 12, i % 2 === 0 ? "#3BE8B0" : "#FF4D8D");
    }
    rect(x + 12, GROUND_Y - 50, 34, 28, "#1E164B");
    rect(x + 16, GROUND_Y - 46, 26, 20, "#FF7EB6");
    rect(x + 28, GROUND_Y - 46, 2, 20, "#3BE8B0");
    rect(x + 56, GROUND_Y - 48, 24, 48, "#3BE8B0");
    rect(x + 60, GROUND_Y - 44, 16, 40, "#1E164B");
    rect(x + 64, GROUND_Y - 38, 8, 12, "#FF4D8D");
  }

  function drawSkyscraper() {
    const x = 358;
    rect(x, GROUND_Y - 122, 62, 122, "#2B2172");
    rect(x + 6, GROUND_Y - 130, 50, 8, "#3F3199");
    rect(x + 28, GROUND_Y - 140, 4, 10, "#FF6B4A");
    for (let row = 0; row < 10; row += 1) {
      for (let col = 0; col < 5; col += 1) {
        const lit = (row * 7 + col * 3 + Math.floor(state.tick / 35)) % 4;
        const c = lit === 0 ? "#3BE8B0" : lit === 1 ? "#FFD000" : lit === 2 ? "#FF4D8D" : "#4338A6";
        rect(x + 8 + col * 10, GROUND_Y - 112 + row * 10, 6, 5, c);
      }
    }
  }

  function drawCar(t) {
    const cx = 446 + Math.round(Math.sin(t * 0.015) * 8);
    rect(cx + 12, GROUND_Y - 34, 44, 14, "#E11D64");
    rect(cx + 18, GROUND_Y - 30, 14, 8, "#6EA2FF");
    rect(cx + 36, GROUND_Y - 30, 14, 8, "#6EA2FF");
    rect(cx, GROUND_Y - 22, 72, 14, "#FF2E74");
    rect(cx + 66, GROUND_Y - 18, 6, 4, "#FFD000");
    rect(cx, GROUND_Y - 18, 4, 4, "#FF9EB5");
    rect(cx + 12, GROUND_Y - 12, 12, 12, "#1E164B");
    rect(cx + 15, GROUND_Y - 9, 6, 6, "#94A3B8");
    rect(cx + 48, GROUND_Y - 12, 12, 12, "#1E164B");
    rect(cx + 51, GROUND_Y - 9, 6, 6, "#94A3B8");
  }

  function drawPipeAndCat() {
    const px = 310;
    rect(px, GROUND_Y - 28, 28, 28, "#FF6B4A");
    rect(px - 4, GROUND_Y - 34, 36, 8, "#FF8A65");
    rect(px + 2, GROUND_Y - 26, 6, 26, "#FFB09C");
    rect(px + 8, GROUND_Y - 48, 14, 14, "#F8FAFC");
    rect(px + 8, GROUND_Y - 52, 4, 4, "#F8FAFC");
    rect(px + 18, GROUND_Y - 52, 4, 4, "#F8FAFC");
    rect(px + 11, GROUND_Y - 44, 2, 2, "#1E164B");
    rect(px + 17, GROUND_Y - 44, 2, 2, "#1E164B");
    rect(px + 14, GROUND_Y - 41, 2, 2, "#FF4D8D");
    rect(px + 22, GROUND_Y - 40, 6, 4, "#E9D5FF");
  }

  function drawTargetMarker() {
    if (state.targetX === null) {
      return;
    }
    const tx = Math.round(state.targetX);
    const pulse = Math.sin(state.tick * 0.25) > 0 ? 2 : 0;
    rect(tx - 6, GROUND_Y - 10 - pulse, 12, 4, "#FFD000");
    rect(tx - 2, GROUND_Y - 6 - pulse, 4, 4, "#FFD000");
  }

  function drawZoneSigns() {
    const isEn = state.lang === "en";
    const signs = [
      { x: 64, text: isEn ? ZONES[0].signEn : ZONES[0].signPt, color: "#3BE8B0" },
      { x: 256, text: isEn ? ZONES[1].signEn : ZONES[1].signPt, color: "#FF4D8D" },
      { x: 500, text: isEn ? ZONES[2].signEn : ZONES[2].signPt, color: "#FFD000" }
    ];
    ctx.font = "bold 9px monospace";
    ctx.textAlign = "center";
    signs.forEach(function (s) {
      rect(s.x - 2, GROUND_Y - 24, 4, 24, "#1E164B");
      rect(s.x - 36, GROUND_Y - 38, 72, 16, "#1E164B");
      ctx.strokeStyle = s.color;
      ctx.lineWidth = 2;
      ctx.strokeRect(s.x - 35, GROUND_Y - 37, 70, 14);
      ctx.fillStyle = s.color;
      ctx.fillText(s.text, s.x, GROUND_Y - 27);
    });
  }

  function drawGround() {
    rect(0, GROUND_Y, W, H - GROUND_Y, "#B84C7B");
    for (let x = 0; x < W; x += 24) {
      rect(x, GROUND_Y, 22, 6, "#3BE8B0");
      rect(x + 4, GROUND_Y + 2, 6, 2, "#0E6B47");
    }
    for (let row = 0; row < 2; row += 1) {
      const yy = GROUND_Y + 8 + row * 12;
      const offset = row % 2 === 0 ? 0 : 12;
      for (let x = -12; x < W; x += 24) {
        rect(x + offset, yy, 22, 10, "#FF93B3");
        rect(x + offset, yy + 8, 22, 2, "#7F2B5A");
      }
    }
  }

  function drawPlayer() {
    const px = Math.round(state.playerX);
    const py = Math.round(GROUND_Y - state.playerY);
    const walking = state.moveLeft || state.moveRight || state.targetX !== null;
    const bob = walking ? Math.sin(state.stepPhase * 0.45) * 2 : 0;
    const legSwing = walking ? Math.sin(state.stepPhase * 0.5) * 4 : 0;

    rect(px - 10, GROUND_Y - 2, 20, 4, "rgba(20, 14, 54, 0.45)");
    rect(px - 7 + legSwing, py - 12, 6, 12, "#1E164B");
    rect(px + 1 - legSwing, py - 12, 6, 12, "#1E164B");
    rect(px - 7 + legSwing, py - 3, 7, 3, "#3BE8B0");
    rect(px + 1 - legSwing, py - 3, 7, 3, "#3BE8B0");
    rect(px - 10, py - 26 + bob, 20, 14, "#FF6B4A");
    rect(px - 6, py - 26 + bob, 12, 14, "#5B3CE0");
    rect(px - 1, py - 24 + bob, 2, 10, "#1E164B");
    rect(px - 9, py - 42 + bob, 18, 16, "#FFC299");
    rect(px - 10, py - 46 + bob, 20, 8, "#16A366");
    rect(px - 8, py - 48 + bob, 14, 4, "#3BE8B0");
    const eyeShift = state.facing > 0 ? 2 : -2;
    rect(px - 4 + eyeShift, py - 35 + bob, 3, 4, "#1E164B");
    rect(px + 2 + eyeShift, py - 35 + bob, 3, 4, "#1E164B");
  }

  function updateAnimBtnLabel() {
    const animBtn = document.getElementById("btn-toggle-anim");
    if (!animBtn) {
      return;
    }
    const prefix = state.lang === "en" ? "Animation: " : "Animação: ";
    animBtn.textContent = prefix + (state.animating ? "ON" : "OFF");
    animBtn.setAttribute("aria-pressed", String(state.animating));
  }

  function updateZoneUi() {
    let current = ZONES[0];
    for (let i = 0; i < ZONES.length; i += 1) {
      if (state.playerX >= ZONES[i].minX && state.playerX <= ZONES[i].maxX) {
        current = ZONES[i];
        break;
      }
    }
    state.zoneCat = current.cat;
    state.visited[current.cat] = true;

    const exploredCount = Object.keys(state.visited).length;
    const isEn = state.lang === "en";
    const labelEl = document.getElementById("stage-zone-label");
    const exploredEl = document.getElementById("stage-explored-label");
    const btnEl = document.getElementById("btn-stage-filter");

    if (labelEl) {
      labelEl.textContent = isEn ? current.labelEn : current.labelPt;
    }
    if (exploredEl) {
      const prefix = isEn ? "ZONES: " : "ZONAS: ";
      const suffix = exploredCount === 3 ? " ✓" : "";
      exploredEl.textContent = prefix + exploredCount + "/3" + suffix;
      if (exploredCount === 3) {
        exploredEl.classList.add("is-complete");
      } else {
        exploredEl.classList.remove("is-complete");
      }
    }
    if (btnEl) {
      btnEl.textContent = isEn ? current.btnEn : current.btnPt;
      btnEl.setAttribute("data-zone-cat", current.cat);
    }
  }

  function stepPhysics() {
    if (state.moveLeft) {
      state.targetX = null;
      state.playerX -= 4;
      state.facing = -1;
      state.stepPhase += 1;
    } else if (state.moveRight) {
      state.targetX = null;
      state.playerX += 4;
      state.facing = 1;
      state.stepPhase += 1;
    } else if (state.targetX !== null) {
      const delta = state.targetX - state.playerX;
      if (Math.abs(delta) <= 5) {
        state.playerX = state.targetX;
        state.targetX = null;
      } else {
        const dir = delta > 0 ? 1 : -1;
        state.playerX += dir * 5;
        state.facing = dir;
        state.stepPhase += 1;
      }
    }
    if (state.playerX < 24) {
      state.playerX = 24;
    }
    if (state.playerX > W - 24) {
      state.playerX = W - 24;
    }
    if (state.playerY > 0 || state.velY !== 0) {
      state.playerY += state.velY;
      state.velY -= 0.85;
      if (state.playerY <= 0) {
        state.playerY = 0;
        state.velY = 0;
      }
    }
    updateZoneUi();
  }

  function render() {
    drawSkyAndSun(state.tick);
    drawCloud(((state.tick * 0.25) % (W + 100)) - 68, 30);
    drawCloud((((state.tick * 0.16) + 290) % (W + 100)) - 68, 62);
    drawMountain(120, 180, 96, "#4D6999", "#7FA0C8");
    drawMountain(320, 210, 78, "#455E8C", "#6E8EC0");
    drawMountain(540, 160, 84, "#3F547F", "#6684B5");
    drawShop();
    drawSkyscraper();
    drawTree(22);
    drawTree(586);
    drawPipeAndCat();
    drawCar(state.tick);
    drawZoneSigns();
    drawGround();
    drawTargetMarker();
    drawPlayer();
  }

  function shouldKeepRunning() {
    return (
      state.animating ||
      state.moveLeft ||
      state.moveRight ||
      state.targetX !== null ||
      state.playerY > 0 ||
      state.velY !== 0
    );
  }

  function ensureLoop() {
    if (!state.rafId && shouldKeepRunning()) {
      state.rafId = window.requestAnimationFrame(loop);
    }
  }

  function loop() {
    state.rafId = 0;
    if (state.animating) {
      state.tick += 1;
    }
    stepPhysics();
    render();
    if (shouldKeepRunning()) {
      state.rafId = window.requestAnimationFrame(loop);
    }
  }

  function triggerJump() {
    if (state.playerY === 0) {
      state.velY = 10.5;
      ensureLoop();
    }
  }

  function nudge(dir) {
    state.targetX = null;
    state.facing = dir;
    state.playerX = Math.max(24, Math.min(W - 24, state.playerX + dir * 48));
    state.stepPhase += 3;
    updateZoneUi();
    render();
  }

  function bindControls() {
    const leftBtn = document.getElementById("btn-move-left");
    const rightBtn = document.getElementById("btn-move-right");
    const jumpBtn = document.getElementById("btn-jump");
    const animBtn = document.getElementById("btn-toggle-anim");

    canvas.addEventListener("click", function (ev) {
      const rectBox = canvas.getBoundingClientRect();
      if (!rectBox.width) {
        return;
      }
      const clickX = (ev.clientX - rectBox.left) * (W / rectBox.width);
      state.targetX = Math.max(24, Math.min(W - 24, clickX));
      ensureLoop();
    });

    if (leftBtn) {
      leftBtn.addEventListener("click", function () {
        nudge(-1);
      });
    }
    if (rightBtn) {
      rightBtn.addEventListener("click", function () {
        nudge(1);
      });
    }
    if (jumpBtn) {
      jumpBtn.addEventListener("click", triggerJump);
    }
    if (animBtn) {
      updateAnimBtnLabel();
      animBtn.addEventListener("click", function () {
        state.animating = !state.animating;
        updateAnimBtnLabel();
        ensureLoop();
      });
    }

    document.addEventListener("keydown", function (ev) {
      const tag = ev.target && ev.target.tagName ? ev.target.tagName.toLowerCase() : "";
      if (tag === "input" || tag === "textarea" || tag === "select") {
        return;
      }
      const modal = document.getElementById("project-modal");
      if (modal && modal.open) {
        return;
      }
      if (ev.key === "ArrowLeft") {
        ev.preventDefault();
        state.moveLeft = true;
        ensureLoop();
      } else if (ev.key === "ArrowRight") {
        ev.preventDefault();
        state.moveRight = true;
        ensureLoop();
      } else if (ev.key === "ArrowUp") {
        ev.preventDefault();
        triggerJump();
      }
    });

    document.addEventListener("keyup", function (ev) {
      if (ev.key === "ArrowLeft") {
        state.moveLeft = false;
      } else if (ev.key === "ArrowRight") {
        state.moveRight = false;
      }
    });

    window.addEventListener("blur", function () {
      state.moveLeft = false;
      state.moveRight = false;
    });

    window.addEventListener("portfolio:langchange", function (ev) {
      const nextLang = ev && ev.detail && ev.detail.lang === "en" ? "en" : "pt";
      state.lang = nextLang;
      updateAnimBtnLabel();
      updateZoneUi();
      render();
    });
  }

  updateZoneUi();
  bindControls();
  render();
  ensureLoop();
})();
