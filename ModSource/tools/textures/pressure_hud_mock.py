"""Mock-ups of the spiritual pressure readout (Design/Expansion.md section 24), for the owner to judge before playing.

    python ModSource/tools/textures/pressure_hud_mock.py

Reads the icons written by pressure_glyphs.py and the vanilla font sheet from References/ (read only, used to set the
words the way the game does; nothing is copied into the mod). Writes ToTest/shots/pressure_hud/:
  v4_flames.png    the six flames side by side: 1x, 4x with their words, over heads, and as crosshair markers
  v4_marker.png    crosshair marker on a Far stronger being, small flames over three other beings
  v4_goggles.png   the Reiatsu Goggles panel on an Overwhelming being, with its aura flame
  v4_weaker.png    goggles on a weaker being
(Older v3_* pictures there are the rejected burst / ring / seal shapes.)
Layout numbers follow client/hud/PressureHud.java and GogglesHud.java (GUI scale 3, 1280 x 720).
"""
import os

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.dirname(os.path.dirname(HERE))
ROOT = os.path.dirname(MOD)
ICON_DIR = os.path.join(MOD, "src", "main", "resources", "assets", "bleachmod", "textures", "gui", "pressure")
FONT = os.path.join(ROOT, "References", "ModdingDocs", "minecraft-sources-26.3", "assets", "minecraft", "textures",
                    "font", "ascii.png")
OUT = os.path.join(ROOT, "ToTest", "shots", "pressure_hud")

STYLE = "flame"            # PressureHud.ICON_STYLE
STYLES = ["flame", "burst", "ring", "seal"]
S = 3                      # GUI scale
W, H = 1280, 720
GW, GH = W // S, H // S    # GUI size
TEXT_SCALE = 0.75
REL_COLOR = [0x9CC0DE, 0xE8EEF4, 0xF2D25A, 0xF0A040, 0xF06A3C, 0xF03A44]
WORDS = ["Weaker than you", "Even with you", "Stronger than you", "Far stronger than you", "Crushing pressure",
         "Overwhelming pressure"]
TEAL, NAME, TRACK, BACK = 0x3FE0CF, 0xE8F4F4, 0x1E3A40, 0x05141A

ICONS = {s: [Image.open(os.path.join(ICON_DIR, f"{s}_{i}.png")).convert("RGBA") for i in range(6)] for s in STYLES}


def rgb(c, a=255):
    return ((c >> 16) & 255, (c >> 8) & 255, c & 255, a)


# ------------------------------------------------------------------ the vanilla bitmap font, set as the game sets it
_sheet = Image.open(FONT).convert("RGBA")
_glyphs = {}


