# Cyrillic bitmap fonts (CP866)

These fonts are used for the Russian translation when the game data was
extracted from a Warcraft II release that only ships CP437 fonts without
Cyrillic glyphs (see `scripts/fonts.lua`).

All five fonts are generated entirely from **PT Serif Bold** by ParaType
(https://fonts.google.com/specimen/PT+Serif), licensed under the SIL Open Font
License 1.1 (see `OFL.txt`). They contain no glyphs, pixels or palette data
from the original Warcraft II fonts.

Layout: 15 glyphs per row, 15 rows in total so that all CP866 code points
(0x20-0xFF) fit in the grid. Only the glyphs needed by the game are rendered:
ASCII (0x20-0x7E) and Cyrillic letters at their CP866 positions
0x80-0xAF (А-п), 0xE0-0xEF (р-я), 0xF0 (Ё), 0xF1 (ё), 0xF8 (°), 0xFC (№).

| File        | Glyph size | Font size | Notes                         |
|-------------|------------|-----------|-------------------------------|
| `game.png`  | 13x14      | 11 px     | main game font                |
| `large.png` | 17x17      | 13 px     | menu font                     |
| `small.png` | 7x6        | 5 px      | small font                    |
| `small-title.png` | 32x35 | 26 px    | campaign act titles           |
| `large-title.png` | 52x50 | 40 px    | campaign chapter titles       |

The generated PNGs are committed to the repository. `generate_fonts.py` is an
offline regeneration helper only: it is not needed during the build, data
extraction or at runtime, so the game does not require Python or Pillow.
To regenerate the PNGs manually:

    python generate_fonts.py /path/to/PT_Serif-Bold.ttf .
