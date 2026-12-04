"""Map place icons for Upgrade Arsenal's team map (one per bleachmod place group, a group being a family of structures).

Run:  python ModSource/tools/textures/place_icons.py

Writes 64x64 badges to assets/bleachmod/textures/gui/places/<group>.png (+ .mcmeta, smooth filtering like Upgrade Arsenal's
own place icons) and the copies JourneyMap needs under places/journeymap/. The badge matches Upgrade Arsenal's place_*.png:
a navy outline, a bevelled ring in the group colour, a dark tinted disc and a white glyph with a dark edge. Drawn at 4x and
reduced, so the result is anti-aliased like theirs. Deterministic, no input files except, for the preview sheet only,
Upgrade Arsenal's five icons when the working clone is next to the project.

Glyphs (original pixel art, not traced from anything). The ring colour is the faction (Soul Reaper blue, shrine green,
Hollow teal, other paths pink); the glyph is the family:
  soul_society  a two-roofed palace with a gate (Seireitei, Royal Palace)
  dojos         a sheathed katana with a round guard, on the diagonal (Academy dojo)
  shops         a shop front: eave, sign, and a doorway hung with a three-panel noren (Urahara Shop)
  villages      a small house with a steep roof and a door (Rukongai, Shiba house, expedition camp)
  shrines       a torii gate (roadside and torii shrines, Senkaimon shrine, burial ground)
  las_noches    a dome between two pillars (Las Noches and its outposts)
  towers        a tall tower with a crenellated crown and slit windows (the Privaron towers)
  dens          a Hollow mask, cracked open at one side, slanted eye holes and a row of teeth (dens and pits)
  quincy        a five-armed cross, the Quincy sign (Quincy ruins)
  hideouts      a sawtooth-roofed warehouse with a roller door (XCUTION, Visored warehouse, clinic)

Ids and colours must match compat/arsenal/PlacesBridge.GROUPS.
"""
import json
import math
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

TOOLS = Path(__file__).resolve().parent.parent
ROOT = TOOLS.parent.parent
OUT = TOOLS.parent / "src" / "main" / "resources" / "assets" / "bleachmod" / "textures" / "gui" / "places"
SHEET = ROOT / "Design" / "sheets" / "place_icons.png"
UA = ROOT / "UpgradeArsenal" / "src" / "main" / "resources" / "assets" / "upgradearsenal" / "textures" / "gui" / "ui" / "squad"

SIZE = 64
SS = 4  # supersampling
BIG = SIZE * SS
C = BIG / 2

SOUL_REAPER, SHRINE, HOLLOW, OTHER = 0x5F9CF0, 0xA8DC64, 0x40E0D0, 0xF08CC8
GROUPS = {
    "soul_society": SOUL_REAPER,
    "dojos": SOUL_REAPER,
    "shops": SOUL_REAPER,
    "villages": SOUL_REAPER,
    "shrines": SHRINE,
    "las_noches": HOLLOW,
    "towers": HOLLOW,
    "dens": HOLLOW,
    "quincy": OTHER,
    "hideouts": OTHER,
}

WHITE = (253, 253, 253, 255)


def rgb(c):
    return (c >> 16) & 255, (c >> 8) & 255, c & 255


def scale(col, f):
    return tuple(max(0, min(255, round(v * f))) for v in col)


def disc(draw, r, fill):
    draw.ellipse((C - r, C - r, C + r, C + r), fill=fill)