def glyph(ch):
    if ch in _glyphs:
        return _glyphs[ch]
    if ch == "·":  # the middle dot lives in another font sheet: one pixel at mid height
        g = Image.new("RGBA", (8, 8), (0, 0, 0, 0))
        g.putpixel((0, 3), (255, 255, 255, 255))
        _glyphs[ch] = (g, 2)
        return _glyphs[ch]
    code = ord(ch)
    gx, gy = (code % 16) * 8, (code // 16) * 8
    g = _sheet.crop((gx, gy, gx + 8, gy + 8))
    width = 0
    for x in range(8):
        if any(g.getpixel((x, y))[3] > 0 for y in range(8)):
            width = x + 1
    if ch == " ":
        width = 3
    _glyphs[ch] = (g, width + 1)
    return _glyphs[ch]


def text_width(s):
    return sum(glyph(c)[1] for c in s)


def draw_text(img, s, gx, gy, color, scale=TEXT_SCALE, alpha=255):
    """Text at GUI (gx, gy) with the game's drop shadow, scaled like ReiatsuHud.text."""
    w = text_width(s) + 1
    layer = Image.new("RGBA", (w * S, 9 * S), (0, 0, 0, 0))
    for off, col in (((1, 1), tuple(v // 4 for v in rgb(color)[:3]) + (alpha,)), ((0, 0), rgb(color, alpha))):
        x = 0
        for c in s:
            g, adv = glyph(c)
            big = Image.new("RGBA", (8 * S, 8 * S), col)
            layer.paste(big, ((x + off[0]) * S, off[1] * S), g.split()[3].resize((8 * S, 8 * S), Image.NEAREST))
            x += adv
    layer = layer.resize((round(layer.width * scale), round(layer.height * scale)), Image.NEAREST)
    img.alpha_composite(layer, (round(gx * S), round(gy * S)))


def icon(img, rel, gx, gy, texel=S, alpha=1.0, style=STYLE):
    ic = ICONS[style][rel].resize((16 * texel, 16 * texel), Image.NEAREST)
    if alpha < 1:
        ic.putalpha(ic.split()[3].point(lambda v: int(v * alpha)))
    img.alpha_composite(ic, (round(gx * S), round(gy * S)))


def fill(img, x0, y0, x1, y1, color, alpha=255):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).rectangle((x0 * S, y0 * S, x1 * S - 1, y1 * S - 1), fill=rgb(color, alpha))
    img.alpha_composite(layer)


# ------------------------------------------------------------------ a plain stand-in scene (no game art)
def scene(w=W, h=H):
    img = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(img)
    for y in range(h):
        t = y / h
        if y < h * 0.55:
            c = (int(40 + 40 * t), int(52 + 50 * t), int(78 + 50 * t))
        else:
            c = (int(70 - 30 * t), int(62 - 20 * t), int(48 - 15 * t))
        d.line((0, y, w, y), fill=c + (255,))
    for x in range(0, w, 48):  # floor boards
        d.line((x, int(h * 0.55), x - 200 + x // 3, h), fill=(52, 44, 34, 255), width=3)
    return img


def being(img, gx, gy_feet, height_gui, width_gui, color=(24, 26, 34)):
    """A dark stand-in silhouette (feet at gy_feet); returns its head-top GUI y."""
    d = ImageDraw.Draw(img)
    top = gy_feet - height_gui
    d.rectangle(((gx - width_gui / 2) * S, top * S, (gx + width_gui / 2) * S, gy_feet * S), fill=color + (255,))
    d.rectangle(((gx - width_gui / 3) * S, (top - width_gui * 0.7) * S, (gx + width_gui / 3) * S, top * S),
                fill=color + (255,))
    return top - width_gui * 0.7


def crosshair(img, cx=None, cy=None):
    cx = W // 2 if cx is None else cx
    cy = H // 2 if cy is None else cy
    d = ImageDraw.Draw(img)
    d.rectangle((cx - 1, cy - 4 * S, cx + 1, cy + 4 * S), fill=(235, 235, 235, 255))
    d.rectangle((cx - 4 * S, cy - 1, cx + 4 * S, cy + 1), fill=(235, 235, 235, 255))


def overhead(img, rel, gx, head_gy, texel, alpha, style=STYLE):
    size = 16 * texel / S
    icon(img, rel, gx - size / 2, head_gy - 2 - size, texel, alpha, style)


def marker_line(img, rel, text, y, cx=GW // 2, style=STYLE):
    tw = text_width(text) * TEXT_SCALE
    x = cx - round(18 + tw) // 2
    icon(img, rel, x, y, style=style)
    draw_text(img, text, x + 18, y + (16 - 9 * TEXT_SCALE) / 2 + 1, REL_COLOR[rel])


MARKER_TOP = GH // 2 + 9 + 7  # crosshair gap + the attack indicator row


def goggles_panel(img, rel, name, theirs):
    """GogglesHud.renderReadout: the aura flame left, then name, reading line and one bar; flame base on the bar."""
    pad, line, bar_w, bar_h, icon_w = 3, 7, 56, 2, 16 + 3
    reading = f"{theirs} · {WORDS[rel]}"
    text_w = icon_w + max(max(text_width(name), text_width(reading)) * TEXT_SCALE, bar_w)
    inner_w = round(text_w)
    inner_h = 2 * line + 2 + bar_h
    w, h = inner_w + pad * 2 + 1, inner_h + pad * 2
    x0, y0 = GW // 2 + 12, GH // 2 + 4 - h
    fill(img, x0, y0, x0 + w, y0 + h, BACK, int(0.62 * 255))
    fill(img, x0, y0, x0 + 1, y0 + h, TEAL, int(0.9 * 255))
    left = x0 + 1 + pad
    tx, ty = left + icon_w, y0 + pad
    draw_text(img, name, tx, ty, NAME)
    draw_text(img, reading, tx, ty + line, REL_COLOR[rel])
    by = ty + 2 * line + 1
    fill(img, tx, by, tx + bar_w, by + bar_h, TRACK)
    fill(img, tx, by, tx + round(bar_w * min(1, theirs / 80)), by + bar_h, REL_COLOR[rel])
    icon(img, rel, left, by + bar_h - 16 + 1)


def save(img, name):
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, name)
    img.convert("RGB").save(path)
    print("wrote", os.path.relpath(path, ROOT))


def flames_sheet():
    """All six flames side by side: 1x, 4x with words, over heads in a scene, and as crosshair markers."""
    sheet = Image.new("RGBA", (W, 790), (30, 33, 40, 255))
    draw_text(sheet, "1x (actual pixels)", 10 / S, 10 / S, 0xFFFFFF, scale=0.75)
    for i in range(6):
        sheet.alpha_composite(ICONS[STYLE][i], (20 + i * 30, 36))
    draw_text(sheet, "4x", 10 / S, 66 / S, 0xFFFFFF, scale=0.75)
    for i in range(6):
        x = 60 + i * 200
        sheet.alpha_composite(ICONS[STYLE][i].resize((64, 64), Image.NEAREST), (x, 62))
        draw_text(sheet, WORDS[i], (x - 20) / S, (130 + (i % 2) * 22) / S, REL_COLOR[i], scale=0.75)
    # over heads: six beings, the flame at three quarters size (2 screen pixels per texture pixel at GUI scale 3)
    spot = scene(W, 260)
    for i in range(6):
        gx = (100 + i * 200) / S
        head = being(spot, gx, 230 / S, 30, 12)
        overhead(spot, i, gx, head, 2, 1.0)
    draw_text(spot, "over heads, up close", 10 / S, 8 / S, 0xFFFFFF, scale=0.75)
    sheet.alpha_composite(spot, (0, 190))
    # crosshair markers, as drawn under the crosshair (full size, words in the same colour)
    spot = scene(W, 320)
    for i in range(6):
        cx = (320 + (i % 2) * 640) / S
        y = (30 + (i // 2) * 95) / S
        marker_line(spot, i, WORDS[i], y, cx=cx)
    draw_text(spot, "under the crosshair", 10 / S, 8 / S, 0xFFFFFF, scale=0.75)
    sheet.alpha_composite(spot, (0, 465))
    save(sheet, "v4_flames.png")


def main():
    flames_sheet()

    # Marker on the looked-at being; small flames over three others (near, middle, far and fading).
    img = scene()
    being(img, GW // 2, GH // 2 + 40, 52, 16)
    h1 = being(img, 90, GH * 0.62, 34, 12)
    h2 = being(img, 330, GH * 0.58, 22, 8)
    h3 = being(img, 372, GH * 0.56, 12, 5)
    overhead(img, 2, 90, h1, 2, 1.0)        # Stronger, 7 blocks: three quarters size
    overhead(img, 5, 330, h2, 2, 1.0)       # Overwhelming, 13 blocks
    overhead(img, 4, 372, h3, 1, 0.55)      # Crushing, 21 blocks: smaller, fading
    crosshair(img)
    marker_line(img, 3, WORDS[3], MARKER_TOP)
    save(img, "v4_marker.png")

    # Goggles on Urahara: the panel, with his aura flame, replaces the marker and his over-head flame.
    img = scene()
    being(img, GW // 2 - 6, GH // 2 + 40, 52, 16)
    h1 = being(img, 90, GH * 0.62, 34, 12)
    overhead(img, 2, 90, h1, 2, 1.0)
    crosshair(img)
    goggles_panel(img, 5, "Kisuke Urahara", 80)
    save(img, "v4_goggles.png")

    # Goggles on a weaker being.
    img = scene()
    being(img, GW // 2 - 6, GH // 2 + 30, 26, 12)
    crosshair(img)
    goggles_panel(img, 0, "Fishbone D", 8)
    save(img, "v4_weaker.png")


if __name__ == "__main__":
    main()
