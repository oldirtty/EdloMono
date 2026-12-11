#!/usr/bin/env python3
"""Generate Edlo Mono variants (5 weights x 2 styles) from sources/edlo.ttf.

Pipeline per variant:
  1. Open the source and convert outlines to cubic (avoids the
     "Invalid 2nd order spline" errors from changeWeight on TrueType curves).
  2. Add the glyphs missing in Edlo (tilde, cedilla, Ã ã Õ õ Ñ ñ Ç ç).
  3. Change weight on ALL glyphs with the same delta, so accents get exactly
     the same stroke thickness as the letters.
  4. Skew for italics (box drawing and blocks stay upright).
  5. Restore the monospaced advance width and write the SFNT names.
"""

import math
import shutil
import subprocess
from pathlib import Path

import fontforge
import psMat

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "sources" / "edlo.ttf"
OUT_DIR = ROOT / "fonts" / "EdloMono"

FAMILY = "EdloMono"
ITALIC_ANGLE_DEG = 11.0
ADVANCE = 600
CAP_ACCENT_SHIFT = 195  # vertical shift of accents over capitals (from Aacute)

WEIGHTS = [
  {"name": "Light", "delta": -14, "os2_weight": 300, "panose_weight": 4, "is_bold": False},
  {"name": "Regular", "delta": 0, "os2_weight": 400, "panose_weight": 5, "is_bold": False},
  {"name": "Medium", "delta": 9, "os2_weight": 500, "panose_weight": 6, "is_bold": False},
  {"name": "SemiBold", "delta": 21, "os2_weight": 600, "panose_weight": 7, "is_bold": False},
  {"name": "Bold", "delta": 32, "os2_weight": 700, "panose_weight": 8, "is_bold": True},
]

STYLES = [
  {"suffix": "", "italic": False},
  {"suffix": "Italic", "italic": True},
]

# (codepoint, glyph name, base glyph, accent glyph, is_capital)
MISSING_ACCENTED = [
  (0xC3, "Atilde", "A", "tilde", True),
  (0xE3, "atilde", "a", "tilde", False),
  (0xD5, "Otilde", "O", "tilde", True),
  (0xF5, "otilde", "o", "tilde", False),
  (0xD1, "Ntilde", "N", "tilde", True),
  (0xF1, "ntilde", "n", "tilde", False),
  (0xC7, "Ccedilla", "C", "cedilla", False),
  (0xE7, "ccedilla", "c", "cedilla", False),
]


def copy_glyph_contours(font, src_name, dst_name):
  font.selection.select(src_name)
  font.copy()
  font.selection.select(dst_name)
  font.paste()


def center_x(glyph, target=300):
  xmin, _, xmax, _ = glyph.boundingBox()
  glyph.transform(psMat.translate(target - (xmin + xmax) / 2, 0))


def add_missing_glyphs(font):
  """Create tilde and cedilla accents, then the composed letters, as plain contours."""
  # Tilde accent: ASCII tilde scaled down and raised to the accent zone.
  tilde = font.createChar(0x2DC, "tilde")
  copy_glyph_contours(font, "asciitilde", "tilde")
  tilde.transform(psMat.scale(0.64))
  _, ymin, _, _ = tilde.boundingBox()
  tilde.transform(psMat.translate(0, 605 - ymin))
  center_x(tilde)
  tilde.width = ADVANCE

  # Cedilla: comma moved under the baseline, joined to the letter bottom.
  cedilla = font.createChar(0xB8, "cedilla")
  copy_glyph_contours(font, "comma", "cedilla")
  cedilla.transform(psMat.scale(0.85))
  _, _, _, ymax = cedilla.boundingBox()
  cedilla.transform(psMat.translate(0, 8 - ymax))
  center_x(cedilla)
  cedilla.width = ADVANCE

  for codepoint, name, base, accent, is_cap in MISSING_ACCENTED:
    glyph = font.createChar(codepoint, name)
    glyph.clear()
    glyph.addReference(base)
    dy = CAP_ACCENT_SHIFT if (is_cap and accent != "cedilla") else 0
    glyph.addReference(accent, psMat.translate(0, dy))
    glyph.unlinkRef()
    glyph.removeOverlap()
    glyph.width = ADVANCE


