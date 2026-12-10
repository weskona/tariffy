"""Shrinks PNG screenshots above 450 KB by reducing them to an adaptive 256-colour palette (the wiki allows 500 KB per image).
Usage: python3 tests/frontend/shrink-png.py <dir>"""
import sys
from pathlib import Path

from PIL import Image

LIMIT = 450 * 1024
for path in sorted(Path(sys.argv[1]).glob("*.png")):
    if path.stat().st_size <= LIMIT:
        continue
    before = path.stat().st_size
    Image.open(path).convert("RGB").quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(path, optimize=True)
    print(f"{path.name}: {before // 1024} KB -> {path.stat().st_size // 1024} KB")
