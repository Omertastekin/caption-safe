"""Caption layout. Standard library only: you supply the function that measures text."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Sequence

SENTENCE_END = (".", "?", "!", "…")
Measure = Callable[[str], float]


@dataclass(frozen=True)
class SafeArea:
    """The part of the frame captions may use. Margins are fractions of the frame size.

    The defaults come from 1080x1920 Instagram Reels work: 100 px at each side,
    250 px at the top and 390 px at the bottom. They are not official platform values.
    """

    width: int = 1080
    height: int = 1920
    side: float = 100 / 1080
    top: float = 250 / 1920
    bottom: float = 390 / 1920

    def __post_init__(self) -> None:
        if self.width <= 0 or self.height <= 0:
            raise ValueError("width and height must be positive")
        if min(self.side, self.top, self.bottom) < 0 or 2 * self.side >= 1 or self.top + self.bottom >= 1:
            raise ValueError("margins leave no usable area")

    @property
    def box(self) -> tuple[float, float, float, float]:
        """Safe rectangle as (left, top, right, bottom) in pixels."""
        return (self.width * self.side, self.height * self.top,
                self.width * (1 - self.side), self.height * (1 - self.bottom))

    def text_width(self, outline: float = 0, shadow: float = 0) -> float:
        """Widest text that still fits once outline and shadow are drawn on both sides."""
        left, _, right, _ = self.box
        width = right - left - 2 * (outline + shadow)
        if width <= 0:
            raise ValueError("outline and shadow leave no room for text")
        return width

    def check(self, box: Sequence[float], tolerance: float = 0.5) -> list[str]:
        """Describe every side where a drawn caption box leaves the safe area. Empty means it fits."""
        left, top, right, bottom = self.box
        x0, y0, x1, y1 = box
        problems = []
        if x0 < left - tolerance:
            problems.append(f"left: {x0:.0f} < {left:.0f}")
        if y0 < top - tolerance:
            problems.append(f"top: {y0:.0f} < {top:.0f}")
        if x1 > right + tolerance:
            problems.append(f"right: {x1:.0f} > {right:.0f}")
        if y1 > bottom + tolerance:
            problems.append(f"bottom: {y1:.0f} > {bottom:.0f}")
        return problems


def split_captions(text: str, measure: Measure, max_width: float, max_lines: int = 2) -> list[list[str]]:
    """Split text into captions, each a list of at most ``max_lines`` balanced lines.

    ``measure`` returns the pixel width of a string. Words are never broken and text is
    never shrunk. A caption also ends at the end of a sentence, unless that would leave a
    single word on its own. Raises ValueError if one word is wider than ``max_width``.
    """
    if max_lines < 1:
        raise ValueError("max_lines must be at least 1")
    captions: list[list[str]] = []
    words: list[str] = []
    for word in text.split():
        if measure(word) > max_width:
            raise ValueError(f"word is too wide ({measure(word):.0f} > {max_width:.0f} px): {word!r}")
        if words and len(_wrap(words + [word], measure, max_width)) > max_lines:
            captions.append(_balance(words, measure, max_width))
            words = []
        words.append(word)
        if len(words) > 1 and word.endswith(SENTENCE_END):
            captions.append(_balance(words, measure, max_width))
            words = []
    if words:
        captions.append(_balance(words, measure, max_width))
    return captions


def _wrap(words: list[str], measure: Measure, max_width: float) -> list[str]:
    lines = [words[0]]
    for word in words[1:]:
        candidate = f"{lines[-1]} {word}"
        if measure(candidate) <= max_width:
            lines[-1] = candidate
        else:
            lines.append(word)
    return lines


def _balance(words: list[str], measure: Measure, max_width: float) -> list[str]:
    """Keep the smallest possible number of lines, but make the widest one as narrow as possible."""
    best = _wrap(words, measure, max_width)
    count = len(best)
    while count > 1:
        widest = max(measure(line) for line in best)
        # Try to beat the current widest line without adding a line.
        candidate = _wrap(words, measure, widest - 0.01)
        if len(candidate) > count or max(measure(line) for line in candidate) >= widest:
            break
        best = candidate
    return best


def distribute_time(weights: Sequence[float], start: float, end: float, minimum: float = 4) -> list[tuple[float, float]]:
    """Share the time between start and end in proportion to weights (usually text lengths)."""
    if end < start:
        raise ValueError("end is before start")
    adjusted = [max(weight, minimum) for weight in weights]
    total, done, spans = sum(adjusted), 0.0, []
    for weight in adjusted:
        begin = start + (end - start) * done / total
        done += weight
        spans.append((begin, start + (end - start) * done / total))
    return spans