def apply_weight(font, delta):
  if delta == 0:
    return
  font.selection.all()
  font.changeWeight(delta, "auto", 0, 0, "squish")


def apply_italic(font):
  tan_theta = math.tan(math.radians(ITALIC_ANGLE_DEG))
  x_shift = round(font.em * 0.30 * tan_theta)
  skew = psMat.compose(psMat.skew(math.radians(ITALIC_ANGLE_DEG)), psMat.translate(-x_shift, 0))
  for glyph in font.glyphs():
    if glyph.unicode is not None and 0x2500 <= glyph.unicode <= 0x259F:
      continue
    if len(glyph.foreground) > 0:
      glyph.transform(skew)


def set_sfnt_names(font, names):
  """Replace (not append) English names; appending keeps the source's stale entries."""
  kept = tuple(n for n in font.sfnt_names if not (n[0] == "English (US)" and n[1] in names))
  font.sfnt_names = kept + tuple(("English (US)", key, value) for key, value in names.items())


def build_variant(weight_spec, style_spec):
  font = fontforge.open(str(SRC))
  font.is_quadratic = False  # work in cubic; TrueType conversion happens on generate

  add_missing_glyphs(font)
  apply_weight(font, weight_spec["delta"])

  is_italic = style_spec["italic"]
  if is_italic:
    apply_italic(font)

  w_name = weight_spec["name"]
  is_bold = weight_spec["is_bold"]
  typographic_style = (
    "Italic" if (w_name == "Regular" and is_italic)
    else f"{w_name} Italic" if is_italic
    else w_name
  )
  ps_style = typographic_style.replace(" ", "")

  if w_name in ("Regular", "Bold"):
    ribbi_family, ribbi_subfamily = FAMILY, typographic_style
  else:
    ribbi_family = f"{FAMILY} {w_name}"
    ribbi_subfamily = "Italic" if is_italic else "Regular"

  if is_bold and is_italic:
    os2_stylemap, macstyle = 33, 3
  elif is_bold:
    os2_stylemap, macstyle = 32, 1
  elif is_italic:
    os2_stylemap, macstyle = 1, 2
  else:
    os2_stylemap, macstyle = 64, 0

  font.familyname = ribbi_family
  font.fontname = f"{FAMILY.replace(' ', '')}-{ps_style}"
  font.fullname = f"{FAMILY} {typographic_style}"
  font.weight = w_name
  font.os2_weight = weight_spec["os2_weight"]
  font.os2_stylemap = os2_stylemap
  font.macstyle = macstyle
  if is_italic:
    font.italicangle = -ITALIC_ANGLE_DEG

  panose = list(font.os2_panose)
  if len(panose) == 10:
    panose[2] = weight_spec["panose_weight"]
    panose[3] = 9  # monospaced
    font.os2_panose = tuple(panose)

  set_sfnt_names(font, {
    "Family": ribbi_family,
    "SubFamily": ribbi_subfamily,
    "Preferred Family": FAMILY,
    "Preferred Styles": typographic_style,
    "Fullname": f"{FAMILY} {typographic_style}",
    "PostScriptName": f"{FAMILY.replace(' ', '')}-{ps_style}",
    "UniqueID": f"{FAMILY.replace(' ', '')}-{ps_style}-1.0",
  })

  # Keep the monospaced advance on every glyph with outlines
  for glyph in font.glyphs():
    if glyph.width != 0:
      glyph.width = ADVANCE

  OUT_DIR.mkdir(parents=True, exist_ok=True)
  out_path = OUT_DIR / f"{FAMILY.replace(' ', '')}-{ps_style}.ttf"
  font.generate(str(out_path))
  font.close()

  ttfautohint = shutil.which("ttfautohint")
  if ttfautohint:
    tmp = out_path.with_suffix(".hinted.ttf")
    subprocess.run([ttfautohint, str(out_path), str(tmp)], check=True)
    tmp.replace(out_path)

  print(f"Generated: {out_path}")


if __name__ == "__main__":
  for weight in WEIGHTS:
    for style in STYLES:
      build_variant(weight, style)
