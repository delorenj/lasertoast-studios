# /// script
# requires-python = ">=3.11"
# dependencies = ["fonttools>=4.50", "uharfbuzz>=0.39"]
# ///
"""Build the Lasertoast brand SVGs in design/brand/ with every glyph outlined.

The wordmark is set the way the lasertoast.io station ident sets it: LASER over
T-[toast]-AST in Anton, line-height 0.86em, the toast slice standing in for the
O, and STUDIOS tracked out in Space Grotesk Bold underneath. Outlining the type
means the files render the same everywhere: store art, Godot, a README, an
email. No font has to load.

    uv run design/scripts/build-brand.py --fonts DIR

DIR holds Anton-Regular.ttf and SpaceGrotesk[wght].ttf (both OFL, from
github.com/google/fonts). The fonts are not committed; the SVGs are.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "brand"

# colours come from tokens.json, so a palette change reaches the brand files on the next build
_COLOR = {t["name"]: t["value"] for t in json.loads((ROOT / "tokens.json").read_text())["color"]["tokens"]}
CRUMB = _COLOR["crumb"]
INK = _COLOR["ink"]
INK_MUTED = _COLOR["ink-muted"]
BUTTER = _COLOR["butter"]
LASER = _COLOR["laser"]
SLIME = _COLOR["slime"]
ALIEN = _COLOR["alien"]
CRUST_BROWN = _COLOR["crust-brown"]

EM = 1000  # wordmark units: 1em of Anton = 1000


class Face:
    def __init__(self, path: Path, wght: int | None = None):
        font = TTFont(path)
        if wght is not None and "fvar" in font:
            font = instantiateVariableFont(font, {"wght": wght})
        self.font = font
        self.upem = font["head"].unitsPerEm
        self.glyphs = font.getGlyphSet()
        tmp = OUT.parent / ".brand-font.ttf"
        font.save(tmp)
        blob = hb.Blob.from_file_path(str(tmp))
        tmp.unlink()
        self.hb = hb.Font(hb.Face(blob))
        os2 = font["OS/2"]
        self.cap = os2.sCapHeight

    def run(self, text: str, size: float, tracking: float = 0.0) -> tuple[str, float]:
        """Shape text; return an SVG path (baseline at y=0, origin x=0) and its advance."""
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.hb, buf, {"kern": True, "liga": False})
        k = size / self.upem
        x = 0.0
        d = []
        order = self.font.getGlyphOrder()
        for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
            name = order[info.codepoint]
            pen = SVGPathPen(self.glyphs)
            self.glyphs[name].draw(TransformPen(pen, (k, 0, 0, -k, x + pos.x_offset * k, -pos.y_offset * k)))
            d.append(pen.getCommands())
            x += pos.x_advance * k + tracking * size
        return " ".join(p for p in d if p), x - tracking * size


def toast(x: float, y: float, w: float, h: float, scorch: bool = True) -> str:
    """The slice from the ident (viewBox 0 0 100 110), placed at x,y with size w,h."""
    sx, sy = w / 100, h / 110
    zig = []
    if scorch:
        for i in range(8):
            zig.append(f"{20 + 60 * (i % 2)} {round(110 * (0.28 + i * 0.085), 2)}")
    scorch_path = (
        f'<path d="M{" L".join(zig)}" fill="none" stroke="{CRUMB}" stroke-width="3.6" '
        'stroke-linecap="round" stroke-linejoin="round" clip-path="url(#lt-slice)"/>'
        if scorch
        else ""
    )
    return (
        f'<g transform="translate({x:.2f} {y:.2f}) scale({sx:.4f} {sy:.4f})">'
        '<defs><clipPath id="lt-slice"><circle cx="31" cy="34" r="25"/><circle cx="69" cy="34" r="25"/>'
        '<rect x="14" y="34" width="72" height="72" rx="9"/></clipPath></defs>'
        f'<g fill="{CRUST_BROWN}"><circle cx="31" cy="34" r="29"/><circle cx="69" cy="34" r="29"/>'
        '<rect x="10" y="34" width="80" height="76" rx="12"/></g>'
        f'<rect x="0" y="0" width="100" height="110" fill="{BUTTER}" clip-path="url(#lt-slice)"/>'
        f"{scorch_path}</g>"
    )


def svg(w: float, h: float, body: str, title: str, bg: str | None = None, pad: float = 0) -> str:
    vb = f"{-pad:.1f} {-pad:.1f} {w + 2 * pad:.1f} {h + 2 * pad:.1f}"
    ground = f'<rect x="{-pad}" y="{-pad}" width="{w + 2 * pad}" height="{h + 2 * pad}" fill="{bg}"/>' if bg else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" role="img" aria-label="{title}">'
        f"<title>{title}</title>{ground}{body}</svg>\n"
    )


def wordmark(anton: Face, grotesk: Face, fill: str, studios_fill: str) -> tuple[str, float, float]:
    cap = anton.cap * EM / anton.upem
    lh = 0.86 * EM
    b1 = cap  # LASER caps sit on the top edge
    b2 = b1 + lh + 0.07 * EM  # .wm-laser margin-bottom in the ident
    laser, w1 = anton.run("LASER", EM)
    t, wt = anton.run("T", EM)
    ast, wast = anton.run("AST", EM)
    tw, th = 0.62 * EM, 0.78 * EM
    gap = 0.02 * EM
    tx = wt + gap
    ty = b2 + 0.03 * EM - th
    ax = tx + tw + gap
    w2 = ax + wast
    s_size = 0.13 * EM
    studios, ws = grotesk.run("STUDIOS", s_size, tracking=0.42)
    s_cap = grotesk.cap * s_size / grotesk.upem
    b3 = b2 + 0.03 * EM + 0.09 * EM + s_cap
    width = max(w1, w2, ws)
    body = (
        f'<g fill="{fill}"><path d="{laser}" transform="translate(0 {b1:.2f})"/>'
        f'<path d="{t}" transform="translate(0 {b2:.2f})"/>'
        f'<path d="{ast}" transform="translate({ax:.2f} {b2:.2f})"/></g>'
        + toast(tx, ty, tw, th)
        + f'<path d="{studios}" fill="{studios_fill}" transform="translate({0.02 * EM:.2f} {b3:.2f})"/>'
    )
    return body, width, b3


def lockup_horizontal(anton: Face, fill: str) -> tuple[str, float, float]:
    """One line: LASER T[toast]AST, for headers and app bars."""
    cap = anton.cap * EM / anton.upem
    laser, w1 = anton.run("LASER", EM)
    t, wt = anton.run("T", EM)
    ast, wast = anton.run("AST", EM)
    tw, th = 0.62 * EM, 0.78 * EM
    gap = 0.02 * EM
    word_gap = 0.0  # LASERTOAST is one word
    tx = w1 + word_gap + wt + gap
    ax = tx + tw + gap
    body = (
        f'<g fill="{fill}"><path d="{laser}" transform="translate(0 {cap:.2f})"/>'
        f'<path d="{t}" transform="translate({w1 + word_gap:.2f} {cap:.2f})"/>'
        f'<path d="{ast}" transform="translate({ax:.2f} {cap:.2f})"/></g>'
        + toast(tx, cap + 0.03 * EM - th, tw, th)
    )
    return body, ax + wast, cap + 0.03 * EM


ALIEN_BODY = f"""<g stroke-linecap="round">
<path d="M86 128 L66 168" stroke="{CRUMB}" stroke-width="11"/><path d="M86 128 L66 168" stroke="{ALIEN}" stroke-width="5"/>
<circle cx="66" cy="170" r="8" fill="{SLIME}" stroke="{CRUMB}" stroke-width="3.5"/>
<path d="M116 128 L136 160" stroke="{CRUMB}" stroke-width="11"/><path d="M116 128 L136 160" stroke="{ALIEN}" stroke-width="5"/>
<circle cx="137" cy="162" r="8" fill="{SLIME}" stroke="{CRUMB}" stroke-width="3.5"/></g>
<ellipse cx="100" cy="98" rx="56" ry="38" fill="{CRUMB}"/><ellipse cx="100" cy="48" rx="33" ry="36" fill="{CRUMB}"/>
<ellipse cx="100" cy="98" rx="52" ry="34" fill="{ALIEN}"/><ellipse cx="100" cy="48" rx="29" ry="32" fill="{ALIEN}"/>
<rect x="86" y="4" width="13" height="22" rx="6" fill="{LASER}" stroke="{CRUMB}" stroke-width="3"/>
<path d="M84 30 Q100 16 114 28" fill="none" stroke="{CRUMB}" stroke-width="4" stroke-linecap="round"/>
<circle cx="118" cy="88" r="19" fill="{INK}" stroke="{CRUMB}" stroke-width="3.5"/><circle cx="118" cy="88" r="9" fill="{CRUMB}"/><circle cx="115" cy="85" r="3" fill="{INK}"/>
<circle cx="80" cy="84" r="12" fill="{INK}" stroke="{CRUMB}" stroke-width="3.5"/><circle cx="80" cy="84" r="5.8" fill="{CRUMB}"/><circle cx="78" cy="82" r="2" fill="{INK}"/>"""


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--fonts", required=True, type=Path)
    args = ap.parse_args()
    OUT.mkdir(exist_ok=True)
    anton = Face(args.fonts / "Anton-Regular.ttf")
    grotesk = Face(next(args.fonts.glob("SpaceGrotesk*.ttf")), wght=700)

    files = {}
    body, w, h = wordmark(anton, grotesk, INK, INK_MUTED)
    files["wordmark.svg"] = svg(w, h, body, "Lasertoast Studios")
    body, w, h = wordmark(anton, grotesk, CRUMB, CRUMB)
    files["wordmark-crumb.svg"] = svg(w, h, body, "Lasertoast Studios")
    body, w, h = wordmark(anton, grotesk, INK, INK_MUTED)
    files["wordmark-on-crumb.svg"] = svg(w, h, body, "Lasertoast Studios", bg=CRUMB, pad=0.12 * EM)
    body, w, h = lockup_horizontal(anton, INK)
    files["lockup.svg"] = svg(w, h, body, "Lasertoast")
    body, w, h = lockup_horizontal(anton, CRUMB)
    files["lockup-crumb.svg"] = svg(w, h, body, "Lasertoast")
    files["toast.svg"] = svg(100, 110, toast(0, 0, 100, 110), "Toast", pad=0)
    files["toast-plain.svg"] = svg(100, 110, toast(0, 0, 100, 110, scorch=False), "Toast")
    files["alien.svg"] = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 190" role="img" aria-label="The Lasertoast alien">'
        f"<title>The Lasertoast alien</title>{ALIEN_BODY}</svg>\n"
    )
    for name, text in files.items():
        (OUT / name).write_text(text)
        print(f"brand/{name}: {len(text)} bytes")


if __name__ == "__main__":
    main()
