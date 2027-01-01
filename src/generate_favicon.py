"""Gerador do favicon retrô pixel art (personagem jogável do cenário) em SVG e PNG."""

from __future__ import annotations

from pathlib import Path

from src.portfolio_catalog import ROOT

IMG_DIR = ROOT / "site" / "assets" / "img"
SVG_PATH = IMG_DIR / "favicon.svg"
PNG_32_PATH = IMG_DIR / "favicon-32.png"
APPLE_TOUCH_PATH = IMG_DIR / "apple-touch-icon.png"

PALETA: dict[str, str] = {
    ".": "#5046FF",
    "Y": "#FFD000",
    "M": "#3BE8B0",
    "G": "#16A366",
    "S": "#FFC299",
    "N": "#1E164B",
    "P": "#FF93B3",
    "C": "#FF6B4A",
    "V": "#5B3CE0",
}

GRADE: tuple[str, ...] = (
    "................",
    "..Y..........Y..",
    ".....MMMMMM.....",
    "....GGGGGGGG....",
    "....GGGGGGGG....",
    "....GSSSSSSG....",
    "....SSNSSNSS....",
    "....SSNSSNSS....",
    "....SSSSSSSS....",
    "....SSSPPSSS....",
    ".....SSSSSS.....",
    "...CCCVVVVCCC...",
    "...CCCVNNVCCC...",
    "...CCCVVVVCCC...",
    "MMMMMMMMMMMMMMMM",
    "PPPPPPPPPPPPPPPP",
)

assert len(GRADE) == 16 and all(len(row) == 16 for row in GRADE)
assert all(ch in PALETA for row in GRADE for ch in row)


def _hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    h = hex_color.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def gerar_svg() -> str:
    linhas = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16" '
        'shape-rendering="crispEdges" role="img" aria-label="WENDELL.OPS">',
        f'  <rect width="16" height="16" fill="{PALETA["."]}"/>',
    ]
    for y, row in enumerate(GRADE):
        x = 0
        while x < 16:
            ch = row[x]
            if ch == ".":
                x += 1
                continue
            start = x
            while x < 16 and row[x] == ch:
                x += 1
            width = x - start
            linhas.append(
                f'  <rect x="{start}" y="{y}" width="{width}" height="1" fill="{PALETA[ch]}"/>'
            )
    linhas.append("</svg>")
    return "\n".join(linhas) + "\n"


def gerar_pngs(
    png_32_path: Path = PNG_32_PATH,
    apple_touch_path: Path = APPLE_TOUCH_PATH,
) -> tuple[Path, Path]:
    from PIL import Image

    img = Image.new("RGB", (16, 16), _hex_to_rgb(PALETA["."]))
    pixels = img.load()
    for y, row in enumerate(GRADE):
        for x, ch in enumerate(row):
            pixels[x, y] = _hex_to_rgb(PALETA[ch])

    png_32_path.parent.mkdir(parents=True, exist_ok=True)
    img.resize((32, 32), Image.NEAREST).save(png_32_path, format="PNG", optimize=True)
    img.resize((180, 180), Image.NEAREST).save(apple_touch_path, format="PNG", optimize=True)
    return png_32_path, apple_touch_path


def main() -> None:
    IMG_DIR.mkdir(parents=True, exist_ok=True)
    SVG_PATH.write_text(gerar_svg(), encoding="utf-8")
    p32, p180 = gerar_pngs()
    print(
        f"Favicons gerados: {SVG_PATH.name} ({SVG_PATH.stat().st_size} B), "
        f"{p32.name} ({p32.stat().st_size} B), {p180.name} ({p180.stat().st_size} B)"
    )


if __name__ == "__main__":
    main()
