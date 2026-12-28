# /// script
# requires-python = ">=3.12"
# dependencies = ["fonttools[woff]==4.60.1"]
# ///
"""Draws the banners at the top of the READMEs of all four repositories, in light and dark.

    uv run .github/make_banners.py <folder>

Needs the installed packages of guardian-console in GUARDIAN_CONSOLE_SOURCE, because the banners use its font. Texts
become shapes, so a banner looks the same on every computer. The logo is the favicon.svg of guardian-console, and the
colours are those of its styles.css.
"""

import os
import re
import sys
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

WIDTH, HEIGHT = 1280, 340
SECONDS = 9
LIGHT = {
    "canvas": "#f5f6f7", "surface": "#ffffff", "line": "#dfe2e6", "medium": "#c9ced5", "strong": "#7f8791",
    "ink": "#16191d", "muted": "#59616b", "accent": "#2457d6", "accent-soft": "#e8eefc", "danger": "#b3261e",
    "danger-soft": "#fcebea", "success": "#1b6b3a", "success-soft": "#e4f4e9", "teal": "#0b7a66", "violet": "#6a45c9",
}  # fmt: skip
DARK = {
    "canvas": "#101317", "surface": "#181c21", "line": "#2d333b", "medium": "#434b56", "strong": "#6f7985",
    "ink": "#e8ebee", "muted": "#a0aab5", "accent": "#8babff", "accent-soft": "#1d2a48", "danger": "#ff9f97",
    "danger-soft": "#3a1d1c", "success": "#82d29d", "success-soft": "#173121", "teal": "#45c9ae", "violet": "#b09aff",
}  # fmt: skip


class Fonts:
    def __init__(self, console: Path):
        folder = console / "node_modules"
        sans = folder / "@fontsource-variable/ibm-plex-sans/files/ibm-plex-sans-latin-wght-normal.woff2"
        mono = folder / "@fontsource/ibm-plex-mono/files/ibm-plex-mono-latin-500-normal.woff2"
        self.fonts = {weight: instantiateVariableFont(TTFont(sans), {"wght": weight}) for weight in (400, 500, 600)} | {
            "mono": TTFont(mono)
        }

        # The tile of the logo is drawn in the header, which gives it a line around it.
        logo = (console / "public/favicon.svg").read_text()
        self.logo = re.sub(r"</?svg[^>]*>|<rect[^>]*/>", "", logo).strip()

    def width(self, text: str, size: float, weight=500) -> float:
        font = self.fonts[weight]
        names, metrics = font.getBestCmap(), font["hmtx"]
        return sum(metrics[names[ord(letter)]][0] for letter in text) * size / font["head"].unitsPerEm

    def path(self, text: str, x: float, y: float, size: float, weight=500) -> str:
        font = self.fonts[weight]
        names, metrics, glyphs = font.getBestCmap(), font["hmtx"], font.getGlyphSet()
        scale = size / font["head"].unitsPerEm
        pen = SVGPathPen(glyphs, ntos=lambda number: f"{number:.1f}".rstrip("0").rstrip("."))
        for letter in text:
            glyphs[names[ord(letter)]].draw(TransformPen(pen, (scale, 0, 0, -scale, x, y)))
            x += metrics[names[ord(letter)]][0] * scale
        return pen.getCommands()


