"""Preview sheets of VFX pass 5 (vfx_pass5.py): the charges, and the moves that had stand-ins.

    python ModSource/tools/vfx/preview_pass5.py            # both sheets
    python ModSource/tools/vfx/preview_pass5.py charges    # one of them
    python ModSource/tools/vfx/preview_pass5.py moves
    python ModSource/tools/vfx/preview_pass5.py trails

Writes Design/sheets/vfx_charges.png, vfx_moves_pass5.png and vfx_cero_trail.png. One row per kind, set up the way Combat
plays it, at the ticks that matter. A charge is drawn at its authored pace (20 ticks of wind-up, release on 20); in
the game the wind-up is stretched to the move's own (8 to 30 ticks) and rides the caster's hand. Uses the offline
previewer's simulation (preview_vfx.Sim), so it reads exactly the definitions the game is generated from.
"""
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_vfx  # noqa: E402
import preview_vfx as pv  # noqa: E402
from preview_hollow import frames  # noqa: E402

SHEETS = pv.SHEETS
TILE = 150
COLS = 7
HAND = (0, 1.42, 0.9)       # a standing caster's charge point: an arm's length along the look, under the eyes
CHEST = 1.1
CT = [0, 5, 10, 15, 19, 20, 22]          # charge frames: the build, the stillness, the release

CHARGES = [
    ("CERO_CHARGE", "Cero (Hollow, masked Soul Reaper, mobs)", dict(at=HAND, dir=(0, 0, 1), cam=3.2), CT),
    ("GETSUGA_CHARGE", "Tensa Zangetsu's black Getsuga, colour TENSA_RED", dict(at=HAND, dir=(0, 0, 1), cam=3.2), CT),
    ("ICE_CHARGE", "Ryusenka, Sennen Hyoro; Hyorinmaru colour", dict(at=HAND, dir=(0, 0, 1), cam=3.0, color=0x7FD8FF), CT),
    ("FIRE_CHARGE", "Tenchi Kaijin; Ryujin Jakka colour", dict(at=HAND, dir=(0, 0, 1), cam=3.2, color=0xFF7A1A), CT),
    ("REISHI_CHARGE", "Licht Regen, Sankt Zwinger", dict(at=HAND, dir=(0, 0, 1), cam=3.4), CT),
    ("BRINGER_CHARGE", "Bringer (completed), El Directo, La Muerte", dict(at=HAND, dir=(0, 0, 1), cam=3.0), CT),
    ("KIDO_CHARGE", "Sokatsui (Sokatsui blue)", dict(at=HAND, dir=(0, 0, 1), cam=3.0), CT),
    ("RAIKOBEN_CHARGE", "Jakuho Raikoben", dict(at=HAND, dir=(0, 0, 1), cam=6.5), CT),
    ("HIKOTSU_TAIHO_CHARGE", "Hikotsu Taiho", dict(at=HAND, dir=(0, 0, 1), cam=4.0), CT),
    ("GRAN_REY_CERO_CHARGE", "Gran Rey Cero (30 ticks)", dict(at=HAND, dir=(0, 0, 1), cam=5.0), [0, 6, 12, 20, 27, 30, 31]),
]

MOVES = [
    ("KIDO_BYAKURAI", "eye, dir = to the end (24 blocks)", dict(at=(0, 1.62, 0), dir=(0, 0, 24), cam=12), [0, 1, 2, 3, 4, 6, 9]),
    ("SOKATSUI_WAVE", "feet, dir = flat look", dict(dir=(0, 0, 1), cam=9), [0, 1, 3, 5, 8, 12, 20]),
    ("KIDO_ROPE", "eye, dir = to the target's eyes (8 blocks)", dict(at=(0, 1.62, 0), dir=(0, 0, 8), cam=6), [0, 1, 2, 3, 5, 8, 13]),
    ("KIDO_BIND", "target middle, scale = height / 2 (0.9)", dict(at=(0, 0.9, 0), scale=0.9, cam=3.2), [0, 2, 4, 6, 8, 14, 24]),
    ("SEELE_SLASH", "chest, dir = look", dict(at=(0, CHEST, 0), dir=(0, 0, 1), cam=3), [0, 1, 2, 3, 4, 6, 8]),
    ("QUINCY_CAGE", "target middle, scale = height / 2 (0.9)", dict(at=(0, 0.9, 0), scale=0.9, cam=4), [0, 1, 2, 3, 5, 12, 24]),
    ("ZWINGER_MARK", "the spot, scale = radius / 2.5 (1.8)", dict(scale=1.8, cam=11), [0, 3, 6, 8, 12, 24, 40]),
    ("ZWINGER_PULSE", "4 above the spot, dir = down, scale 1.8", dict(at=(0, 4, 0), dir=(0, -1, 0), scale=1.8, cam=11),
     [0, 1, 2, 3, 4, 6, 10]),
    ("HOLLOW_ROAR", "mouth, dir = look", dict(at=(0, 1.5, 0), dir=(0, 0, 1), cam=8), [0, 1, 2, 4, 6, 9, 14]),
    ("CERO_DOBLE_OPEN", "mouth, dir = look", dict(at=(0, 1.6, 0.6), dir=(0, 0, 1), cam=2.6), [0, 1, 2, 4, 7, 11, 16]),
    ("DIRTY_BOOTS", "feet, scale = radius / 3 (1.33)", dict(scale=1.33, cam=8), [0, 1, 2, 4, 7, 12, 22]),
    ("EL_DIRECTO", "eye, dir = look (12 blocks)", dict(at=(0, 1.62, 0), dir=(0, 0, 1), cam=9), [0, 1, 2, 3, 4, 6, 9]),
    ("FULLBRING_IMPACT", "the hit, dir = travel", dict(at=(0, 1.2, 0), dir=(0, 0, 1), cam=3), [0, 1, 2, 3, 4, 6, 9]),
    ("LA_MUERTE", "the spot, scale = radius / 2.5 (1.4)", dict(scale=1.4, cam=10), [0, 1, 2, 4, 7, 12, 24]),
    ("JUJISHO_CUT", "2 ahead of the chest, dir = look (first cut)", dict(at=(0, CHEST, 2), dir=(0, 0, 1), cam=5),
     [0, 1, 2, 3, 5, 8, 12]),
]


