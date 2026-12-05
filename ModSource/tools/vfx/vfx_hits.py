"""Empowered hits: the small mark of a melee swing that spends energy ("Reiatsu Empowered Hits", key R in the pack).

Imported at the bottom of vfx_defs.py. One VfxKind, EMPOWERED_HIT, with a look per role. The role travels as the
LENGTH of the direction passed to Vfx.play (the direction itself is the hit's, eye to target); VfxKind.HIT_* name the
lengths and VfxTimeline.graphFor picks the graph:

    1  Soul Reaper          EMPOWERED_HIT            the player's own spirit colour ($c)
    2  Soul Reaper, masked  EMPOWERED_HIT_MASKED     black-red core, red edge
    3  Quincy               EMPOWERED_HIT_QUINCY     pale blue-white
    4  Fullbringer          EMPOWERED_HIT_BRINGER    green
    5  (Hollow, reserved)   plays EMPOWERED_HIT until its own look is built (dark red, a bone-white rim)

Sized like Upgrade Arsenal's cursed-energy punch: at scale 1 about four fifths of a block across, gone in 6 to 8
ticks. The combat lane plays it at scale STRIKE_VFX_BASE + bonus * STRIKE_VFX_PER_BONUS (about 0.55 to 0.9), at the
surface of the target facing the attacker. Every hit has the same skeleton, in the order the eye takes it in:

    flare    a tight hot point at the contact, two ticks of white
    mark     the role's own cut shape (nick, five-point cross, hexagon), flat across the hit direction
    ring     one thin shock ring facing along the hit
    streaks  a few short sparks thrown on through the target

Not a big moment: no flash, no screen treatment, no FOV, no hit-stop (VfxMoment.tier is -1 for it), and only a
hair of shake for whoever stands right next to the contact. No sound: the combat lane plays the hit's sound itself.
Nothing here uses the direction's length (no lines with a negative far end, no beams, not moving), because it
carries the role.
"""
from vfx_defs import P, M, E
from vfx_releases import shake

HITS_LENGTH = 8


def _flare(col="$c", core="WHITE", size=0.22, glow_core=True):
    """The contact: a coloured bloom that pops and shrinks, and a hard white (or black) pin at its heart."""
    return [P(t=(0, 1), spr="GLOW", fr=0, life=3, size=(size, size * 1.8, "OUT_CUBIC"), col=col, a=(0.9, 0, 0.6),
              glow=True),
            P(t=(0, 1), spr="GLOW", fr=1, life=4, size=(size * 0.85, size * 0.25, "IN_CUBIC"), col=core,
              a=(1, 0, 0.4), glow=glow_core),
            P(t=(0, 1), spr="BURST", fr="age", life=5, size=(size * 0.6, size * 1.6, "OUT_CUBIC"), col=("WHITE", col),
              a=(1, 0, 0.45), glow=True, roll=(True, 0, 0))]


def _ring(r=0.58, lead="$cl", trail="$cd", w=0.06, life=6, alpha=0.85, blend=False):
    """The thin shock ring, its plane across the hit direction."""
    return M("ring", t=0, r=(0.08, r), w=w, life=life, ease="OUT_CUBIC", normal=True, col=(lead, "NONE", trail),
             alpha=alpha, blend=blend)


def _streaks(n=7, col=("WHITE", "$c"), cone=55, speed=(0.18, 0.34), life=(3, 6), size=0.11, sec=False):
    """Short sparks thrown on along the swing, through and past the target."""
    return P(t=(0, 1), n=n, spr="SPARK", fr="rand", shape=("cone", 0, 0.05), cone=cone, v=(0, 0), vf=speed,
             drag=0.8, life=life, size=(size, size * 0.3, "LINEAR"), col=col, a=(1, 0, 0.5), glow=True, fc="vel",
             sec=sec)


def _hair():
    """A hair of shake for whoever stands within a few blocks of the contact; nothing at all for anyone farther."""
    return shake(0, 0.3, r=5, life=2)


