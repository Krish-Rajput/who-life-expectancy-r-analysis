#!/usr/bin/env python3
"""Resize and recompress week plots so the Word reports stay under 2048 KB.

Reads  <week>/plots/*.{png,jpg}
Writes <week>/plots_compact/<same-stem>.jpg  (or .png for line-art)

Usage (from the repo root):
    python3 tools/compact_plots.py                 # every week folder
    python3 tools/compact_plots.py week2_viz       # one week
"""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image

REPO = Path(__file__).resolve().parents[1]
WEEKS = ("week1_r_analysis", "week2_viz", "week3_model", "week4_capstone")
MAX_WIDTH = 1000
JPEG_QUALITY = 70
# Keep screenshots / flowcharts as PNG so text stays sharp.
KEEP_PNG = (
    "ss_",
    "pipeline",
    "decision",
    "flowchart",
    "00_arc",
)


def should_keep_png(stem: str) -> bool:
    low = stem.lower()
    return any(token in low for token in KEEP_PNG)


def compact_one(src: Path, dest_dir: Path) -> Path:
    dest_dir.mkdir(parents=True, exist_ok=True)
    with Image.open(src) as im:
        im = im.convert("RGB")
        w, h = im.size
        if w > MAX_WIDTH:
            h = int(h * MAX_WIDTH / w)
            w = MAX_WIDTH
            im = im.resize((w, h), Image.Resampling.LANCZOS)
        if should_keep_png(src.stem):
            out = dest_dir / f"{src.stem}.png"
            im.save(out, "PNG", optimize=True)
        else:
            out = dest_dir / f"{src.stem}.jpg"
            im.save(out, "JPEG", quality=JPEG_QUALITY, optimize=True)
    return out


def compact_week(week: Path) -> int:
    src_dir = week / "plots"
    dest_dir = week / "plots_compact"
    if not src_dir.is_dir():
        print(f"skip {week.name}: no plots/")
        return 0
    n = 0
    for src in sorted(src_dir.iterdir()):
        if src.suffix.lower() not in {".png", ".jpg", ".jpeg"}:
            continue
        out = compact_one(src, dest_dir)
        print(f"  {src.name:40s} -> {out.name:40s}  {out.stat().st_size // 1024:4d} KB")
        n += 1
    return n


def main() -> int:
    if len(sys.argv) > 1:
        weeks = [REPO / name for name in sys.argv[1:]]
    else:
        weeks = [REPO / name for name in WEEKS]
    total = 0
    for week in weeks:
        print(f"\n== {week.name} ==")
        total += compact_week(week)
    print(f"\ncompacted {total} images")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