class Banner:
    def __init__(self, fonts: Fonts, colours: dict[str, str]):
        self.fonts, self.colours = fonts, colours
        self.parts: list[str] = []
        self.styles: list[str] = []

    def add(self, part: str) -> None:
        self.parts.append(part)

    def text(self, text, x, y, size, colour="ink", weight=500, anchor="start") -> str:
        width = self.fonts.width(text, size, weight)
        x -= {"start": 0, "middle": width / 2, "end": width}[anchor]
        return f'<path fill="{self.colours[colour]}" d="{self.fonts.path(text, x, y, size, weight)}"/>'

    def box(self, x, y, width, height, radius=12, fill="surface", stroke="medium", line=1.5) -> str:
        border = f' stroke="{self.colours[stroke]}" stroke-width="{line}"' if stroke else ""
        return (
            f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="{radius}" '
            f'fill="{self.colours[fill]}"{border}/>'
        )

    def line(self, path, colour="strong", width=2.5, dash="", extra="") -> str:
        dashes = f' stroke-dasharray="{dash}"' if dash else ""
        return (
            f'<path d="{path}" fill="none" stroke="{self.colours[colour]}" stroke-width="{width}" '
            f'stroke-linecap="round" stroke-linejoin="round"{dashes}{extra}/>'
        )

    def dot(self, x, y, colour="teal", radius=8) -> str:
        return (
            f'<circle cx="{x}" cy="{y}" r="{radius}" fill="{self.colours[colour]}" '
            f'stroke="{self.colours["surface"]}" stroke-width="3"/>'
        )

    def tick(self, x, y, radius=12) -> str:
        return f'<circle cx="{x}" cy="{y}" r="{radius}" fill="{self.colours["success-soft"]}"/>' + self.line(
            f"M{x - 5} {y}l3.6 3.8 6.4-7.4", "success", 2.4
        )

    def pill(self, text, x, y, colour="danger", fill="danger-soft", size=19, height=34, weight=600) -> str:
        """A label whose middle is at x and y."""
        width = self.fonts.width(text, size, weight) + 28
        return self.box(x - width / 2, y - height / 2, width, height, height / 2, fill, None) + self.text(
            text, x, y + size * 0.35, size, colour, weight, "middle"
        )

    def moving(self, name: str, frames: dict[float, str], content: str, still: str = "") -> None:
        """Content that changes over time. Whoever turned animations off sees the state in `still`."""
        steps = "".join(f"{at}%{{{state}}}" for at, state in frames.items())
        self.styles.append(f"@keyframes {name}{{{steps}}}.{name}{{animation:{name} {SECONDS}s ease-in-out infinite}}")
        self.add(f'<g class="{name}"{f" style={chr(34)}{still}{chr(34)}" if still else ""}>{content}</g>')

    def appear(self, name: str, at: float, content: str, until: float = 94) -> None:
        self.moving(
            name, {0: "opacity:0", at: "opacity:0", at + 2: "opacity:1", until: "opacity:1", until + 4: "opacity:0",
                   100: "opacity:0"}, content,
        )  # fmt: skip

    def travel(self, name: str, start: float, end: float, stops: list[tuple[float, float]], content: str) -> None:
        """Moves content along the stops, which count from where it is drawn, and hides it before and after."""
        first, last = stops[0], stops[-1]
        frames = {0: f"opacity:0;transform:translate({first[0]}px,{first[1]}px)"}
        frames[start] = frames[0]
        for index, (x, y) in enumerate(stops):
            at = start + 1 + (end - start - 1) * index / (len(stops) - 1)
            frames[round(at, 2)] = f"opacity:1;transform:translate({x}px,{y}px)"
        frames[end + 1.5] = f"opacity:0;transform:translate({last[0]}px,{last[1]}px)"
        frames[100] = f"opacity:0;transform:translate({last[0]}px,{last[1]}px)"
        self.moving(name, frames, content, "opacity:0")

    def header(self, part: str, lines: list[str]) -> None:
        self.add(
            '<g transform="translate(56 76) scale(2.25)"><rect width="32" height="32" rx="7" fill="#16191d"/>'
            '<rect x=".25" y=".25" width="31.5" height="31.5" rx="6.8" fill="none" stroke="#fff" stroke-opacity=".16"'
            f' stroke-width=".5"/>{self.fonts.logo}</g>'
        )
        self.add(self.text("Guardian", 150, 131, 62, weight=600))
        if part:
            x = 150 + self.fonts.width("Guardian", 62, 600) + 14
            self.add(self.text(part, x, 131, 40, "muted", 400))
        for index, line in enumerate(lines):
            self.add(
                self.text(line, 56, 206 + index * 38, 28, "ink" if index == 0 else "muted", 500 if index == 0 else 400)
            )

    def stage(self, x, y, title, service, width=180) -> str:
        return (
            self.box(x, y, width, 92)
            + self.text(title, x + 16, y + 38, 21, weight=600)
            + self.text(service, x + 16, y + 68, 17, "muted", 400)
        )

    def svg(self, title: str) -> str:
        still = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
        dots = f'<circle cx="2" cy="2" r="1.3" fill="{self.colours["medium"]}" opacity=".7"/>'
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-label="{title}">'
            f"<title>{title}</title><style>{''.join(self.styles)}{still}</style>"
            f'<defs><pattern id="dots" width="20" height="20" patternUnits="userSpaceOnUse">{dots}</pattern>'
            f'<linearGradient id="fade"><stop offset=".36" stop-color="{self.colours["canvas"]}"/>'
            f'<stop offset=".6" stop-color="{self.colours["canvas"]}" stop-opacity="0"/></linearGradient></defs>'
            + self.box(1, 1, WIDTH - 2, HEIGHT - 2, 20, "canvas", "line", 2)
            + f'<rect x="2" y="2" width="{WIDTH - 4}" height="{HEIGHT - 4}" rx="19" fill="url(#dots)"/>'
            f'<rect x="2" y="2" width="{WIDTH - 4}" height="{HEIGHT - 4}" rx="19" fill="url(#fade)"/>'
            + "".join(self.parts)
            + "</svg>\n"
        )