def badge(col):
    """Outline, ring and inner disc, at 4x."""
    im = Image.new("RGBA", (BIG, BIG), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    u = SS
    disc(d, 31.2 * u, (8, 8, 18, 175))           # soft outer edge
    disc(d, 30.0 * u, (0, 2, 12, 250))           # navy outline
    disc(d, 28.6 * u, scale(col, 1.05) + (255,))  # ring, bright bevel at the outer edge
    disc(d, 28.0 * u, col + (255,))
    disc(d, 24.9 * u, scale(col, 1.06) + (255,))  # bright bevel at the inner edge
    disc(d, 24.3 * u, scale(col, 0.71) + (255,))  # shadow line
    disc(d, 23.4 * u, scale(col, 0.17) + (255,))  # dark rim
    disc(d, 22.4 * u, scale(col, 0.22) + (255,))  # disc
    return im


def P(x, y):
    """64-unit coordinates (centre 32,32) to the 4x canvas."""
    return x * SS, y * SS


def poly(d, pts, fill=255):
    d.polygon([P(x, y) for x, y in pts], fill=fill)


def rot(pts, cx, cy, deg):
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    return [(cx + (x - cx) * ca - (y - cy) * sa, cy + (x - cx) * sa + (y - cy) * ca) for x, y in pts]


# ---------------------------------------------------------------- glyphs: a white mask and the holes cut into it


def katana():
    m = Image.new("L", (BIG, BIG), 0)
    d = ImageDraw.Draw(m)
    cx = cy = 32
    # Built pointing up, then turned 45 degrees: scabbard above the guard, hilt below.
    saya = [(28.6, 13.0), (30.4, 9.4), (35.4, 10.6), (35.4, 33.0), (28.6, 33.0)]
    tsuba = [(23.6, 33.6), (40.4, 33.6), (40.4, 38.0), (23.6, 38.0)]
    tsuka = [(29.2, 38.4), (34.8, 38.4), (34.8, 51.8), (33.4, 53.6), (30.6, 53.6), (29.2, 51.8)]
    for shape in (saya, tsuba, tsuka):
        poly(d, rot(shape, cx, cy, 45))
    cut = Image.new("L", (BIG, BIG), 0)
    dc = ImageDraw.Draw(cut)
    # Diamond wrapping on the hilt, and the mouth of the scabbard.
    for y in (42.0, 47.4):
        poly(dc, rot([(32, y - 2.0), (33.6, y), (32, y + 2.0), (30.4, y)], cx, cy, 45))
    poly(dc, rot([(28.6, 29.4), (35.4, 29.4), (35.4, 30.8), (28.6, 30.8)], cx, cy, 45))
    return m, cut


def mask():
    m = Image.new("L", (BIG, BIG), 0)
    d = ImageDraw.Draw(m)
    # Face: wide brow, narrowing to the jaw.
    face = [(16.5, 21.0), (20.5, 14.0), (27.5, 11.0), (36.5, 11.0), (43.5, 14.0), (47.5, 21.0), (47.5, 31.0),
            (44.5, 40.5), (39.0, 48.5), (32.0, 51.5), (25.0, 48.5), (19.5, 40.5), (16.5, 31.0)]
    poly(d, face)
    cut = Image.new("L", (BIG, BIG), 0)
    dc = ImageDraw.Draw(cut)
    # Broken off at the upper right: a jagged bite out of the brow.
    poly(dc, [(36.0, 8.0), (50.0, 8.0), (50.0, 29.0), (46.0, 26.0), (46.5, 22.0), (42.0, 20.5), (41.5, 16.5), (37.5, 15.0)])
    # A crack running down from the break.
    dc.line([P(38.5, 15.5), P(35.8, 20.0), P(37.0, 23.0)], fill=255, width=int(1.4 * SS))
    # Slanted eye holes, wide and mean.
    poly(dc, [(19.5, 23.5), (30.0, 27.0), (29.0, 32.5), (22.0, 30.5)])
    poly(dc, [(44.5, 23.5), (34.0, 27.0), (35.0, 32.5), (42.0, 30.5)])
    # Mouth: a dark band with the teeth left standing in it.
    poly(dc, [(22.5, 37.5), (41.5, 37.5), (39.5, 44.5), (24.5, 44.5)])
    teeth = Image.new("L", (BIG, BIG), 0)
    dt = ImageDraw.Draw(teeth)
    for x in (24.0, 28.5, 33.0, 37.5):
        poly(dt, [(x, 37.5), (x + 3.0, 37.5), (x + 1.5, 41.6)])
    for x in (25.75, 30.25, 34.75):
        poly(dt, [(x + 0.5, 44.5), (x + 2.0, 40.4), (x + 3.5, 44.5)])
    cut = ImageChops.subtract(cut, teeth)
    return m, cut


def quincy():
    m = Image.new("L", (BIG, BIG), 0)
    d = ImageDraw.Draw(m)
    cx, cy = 32, 33.0
    # Each arm widens towards a flat end, like a cross pattee with five arms.
    arm = [(30.4, cy), (28.0, 14.2), (36.0, 14.2), (33.6, cy)]
    for k in range(5):
        poly(d, rot(arm, cx, cy, k * 72))
    r = 5.6
    d.ellipse((*P(cx - r, cy - r), *P(cx + r, cy + r)), fill=255)
    cut = Image.new("L", (BIG, BIG), 0)
    dc = ImageDraw.Draw(cut)
    r = 2.4
    dc.ellipse((*P(cx - r, cy - r), *P(cx + r, cy + r)), fill=255)
    return m, cut


def torii():
    m = Image.new("L", (BIG, BIG), 0)
    d = ImageDraw.Draw(m)
    # Kasagi: the top beam, ends swept up.
    poly(d, [(15.0, 16.5), (20.0, 18.6), (44.0, 18.6), (49.0, 16.5), (48.0, 22.0), (16.0, 22.0)])
    # Nuki: the second beam.
    poly(d, [(18.5, 26.5), (45.5, 26.5), (45.5, 30.0), (18.5, 30.0)])
    # Gakuzuka: the short post between them.
    poly(d, [(30.3, 21.5), (33.7, 21.5), (33.7, 27.0), (30.3, 27.0)])
    # Hashira: two posts, slightly leaning in.
    poly(d, [(21.2, 21.5), (25.4, 21.5), (26.0, 49.0), (20.6, 49.0)])
    poly(d, [(38.6, 21.5), (42.8, 21.5), (43.4, 49.0), (38.0, 49.0)])
    return m, Image.new("L", (BIG, BIG), 0)


def rect(d, x0, y0, x1, y1, fill=255):
    d.rectangle((*P(x0, y0), *P(x1, y1)), fill=fill)


def blank():
    return Image.new("L", (BIG, BIG), 0)


def palace():
    m, cut = blank(), blank()
    d, dc = ImageDraw.Draw(m), ImageDraw.Draw(cut)
    # Upper roof with swept ends, and the small upper storey under it.
    poly(d, [(19.0, 22.0), (24.0, 17.0), (40.0, 17.0), (45.0, 22.0), (42.0, 23.2), (22.0, 23.2)])
    poly(d, [(29.0, 13.6), (35.0, 13.6), (36.0, 17.2), (28.0, 17.2)])   # ridge
    rect(d, 25.0, 23.0, 39.0, 29.0)
    # Lower roof, wider, and the wall below it.
    poly(d, [(13.5, 33.6), (20.0, 28.4), (44.0, 28.4), (50.5, 33.6), (46.5, 35.0), (17.5, 35.0)])
    rect(d, 19.0, 34.8, 45.0, 47.0)
    # Gate, windows, and a dark line under each roof so the tiers read apart.
    rect(dc, 28.6, 38.6, 35.4, 47.2)
    rect(dc, 22.0, 38.6, 25.4, 42.0)
    rect(dc, 38.6, 38.6, 42.0, 42.0)
    rect(dc, 30.2, 24.6, 33.8, 27.6)
    return m, cut


def shop():
    m, cut = blank(), blank()
    d, dc = ImageDraw.Draw(m), ImageDraw.Draw(cut)
    poly(d, [(18.0, 15.5), (46.0, 15.5), (50.5, 22.5), (13.5, 22.5)])   # eave
    rect(d, 18.0, 22.0, 46.0, 46.5)                                      # front
    rect(dc, 21.0, 17.6, 43.0, 20.6)                                     # the sign board, dark
    rect(dc, 21.5, 27.0, 42.5, 46.8)                                     # doorway
    noren = blank()
    dn = ImageDraw.Draw(noren)
    for x0 in (21.5, 29.8, 38.1):                                        # three curtain panels, gaps wide enough to read
        rect(dn, x0, 27.0, x0 + 4.4, 35.0)
    cut = ImageChops.subtract(cut, noren)
    return m, cut


def house():
    m, cut = blank(), blank()
    d, dc = ImageDraw.Draw(m), ImageDraw.Draw(cut)
    poly(d, [(13.0, 32.0), (32.0, 14.0), (51.0, 32.0), (47.0, 32.0), (32.0, 18.6), (17.0, 32.0)])  # roof, eaves out
    poly(d, [(20.5, 30.5), (32.0, 19.8), (43.5, 30.5), (43.5, 47.0), (20.5, 47.0)])             # walls and gable
    rect(dc, 28.4, 35.0, 35.6, 47.2)                                     # door
    rect(dc, 30.2, 25.4, 33.8, 29.0)                                     # gable window
    return m, cut


def dome():
    m, cut = blank(), blank()
    d, dc = ImageDraw.Draw(m), ImageDraw.Draw(cut)
    d.chord((*P(21.0, 21.0), *P(43.0, 45.0)), 180, 360, fill=255)       # round dome, top at y 21, base at y 33
    rect(d, 21.0, 34.8, 43.0, 46.0)                                      # the base, as wide as the dome
    for x0 in (15.0, 49.0):                                              # two free-standing pillars with pointed tops
        x1 = x0 + 3.4 if x0 < 30 else x0 - 3.4
        poly(d, [(x0, 42.0), (x0, 27.0), ((x0 + x1) / 2, 22.5), (x1, 27.0), (x1, 42.0)])
    rect(dc, 29.6, 38.6, 34.4, 46.2)                                     # door
    return m, cut


def tower():
    m, cut = blank(), blank()
    d, dc = ImageDraw.Draw(m), ImageDraw.Draw(cut)
    rect(d, 24.0, 13.5, 40.0, 21.0)                                      # crown
    poly(d, [(26.0, 21.0), (38.0, 21.0), (36.5, 24.0), (27.5, 24.0)])   # corbel under it
    rect(d, 27.5, 23.5, 36.5, 46.0)                                      # shaft
    rect(d, 23.5, 44.0, 40.5, 49.5)                                      # footing
    for x0 in (27.2, 33.6):                                              # crenels in the crown
        rect(dc, x0, 13.0, x0 + 3.2, 16.2)
    for y0 in (27.0, 35.0):                                              # slit windows
        rect(dc, 30.8, y0, 33.2, y0 + 4.6)
    return m, cut


def warehouse():
    m, cut = blank(), blank()
    d, dc = ImageDraw.Draw(m), ImageDraw.Draw(cut)
    poly(d, [(16.5, 25.5), (16.5, 17.5), (27.0, 25.0), (27.0, 17.5), (37.5, 25.0), (37.5, 17.5), (48.0, 25.5)])  # sawtooth roof
    rect(d, 16.5, 25.0, 47.5, 46.0)
    rect(dc, 21.5, 30.0, 42.5, 46.2)                                     # roller door opening
    slats = blank()
    ds = ImageDraw.Draw(slats)
    for y0 in (32.0, 37.2, 42.4):                                        # the door's slats, left white, wide gaps
        rect(ds, 23.0, y0, 41.0, y0 + 2.6)
    cut = ImageChops.subtract(cut, slats)
    return m, cut


GLYPHS = {"soul_society": palace, "dojos": katana, "shops": shop, "villages": house, "shrines": torii,
          "las_noches": dome, "towers": tower, "dens": mask, "quincy": quincy, "hideouts": warehouse}


def icon(name):
    col = rgb(GROUPS[name])
    im = badge(col)
    shape, cut = GLYPHS[name]()
    glyph = ImageChops.subtract(shape, cut)
    # Dark edge round the glyph, about one icon pixel wide.
    edge = glyph.filter(ImageFilter.MaxFilter(2 * SS + 1))
    im.paste(Image.new("RGBA", (BIG, BIG), scale(col, 0.1) + (255,)), (0, 0), edge)
    im.paste(Image.new("RGBA", (BIG, BIG), WHITE), (0, 0), glyph)
    # Holes show the dark disc colour, a little deeper than the background.
    hole = ImageChops.multiply(cut, shape)
    im.paste(Image.new("RGBA", (BIG, BIG), scale(col, 0.12) + (255,)), (0, 0), hole)
    return im.resize((SIZE, SIZE), Image.LANCZOS)


def write(im, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path, optimize=False)
    path.with_name(path.name + ".mcmeta").write_text(json.dumps({"texture": {"blur": True, "clamp": True}}) + "\n", encoding="utf-8")


def sheet(icons):
    ua = []
    for n in ("jjk", "titans", "lairs", "ruins", "altars"):
        f = UA / f"place_{n}.png"
        if f.exists():
            ua.append((n, Image.open(f).convert("RGBA")))
    row = ua + list(icons.items())
    cell = 24 * 8 + 16
    w = len(row) * cell + 16
    out = Image.new("RGBA", (w, 64 + 16 + 48 + 16 + cell + 24), (16, 18, 28, 255))
    d = ImageDraw.Draw(out)
    for i, (n, im) in enumerate(row):
        x = 16 + i * cell
        out.alpha_composite(im, (x, 8))                                     # 1x, native 64
        big = im.resize((39, 39), Image.BILINEAR)                           # the team map at GUI scale 3
        out.alpha_composite(big, (x, 88))
        small = im.resize((24, 24), Image.BILINEAR)                         # the minimap
        out.alpha_composite(small, (x + 48, 96))
        out.alpha_composite(small.resize((24 * 8, 24 * 8), Image.NEAREST), (x, 144))  # 8x of the minimap size
        d.text((x, 144 + 24 * 8 + 4), n, fill=(200, 200, 210, 255))
    SHEET.parent.mkdir(parents=True, exist_ok=True)
    out.save(SHEET)


def main():
    icons = {}
    for name in GROUPS:
        im = icon(name)
        icons[name] = im
        write(im, OUT / f"{name}.png")
        write(im, OUT / "journeymap" / f"{name}.png")
    sheet(icons)
    print(f"Wrote {len(icons)} place icons to {OUT} and the sheet {SHEET}")


if __name__ == "__main__":
    main()
