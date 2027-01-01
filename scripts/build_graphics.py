"""Builds the README graphics in assets/.

Usage:
    pip install fonttools
    python scripts/build_graphics.py path/to/BricolageGrotesque.ttf

Font: https://github.com/google/fonts/tree/main/ofl/bricolagegrotesque (OFL).
Text is drawn as outlines because GitHub shows README images without web fonts.
To update the recap, change the numbers below and run the script again.
"""
import sys
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

# Commits authored by rab781 on default branches, 2026-01-01 to 2026-12-31,
# private repositories included. Source: GitHub commit and pull request search.
STATS = [("1,174", "commits"), ("410", "pull requests merged"),
         ("125", "active days"), ("20", "repositories")]
MONTHS = [("Jan", 87), ("Feb", 104), ("Mar", 331), ("Apr", 105), ("May", 69), ("Jun", 41),
          ("Jul", 13), ("Aug", 97), ("Sep", 2), ("Oct", 16), ("Nov", 0), ("Dec", 309)]
PROJECTS = [("RabTradebot", 266), ("Portfolio website", 223), ("Trip Planner", 202),
            ("Private projects", 181), ("Auto-Clip", 127), ("Presentation Tools", 73),
            ("BakoBot", 36), ("9 other repositories", 66)]
assert sum(n for _, n in MONTHS) == sum(n for _, n in PROJECTS) == 1174

THEMES = {
    "light": dict(ink="#1f2328", muted="#59636e", line="#d1d9e0", bar="#e8590c"),
    "dark": dict(ink="#f0f6fc", muted="#9198a1", line="#3d444d", bar="#ff7a33"),
}
OUT = Path(__file__).resolve().parent.parent / "assets"


class Face:
    def __init__(self, path, weight, size):
        self.font = instantiateVariableFont(TTFont(path), {"wght": weight, "wdth": 100, "opsz": size})
        self.glyphs, self.cmap = self.font.getGlyphSet(), self.font.getBestCmap()
        self.upm = self.font["head"].unitsPerEm

    def text(self, x, y, s, size, fill, anchor="start"):
        k = size / self.upm
        names = [self.cmap[ord(c)] for c in s]
        width = sum(self.glyphs[n].width for n in names) * k
        x -= {"start": 0, "middle": width / 2, "end": width}[anchor]
        pen = SVGPathPen(self.glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        for n in names:
            self.glyphs[n].draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
            x += self.glyphs[n].width * k
        return f'<path fill="{fill}" d="{pen.getCommands()}"/>'


def svg(w, h, title, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'role="img"><title>{title}</title>{"".join(body)}</svg>\n')


def banner(display, body, narrow):
    w, h = (420, 300) if narrow else (840, 300)
    cx, ink = w / 2, "#1E2A26"
    out = [f'<defs><clipPath id="c"><rect width="{w}" height="{h}" rx="12"/></clipPath></defs>'
           f'<g clip-path="url(#c)"><rect width="{w}" height="{h}" fill="#FF7A33"/>']
    for r, color in ((420, "#FF8438"), (310, "#FF9140"), (205, "#FFA04A"), (120, "#FFD23F")):
        r = r * (.72 if narrow else 1)
        out.append(f'<circle cx="{cx}" cy="250" r="{r:.0f}" fill="{color}"/>')
    s = w / 1440
    for d, color in (("M0 56C180 4 330 6 520 42C700 76 850 78 1030 38C1190 4 1320 10 1440 40V260H0Z", "#2FA866"),
                     ("M0 96C220 56 420 60 640 88C860 114 1100 112 1440 72V260H0Z", "#1E7A48")):
        out.append(f'<path transform="translate(0 {h - 62}) scale({s:.4f} .5)" d="{d}" fill="{color}"/>')
    if narrow:
        out += [display.text(cx, 84, "Mohammad", 52, ink, "middle"),
                display.text(cx, 136, "Raihan Rabbani", 52, ink, "middle"),
                body.text(cx, 176, "I build AI models and the apps", 20, ink, "middle"),
                body.text(cx, 202, "that put them to use.", 20, ink, "middle")]
    else:
        out += [display.text(cx, 122, "Mohammad Raihan Rabbani", 56, ink, "middle"),
                body.text(cx, 164, "I build AI models and the apps that put them to use.", 24, ink, "middle")]
    return svg(w, h, "Mohammad Raihan Rabbani", out + ["</g>"])


def recap(display, body, t, narrow):
    w = 420 if narrow else 840
    out, y = [], 0
    cols = 2 if narrow else 4
    for i, (value, label) in enumerate(STATS):
        x, top = (i % cols) * w / cols, (i // cols) * 88
        out += [display.text(x, top + 42, value, 46, t["ink"]), body.text(x, top + 66, label, 16, t["muted"])]
        y = top + 88

    y += 40
    out.append(body.text(0, y, "Commits per month", 19, t["ink"]))
    base, full, step = y + 220, 165, w / 12
    bar = 22 if narrow else 40
    for i, (name, n) in enumerate(MONTHS):
        x, height = i * step + step / 2, n / 331 * full
        if n:
            r = min(4, height)
            out.append(f'<path fill="{t["bar"]}" d="M{x - bar / 2:.1f} {base}v{-(height - r):.1f}q0 {-r:.1f} {r:.1f} {-r:.1f}'
                       f'h{bar - 2 * r:.1f}q{r:.1f} 0 {r:.1f} {r:.1f}v{height - r:.1f}z"/>')
        out += [body.text(x, base - height - 8, str(n), 15, t["ink"], "middle"),
                body.text(x, base + 22, name, 15, t["muted"], "middle")]
    out.append(f'<path stroke="{t["line"]}" d="M0 {base + .5}H{w}"/>')

    y = base + 76
    out.append(body.text(0, y, "Where the commits went", 19, t["ink"]))
    left, row = (164, 32) if narrow else (184, 32)
    for i, (name, n) in enumerate(PROJECTS):
        top, length = y + 20 + i * row, n / 266 * (w - left - 44)
        out += [body.text(0, top + 15, name, 16, t["ink"]),
                f'<path fill="{t["bar"]}" d="M{left} {top}h{length - 4:.1f}q4 0 4 4v12q0 4 -4 4H{left}z"/>',
                body.text(left + length + 8, top + 15, str(n), 15, t["ink"])]
    h = y + 20 + len(PROJECTS) * row + 12
    return svg(w, h, "2026 recap: 1,174 commits", out)


def main(font):
    display, body = Face(font, 800, 64), Face(font, 500, 16)
    OUT.mkdir(exist_ok=True)
    for narrow in (False, True):
        suffix = "-mobile" if narrow else ""
        (OUT / f"banner{suffix}.svg").write_text(banner(display, body, narrow))
        for mode, theme in THEMES.items():
            (OUT / f"recap-2026-{mode}{suffix}.svg").write_text(recap(display, body, theme, narrow))


if __name__ == "__main__":
    main(sys.argv[1])
