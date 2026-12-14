"""Draw the README greeting as a terminal line that types itself out.

Writes assets/greeting-light.svg and assets/greeting-dark.svg; the README
shows whichever matches the visitor's GitHub theme. Run it again only if you
change the greeting. Standard library only.

    python3 scripts/greeting.py
"""

from html import escape
from pathlib import Path

GREETING = "Hello, world · 你好，世界"
PROMPT = ">"  # plain ASCII: every monospace font has it, so it never changes shape
ASSETS = Path(__file__).resolve().parent.parent / "assets"

FONT = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"
FONT_SIZE = 26
WIDTH, HEIGHT = 480, 44

START = 0.15    # seconds before typing begins; the prompt shows at once
KEYSTROKE = 0.09  # seconds per character
PAUSE = 0.3     # extra pause after punctuation, like a person typing
PAUSE_AFTER = set(",，·")

THEMES = {
    "light": {"text": "#1f2328", "prompt": "#1a7f37"},  # prompt colour is also the cursor's
    "dark": {"text": "#e6edf3", "prompt": "#3fb950"},
}


def typing_times(text: str) -> list[float]:
    """When each character appears, in seconds from load."""
    times, clock = [], START
    for char in text:
        clock += KEYSTROKE
        times.append(round(clock, 2))
        if char in PAUSE_AFTER:
            clock += PAUSE
    return times


def render(colors: dict[str, str]) -> str:
    times = typing_times(GREETING)
    # One line of text per keystroke, each visible only until the next one, so
    # the browser lays out every step itself and the cursor always sits at the
    # end of the text. The last step stays, with a blinking cursor.
    steps = []
    for count, (begin, end) in enumerate(zip(times, times[1:] + [None]), start=1):
        hide = f'<set attributeName="visibility" to="hidden" begin="{end}s" fill="freeze"/>' if end else ""
        cursor = _cursor(colors, blink_from=begin if end is None else None)
        steps.append(
            f'  <text {_TEXT} fill="{colors["text"]}" visibility="hidden">'
            f'<set attributeName="visibility" to="visible" begin="{begin}s" fill="freeze"/>{hide}'
            f'<tspan fill="{colors["prompt"]}">{PROMPT} </tspan>{escape(GREETING[:count])}{cursor}</text>'
        )
    before = f'  <text {_TEXT}><tspan fill="{colors["prompt"]}">{PROMPT} </tspan>{_cursor(colors)}' \
             f'<set attributeName="visibility" to="hidden" begin="{times[0]}s" fill="freeze"/></text>'
    return "\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}">',
        f"  <title>{escape(GREETING)}</title>",
        before,
        *steps,
        "</svg>",
    ]) + "\n"


_TEXT = f'x="2" y="31" font-family="{FONT}" font-size="{FONT_SIZE}" font-weight="600"'


def _cursor(colors: dict[str, str], blink_from: float | None = None) -> str:
    blink = (
        f'<animate attributeName="fill-opacity" values="1;0" calcMode="discrete" dur="1.1s"'
        f' begin="{blink_from}s" repeatCount="indefinite"/>'
        if blink_from is not None else ""
    )
    return f'<tspan dx="4" fill="{colors["prompt"]}">▌{blink}</tspan>'


def main() -> None:
    for theme, colors in THEMES.items():
        (ASSETS / f"greeting-{theme}.svg").write_text(render(colors), encoding="utf-8")


if __name__ == "__main__":
    main()