def guardian(banner: Banner) -> str:
    """What the first request stores is compared with later ones. Two requests that cheat do not pass."""
    banner.header("", ["The right order. The right values.", "Every request is checked against", "what really happened before."])
    left, top, step, bar, low = 588, 44, 228, 168, 250
    pay, confirm = left + step + 66, left + 2 * step + 90
    for x in (pay, confirm):
        banner.add(banner.line(f"M{x} {low}V{top + 98}", "danger", 2.5, "3 8"))
    for index, colour in enumerate(("teal", "violet")):
        start = left + 180 + index * step
        banner.add(banner.line(f"M{start} {top + 46}h42", colour, 3, "" if index else "7 7"))
        banner.add(banner.line(f"M{start + 36} {top + 39}l8 7-8 7", colour, 3))
    names = [("Book", "booking-service"), ("Pay", "payment-service"), ("Confirm", "booking-service")]
    for index, (title, service) in enumerate(names):
        banner.add(banner.stage(left + index * step, top, title, service))
    banner.add(banner.box(left, bar, 2 * step + 180, 50, 25, "surface", "medium"))
    banner.add(banner.text("Context", left + 22, bar + 31, 18, "muted", 400))
    banner.appear("k0", 7, banner.pill("price 450", left + 160, bar + 25, "teal", "canvas", 18, 32))
    banner.appear("k1", 9, banner.pill("booking 7", left + 280, bar + 25, "teal", "canvas", 18, 32))
    for index, text in enumerate(("Pay 45 instead of 450", "Confirm without paying")):
        x = left + index * (step * 2 + 180 - 310)
        banner.add(banner.box(x, low, 310, 50, 12, "danger-soft", None))
        banner.add(banner.text(text, x + 16, low + 32, 19, "danger", 600))
    banner.travel("a1", 12, 20, [(0, 0), (step - 180, 0)], banner.dot(left + 180, top + 46))
    banner.travel("a2", 24, 32, [(0, 0), (step - 180, 0)], banner.dot(left + 180 + step, top + 46, "violet"))
    for index, at in enumerate((5, 21, 33)):
        banner.appear(f"t{index}", at, banner.tick(left + index * step + 180, top))
    for index, (x, at) in enumerate(((pay, 42), (confirm, 60))):
        banner.travel(f"b{index}", at, at + 9, [(0, 0), (0, top + 98 - low)], banner.dot(x, low, "danger"))
        right = left + index * (step * 2 + 180 - 310) + 310
        banner.appear(f"c{index}", at + 9, banner.pill("409", right - 38, low + 25, "surface", "danger", 18, 30))
    return (
        "Guardian. The right order. The right values. Book stores the price 450 and the booking 7. "
        "Paying 45 instead of 450 is blocked, and so is confirming without paying."
    )


