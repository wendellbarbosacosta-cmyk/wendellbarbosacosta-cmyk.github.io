"""Gerador determinístico das 3 capas 1280x769 (8-bit RGB PNG) dos projetos de ML."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from src.portfolio_catalog import ROOT

DEST_DIR = ROOT / "site" / "assets" / "img" / "projects"
W, H = 1280, 769

BG_TOP = (11, 18, 36)
BG_BOT = (18, 28, 56)
CARD = (20, 30, 58)
CARD_ALT = (26, 39, 72)
BORDER = (58, 78, 128)
WHITE = (248, 250, 252)
MUTED = (176, 192, 224)
GRID = (34, 48, 84)


def _lerp(c1: tuple[int, int, int], c2: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    return (
        int(c1[0] + (c2[0] - c1[0]) * t),
        int(c1[1] + (c2[1] - c1[1]) * t),
        int(c1[2] + (c2[2] - c1[2]) * t),
    )


def _load_font(size: int, bold: bool = False) -> Any:
    from PIL import ImageFont

    candidates = (
        [
            "C:/Windows/Fonts/segoeuib.ttf",
            "C:/Windows/Fonts/consolab.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        ]
        if bold
        else [
            "C:/Windows/Fonts/segoeui.ttf",
            "C:/Windows/Fonts/consola.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        ]
    )
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


def _draw_background(img: Any, draw: Any) -> None:
    for y in range(H):
        draw.line([(0, y), (W, y)], fill=_lerp(BG_TOP, BG_BOT, y / float(H - 1)))
    for x in range(0, W, 64):
        draw.line([(x, 0), (x, H)], fill=GRID, width=1)
    for y in range(0, H, 64):
        draw.line([(0, y), (W, y)], fill=GRID, width=1)


def _draw_header_and_kpis(
    draw: Any,
    badge: str,
    title_l1: str,
    title_l2: str,
    subtitle: str,
    accent: tuple[int, int, int],
    kpis: list[tuple[str, str, tuple[int, int, int]]],
    stack: list[str],
) -> None:
    f_badge = _load_font(13, bold=True)
    f_title = _load_font(54, bold=True)
    f_sub = _load_font(18, bold=False)
    f_klbl = _load_font(12, bold=True)
    f_kval = _load_font(28, bold=True)
    f_tag = _load_font(14, bold=True)

    bw = int(draw.textlength(badge, font=f_badge)) + 32
    draw.rounded_rectangle([60, 56, 60 + bw, 88], radius=16, fill=CARD, outline=accent, width=2)
    draw.text((76, 65), badge, font=f_badge, fill=accent)

    draw.text((60, 118), title_l1, font=f_title, fill=WHITE)
    draw.text((60, 180), title_l2, font=f_title, fill=accent)
    draw.text((60, 260), subtitle, font=f_sub, fill=MUTED, spacing=6)

    sx, sy, cw, ch, gx, gy = 60, 356, 250, 104, 18, 18
    for idx, (lbl, val, col) in enumerate(kpis):
        col_i = idx % 2
        row_i = idx // 2
        x0 = sx + col_i * (cw + gx)
        y0 = sy + row_i * (ch + gy)
        draw.rounded_rectangle([x0, y0, x0 + cw, y0 + ch], radius=12, fill=CARD, outline=BORDER,
                               width=2)
        draw.rectangle([x0 + 16, y0 + 16, x0 + 54, y0 + 21], fill=col)
        draw.text((x0 + 16, y0 + 30), lbl, font=f_klbl, fill=MUTED)
        draw.text((x0 + 16, y0 + 52), val, font=f_kval, fill=WHITE)

    tx = 60
    for tag in stack:
        tw = int(draw.textlength(tag, font=f_tag)) + 26
        draw.rounded_rectangle([tx, 616, tx + tw, 650], radius=8, fill=CARD_ALT, outline=BORDER,
                               width=1)
        draw.text((tx + 13, 625), tag, font=f_tag, fill=WHITE)
        tx += tw + 10

    f_foot = _load_font(13, bold=False)
    draw.text(
        (60, 688),
        "Wendell Barbosa Costa · Ciência de Dados & ML · github.com/wendellbarbosacosta-cmyk",
        font=f_foot,
        fill=MUTED,
    )


def _draw_panel_frame(draw: Any, heading: str, status: str, accent: tuple[int, int, int]) -> None:
    mx0, my0, mx1, my1 = 626, 62, 1218, 692
    draw.rounded_rectangle([mx0, my0, mx1, my1], radius=18, fill=CARD, outline=BORDER, width=2)
    for i, dot in enumerate(((255, 95, 87), (254, 188, 46), (40, 200, 64))):
        draw.ellipse([mx0 + 22 + i * 20, my0 + 20, mx0 + 34 + i * 20, my0 + 32], fill=dot)
    draw.text((mx0 + 92, my0 + 17), heading, font=_load_font(15, bold=True), fill=WHITE)
    sw = draw.textlength(status, font=_load_font(12, bold=True))
    draw.text((mx1 - 24 - sw, my0 + 19), status, font=_load_font(12, bold=True), fill=accent)
    draw.line([(mx0 + 20, my0 + 48), (mx1 - 20, my0 + 48)], fill=BORDER, width=1)


def _draw_hbars(
    draw: Any,
    x0: int,
    y0: int,
    bar_max_w: int,
    rows: list[tuple[str, float, str, tuple[int, int, int]]],
    label_w: int = 165,
    row_h: int = 44,
) -> None:
    f_lbl = _load_font(14, bold=True)
    f_val = _load_font(13, bold=True)
    for i, (label, pct, val_txt, col) in enumerate(rows):
        ry = y0 + i * row_h
        draw.text((x0, ry + 5), label, font=f_lbl, fill=WHITE)
        bx0 = x0 + label_w
        draw.rounded_rectangle([bx0, ry + 4, bx0 + bar_max_w, ry + 26], radius=6, fill=CARD_ALT)
        bw = max(14, int(bar_max_w * min(1.0, max(0.0, pct))))
        draw.rounded_rectangle([bx0, ry + 4, bx0 + bw, ry + 26], radius=6, fill=col)
        draw.text((bx0 + bar_max_w + 12, ry + 5), val_txt, font=f_val, fill=col)


def _make_healthcare(dest_dir: Path) -> Path:
    from PIL import Image, ImageDraw

    accent = (56, 189, 248)
    mint = (52, 211, 153)
    amber = (251, 191, 36)
    rose = (251, 113, 133)

    img = Image.new("RGB", (W, H), BG_TOP)
    draw = ImageDraw.Draw(img)
    _draw_background(img, draw)
    _draw_header_and_kpis(
        draw,
        "MACHINE LEARNING · SAÚDE",
        "Healthcare",
        "No-Show & ML",
        "Previsão de faltas em 1.200 consultas de\n6 especialidades · Scikit-Learn 5-fold CV",
        accent,
        [
            ("TEST ROC-AUC (RF)", "0,694", accent),
            ("RECALL NO-SHOW", "64,0%", mint),
            ("ECONOMIA ESTIMADA", "R$ 240k/ano", amber),
            ("CUSTO OCIOSIDADE", "R$ 131,4 mil", rose),
        ],
        ["Python", "Scikit-Learn", "Pandas", "ML", "Pytest"],
    )
    _draw_panel_frame(draw, "Comparativo de Modelos & Risco Clínico", "RANDOM FOREST", mint)

    draw.text((656, 130), "TEST ROC-AUC POR MODELO (80/20 ESTRATIFICADO)",
              font=_load_font(13, bold=True), fill=MUTED)
    _draw_hbars(
        draw,
        656,
        164,
        290,
        [
            ("Random Forest", 0.694 / 0.80, "0,694 (top)", mint),
            ("Reg. Logística", 0.678 / 0.80, "0,678", accent),
            ("Rede Neural MLP", 0.662 / 0.80, "0,662", amber),
        ],
        label_w=160,
        row_h=46,
    )

    draw.line([(656, 326), (1188, 326)], fill=BORDER, width=1)
    draw.text((656, 344), "TAXA DE NO-SHOW POR ESPECIALIDADE",
              font=_load_font(13, bold=True), fill=MUTED)
    _draw_hbars(
        draw,
        656,
        378,
        290,
        [
            ("Dermatologia", 0.4663 / 0.65, "46,6%", rose),
            ("Ginecologia", 0.4308 / 0.65, "43,1%", amber),
            ("Ortopedia", 0.4150 / 0.65, "41,5%", accent),
        ],
        label_w=160,
        row_h=46,
    )

    # Insight banner
    draw.rounded_rectangle([656, 540, 1188, 656], radius=12, fill=CARD_ALT, outline=mint, width=2)
    draw.text((678, 558), "IMPACTO DA CONFIRMAÇÃO DIGITAL (WHATSAPP)",
              font=_load_font(13, bold=True), fill=mint)
    draw.text((678, 588), "Sem confirmação: 59,8% falta   →   Confirmadas: 32,2% falta",
              font=_load_font(16, bold=True), fill=WHITE)
    draw.text((678, 618), "Overbooking estratégico 10%–15% + régua ativa D-3 / D-1",
              font=_load_font(13, bold=False), fill=MUTED)

    out = dest_dir / "healthcare-patient-no-show.png"
    img.save(out, format="PNG", optimize=True)
    return out


def _make_credit(dest_dir: Path) -> Path:
    from PIL import Image, ImageDraw

    accent = (250, 204, 21)
    mint = (52, 211, 153)
    sky = (56, 189, 248)
    coral = (251, 146, 60)

    img = Image.new("RGB", (W, H), BG_TOP)
    draw = ImageDraw.Draw(img)
    _draw_background(img, draw)
    _draw_header_and_kpis(
        draw,
        "MACHINE LEARNING · FINTECH",
        "Credit Risk",
        "Scoring & Basileia",
        "Probabilidade de Inadimplência (PD), Expected Loss\n"
        "e matriz prudencial BACEN (1.200 propostas)",
        accent,
        [
            ("ROC-AUC (GBC)", "0,887", mint),
            ("ÍNDICE DE GINI", "0,774", accent),
            ("KS STATISTIC", "0,584", sky),
            ("ACURÁCIA GLOBAL", "88,6%", coral),
        ],
        ["Python", "Scikit-Learn", "GBC", "ML", "Pandas"],
    )
    _draw_panel_frame(draw, "Gradient Boosting vs. Logística WOE", "BASILEIA & PD", accent)

    draw.text((656, 130), "PERFORMANCE ESTATÍSTICA DO MODELO CAMPEÃO",
              font=_load_font(13, bold=True), fill=MUTED)
    _draw_hbars(
        draw,
        656,
        164,
        290,
        [
            ("ROC-AUC", 0.887, "0,887 (+6,7%)", mint),
            ("Índice Gini", 0.774, "0,774 (+16,9%)", accent),
            ("KS Statistic", 0.584, "0,584 (+18,7%)", sky),
            ("Acurácia", 0.886, "88,6% (+7,9%)", coral),
        ],
        label_w=132,
        row_h=46,
    )

    draw.line([(656, 368), (1188, 368)], fill=BORDER, width=1)
    draw.text((656, 386), "RATINGS PRUDENCIAIS (SPREAD A.M.)",
              font=_load_font(13, bold=True), fill=MUTED)
    ratings = [
        ("AAA", "1,39%", mint),
        ("AA", "1,89%", mint),
        ("A", "2,39%", sky),
        ("B", "2,99%", accent),
        ("C", "3,69%", coral),
        ("D", "4,89%", (251, 113, 133)),
    ]
    rx = 656
    rw = 81
    for code, rate, col in ratings:
        draw.rounded_rectangle([rx, 424, rx + rw, 506], radius=10, fill=CARD_ALT, outline=col,
                               width=2)
        cw = draw.textlength(code, font=_load_font(18, bold=True))
        rw_t = draw.textlength(rate, font=_load_font(13, bold=True))
        draw.text((rx + (rw - cw) / 2, 440), code, font=_load_font(18, bold=True), fill=col)
        draw.text((rx + (rw - rw_t) / 2, 472), rate, font=_load_font(13, bold=True), fill=WHITE)
        rx += rw + 10

    draw.rounded_rectangle([656, 540, 1188, 656], radius=12, fill=CARD_ALT, outline=accent, width=2)
    draw.text((678, 558), "FÓRMULA DE PERDA ESPERADA (PDD / BASILEIA)",
              font=_load_font(13, bold=True), fill=accent)
    draw.text((678, 588), "EL = PD × EAD × LGD   ·   Regra DTI + Bureau",
              font=_load_font(17, bold=True), fill=WHITE)
    draw.text((678, 618), "Risk-Based Pricing automático em 6 faixas de risco (AAA a D)",
              font=_load_font(13, bold=False), fill=MUTED)

    out = dest_dir / "credit-risk-scoring.png"
    img.save(out, format="PNG", optimize=True)
    return out


def _make_churn(dest_dir: Path) -> Path:
    from PIL import Image, ImageDraw

    accent = (244, 114, 182)
    mint = (52, 211, 153)
    sky = (56, 189, 248)
    amber = (251, 191, 36)

    img = Image.new("RGB", (W, H), BG_TOP)
    draw = ImageDraw.Draw(img)
    _draw_background(img, draw)
    _draw_header_and_kpis(
        draw,
        "MACHINE LEARNING · E-COMMERCE",
        "E-Commerce",
        "Churn & RFM",
        "Segmentação RFM & previsão de evasão de\n1.200 clientes · Random Forest (150 árvores)",
        accent,
        [
            ("ROC-AUC (RF)", "0,924", mint),
            ("F1-SCORE", "86,6%", accent),
            ("ACURÁCIA GLOBAL", "89,4%", sky),
            ("RECALL CHURN", "88,1%", amber),
        ],
        ["Python", "Scikit-Learn", "RF", "RFM", "Pandas"],
    )
    _draw_panel_frame(draw, "Importância de Features & Segmentação RFM", "ROC-AUC 0,924", accent)

    draw.text((656, 130), "TOP 3 VARIÁVEIS MAIS IMPORTANTES (RF)",
              font=_load_font(13, bold=True), fill=MUTED)
    _draw_hbars(
        draw,
        656,
        164,
        290,
        [
            ("Recência (dias)", 0.35 / 0.40, "35%", accent),
            ("Chamados Suporte", 0.25 / 0.40, "25%", sky),
            ("Freq. Pedidos", 0.17 / 0.40, "17%", mint),
        ],
        label_w=165,
        row_h=48,
    )

    draw.line([(656, 332), (1188, 332)], fill=BORDER, width=1)
    draw.text((656, 350), "RISCO DE CHURN POR CHAMADOS DE SUPORTE",
              font=_load_font(13, bold=True), fill=MUTED)
    _draw_hbars(
        draw,
        656,
        384,
        290,
        [
            ("3+ chamados", 0.742, "74,2%", accent),
            ("0 chamados", 0.121, "12,1%", mint),
        ],
        label_w=165,
        row_h=48,
    )

    draw.rounded_rectangle([656, 540, 1188, 656], radius=12, fill=CARD_ALT, outline=accent, width=2)
    draw.text((678, 558), "SEGMENTO CAMPEÕES (MATRIZ RFM)",
              font=_load_font(13, bold=True), fill=accent)
    draw.text((678, 588), "15,8% da base gera 38% do faturamento líquido",
              font=_load_font(16, bold=True), fill=WHITE)
    draw.text((678, 618), "Janela crítica de inatividade: 60–90 dias · Ação preventiva no dia 45",
              font=_load_font(13, bold=False), fill=MUTED)

    out = dest_dir / "ecommerce-analytics-churn.png"
    img.save(out, format="PNG", optimize=True)
    return out


def gerar_capas_ml(dest_dir: Path = DEST_DIR) -> list[Path]:
    dest_dir.mkdir(parents=True, exist_ok=True)
    return [
        _make_healthcare(dest_dir),
        _make_credit(dest_dir),
        _make_churn(dest_dir),
    ]


def main() -> None:
    paths = gerar_capas_ml()
    for path in paths:
        print(f"Capa ML gerada: {path.name} ({path.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
