"""Command line: re-break an SRT file so every caption fits the safe area."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .layout import SafeArea
from .srt import format_srt, parse_srt, reflow


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="caption-safe", description=__doc__)
    p.add_argument("input", type=Path, help="SRT file (UTF-8)")
    p.add_argument("-o", "--output", type=Path, required=True, help="where to write the new SRT file")
    p.add_argument("--font", required=True, help="the TTF or OTF file the captions are drawn with")
    p.add_argument("--size", type=int, default=74, help="font size in pixels (default: 74)")
    p.add_argument("--outline", type=float, default=0, help="outline width in pixels")
    p.add_argument("--shadow", type=float, default=0, help="shadow size in pixels")
    p.add_argument("--video", default="1080x1920", metavar="WxH", help="video size (default: 1080x1920)")
    p.add_argument("--max-lines", type=int, default=2, help="lines per caption (default: 2)")
    a = p.parse_args(argv)
    try:
        from PIL import ImageFont
    except ImportError:
        p.error("Pillow is needed to measure text: pip install Pillow")
    try:
        if a.output.resolve() == a.input.resolve():
            raise ValueError("output must be a different file from input")
        width, height = map(int, a.video.lower().split("x"))
        font = ImageFont.truetype(a.font, a.size)
        limit = SafeArea(width, height).text_width(a.outline, a.shadow)
        old = parse_srt(a.input.read_text(encoding="utf-8-sig"))
        new = reflow(old, font.getlength, limit, a.max_lines)
        a.output.write_text(format_srt(new), encoding="utf-8", newline="\n")
    except (OSError, ValueError) as error:
        print(f"caption-safe: {error}", file=sys.stderr)
        return 1
    print(f"{len(old)} subtitles -> {len(new)} captions, each at most {limit:.0f} px wide")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