HITS = [
    E("EMPOWERED_HIT", HITS_LENGTH, "SMALL", "SHIKAI_PALE",
      doc="an empowered Soul Reaper hit (direction length = the role, see VfxKind.HIT_*): a flare in the player's "
          "spirit colour, a clean crescent nick across it like a sword's edge, a thin ring, a few sparks", layers=[
        _flare("$c"),
        # the nick: a blade's edge cut across the flare, at whatever angle the swing came in
        P(t=(0, 1), spr="HITMARK", fr=0, fc="plane", life=5, size=(0.26, 0.36, "OUT_CUBIC"), col=("WHITE", "$c"),
          a=(1, 0, 0.5), glow=True, roll=(True, 0, 0)),
        _ring(),
        _streaks(),
        P(t=(1, 2), n=2, spr="STREAK", fr=1, shape=("sphere", 0, 0.05), v=(0.22, 0.32), drag=0.75, life=3,
          size=(0.2, 0.06, "LINEAR"), col=("WHITE", "$c"), a=(0.8, 0, 0.6), glow=True, fc="vel", sec=True),
        _hair(),
    ]),
    E("EMPOWERED_HIT_MASKED", HITS_LENGTH, "SMALL", "HOLLOW_RED",
      doc="(variant) an empowered hit with the Hollow mask on: the same nick and ring, a black core with a red edge",
      layers=[
        # red rim (additive) under a black heart (alpha-blended): additive light cannot be black
        P(t=(0, 1), spr="GLOW", fr=0, life=4, size=(0.24, 0.4, "OUT_CUBIC"), col="$c", a=(0.85, 0, 0.6), glow=True),
        P(t=(0, 1), spr="GLOW", fr=0, life=4, size=(0.2, 0.3, "OUT_CUBIC"), col="BANKAI_BLACK", a=(0.9, 0, 0.6)),
        P(t=(0, 1), spr="GLOW", fr=1, life=5, size=(0.14, 0.05, "IN_CUBIC"), col="BANKAI_BLACK", a=(1, 0, 0.4)),
        P(t=(0, 1), spr="BURST", fr="age", life=5, size=(0.11, 0.28, "OUT_CUBIC"), col=("$c", "TENSA_RED"),
          a=(1, 0, 0.45), glow=True, roll=(True, 0, 0)),
        P(t=(0, 1), spr="HITMARK", fr=0, fc="plane", life=5, size=(0.26, 0.36, "OUT_CUBIC"), col=("$c", "TENSA_RED"),
          a=(1, 0, 0.5), glow=True, roll=(True, 0, 0)),
        _ring(lead="$c", trail="BANKAI_BLACK"),
        _streaks(col=("$c", "TENSA_RED")),
        # a breath of black Reiatsu where it struck
        P(t=(0, 2), n=1, spr="WISP", fr="age", shape=("sphere", 0, 0.06), vj=0.015, life=(6, 8),
          size=(0.16, 0.05, "IN_CUBIC"), col="BANKAI_BLACK", a=(0.8, 0, 0.5), sec=True),
        _hair(),
    ]),
    E("EMPOWERED_HIT_QUINCY", HITS_LENGTH, "SMALL", "QUINCY_WHITE",
      doc="(variant) an empowered Quincy hit (Blut Arterie): a pale blue-white flare, a small five-point cross "
          "flash, a thin ring, hard Reishi shards", layers=[
        _flare("$c", size=0.16),
        # the five-point cross, upright, snapping open and gone
        P(t=(0, 1), spr="HITMARK", fr=1, fc="plane", life=4, size=(0.14, 0.32, "OUT_CUBIC"), col=("WHITE", "$c"),
          a=(1, 0, 0.45), glow=True),
        _ring(r=0.38, lead="WHITE", trail="$c", w=0.04, life=5, alpha=0.75),
        # hard Reishi shards: faceted splinters flying on, point first
        P(t=(0, 1), n=5, spr="HITMARK", fr=3, shape=("cone", 0, 0.05), cone=60, v=(0, 0), vf=(0.14, 0.26),
          vj=0.03, drag=0.82, life=(5, 7), size=(0.08, 0.05, "LINEAR"), col=("WHITE", "$c"), a=(1, 0, 0.4),
          glow=True, fc="vel"),
        P(t=(1, 2), n=2, spr="MOTE", fr=2, shape=("sphere", 0.05, 0.2), life=(4, 6), size=(0.06, 0.02, "LINEAR"),
          col=("WHITE", "$c"), a=(1, 0, 0.5), glow=True, sec=True),
        _hair(),
    ]),
    E("EMPOWERED_HIT_BRINGER", HITS_LENGTH, "SMALL", "FULLBRING_GREEN",
      doc="(variant) an empowered Fullbringer hit (Bringer strike): a green flare, a hexagonal ring, a quick "
          "Bringer Light skid behind the fist", layers=[
        _flare("$c", size=0.17),
        # the hexagon: the shock ring of a Fullbring is cut, not round; a second, smaller one turned half a side
        P(t=(0, 1), spr="HITMARK", fr=2, fc="plane", life=6, size=(0.1, 0.4, "OUT_CUBIC"), col=("$cl", "$c"),
          a=(1, 0, 0.55), glow=True),
        P(t=(1, 2), spr="HITMARK", fr=2, fc="plane", life=5, size=(0.08, 0.26, "OUT_CUBIC"), col=("$c", "$cd"),
          a=(0.7, 0, 0.5), glow=True, roll=(False, 30, 0), sec=True),
        # the skid: Bringer Light smeared back along the fist's path, toward the attacker, sliding off
        P(t=(0, 1), n=3, spr="STREAK", fr=1, shape=("line", 0, 0.04), l=(-0.55, 0.0), fc="dir", vf=(-0.05, -0.02),
          drag=0.8, life=(3, 5), size=(0.2, 0.08, "LINEAR"), col=("$cl", "$c"), a=(0.85, 0, 0.6), glow=True),
        _streaks(n=4, col=("$cl", "$c")),
        # square flecks of green light
        P(t=(1, 2), n=3, spr="MOTE", fr=1, shape=("sphere", 0.05, 0.2), vj=0.02, life=(4, 6),
          size=(0.05, 0.03, "LINEAR"), col=("$cl", "$c"), a=(1, 0, 0.5), glow=True, sec=True),
        _hair(),
    ]),
]

# Effects that exist only as variants (not VfxKinds), picked by VfxTimeline.graphFor.
HIT_VARIANTS = {"EMPOWERED_HIT_MASKED", "EMPOWERED_HIT_QUINCY", "EMPOWERED_HIT_BRINGER"}
