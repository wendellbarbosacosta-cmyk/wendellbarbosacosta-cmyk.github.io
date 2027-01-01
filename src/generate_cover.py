"""Gerador de capa Open Graph retrô pixel art 1280x769 (8-bit RGB PNG)."""

from __future__ import annotations

import math
import shutil
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont

from src.portfolio_catalog import ROOT, construir_payload_portfolio

DEFAULT_COVER = ROOT / "outputs" / "capa_portfolio_pixel_1280x769.png"
OG_COVER = ROOT / "site" / "assets" / "img" / "og-portfolio-pixel.png"
DOWNLOADS_COVER = Path.home() / "Downloads" / "capa_portfolio_pixel_1280x769.png"

W, H = 1280, 769
SKY_TOP = (80, 70, 255)        # #5046FF
SKY_BOT = (95, 140, 255)       # #5F8CFF
NIGHT = (30, 22, 75)           # #1E164B
NIGHT_DEEP = (20, 14, 54)      # #140E36
PINK_SHADOW = (255, 126, 182)  # #FF7EB6
SUN_GOLD = (255, 208, 0)       # #FFD000
CORAL = (255, 107, 74)         # #FF6B4A
MINT = (59, 232, 176)          # #3BE8B0
MINT_DARK = (14, 107, 71)
MAGENTA = (255, 77, 141)       # #FF4D8D
WHITE = (255, 255, 255)
MUTED = (212, 220, 255)
BRICK_LIGHT = (255, 147, 179)
BRICK_DARK = (127, 43, 90)
BRICK_BG = (184, 76, 123)