def server(banner: Banner) -> str:
    """A new version starts when all services have it."""
    banner.header(
        "server",
        ["One place for all your flows.", "Decides who may change them, and", "delivers them to your services."],
    )
    x, y = 620, 104
    banner.add(banner.box(x, y, 232, 132, 14))
    banner.add(banner.text("Checkout", x + 20, y + 40, 24, weight=600))
    banner.add(banner.text("Version 3", x + 20, y + 72, 19, "muted", 400))
    waiting = {0: "opacity:1", 38: "opacity:1", 40: "opacity:0", 98: "opacity:0", 100: "opacity:1"}
    active = {0: "opacity:0", 38: "opacity:0", 40: "opacity:1", 98: "opacity:1", 100: "opacity:0"}
    banner.moving("w", waiting, banner.pill("Waiting", x + 66, y + 104, "accent", "accent-soft", 18, 32), "opacity:0")
    banner.moving("a", active, banner.pill("Active", x + 60, y + 104, "success", "success-soft", 18, 32))
    for index, service in enumerate(("booking-service", "payment-service", "ticket-service")):
        middle = 74 + index * 96
        path = f"M{x + 232} 170C{x + 300} 170 {x + 290} {middle} {x + 356} {middle}"
        banner.add(banner.line(path, "teal", 3, "7 7"))
        banner.add(banner.box(x + 356, middle - 34, 236, 68))
        banner.add(banner.text(service, x + 376, middle + 7, 20, weight=600))
        banner.travel(
            f"d{index}", 14 + index * 4, 28 + index * 4,
            [(0, 0), (34, (middle - 170) * 0.12), (62, (middle - 170) * 0.5), (90, (middle - 170) * 0.88), (124, middle - 170)],
            banner.dot(x + 232, 170),
        )  # fmt: skip
        banner.appear(f"t{index}", 29 + index * 4, banner.tick(x + 562, middle))
    return "Guardian server. A new version starts when the booking, payment and ticket services have it."


def console(banner: Banner) -> str:
    """Somebody connects the stages, and adds a check of a value."""
    banner.header(
        "console", ["Draw it. Try it. Publish it.", "See what a flow blocks, before", "anybody depends on it."]
    )
    left, y = 640, 60
    banner.add(banner.stage(left, y, "Create booking", "booking-service", 208))
    banner.add(banner.stage(left + 368, y, "Pay", "payment-service", 208))
    banner.add(banner.stage(left + 184, y + 150, "Confirm", "booking-service", 208))
    length = 160
    banner.moving(
        "e1", {0: f"stroke-dashoffset:{length}", 10: f"stroke-dashoffset:{length}", 26: "stroke-dashoffset:0",
               94: "stroke-dashoffset:0;opacity:1", 98: "stroke-dashoffset:0;opacity:0", 100: f"stroke-dashoffset:{length};opacity:0"},
        banner.line(f"M{left + 208} {y + 46}h{length}", "teal", 3.5), f"stroke-dasharray:{length}",
    )  # fmt: skip
    down = 190
    banner.moving(
        "e2", {0: f"stroke-dashoffset:{down}", 40: f"stroke-dashoffset:{down}", 56: "stroke-dashoffset:0",
               94: "stroke-dashoffset:0;opacity:1", 98: "stroke-dashoffset:0;opacity:0", 100: f"stroke-dashoffset:{down};opacity:0"},
        banner.line(f"M{left + 472} {y + 92}V{y + 196}H{left + 392}", "violet", 3.5), f"stroke-dasharray:{down}",
    )  # fmt: skip
    for x, height in ((left + 208, y + 46), (left + 368, y + 46), (left + 472, y + 92), (left + 392, y + 196)):
        banner.add(
            f'<circle cx="{x}" cy="{height}" r="7" fill="{banner.colours["surface"]}" '
            f'stroke="{banner.colours["strong"]}" stroke-width="2.5"/>'
        )
    banner.appear("w1", 26, banner.pill("within 5 min", left + 288, y + 46, "muted", "surface", 17, 32, 500))
    banner.appear("w2", 44, banner.pill("amount = price", left + 492, y - 5, "accent", "accent-soft", 17, 32))
    banner.appear(
        "ok",
        60,
        banner.tick(left + 24, y + 196, 13) + banner.text("No problems", left + 46, y + 203, 20, "success", 600),
    )
    arrow = (
        f'<path d="M0 0l7 24 5.5-9.5L23 9z" fill="{banner.colours["ink"]}" stroke="{banner.colours["surface"]}" '
        f'stroke-width="2.5" stroke-linejoin="round"/>'
    )
    points = {
        0: (240, 150),
        9: (208, 46),
        26: (368, 46),
        34: (420, 80),
        39: (472, 92),
        50: (472, 196),
        56: (392, 196),
        66: (330, 236),
        94: (330, 236),
        100: (240, 150),
    }
    banner.moving(
        "m", {at: f"transform:translate({left + x}px,{y + h}px)" for at, (x, h) in points.items()}, arrow,
        f"transform:translate({left + 330}px,{y + 236}px)",
    )  # fmt: skip
    return "Guardian console. Somebody connects the stages Create booking, Pay and Confirm, and Pay checks that the amount is the price."


