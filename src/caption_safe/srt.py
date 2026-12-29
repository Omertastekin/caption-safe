"""Read, reflow and write SRT subtitles."""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Iterable

from .layout import Measure, distribute_time, split_captions

_TIME = re.compile(r"^\s*(\d+):(\d\d):(\d\d)[,.](\d{3})\s*-->\s*(\d+):(\d\d):(\d\d)[,.](\d{3})")
_TAG = re.compile(r"</?[a-zA-Z][^>]*>|\{\\[^}]*\}")


@dataclass(frozen=True)
class Cue:
    """One subtitle. Times are in milliseconds."""

    start: int
    end: int
    text: str


def parse_srt(source: str) -> list[Cue]:
    cues = []
    source = source.lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n").strip()
    for block in re.split(r"\n\s*\n", source) if source else []:
        lines = block.split("\n")
        at = next((i for i, line in enumerate(lines[:2]) if _TIME.match(line)), None)
        if at is None:
            raise ValueError(f"no valid time line in SRT block: {lines[0]!r}")
        h1, m1, s1, f1, h2, m2, s2, f2 = map(int, _TIME.match(lines[at]).groups())
        start = ((h1 * 60 + m1) * 60 + s1) * 1000 + f1
        end = ((h2 * 60 + m2) * 60 + s2) * 1000 + f2
        if end < start:
            raise ValueError(f"subtitle ends before it starts: {lines[at]!r}")
        cues.append(Cue(start, end, "\n".join(lines[at + 1:])))
    return cues


def format_srt(cues: Iterable[Cue]) -> str:
    return "\n".join(f"{n}\n{_stamp(c.start)} --> {_stamp(c.end)}\n{c.text}\n" for n, c in enumerate(cues, 1))


def reflow(cues: Iterable[Cue], measure: Measure, max_width: float, max_lines: int = 2) -> list[Cue]:
    """Re-break every cue to fit. Cues that need several captions share their original time.

    Inline formatting tags are removed, because they would make the measured width wrong.
    """
    result = []
    for cue in cues:
        captions = split_captions(_TAG.sub("", cue.text), measure, max_width, max_lines)
        spans = distribute_time([sum(map(len, lines)) for lines in captions], cue.start, cue.end)
        result += [Cue(round(a), round(b), "\n".join(lines)) for lines, (a, b) in zip(captions, spans)]
    return result


def _stamp(ms: int) -> str:
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"
