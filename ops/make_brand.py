#!/usr/bin/env python3
"""Builds the TANDAVA▼ wordmark and the triangle fonts from Libre Baskerville.

The band's triangle ▼ must be exactly as tall as the capitals next to it, and
neither web font has a ▼ glyph (browsers would fall back to some other font's
smaller, differently placed triangle). So this writes:

  assets/logo.svg                        "TANDAVA▼" as Libre Baskerville outlines,
                                         the triangle from baseline to cap height
  assets/fonts/tandava-mark-serif.woff2  only ▼, sized to Libre Baskerville's caps
  assets/fonts/tandava-mark-display.woff2  only ▼, sized to Cinzel's caps

css/style.css loads the two mark fonts with `unicode-range: U+25BC` ahead of
each text font, so every ▼ typed in the page matches the letters around it.
Render assets/logo.png from the SVG afterwards (see docs/features/brand.md).

Usage: pip install fonttools brotli uharfbuzz && python3 ops/make_brand.py
"""

import io
from pathlib import Path

import uharfbuzz as hb
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "assets" / "fonts"
BASKERVILLE = FONTS / "libre-baskerville-latin.woff2"
CINZEL = FONTS / "cinzel-latin.woff2"

NAME = "TANDAVA"
TRACKING = 0.14       # extra space between letters, in em
TRI_RATIO = 22 / 19   # width / height, the same shape as the site's SVG triangles
COLOR = "#f1f0ec"


def cap_height(path):
    return TTFont(path)["OS/2"].sCapHeight


def triangle(cap):
    """Downward triangle points: flat top at cap height, tip on the baseline."""
    width = cap * TRI_RATIO
    return [(0, cap), (width, cap), (width / 2, 0)], width


def draw_triangle(pen, cap, x=0):
    points, _ = triangle(cap)
    pen.moveTo((x + points[0][0], points[0][1]))
    pen.lineTo((x + points[1][0], points[1][1]))
    pen.lineTo((x + points[2][0], points[2][1]))
    pen.closePath()


def mark_font(source, out, family):
    """A font holding only ▼, with the source font's em, cap height and line metrics."""
    src = TTFont(source)
    upm = src["head"].unitsPerEm
    cap = src["OS/2"].sCapHeight
    side = round(upm * 0.05)
    _, width = triangle(cap)
    advance = round(width + 2 * side)

    pen = TTGlyphPen(None)
    draw_triangle(pen, cap, side)
    tri = pen.glyph()
    empty = TTGlyphPen(None).glyph()

    fb = FontBuilder(upm, isTTF=True)
    fb.setupGlyphOrder([".notdef", "triangledown"])
    fb.setupCharacterMap({0x25BC: "triangledown"})
    fb.setupGlyf({".notdef": empty, "triangledown": tri})
    fb.setupHorizontalMetrics({".notdef": (upm // 2, 0), "triangledown": (advance, side)})
    hhea = src["hhea"]
    fb.setupHorizontalHeader(ascent=hhea.ascent, descent=hhea.descent)
    fb.setupNameTable({"familyName": family, "styleName": "Regular"})
    os2 = src["OS/2"]
    fb.setupOS2(
        sTypoAscender=os2.sTypoAscender, sTypoDescender=os2.sTypoDescender,
        sTypoLineGap=os2.sTypoLineGap, usWinAscent=os2.usWinAscent,
        usWinDescent=os2.usWinDescent, sCapHeight=cap, sxHeight=os2.sxHeight,
    )
    fb.setupPost()
    fb.font.flavor = "woff2"
    fb.save(out)
    print(f"wrote {out.relative_to(ROOT)} (cap height {cap}/{upm})")


def logo(out):
    """The wordmark as outlines, so it renders the same without web fonts."""
    font = TTFont(BASKERVILLE)
    glyphs = font.getGlyphSet()
    upm = font["head"].unitsPerEm
    cap = font["OS/2"].sCapHeight

    # Shape with HarfBuzz so the font's own kerning (AV, VA) applies.
    face = hb.Face(_ttf_bytes())
    hbfont = hb.Font(face)
    buf = hb.Buffer()
    buf.add_str(NAME)
    buf.guess_segment_properties()
    hb.shape(hbfont, buf, {"kern": True, "liga": False})

    order = font.getGlyphOrder()
    track = TRACKING * upm
    pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    x = 0.0
    left = None
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        name = order[info.codepoint]
        glyphs[name].draw(TransformPen(pen, (1, 0, 0, -1, x + pos.x_offset, cap)))
        if left is None:
            left = font["hmtx"][name][1]
        x += pos.x_advance + track
    _, tri_width = triangle(cap)
    draw_triangle(TransformPen(pen, (1, 0, 0, -1, 0, cap)), cap, x)
    right = x + tri_width

    pad = round(upm * 0.012)
    vb = (round(left) - pad, -pad, round(right - left) + 2 * pad, cap + 2 * pad)
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{" ".join(map(str, vb))}" '
        f'role="img" aria-label="TANDAVA▼"><title>TANDAVA▼</title>'
        f'<path fill="{COLOR}" d="{pen.getCommands()}"/></svg>\n'
    )
    out.write_text(svg)
    print(f"wrote {out.relative_to(ROOT)} (viewBox {vb[2]}x{vb[3]}, aspect {vb[2] / vb[3]:.4f})")


def _ttf_bytes():
    """HarfBuzz reads plain sfnt data, not WOFF2."""
    font = TTFont(BASKERVILLE)
    font.flavor = None
    data = io.BytesIO()
    font.save(data)
    return data.getvalue()


if __name__ == "__main__":
    mark_font(BASKERVILLE, FONTS / "tandava-mark-serif.woff2", "Tandava Mark Serif")
    mark_font(CINZEL, FONTS / "tandava-mark-display.woff2", "Tandava Mark Display")
    logo(ROOT / "assets" / "logo.svg")