# a Cero flies 2 blocks a tick; the previewer moves a shot by dir length x scale, so dir = 2 / scale
TRAILS = [
    ("CERO_TRAIL", "Hollow Cero, Shikai (size 1)", dict(at=(0, CHEST, 0), dir=(0, 0, 2.0), cam=9), [2, 4, 6, 8, 10, 12, 14]),
    ("CERO_TRAIL", "Hollow Cero, Bankai stage (size 1.95)", dict(at=(0, CHEST, 0), dir=(0, 0, 2 / 1.95), scale=1.95, cam=13),
     [2, 4, 6, 8, 10, 12, 14]),
    ("CERO_TRAIL", "mob green Cero (size 1)", dict(at=(0, CHEST, 0), dir=(0, 0, 2.0), color=0x3CFF6A, cam=9),
     [2, 4, 6, 8, 10, 12, 14]),
    ("GRAN_REY_CERO_TRAIL", "Gran Rey Cero (size 2.4)", dict(at=(0, CHEST, 0), dir=(0, 0, 2 / 2.4), scale=2.4, cam=16),
     [2, 4, 6, 8, 10, 12, 14]),
]


def sheet(name, title, rows):
    effects, palette, sprite_frames, _ = gen_vfx.load()
    by = {e["kind"]: e for e in effects}
    head = 16
    out = Image.new("RGB", (COLS * TILE + 8, 22 + len(rows) * (TILE + head)), (12, 12, 16))
    pv.label(out, title, (4, 4), (255, 220, 140))
    for r, (kind, caption, setup, ticks) in enumerate(rows):
        eff = by[kind]
        y0 = 22 + r * (TILE + head)
        imgs, sim = frames(eff, palette, sprite_frames, setup, ticks)
        extra = ", release at %d" % eff["charge"] if eff.get("charge") else ""
        pv.label(out, "%s  (%d t, %s%s)  -  %s   peak %d parts" % (kind, eff["length"], eff["budget"], extra, caption,
                                                                    sim.peak_parts), (4, y0 + 2), (230, 230, 230))
        for i, t in enumerate(ticks):
            im, _ = imgs[t]
            x = i * TILE
            out.paste(im, (x, y0 + head))
            pv.label(out, "t=%d" % t, (x + 3, y0 + head + 2))
    os.makedirs(SHEETS, exist_ok=True)
    path = os.path.join(SHEETS, name + ".png")
    out.save(path)
    print("wrote", os.path.relpath(path, gen_vfx.ROOT))


def main(which):
    if not which or "charges" in which:
        sheet("vfx_charges", "Charges (pass 5): authored pace, 20 ticks of wind-up, release on 20 (Gran Rey Cero 30). "
                             "In game: stretched to the move's wind-up, riding the caster's hand.", CHARGES)
    if not which or "trails" in which:
        sheet("vfx_cero_trail", "Ceros in flight (pass 5): the camera rides with the shot; 2 blocks a tick.", TRAILS)
    if not which or "moves" in which:
        sheet("vfx_moves_pass5", "Moves with their own effect (pass 5), set up as Combat plays them.", MOVES)


if __name__ == "__main__":
    main(set(sys.argv[1:]))
