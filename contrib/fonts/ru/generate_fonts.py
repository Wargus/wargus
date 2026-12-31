#!/usr/bin/env python3
"""Generate the bundled CP866 bitmap fonts from PT Serif Bold.

The generated PNGs are committed to the repository. This script is an
offline regeneration helper only; it is not needed when building, extracting
or running the game.

Usage:
    python generate_fonts.py <PT_Serif-Bold.ttf> <output_dir>

All glyphs (ASCII and Cyrillic) are rendered from PT Serif Bold, which is
distributed under the SIL Open Font License 1.1 (see OFL.txt). No glyphs or
palette data from the original Warcraft II fonts are used.
"""
from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageFont

# ASCII plus the Cyrillic letters used by the CP866 layout.
NEEDED_CODES = (
    list(range(0x20, 0x7F))
    + list(range(0x80, 0xB0))
    + list(range(0xE0, 0xF0))
    + [0xF0, 0xF1, 0xF8, 0xFC]
)

CONFIG = {
    "game": dict(gw=13, gh=14, size=11, baseline=12, shadow=True, maxw=12,
                 levels=((225, 1), (150, 2), (90, 3), (35, 4)), fill_threshold=35),
    "large": dict(gw=17, gh=17, size=13, baseline=13, shadow=True, maxw=16,
                  levels=((225, 1), (150, 2), (90, 3), (35, 4)), fill_threshold=35),
    "small": dict(gw=7, gh=6, size=5, baseline=5, shadow=False, maxw=7,
                  levels=((130, 2), (70, 3), (25, 4)), fill_threshold=35),
    "small-title": dict(gw=32, gh=35, size=26, baseline=28, shadow=True, maxw=30,
                        levels=((220, 1), (160, 2), (100, 3), (45, 4)), fill_threshold=45),
    "large-title": dict(gw=52, gh=50, size=40, baseline=40, shadow=True, maxw=50,
                        levels=((220, 1), (160, 2), (100, 3), (45, 4)), fill_threshold=45),
}

# Font pixels use palette indices 0-5; index 255 is transparent. The game
# replaces colors 0-5 with the active font color, so these are only for preview.
PALETTE = [
    (0, 0, 0),
    (255, 255, 255),
    (220, 220, 220),
    (180, 180, 180),
    (130, 130, 130),
    (60, 60, 60),
]
TRANSPARENT = 255


def build(ttf: str, out_dir: Path, name: str, cfg: dict) -> None:
    gw, gh = cfg["gw"], cfg["gh"]
    cols = rows = 15
    width = gw * cols
    out = Image.new("P", (width, rows * gh), TRANSPARENT)
    palette = [0] * (256 * 3)
    for index, color in enumerate(PALETTE):
        palette[index * 3:index * 3 + 3] = color
    out.putpalette(palette)
    dst = out.load()

    font = ImageFont.truetype(ttf, cfg["size"])

    def alpha_to_index(alpha: int) -> int:
        for threshold, index in cfg["levels"]:
            if alpha >= threshold:
                return index
        return 0

    for code in NEEDED_CODES:
        char = bytes([code]).decode("cp866")
        pad = 48
        img = Image.new("L", (gw + 2 * pad, gh + 2 * pad), 0)
        ImageDraw.Draw(img).text((pad, pad + cfg["baseline"]), char, font=font, fill=255, anchor="ls")
        bbox = img.getbbox()
        if bbox is None:
            continue
        left, top, right, bottom = bbox
        crop = img.crop(bbox)
        cw, ch = crop.size
        if cw > cfg["maxw"]:
            crop = crop.resize((cfg["maxw"], ch), Image.LANCZOS)
            cw, ch = crop.size
        cell_top = top - pad
        if cell_top + ch > gh:
            cell_top = gh - ch
        mask = [[0] * gw for _ in range(gh)]
        for yy in range(ch):
            ty = cell_top + yy
            if 0 <= ty < gh:
                for xx in range(cw):
                    if xx < gw:
                        mask[ty][xx] = crop.getpixel((xx, yy))

        cell = [[0] * gw for _ in range(gh)]
        filled = [[False] * gw for _ in range(gh)]
        for yy in range(gh):
            for xx in range(gw):
                alpha = mask[yy][xx]
                if alpha >= cfg["fill_threshold"]:
                    filled[yy][xx] = True
                cell[yy][xx] = alpha_to_index(alpha)
        if cfg["shadow"]:
            # shadow to the top-left, matching the other bundled fonts
            for yy in range(gh):
                for xx in range(gw):
                    if not filled[yy][xx]:
                        if (xx > 0 and yy > 0 and filled[yy - 1][xx - 1]) or (xx > 0 and filled[yy][xx - 1]):
                            cell[yy][xx] = 5

        frame = code - 32
        row, col = divmod(frame, cols)
        for yy in range(gh):
            for xx in range(gw):
                value = cell[yy][xx]
                dst[col * gw + xx, row * gh + yy] = TRANSPARENT if value == 0 else value

    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{name}.png"
    out.save(path, transparency=TRANSPARENT, optimize=True)
    print(f"built {path} ({out.size[0]}x{out.size[1]})")


def main() -> None:
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    ttf, out_dir = sys.argv[1], Path(sys.argv[2])
    for name, cfg in CONFIG.items():
        build(ttf, out_dir, name, cfg)


if __name__ == "__main__":
    main()