def java_sdk(banner: Banner) -> str:
    """The SDK stands in front of the controller."""
    banner.header("Java SDK", ["Only the right request gets in.", "Checks order and values before", "your Spring Boot code runs."])
    x = 640
    good, bad = 112, 228
    banner.add(banner.line(f"M{x + 190} {good}h200", "teal", 3, "7 7"))
    banner.add(banner.line(f"M{x + 190} {bad}h60", "danger", 3, "3 8"))
    # As dark as the tile of the logo in both themes, so that the logo has its own colours here too.
    banner.add(
        f'<rect x="{x + 256}" y="56" width="60" height="228" rx="14" fill="#16191d" stroke="#fff" stroke-opacity=".4" stroke-width="1.5"/>'
    )
    # The header has the same gradient, and an ID may be there only once.
    logo = banner.fonts.logo.replace('id="g"', 'id="g2"').replace("url(#g)", "url(#g2)")
    banner.add(f'<g transform="translate({x + 259} 143) scale(1.68)">{logo}</g>')
    for middle, title, note in ((good, "POST /payments", "amount 450"), (bad, "POST /payments", "amount 45")):
        banner.add(banner.box(x, middle - 38, 190, 76))
        banner.add(banner.text(title, x + 16, middle - 4, 18, "ink", "mono"))
        banner.add(banner.text(note, x + 16, middle + 22, 17, "muted", 400))
    banner.add(banner.box(x + 390, good - 50, 202, 100))
    banner.add(banner.text("Your code", x + 410, good - 8, 21, weight=600))
    banner.add(banner.text("bookingId = 7", x + 410, good + 24, 17, "muted", "mono"))
    banner.add(banner.pill("price 450", x + 286, 34, "teal", "surface", 18, 32))
    banner.travel("g", 6, 22, [(0, 0), (66, 0), (126, 0), (200, 0)], banner.dot(x + 190, good))
    banner.appear("t", 23, banner.tick(x + 562, good - 15))
    banner.travel("r", 40, 50, [(0, 0), (58, 0)], banner.dot(x + 190, bad, "danger"))
    banner.appear("n", 51, banner.pill("409 Blocked", x + 400, bad, size=20, height=40))
    return "Guardian Java SDK. The booking costs 450. A payment of 450 reaches your code, which also gets the booking ID. A payment of 45 is blocked."


def main() -> int:
    if len(sys.argv) != 2 or not os.environ.get("GUARDIAN_CONSOLE_SOURCE"):
        sys.exit(__doc__)
    fonts = Fonts(Path(os.environ["GUARDIAN_CONSOLE_SOURCE"]))
    scenes = {
        "guardian": guardian,
        "guardian-server": server,
        "guardian-console": console,
        "guardian-java-sdk": java_sdk,
    }
    for repository, scene in scenes.items():
        folder = Path(sys.argv[1]) / repository
        folder.mkdir(parents=True, exist_ok=True)
        for theme, colours in (("light", LIGHT), ("dark", DARK)):
            banner = Banner(fonts, colours)
            title = scene(banner)
            (folder / f"banner-{theme}.svg").write_text(banner.svg(title), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