def _load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidatos = (
        [
            "C:/Windows/Fonts/consolab.ttf",
            "C:/Windows/Fonts/segoeuib.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
        ]
        if bold
        else [
            "C:/Windows/Fonts/segoeui.ttf",
            "C:/Windows/Fonts/consola.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        ]
    )
    for caminho in candidatos:
        if Path(caminho).exists():
            return ImageFont.truetype(caminho, size=size)
    return ImageFont.load_default()


def _lerp_color(
    c1: tuple[int, int, int],
    c2: tuple[int, int, int],
    t: float,
) -> tuple[int, int, int]:
    return (
        int(c1[0] + (c2[0] - c1[0]) * t),
        int(c1[1] + (c2[1] - c1[1]) * t),
        int(c1[2] + (c2[2] - c1[2]) * t),
    )


def _draw_sky_gradient(img: Image.Image) -> None:
    draw = ImageDraw.Draw(img)
    for y in range(H):
        t = min(1.0, y / float(H - 1))
        draw.line([(0, y), (W, y)], fill=_lerp_color(SKY_TOP, SKY_BOT, t))


def _draw_mini_pixel_scene(draw: ImageDraw.ImageDraw, x0: int, y0: int, x1: int, y1: int) -> None:
    w = x1 - x0
    ground_y = y1 - 28
    # Fundo céu do palco
    draw.rectangle([x0, y0, x1, ground_y], fill=(78, 86, 255))
    # Estrelas
    for sx, sy in ((30, 18), (94, 28), (168, 16), (254, 22), (344, 18), (420, 30), (504, 16)):
        draw.rectangle([x0 + sx, y0 + sy, x0 + sx + 4, y0 + sy + 4], fill=WHITE)
    # Sol listrado
    sun_cx, sun_cy, r = x1 - 76, ground_y - 54, 42
    bands = [
        (-42, 12, (255, 224, 51)),
        (-30, 12, SUN_GOLD),
        (-18, 10, (255, 176, 32)),
        (-8, 10, CORAL),
        (4, 8, MAGENTA),
        (16, 8, MAGENTA),
        (28, 6, (217, 58, 122)),
    ]
    for dy, bh, col in bands:
        for yy in range(dy, dy + bh, 2):
            inside = r * r - yy * yy
            if inside <= 0:
                continue
            half = int(math.sqrt(inside))
            draw.rectangle(
                [sun_cx - half, sun_cy + yy, sun_cx + half, sun_cy + yy + 1],
                fill=col,
            )
    # Nuvens
    for cx, cy in ((x0 + 28, y0 + 26), (x0 + 270, y0 + 42)):
        draw.rectangle([cx + 12, cy, cx + 48, cy + 10], fill=(255, 158, 181))
        draw.rectangle([cx + 4, cy + 6, cx + 60, cy + 16], fill=(255, 184, 108))
        draw.rectangle([cx, cy + 12, cx + 68, cy + 20], fill=(124, 103, 200))
    # Montanhas
    for mcx, mbw, mh in ((x0 + 108, 160, 82), (x0 + 276, 170, 68), (x0 + 464, 150, 74)):
        for i in range(0, mh, 6):
            mw = max(12, int(mbw * (1 - i / mh)))
            draw.rectangle([mcx - mw // 2, ground_y - i - 6, mcx + mw // 2, ground_y - i],
                           fill=(77, 105, 153))
            draw.rectangle([mcx - mw // 2, ground_y - i - 6, mcx - mw // 2 + max(6, mw * 2 // 5),
                            ground_y - i], fill=(127, 160, 200))
    # Loja retrô roxa/menta
    sx = x0 + 168
    draw.rectangle([sx, ground_y - 82, sx + 86, ground_y], fill=(75, 38, 140))
    draw.rectangle([sx + 4, ground_y - 90, sx + 82, ground_y - 80], fill=MAGENTA)
    for i in range(6):
        ac = MINT if i % 2 == 0 else MAGENTA
        draw.rectangle([sx - 4 + i * 15, ground_y - 68, sx + 10 + i * 15, ground_y - 56], fill=ac)
    draw.rectangle([sx + 10, ground_y - 46, sx + 42, ground_y - 20], fill=NIGHT)
    draw.rectangle([sx + 14, ground_y - 42, sx + 38, ground_y - 24], fill=PINK_SHADOW)
    draw.rectangle([sx + 52, ground_y - 44, sx + 74, ground_y], fill=MINT)
    draw.rectangle([sx + 56, ground_y - 40, sx + 70, ground_y - 4], fill=NIGHT)
    # Prédio iluminado
    bx = x0 + 308
    draw.rectangle([bx, ground_y - 110, bx + 56, ground_y], fill=(43, 33, 114))
    draw.rectangle([bx + 26, ground_y - 122, bx + 30, ground_y - 110], fill=CORAL)
    for row in range(9):
        for col in range(4):
            lit = (row * 5 + col * 3) % 4
            wc = (
                MINT if lit == 0
                else SUN_GOLD if lit == 1
                else MAGENTA if lit == 2
                else (67, 56, 166)
            )
            draw.rectangle(
                [bx + 8 + col * 11, ground_y - 102 + row * 11,
                 bx + 14 + col * 11, ground_y - 96 + row * 11],
                fill=wc,
            )
    # Carro vermelho
    car_x = x0 + 394
    draw.rectangle([car_x + 12, ground_y - 32, car_x + 54, ground_y - 18], fill=(225, 29, 100))
    draw.rectangle([car_x + 18, ground_y - 28, car_x + 32, ground_y - 20], fill=(110, 162, 255))
    draw.rectangle([car_x + 36, ground_y - 28, car_x + 48, ground_y - 20], fill=(110, 162, 255))
    draw.rectangle([car_x, ground_y - 20, car_x + 68, ground_y - 8], fill=(255, 46, 116))
    draw.rectangle([car_x + 62, ground_y - 17, car_x + 68, ground_y - 12], fill=SUN_GOLD)
    draw.rectangle([car_x + 10, ground_y - 10, car_x + 22, ground_y], fill=NIGHT)
    draw.rectangle([car_x + 46, ground_y - 10, car_x + 58, ground_y], fill=NIGHT)
    # Personagem jogável
    px = x0 + 82
    draw.rectangle([px - 6, ground_y - 12, px - 1, ground_y], fill=NIGHT)
    draw.rectangle([px + 1, ground_y - 12, px + 6, ground_y], fill=NIGHT)
    draw.rectangle([px - 10, ground_y - 26, px + 10, ground_y - 12], fill=CORAL)
    draw.rectangle([px - 6, ground_y - 26, px + 6, ground_y - 12], fill=(91, 60, 224))
    draw.rectangle([px - 9, ground_y - 42, px + 9, ground_y - 26], fill=(255, 194, 153))
    draw.rectangle([px - 10, ground_y - 48, px + 10, ground_y - 40], fill=(22, 163, 102))
    draw.rectangle([px - 8, ground_y - 50, px + 6, ground_y - 46], fill=MINT)
    # Árvore
    tx = x0 + 18
    draw.rectangle([tx + 10, ground_y - 36, tx + 20, ground_y], fill=(59, 30, 78))
    draw.rectangle([tx - 4, ground_y - 62, tx + 34, ground_y - 34], fill=(14, 107, 71))
    draw.rectangle([tx + 2, ground_y - 68, tx + 28, ground_y - 40], fill=(22, 163, 102))
    # Gato no cano
    pipe_x = x0 + 272
    draw.rectangle([pipe_x, ground_y - 24, pipe_x + 24, ground_y], fill=CORAL)
    draw.rectangle([pipe_x - 3, ground_y - 30, pipe_x + 27, ground_y - 23], fill=(255, 138, 101))
    draw.rectangle([pipe_x + 6, ground_y - 42, pipe_x + 18, ground_y - 30], fill=WHITE)
    draw.rectangle([pipe_x + 6, ground_y - 46, pipe_x + 9, ground_y - 42], fill=WHITE)
    draw.rectangle([pipe_x + 15, ground_y - 46, pipe_x + 18, ground_y - 42], fill=WHITE)
    # Tijolinhos do palco
    draw.rectangle([x0, ground_y, x1, y1], fill=BRICK_BG)
    for gx in range(x0, x1, 24):
        draw.rectangle([gx, ground_y, min(x1, gx + 21), ground_y + 5], fill=MINT)
    for row in range(2):
        yy = ground_y + 8 + row * 10
        off = 0 if row % 2 == 0 else 12
        for gx in range(x0 - 12, x1, 24):
            bx0 = max(x0, gx + off)
            bx1 = min(x1, gx + off + 21)
            if bx1 > bx0:
                draw.rectangle([bx0, yy, bx1, yy + 8], fill=BRICK_LIGHT)
    draw.rectangle([x0, y0, x1, y1], outline=WHITE, width=2)
    _ = w


def _draw_cover_art(payload: dict[str, Any]) -> Image.Image:
    img = Image.new("RGB", (W, H), SKY_TOP)
    _draw_sky_gradient(img)
    draw = ImageDraw.Draw(img)

    # Estrelas discretas no fundo
    for sx, sy in ((46, 36), (190, 28), (370, 44), (528, 30), (42, 340), (546, 360)):
        draw.rectangle([sx, sy, sx + 4, sy + 4], fill=(224, 231, 255))

    f_badge = _load_font(14, bold=True)
    f_h1 = _load_font(66, bold=True)
    f_sub = _load_font(20, bold=False)
    f_kpi_lbl = _load_font(12, bold=True)
    f_kpi_val = _load_font(26, bold=True)
    f_tag = _load_font(15, bold=True)
    f_foot = _load_font(15, bold=True)

    # Selo superior esquerdo
    badge_txt = "PORTFÓLIO INTERATIVO · 2026"
    badge_w = int(draw.textlength(badge_txt, font=f_badge)) + 36
    draw.rounded_rectangle([60, 56, 60 + badge_w, 92], radius=18, fill=NIGHT, outline=SUN_GOLD,
                           width=2)
    draw.text((78, 66), badge_txt, font=f_badge, fill=SUN_GOLD)

    # Título branco com sombra rosa deslocada (Canva DAHfWrTvLiI)
    for tx, ty, text in ((60, 126, "WENDELL"), (60, 196, "BARBOSA")):
        draw.text((tx + 6, ty + 6), text, font=f_h1, fill=NIGHT_DEEP)
        draw.text((tx + 3, ty + 3), text, font=f_h1, fill=PINK_SHADOW)
        draw.text((tx, ty), text, font=f_h1, fill=WHITE)

    draw.text(
        (60, 286),
        "Ciência de Dados, SQL & Power BI,\n"
        "Automação WhatsApp + n8n com LGPD\n"
        "e Landing Pages interativas responsivas.",
        font=f_sub,
        fill=WHITE,
        spacing=8,
    )

    cont = payload["resumo_contadores"]
    cards = [
        ("PROJETOS REAIS", str(cont["total_projetos"]), MINT),
        ("DEMOS AO VIVO", str(cont["com_demo_ao_vivo"]), SUN_GOLD),
        ("PILARES", "BI · IA · Web", MAGENTA),
        ("PRIVACIDADE", "100% LGPD", CORAL),
    ]
    start_x, start_y, cw, ch, gx, gy = 60, 412, 244, 92, 18, 16
    for i, (lbl, val, accent) in enumerate(cards):
        col = i % 2
        row = i // 2
        x0 = start_x + col * (cw + gx)
        y0 = start_y + row * (ch + gy)
        draw.rounded_rectangle([x0 + 4, y0 + 4, x0 + cw + 4, y0 + ch + 4], radius=12,
                               fill=NIGHT_DEEP)
        draw.rounded_rectangle([x0, y0, x0 + cw, y0 + ch], radius=12, fill=NIGHT, outline=WHITE,
                               width=2)
        draw.rectangle([x0 + 14, y0 + 14, x0 + 52, y0 + 19], fill=accent)
        draw.text((x0 + 16, y0 + 26), lbl, font=f_kpi_lbl, fill=MUTED)
        draw.text((x0 + 16, y0 + 48), val, font=f_kpi_val, fill=WHITE)

    # Selos de stack
    tags = ["Python", "SQL", "Power BI", "n8n", "IA", "Web"]
    tx = 60
    for tag in tags:
        tw = int(draw.textlength(tag, font=f_tag)) + 28
        draw.rounded_rectangle([tx, 636, tx + tw, 670], radius=8, fill=NIGHT_DEEP, outline=WHITE,
                               width=2)
        draw.text((tx + 14, 645), tag, font=f_tag, fill=MINT)
        tx += tw + 10

    draw.text((60, 692), "wendellbarbosacosta-cmyk.github.io", font=f_foot, fill=SUN_GOLD)

    # Painel direito (moldura translúcida branca)
    mx0, my0, mx1, my1 = 614, 64, 1216, 682
    draw.rounded_rectangle([mx0 + 7, my0 + 7, mx1 + 7, my1 + 7], radius=20, fill=NIGHT_DEEP)
    draw.rounded_rectangle([mx0, my0, mx1, my1], radius=18, fill=NIGHT, outline=WHITE, width=2)

    draw.text((mx0 + 24, my0 + 20), "STAGE 01 · WORLD MAP & VITRINE",
              font=_load_font(15, bold=True), fill=SUN_GOLD)
    draw.text((mx1 - 150, my0 + 20), "ONLINE · 2026",
              font=_load_font(13, bold=True), fill=MINT)

    _draw_mini_pixel_scene(draw, mx0 + 24, my0 + 54, mx1 - 24, my0 + 244)

    # 3 pílulas de categoria
    por_cat = cont["por_categoria"]
    cat_pills = [
        (f"Dados & BI: {por_cat['dados_bi']}", MINT, NIGHT_DEEP),
        (f"Automação & IA: {por_cat['automacao_ia']}", MAGENTA, WHITE),
        (f"Sites & LPs: {por_cat['web_lp']}", SUN_GOLD, NIGHT_DEEP),
    ]
    px = mx0 + 24
    pw = 172
    f_pill = _load_font(13, bold=True)
    for label, bg_c, fg_c in cat_pills:
        draw.rounded_rectangle([px, my0 + 262, px + pw, my0 + 294], radius=8, fill=bg_c,
                               outline=WHITE, width=2)
        lw = draw.textlength(label, font=f_pill)
        draw.text((px + (pw - lw) / 2, my0 + 271), label, font=f_pill, fill=fg_c)
        px += pw + 19

    # 4 projetos em destaque (folga de 36px acima da barra inferior)
    draw.text((mx0 + 24, my0 + 314), "PROJETOS EM DESTAQUE",
              font=_load_font(14, bold=True), fill=WHITE)
    f_row_b = _load_font(13, bold=True)
    f_row = _load_font(12, bold=False)
    for idx, proj in enumerate(payload["projetos"][:4]):
        ry = my0 + 342 + idx * 42
        draw.rounded_rectangle([mx0 + 24, ry, mx1 - 24, ry + 34], radius=8,
                               fill=(42, 33, 108), outline=(120, 110, 210), width=1)
        draw.text((mx0 + 38, ry + 9), str(proj["titulo"]), font=f_row_b, fill=WHITE)
        draw.text((mx0 + 296, ry + 10), str(proj["categoria_label"]), font=f_row, fill=MUTED)
        st_txt = "DEMO AO VIVO" if proj.get("demo_url") else "ARQUITETURA"
        st_col = MINT if proj.get("demo_url") else SUN_GOLD
        sw = draw.textlength(st_txt, font=_load_font(11, bold=True))
        draw.text((mx1 - 38 - sw, ry + 10), st_txt, font=_load_font(11, bold=True), fill=st_col)

    # Barra inferior menta (y = my1-62..my1-24 = 620..658; folga = 620 - 582 = 38px)
    draw.rounded_rectangle([mx0 + 24, my1 - 62, mx1 - 24, my1 - 24], radius=10, fill=MINT)
    foot_bar_txt = "Atualização declarativa via data/projects.json · Zero PII · CI/CD"
    draw.text((mx0 + 40, my1 - 51), foot_bar_txt, font=_load_font(13, bold=True), fill=MINT_DARK)

    # Chão de tijolinhos rosa na base da capa
    draw.rectangle([0, H - 28, W, H], fill=BRICK_BG)
    draw.line([(0, H - 28), (W, H - 28)], fill=WHITE, width=2)
    for gx in range(0, W, 36):
        draw.rectangle([gx, H - 26, gx + 32, H - 15], fill=BRICK_LIGHT)
        draw.rectangle([gx + 32, H - 26, gx + 36, H - 15], fill=BRICK_DARK)
    for gx in range(-18, W, 36):
        draw.rectangle([gx, H - 12, gx + 32, H - 1], fill=BRICK_LIGHT)
        draw.rectangle([gx + 32, H - 12, gx + 36, H - 1], fill=BRICK_DARK)

    return img


def gerar_capa(
    output_path: Path = DEFAULT_COVER,
    og_path: Path = OG_COVER,
    copy_downloads: bool = True,
) -> Path:
    """Gera capa 1280x769 8-bit RGB e replica em site/assets/img/ e Downloads."""
    payload = construir_payload_portfolio()
    img = _draw_cover_art(payload)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(output_path, format="PNG", optimize=True)

    og_path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(output_path, og_path)

    if copy_downloads and DOWNLOADS_COVER.parent.exists():
        shutil.copy2(output_path, DOWNLOADS_COVER)

    return output_path


def main() -> None:
    destino = gerar_capa()
    print(f"Capa gerada: {destino} ({destino.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
