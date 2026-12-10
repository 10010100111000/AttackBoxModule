import os
from pathlib import Path
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen

OUT = Path(os.environ.get("FONT_FIXTURE_DIR", "/tmp/font-fixtures"))
OUT.mkdir(parents=True, exist_ok=True)

def build_font(path, weight):
    builder = FontBuilder(unitsPerEm=1000, isTTF=True)
    order = [".notdef", "space", "A"]
    builder.setupGlyphOrder(order)
    builder.setupCharacterMap({32: "space", 65: "A"})
    glyphs = {}
    for name in order:
        pen = TTGlyphPen(None)
        if name != "space":
            width = 350 + weight // 3
            pen.moveTo((50, 0))
            pen.lineTo((width, 0))
            pen.lineTo((width - 60, 650))
            pen.lineTo((120, 650))
            pen.closePath()
        glyphs[name] = pen.glyph()
    builder.setupGlyf(glyphs)
    builder.setupHorizontalMetrics({
        ".notdef": (600, 0), "space": (300, 0), "A": (650 + weight // 4, 0)
    })
    builder.setupHorizontalHeader(ascent=800, descent=-200)
    builder.setupOS2(
        sTypoAscender=800, sTypoDescender=-200,
        usWinAscent=800, usWinDescent=200, usWeightClass=weight,
    )
    builder.setupNameTable({
        "familyName": "VariaType CI Fixture",
        "styleName": "Light" if weight < 500 else "Bold",
        "uniqueFontIdentifier": f"VariaType-CI-{weight}",
        "fullName": f"VariaType CI Fixture {'Light' if weight < 500 else 'Bold'}",
        "psName": f"VariaTypeCIFixture-{weight}",
        "version": "Version 1.0",
    })
    builder.setupPost()
    builder.setupMaxp()
    builder.font.save(path)

build_font(OUT / "master-light.ttf", 100)
build_font(OUT / "master-bold.ttf", 900)
(OUT / "config.designspace").write_text("""<?xml version="1.0" encoding="UTF-8"?>
<designspace format="5.0">
  <axes><axis tag="wght" name="Weight" minimum="100" maximum="900" default="100"/></axes>
  <sources>
    <source filename="master-light.ttf" name="Light"><location><dimension name="Weight" xvalue="100"/></location></source>
    <source filename="master-bold.ttf" name="Bold"><location><dimension name="Weight" xvalue="900"/></location></source>
  </sources>
  <variable-fonts>
    <variable-font name="VariaType" filename="VariaType-output.ttf">
      <axis-subsets><axis-subset name="Weight"/></axis-subsets>
    </variable-font>
  </variable-fonts>
</designspace>
""", encoding="utf-8")
print("normal font fixtures created")
