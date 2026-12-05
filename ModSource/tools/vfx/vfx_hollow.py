"""The Hollow path (Design/VFX.md "Hollow path: the effects it needs", Paths.md "Hollow (Arrancar)").

Imported at the bottom of vfx_defs.py. The path's look in one line: bone white and dried-blood red, hard edges, dry
sounds; nothing glows blue and nothing leaves an afterimage. The bone shapes (claw rake, Bala's star, plates, blades,
the horned half-helm, the chain link, the spine ridge, Sonido's body slices) are the 'hollowmark' sprite family drawn by
draw_particles.py.

Call shapes (position, direction, scale, colour) are on each VfxKind and in VFX.md. Two kinds carry a value in the
direction's length, as EMPOWERED_HIT carries its role:

    ENCROACHMENT    direction = up x the trial's progress (0 to 1); VfxTune.ENCROACH_MID / ENCROACH_LATE pick the
                    tighter, faster variants; length VfxKind.ENCROACHMENT_FAILED (2) = failed (the links fall)
    DEVOUR          direction = from the dead Hollow to the eater's chest, its length the distance (the motes 'home'
                    on that end point)

Big moments (VfxMoment.tier): REL_RESURRECCION at the Bankai tier (hit on tick 24), GRAN_REY_CERO_IMPACT at the
technique tier (hit on tick 2). Nothing else here is a moment: Lunge, Rend, Bala, Sonido and Hierro are used many times a
fight and stay small (no screen treatment except Sonido's 3-tick speed lines for the stepping player).
"""
from vfx_defs import P, M, E, hot, flash, sparks, dust_ring, ground_ring, decal, wisps
from vfx_releases import snd, scr, shake, fov, big, glint, gather, rising, T
from vfx_attacks import near_snd, impact_frame, debris
from vfx_hits import HITS_LENGTH, _ring, _streaks, _hair

HM = "HOLLOWMARK"
# hollowmark frames
CLAW, STAR, PLATE, ARM_BLADE, HELM, LINK, SPINE = 0, 1, 2, 3, 4, 5, 6
SLICES = (7, 8, 9, 10)


def _plate(t, fr, at, body, size, flip=False, life=22, grow=False, **kw):
    """One bone piece worn on the body (body frame: x right, y up, z forward), turned with it."""
    s0 = size * 0.15 if grow else size
    return P(t=(t, t + 1), spr=HM, fr=fr, body=body, flip=flip, at=at, life=life,
             size=(s0, size, "OUT_BACK" if grow else "LINEAR"), col=("HOLLOW_BONE", "HOLLOW_BONE"),
             a=(0.95, 0.0 if grow else 0.08, 0.08), bright=True, nofirst=True, **kw)


# the Resurreccion form's pieces: (frame, at, body yaw, size, flip)
FORM_PIECES = [
    (PLATE, (0.36, 1.42, 0.0), 30, 0.26, True),           # right shoulder
    (PLATE, (-0.36, 1.42, 0.0), -30, 0.26, False),        # left shoulder
    (ARM_BLADE, (0.4, 0.98, 0.05), 90, 0.3, True),        # right forearm blade
    (ARM_BLADE, (-0.4, 0.98, 0.05), 90, 0.3, False),      # left forearm blade
    (SPINE, (0.0, 1.15, -0.2), 90, 0.34, False),          # the spine ridge
    (HELM, (0.0, 1.72, 0.12), 0, 0.24, False),            # the half-helm with one horn
]


def _form_pieces():
    out = []
    for fr, at, yaw, size, flip in FORM_PIECES:
        out.append(_plate(0, fr, at, yaw, size, flip, life=5, grow=True, once=True))      # snaps on
        out.append(_plate(4, fr, at, yaw, size, flip, life=17, once=True))
        out.append(_plate(0, fr, at, yaw, size, flip, life=22, later=True))                # held
    return out


def _encroach(kind, doc, orbit, radius, rate, pulse=False):
    """The Broken Chain trial: three rusted links circling the chest, black motes drawn into one point on it."""
    return E(kind, 40, "MEDIUM", "CHAIN_RUST", doc=doc, layers=[
        P(t=(0, 1), n=3, spr=HM, fr=LINK, shape=("ring", radius, radius), even=0, orbit=(orbit, 0, 0), life=40,
          size=(0.2, 0.2, "LINEAR"), col=("$cl", "$c"), a=(1, 0.08, 0.08), bright=True, roll=(True, 0, orbit * 0.6)),
        P(t=(0, 36), rate=rate, spr="MOTE", fr=1, shape=("sphere", 0.55, 0.9), attract=0.09, drag=0.78, life=(7, 9),
          size=(0.06, 0.03, "LINEAR"), col=("CERO_BLACK", "BANKAI_BLACK"), a=(0.95, 0.2, 0.2)),
        P(t=(0, 40), every=4, n=1, spr="WISP", fr="age", shape=("sphere", 0.5, 0.7), attract=0.08, drag=0.8,
          life=(8, 10), size=(0.14, 0.04, "IN_CUBIC"), col="BANKAI_BLACK", a=(0.7, 0.2, 0.2), sec=True),
      ] + ([P(t=(0, 40), every=10, n=1, spr="GLOW", fr=0, life=6, size=(0.25, 0.1, "IN_CUBIC"), col="HOLLOW_RED",
             a=(0.5, 0, 0.6), glow=True, sec=True)] if pulse else []))


HOLLOW = [
    # ==================================================================================== beast stages
    E("HOLLOW_LUNGE", 12, "SMALL", "HOLLOW_RED",
      doc="Lunge: dust kicked up at the feet, a low dark-red streak along the leap with three bone scratches beside it, "
          "a landing scuff (direction length = the leap)", layers=[
        near_snd(0, "entity.goat.long_jump", 0.7, 0.7),
        P(t=(0, 1), n=5, spr="DUST", fr="age", shape=("ring", 0.2, 0.2), even=0, ground=True, v=(0.1, 0.14),
          vf=-0.08, drag=0.84, life=(9, 11), size=(0.16, 0.38, "OUT_CUBIC"), col="DUST", a=(0.5, 0.05, 0.7)),
        M("lash", t=0, r=(0, 0), w=0.14, life=6, reveal=1, at=(0, 0.35, 0), col=("$c", "CERO_RED", "BANKAI_BLACK"),
          band="SOFT", alpha=0.9),
        M("lash", t=0, r=(0, 0), w=0.025, life=5, reveal=1, at=(0.28, 0.2, 0), col=("HOLLOW_BONE", "WHITE", "NONE"),
          band="SOFT", alpha=0.95),
        M("lash", t=0, r=(0, 0), w=0.025, life=5, reveal=1, at=(-0.28, 0.25, 0), col=("HOLLOW_BONE", "WHITE", "NONE"),
          band="SOFT", alpha=0.95),
        M("lash", t=1, r=(0, 0), w=0.02, life=4, reveal=1, at=(0.1, 0.55, 0), col=("HOLLOW_BONE", "WHITE", "NONE"),
          band="SOFT", alpha=0.8, sec=True),
        # landing: a scuff and dust, gone in 8 to 10 ticks
        P(t=(1, 2), n=6, spr="DUST", fr="age", shape=("ring", 0.25, 0.25), even=0, end=True, ground=True,
          v=(0.1, 0.14), vf=0.1, drag=0.84, life=(8, 10), size=(0.18, 0.42, "OUT_CUBIC"), col="DUST",
          a=(0.5, 0.05, 0.7)),
        P(t=(1, 2), n=3, spr="SHARD", fr="rand", shape=("sphere", 0, 0.1), end=True, at=(0, 0.1, 0), v=(0.06, 0.12),
          vu=(0.1, 0.18), grav=0.04, drag=0.95, life=(8, 10), size=(0.05, 0.04, "LINEAR"), col="WHITE",
          a=(1, 0, 0.4), roll=(True, 0, 0.4), sec=True),
      ]),
    E("REND", 16, "SMALL", "HOLLOW_RED",
      doc="Rend: a glint at the drawn-back hand, then three broad bone-white claw arcs with dark-red trailing edges "
          "sweep 95 degrees; a big red claw rake hangs in the air, bone chips and a puff of dark-red mist fall from "
          "it (scale = reach / 3.5)", layers=[
        near_snd(1, T + "slash", 0.8, 0.65),
        glint(0, (0.4, 0.15, -0.25), 0.5, "HOLLOW_BONE", 3),
        # the three claws, side by side across the sweep (offset up the swing's plane), one tick apart in reach
        M("arc", t=2, r=(2.2, 2.2), w=0.2, span=95, sweep=3, life=10, at=(0, 0.3, -0.2), roll=(-18, 0),
          col=("HOLLOW_BONE", "WHITE", "HOLLOW_RED"), alpha=1.0),
        M("arc", t=2, r=(2.35, 2.35), w=0.22, span=95, sweep=3, life=10, at=(0, 0.0, -0.2), roll=(-18, 0),
          col=("HOLLOW_BONE", "WHITE", "HOLLOW_RED"), alpha=1.0),
        M("arc", t=2, r=(2.2, 2.2), w=0.2, span=95, sweep=3, life=10, at=(0, -0.3, -0.2), roll=(-18, 0),
          col=("HOLLOW_BONE", "WHITE", "HOLLOW_RED"), alpha=1.0),
        # the claw rake left hanging where the claws passed
        P(t=(4, 5), spr=HM, fr=CLAW, fc="plane", at=(0, 0, 1.7), life=12, size=(0.8, 1.05, "OUT_CUBIC"),
          col=("CERO_RED", "HOLLOW_RED"), a=(1, 0.05, 0.55), bright=True, roll=(False, 35, 0)),
        P(t=(4, 5), spr="GLOW", fr=0, at=(0, 0, 1.7), life=4, size=(0.7, 0.4, "IN_CUBIC"), col="HOLLOW_RED",
          a=(0.6, 0, 0.6), glow=True, sec=True),
        P(t=(3, 4), n=8, spr="SPARK", fr="rand", shape=("cone", 1.6, 2.0), cone=45, v=(0.1, 0.2), drag=0.85,
          life=(4, 8), size=(0.14, 0.04, "LINEAR"), col=("HOLLOW_BONE", "$c"), a=(1, 0, 0.5), glow=True, fc="vel"),
        # bone chips and a puff of dried-blood mist, falling off the rake
        P(t=(4, 5), n=4, spr="SHARD", fr="rand", shape=("sphere", 0, 0.35), at=(0, 0, 1.7), v=(0.04, 0.1),
          vu=(0.04, 0.1), grav=0.04, drag=0.94, life=(10, 14), size=(0.09, 0.06, "LINEAR"),
          col=("HOLLOW_BONE", "HOLLOW_BONE"), a=(1, 0, 0.3), bright=True, roll=(True, 0, 0.3), sec=True),
        P(t=(4, 5), n=3, spr="DUST", fr="age", shape=("sphere", 0, 0.3), at=(0, 0, 1.7), v=(0.02, 0.05), drag=0.9,
          life=(12, 16), size=(0.25, 0.6, "OUT_CUBIC"), col=("HOLLOW_RED", "CERO_BLACK"), a=(0.45, 0.05, 0.6),
          sec=True),
        M("light", t=2, life=6, r=(0, 3.0), alpha=0.45, grow=1, fx="point"),
        shake(2, 0.4, 4, 3),
      ]),

    # ==================================================================================== Bala
    E("BALA_TRAIL", 12, "SMALL", "CERO_RED", moving=True,
      doc="Bala in flight: a short hard bolt, a white core in a red shell, its tail tapering behind; a flat ring at "
          "the fist on the first tick only; no smoke", layers=[
        near_snd(0, T + "cero_fire", 0.45, 1.9, once=True),
        M("ring", t=0, r=(0.05, 0.4), w=0.05, life=5, normal=True, col=("$cl", "NONE", "$cd"), alpha=0.9, once=True),
        M("ribbon", t=0, w=0.16, points=3, band="SOFT", scroll=0, col=("$c", "WHITE", "HOLLOW_RED"), alpha=1.0),
        P(t=(0, 12), n=1, spr="GLOW", fr=1, life=2, size=(0.26, 0.22, "LINEAR"), col="WHITE", a=(1, 0, 0.4),
          glow=True),
        P(t=(0, 12), n=1, spr=HM, fr=STAR, fc="dir", life=2, size=(0.3, 0.26, "LINEAR"), col=("WHITE", "$c"),
          a=(0.9, 0, 0.4), glow=True, follow=True),
        P(t=(0, 12), every=2, n=1, spr="GLOW", fr=0, life=3, size=(0.45, 0.16, "IN_CUBIC"), col="$c", a=(0.8, 0, 0.6),
          glow=True),
        P(t=(0, 12), rate=0.5, spr="SPARK", fr="rand", shape=("sphere", 0, 0.08), v=(0.02, 0.05), vf=(-0.12, -0.06),
          drag=0.85, life=(3, 5), size=(0.08, 0.03, "LINEAR"), col=("WHITE", "$c"), a=(1, 0, 0.5), glow=True, fc="vel",
          sec=True),
      ]),
    E("BALA_IMPACT", 8, "SMALL", "CERO_RED",
      doc="a Bala hits: one tick of a white point, a hard red four-point star, a thin red shock ring facing the shot, "
          "ten sparks and a red blink of light; no scorch, no decal", layers=[
        near_snd(0, T + "cero_impact", 0.35, 1.9),
        P(t=(0, 1), spr="GLOW", fr=1, life=2, size=(0.34, 0.42, "OUT_CUBIC"), col="WHITE", a=(1, 0, 0.5), glow=True),
        P(t=(1, 2), spr=HM, fr=STAR, fc="plane", life=5, size=(0.3, 0.6, "OUT_CUBIC"), col=("WHITE", "$c"),
          a=(1, 0, 0.5), glow=True),
        P(t=(1, 2), spr="GLOW", fr=0, life=3, size=(0.5, 0.3, "IN_CUBIC"), col="$c", a=(0.75, 0, 0.6), glow=True,
          sec=True),
        M("ring", t=0, r=(0.08, 0.75), w=0.05, life=5, ease="OUT_CUBIC", normal=True, col=("$cl", "NONE", "$cd"),
          alpha=0.9),
        sparks(0, 10, col=("WHITE", "$c"), speed=(0.18, 0.34), life=(3, 6), size=0.11, grav=0.01, sec=False),
        M("light", t=0, life=4, r=(0, 2.4), alpha=0.5, grow=1, fx="point"),
      ]),

    # ==================================================================================== Sonido
    E("SONIDO", 10, "SMALL", "HOLLOW_BONE",
      doc="Sonido: the body splits into four flat slices that slide apart, a hard thin ring at each end, a thin "
          "dark-red line between, a dry crack; bone grit falls at both ends (direction length = the step)", layers=[
        near_snd(0, T + "sonido", 1.0, 1.0),
        scr(0, "speed", "$c", 0.6, 3, r=2.5),
        # the four slices of the body, each sliding to one side for two ticks (no afterimage: they are gone at 3)
        [P(t=(0, 1), spr=HM, fr=f, fc="y", at=(0, 1.0, 0), shape=("box", 0.02, 0.02), v=(0.1, 0.16), drag=0.8,
           life=3, size=(1.0, 1.0, "LINEAR"), col=("$c", "HOLLOW_BONE"), a=(0.9, 0, 0.5), bright=True)
         for f in SLICES],
        M("ring", t=0, r=(0.2, 1.3), w=0.04, life=5, normal=True, at=(0, 1.0, 0), col=("WHITE", "NONE", "HOLLOW_RED"),
          alpha=0.95),
        M("lash", t=0, r=(0, 0), w=0.035, life=3, reveal=1, at=(0, 1.0, 0), col=("HOLLOW_RED", "CERO_RED", "NONE"),
          band="SOFT", alpha=0.9),
        P(t=(0, 1), spr="RING", fr=1, fc="plane", end=True, at=(0, 1.0, 0), life=5, size=(0.15, 0.75, "OUT_CUBIC"),
          col=("WHITE", "HOLLOW_RED"), a=(0.95, 0, 0.5), glow=True),
        # grit at both ends
        P(t=(1, 2), n=3, spr="MOTE", fr=1, shape=("ring", 0.2, 0.35), h=(0.6, 1.6), vj=0.01, grav=0.025,
          drag=0.95, life=(6, 8), size=(0.05, 0.04, "LINEAR"), col=("HOLLOW_BONE", "DUST"), a=(1, 0, 0.4),
          bright=True, sec=True),
        P(t=(1, 2), n=3, spr="MOTE", fr=1, shape=("ring", 0.2, 0.35), end=True, h=(0.6, 1.6), vj=0.01, grav=0.025,
          drag=0.95, life=(6, 8), size=(0.05, 0.04, "LINEAR"), col=("HOLLOW_BONE", "DUST"), a=(1, 0, 0.4),
          bright=True, sec=True),
      ]),

    # ==================================================================================== Hierro
    E("HIERRO_ON", 16, "SMALL", "HIERRO_STEEL",
      doc="Hierro on: a pale steel sheen runs from the feet to the head in 6 ticks, a plate flashes on the chest with "
          "a dull clang, grit falls from the shoulders", layers=[
        snd(6, T + "hierro", 0.9, 1.0),
        P(t=(0, 1), spr="RING", fr=0, fc="flat", at=(0, 0.05, 0), vu=0.3, life=6, size=(0.42, 0.38, "LINEAR"),
          col=("$c", "WHITE"), a=(0.85, 0.1, 0.3), glow=True),
        P(t=(1, 2), spr="RING", fr=1, fc="flat", at=(0, 0.05, 0), vu=0.3, life=6, size=(0.4, 0.36, "LINEAR"),
          col=("$c", "$c"), a=(0.6, 0.1, 0.3), glow=True, sec=True),
        P(t=(0, 6), n=1, spr="STREAK", fr=1, shape=("ring", 0.32, 0.36), h=(0.1, 0.3), vu=0.28, life=(4, 6),
          size=(0.18, 0.08, "LINEAR"), col=("WHITE", "$c"), a=(0.8, 0, 0.5), glow=True, fc="y"),
        # the steel band closing in at the feet as the sheen starts to climb
        M("ring", t=0, r=(0.55, 0.42), w=0.05, life=7, ease="OUT_CUBIC", at=(0, 0.1, 0), col=("WHITE", "NONE", "$c"),
          alpha=0.8, ground=True),
        # the plate at the chest, and the hardening rippling out from it
        P(t=(6, 7), spr="SEGMENT", fr=5, fc="y", at=(0, 1.25, 0.28), life=7, size=(0.32, 0.46, "OUT_CUBIC"),
          col=("WHITE", "$c"), a=(1, 0, 0.5), glow=True),
        M("ring", t=6, r=(0.1, 0.9), w=0.04, life=6, ease="OUT_CUBIC", at=(0, 1.25, 0.3), normal=True,
          col=("WHITE", "NONE", "$c"), alpha=0.85),
        M("light", t=6, life=5, r=(0, 2.6), alpha=0.4, grow=1, fx="point", at=(0, 1.25, 0)),
        P(t=(6, 7), spr="GLOW", fr=1, at=(0, 1.25, 0.3), life=2, size=(0.3, 0.35, "LINEAR"), col="WHITE",
          a=(0.9, 0, 0.5), glow=True, reduced=True),
        # grit off the shoulders
        P(t=(7, 8), n=4, spr="MOTE", fr=1, shape=("box", 0.22, 0.36), h=(1.4, 1.5), vj=0.01, grav=0.02, drag=0.96,
          life=(10, 14), size=(0.04, 0.03, "LINEAR"), col=("$c", "DUST"), a=(1, 0, 0.4), bright=True),
      ]),
    E("HIERRO_BLOCK", 8, "SMALL", "HIERRO_STEEL",
      doc="a blow on Hierro: a pale steel plate facing the attacker with a hard white pin where the blow landed, a "
          "thin steel ring, a fan of nine sparks thrown back along the blow and a cold blink; a metal tick", layers=[
        near_snd(0, T + "hierro", 0.45, 1.9),
        P(t=(0, 1), spr="SEGMENT", fr=5, fc="plane", life=4, size=(0.42, 0.6, "OUT_CUBIC"), col=("WHITE", "$c"),
          a=(1, 0, 0.5), glow=True),
        P(t=(0, 1), spr="GLOW", fr=1, life=2, size=(0.22, 0.1, "LINEAR"), col="WHITE", a=(1, 0, 0.5), glow=True),
        M("ring", t=0, r=(0.06, 0.6), w=0.04, life=4, ease="OUT_CUBIC", normal=True, col=("WHITE", "NONE", "$c"),
          alpha=0.85),
        P(t=(0, 1), n=9, spr="SPARK", fr="rand", shape=("cone", 0, 0.05), cone=50, v=(-0.36, -0.2), vu=(0.02, 0.08),
          grav=0.02, drag=0.82, life=(4, 7), size=(0.15, 0.04, "LINEAR"), col=("WHITE", "$c"), a=(1, 0, 0.5),
          glow=True, fc="vel"),
        M("light", t=0, life=3, r=(0, 2.0), alpha=0.4, grow=1, fx="point"),
      ]),

    # ==================================================================================== devouring
    # ==================================================================================== Acid Spit (pass 12)
    E("ACID_TRAIL", 12, "SMALL", "ACID", moving=True,
      doc="Acid Spit in flight: a glossy green gob with a yellow crown and a hard glint riding the shot, a thin slimy "
          "streak behind it, drips falling off it and droplets spattered sideways, a faint fume", layers=[
        # the gob, facing its flight, over a small sickly glow
        P(t=(0, 12), n=1, spr="ACID", fr=0, fc="dir", life=2, size=(0.22, 0.2, "LINEAR"), col=("ACID_YELLOW", "$c"),
          a=(1, 0, 0.3), bright=True, follow=True),
        P(t=(0, 12), every=2, n=1, spr="GLOW", fr=0, life=3, size=(0.34, 0.2, "IN_CUBIC"), col="$c", a=(0.45, 0, 0.6),
          glow=True, follow=True),
        M("ribbon", t=0, w=0.06, points=3, band="SOFT", scroll=0, col=("$c", "ACID_YELLOW", "ACID_DEEP"), alpha=0.85),
        # drips: teardrops that fall off the gob
        P(t=(0, 12), every=2, n=1, spr="ACID", fr=1, shape=("sphere", 0, 0.08), vf=(-0.05, -0.02), vu=(-0.02, 0),
          grav=0.035, drag=0.96, life=(10, 14), size=(0.07, 0.05, "LINEAR"), col=("$c", "ACID_DEEP"), a=(1, 0, 0.3),
          bright=True),
        # spatter thrown off to the sides
        P(t=(0, 12), rate=0.5, spr="ACID", fr=2, shape=("sphere", 0.05, 0.12), v=(0.03, 0.07), vf=(-0.08, -0.04),
          grav=0.03, drag=0.94, life=(8, 12), size=(0.06, 0.04, "LINEAR"), col=("ACID_YELLOW", "$c"), a=(1, 0, 0.3),
          bright=True, sec=True),
        P(t=(0, 12), rate=0.3, spr="DUST", fr="age", shape=("sphere", 0, 0.1), vu=(0.01, 0.03), drag=0.95, curl=0.4,
          life=(12, 18), size=(0.08, 0.22, "OUT_CUBIC"), col=("$c", "SMOKE"), a=(0.3, 0.1, 0.6), sec=True),
        M("light", t=0, life=6, r=(0, 2.5), alpha=0.5, grow=1, fx="point", follow=True, once=True),
      ]),
    E("ACID_SPLASH", 80, "MEDIUM", "ACID",
      doc="Acid Spit lands: a green-white pop, a splash star and droplets thrown up and raining back, a ragged corrosive "
          "stain that hisses with bubbles and a thin fume, then dries (4 s)", layers=[
        near_snd(0, "entity.slime.squish", 0.8, 1.3),
        near_snd(1, "block.lava.extinguish", 0.45, 1.7),
        impact_frame(0, 0.3, "$cl"),
        P(t=(0, 1), spr="ACID", fr=3, life=6, size=(0.2, 0.5, "OUT_CUBIC"), col=("ACID_YELLOW", "$c"), a=(1, 0, 0.5),
          bright=True, roll=(True, 0, 0)),
        # droplets thrown up and raining back
        P(t=(0, 1), n=12, spr="ACID", fr=2, shape=("sphere", 0, 0.15), v=(0.08, 0.2), vu=(0.15, 0.32), grav=0.045,
          drag=0.97, life=(10, 16), size=(0.07, 0.05, "LINEAR"), col=("ACID_YELLOW", "$c"), a=(1, 0, 0.3), bright=True),
        P(t=(1, 2), n=5, spr="ACID", fr=1, shape=("sphere", 0, 0.1), v=(0.04, 0.1), vu=(0.2, 0.3), grav=0.05,
          drag=0.97, life=(12, 16), size=(0.06, 0.05, "LINEAR"), col=("$c", "ACID_DEEP"), a=(1, 0, 0.3), bright=True,
          sec=True),
        # the splash on the ground and the stain it eats in
        P(t=(0, 1), spr="ACID", fr=3, fc="flat", ground=True, life=10, size=(0.3, 0.55, "OUT_CUBIC"),
          col=("ACID_YELLOW", "$c"), a=(1, 0, 0.5), bright=True, roll=(True, 0, 0)),
        P(t=(2, 3), spr="ACID", fr=4, fc="flat", ground=True, life=76, size=(0.5, 0.55, "OUT_CUBIC"),
          col=("$c", "ACID_DEEP"), a=(0.9, 0.05, 0.45), bright=True, roll=(True, 0, 0)),
        decal(1, 0.9, "scorch", col="ACID_DEEP", life=90, alpha=0.6),
        # hissing: bubbles swell and pop on the stain, white flecks jump
        P(t=(3, 60), rate=0.45, spr="ACID", fr=5, fc="flat", shape=("disc", 0, 0.42), ground=True, life=(7, 11),
          size=(0.03, 0.1, "OUT_BACK"), col=("ACID_YELLOW", "$c"), a=(1, 0.05, 0.2), bright=True),
        P(t=(3, 50), rate=0.25, spr="MOTE", fr=2, shape=("disc", 0, 0.4), ground=True, vu=(0.04, 0.08), drag=0.94,
          grav=0.01, life=(5, 8), size=(0.05, 0.03, "LINEAR"), col=("WHITE", "ACID_YELLOW"), a=(1, 0, 0.4), bright=True,
          sec=True),
        # a thin corrosive fume
        P(t=(2, 56), rate=0.2, spr="DUST", fr="age", shape=("disc", 0, 0.4), ground=True, vu=(0.02, 0.04), drag=0.96,
          curl=0.4, life=(20, 30), size=(0.15, 0.45, "OUT_CUBIC"), col=("$c", "SMOKE"), a=(0.32, 0.1, 0.6), sec=True),
        M("light", t=0, life=10, r=(0, 3.0), alpha=0.6, grow=1, fx="point"),
      ]),
    E("ACID_MUZZLE", 10, "SMALL", "ACID",
      doc="Acid Spit leaves the mouth: a spray of drops flung along the shot, a few droplets falling short, a small wet "
          "ring and a puff of fume", layers=[
        P(t=(0, 1), spr="ACID", fr=6, fc="dir", life=5, size=(0.26, 0.42, "OUT_CUBIC"), col=("ACID_YELLOW", "$c"),
          a=(1, 0, 0.5), bright=True),
        P(t=(0, 1), n=10, spr="ACID", fr=2, shape=("cone", 0, 0.05), cone=25, vf=(0.12, 0.3), vu=(0.02, 0.06),
          grav=0.04, drag=0.9, life=(6, 10), size=(0.07, 0.05, "LINEAR"), col=("ACID_YELLOW", "$c"), a=(1, 0, 0.3),
          bright=True),
        M("ring", t=0, r=(0.05, 0.42), w=0.04, life=5, normal=True, col=("$cl", "NONE", "ACID_DEEP"), alpha=0.85),
        P(t=(0, 1), n=3, spr="DUST", fr="age", shape=("sphere", 0, 0.08), vf=(0.02, 0.05), vu=(0.01, 0.03), drag=0.9,
          life=(10, 14), size=(0.08, 0.22, "OUT_CUBIC"), col=("$c", "SMOKE"), a=(0.35, 0.05, 0.6), sec=True),
      ]),

    E("DEVOUR", 16, "SMALL", "HOLLOW_RED",
      doc="a kill eaten: the remains break into motes that curve into the eater's chest over 10 ticks, then a red "
          "flash there (direction = to the eater's chest, its length the distance; colour HOLLOW_RED or pale gold)",
      layers=[
        near_snd(0, T + "devour", 0.9, 1.0),
        P(t=(0, 2), n=6, spr="MOTE", fr="rand", shape=("sphere", 0.1, 0.45), v=(0.12, 0.2), vu=(0.04, 0.1),
          attract=0.045, home=True, drag=0.82, life=(11, 13), size=(0.09, 0.05, "LINEAR"), col=("$cl", "$c"),
          a=(1, 0.1, 0.3), glow=True),
        P(t=(0, 1), n=2, spr="DUST", fr="age", shape=("sphere", 0, 0.3), vj=0.02, drag=0.9, life=(8, 10),
          size=(0.2, 0.4, "OUT_CUBIC"), col="$cd", a=(0.5, 0.05, 0.6), sec=True),
        P(t=(12, 13), spr="GLOW", fr=0, end=True, life=3, size=(0.3, 0.4, "OUT_CUBIC"), col="$c", a=(0.9, 0, 0.6),
          glow=True),
        P(t=(12, 13), spr="GLOW", fr=1, end=True, life=1, size=(0.12, 0.12, "LINEAR"), col="WHITE", a=(1, 0, 0.5),
          glow=True, sec=True),
      ]),

    # ==================================================================================== the Encroachment
    _encroach("ENCROACHMENT", "the Broken Chain trial, early: three rusted links circle the chest slowly, black motes "
              "drawn into one point (direction length = the trial's progress, 0 to 1)", 0.1, 0.55, 0.35),

    # ==================================================================================== Gran Rey Cero
    E("GRAN_REY_CERO_CHARGE", 30, "MEDIUM", "BANKAI_CRIMSON",
      doc="Gran Rey Cero charging (1.5 s): dark-red drops rise from the hand (the blood price), the orb grows with a "
          "black band spinning round it and two thin rings, dust drawn in; then stillness, a third smaller, one glint",
      layers=[
        snd(0, T + "cero_charge", 1.0, 1.13, at=(0, 0, 0)), snd(8, T + "pressure_heartbeat", 0.8, 0.8, at=(0, 0, 0)),
        # 0-8: the blood price, rising from below into the point
        P(t=(0, 8), n=2, spr="MOTE", fr=0, shape=("box", 0.05, 0.22), h=(-0.7, -0.35), attract=0.12, drag=0.75,
          life=(5, 7), size=(0.06, 0.03, "LINEAR"), col=("HOLLOW_RED", "BANKAI_BLACK"), a=(1, 0.1, 0.2), bright=True),
        # 8-24: the orb, crimson with a white heart
        hot(8, 0.55, 16, ease="OUT_CUBIC"),
        P(t=(8, 24), every=2, n=3, spr="STREAK", fr=1, shape=("ring", 0.42, 0.46), even=0, orbit=(0.4, 0, 0),
          life=4, size=(0.16, 0.06, "LINEAR"), col="CERO_BLACK", a=(1, 0, 0.3), fc="vel"),
        M("helix", t=8, r=(0.75, 0.75), len=0.02, turns=1.0, w=0.035, reveal=2, life=16, normal=True, band="NOISE",
          scroll=1.6, col=("$c", "WHITE", "NONE"), alpha=0.9),
        M("helix", t=10, r=(0.62, 0.62), len=0.02, turns=1.0, roll=(90, 0), w=0.03, reveal=2, life=14, normal=True,
          band="NOISE", scroll=-1.6, col=("CERO_BLACK", "$c", "NONE"), alpha=0.9, blend=True),
        P(t=(8, 24), rate=0.6, spr="DUST", fr="age", shape=("ring", 1.8, 2.6), ground=True, attract=0.06, drag=0.8,
          life=(10, 14), size=(0.18, 0.1, "LINEAR"), col="DUST", a=(0.5, 0.1, 0.3), sec=True),
        P(t=(8, 24), rate=0.3, spr="SHARD", fr="rand", shape=("ring", 1.6, 2.4), ground=True, attract=0.07,
          drag=0.8, life=(10, 14), size=(0.04, 0.03, "LINEAR"), col="DEBRIS", a=(1, 0.1, 0.3),
          roll=(True, 0, 0.3), sec=True),
        P(t=(4, 24), every=4, n=1, spr="BOLT", fr="rand", shape=("sphere", 0.3, 0.6), life=(2, 3),
          size=(0.25, 0.2, "LINEAR"), col=("WHITE", "$c"), a=(1, 0, 0.5), glow=True, roll=(True, 0, 0), sec=True),
        # 24-30: stillness, the orb a third smaller, one glint
        hot(24, 0.37, 7, grow=False),
        glint(26, (0, 0, 0), 0.5, "WHITE", 3),
      ]),
    E("GRAN_REY_CERO_TRAIL", 12, "MEDIUM", "BANKAI_CRIMSON", moving=True,
      doc="Gran Rey Cero in flight: a bolt twice a Cero's width, white-hot core, crimson body, a black helix wound "
          "round it, ripple rings shed behind", layers=[
        near_snd(0, T + "cero_fire", 1.0, 0.7, once=True), near_snd(0, T + "cero_impact", 0.5, 1.4, once=True),
        M("ribbon", t=0, w=1.1, points=10, band="NOISE", scroll=1.2, col=("$c", "WHITE", "$cd"), alpha=0.95),
        [M("helix", t=t, r=(0.8, 0.8), len=2.6, turns=1.25, roll=(t * 30, 0), w=0.09, reveal=1, life=4, normal=True,
           at=(0, 0, -2.6), band="NOISE", scroll=1.0, col=("CERO_BLACK", "BANKAI_BLACK", "NONE"), alpha=0.95,
           blend=True) for t in (0, 2, 4, 6, 8, 10)],
        [M("ring", t=t, r=(0.5, 1.9), w=0.12, life=6, normal=True, col=("$cl", "NONE", "$cd"), alpha=0.75)
         for t in (0, 4, 8)],
        P(t=(0, 12), n=1, spr="GLOW", fr=1, life=2, size=(0.75, 0.7, "LINEAR"), col="WHITE", a=(1, 0, 0.4),
          glow=True),
        P(t=(0, 12), every=2, spr="GLOW", fr=0, life=5, size=(1.3, 0.4, "IN_CUBIC"), col="$c", a=(0.7, 0, 0.7),
          glow=True),
        P(t=(0, 12), n=0.6, spr="EMBER", fr="age", shape=("sphere", 0, 0.5), vj=0.03, vu=0.02, curl=0.4,
          life=(10, 14), size=(0.08, 0.03, "LINEAR"), col=("$c", "CERO_BLACK"), a=(0.9, 0, 0.5), glow=True, sec=True),
      ]),
    E("GRAN_REY_CERO_IMPACT", 64, "LARGE", "BANKAI_CRIMSON",
      doc="Gran Rey Cero lands: a white point for 2 ticks, then a crimson dome of radius 5 with a black rim that "
          "holds and collapses, a flat shock ring to 8 and a slower dark one, red-black wisps for 3 s (scale 1 = blast "
          "radius 5)", layers=[
        # 0-1: the impact frame
        P(t=(0, 1), spr="GLOW", fr=1, life=3, size=(0.5, 0.9, "OUT_CUBIC"), col="WHITE", a=(1, 0, 0.3), glow=True),
        # 2: the hit
        snd(2, T + "cero_impact", 1.0, 0.6, at=(0, 0, 0)), snd(2, "entity.generic.explode", 0.9, 0.6, at=(0, 0, 0)),
        snd(2, T + "moment_hit", 0.6, 1.2, at=(0, 0, 0)),
        shake(2, 1.8, 18, 14), fov(2, 0.06, 8, self=False, r=8),
        scr(2, "pulse", "$c", 0.9, 6, r=12), scr(2, "ink", "CERO_BLACK", 0.7, 18, r=10),
        impact_frame(2, 2.4, "$cl"),
        M("dome", t=2, r=(0.6, 5.0), life=8, ease="OUT_QUART", col=("$c", "NONE", "CERO_BLACK"), alpha=0.85),
        M("dome", t=2, r=(0.4, 4.6), life=8, ease="OUT_QUART", col=("CERO_BLACK", "NONE", "$c"), alpha=0.55,
          blend=True),
        M("dome", t=9, r=(5.0, 0.4), life=7, ease="IN_CUBIC", col=("$c", "NONE", "CERO_BLACK"), alpha=0.8),
        ground_ring(2, (0.6, 8.0), w=0.8, life=14, lead="$cl", trail="CERO_BLACK"),
        M("ring", t=4, r=(0.6, 8.0), w=0.6, life=24, ease="OUT_CUBIC", ground=True,
          col=("CERO_BLACK", "NONE", "BANKAI_BLACK"), alpha=0.8, blend=True),
        P(t=(2, 4), n=8, spr="EMBER", fr="age", shape=("sphere", 0, 0.4), v=(0.3, 0.6), vu=0.06, grav=0.01,
          drag=0.88, life=(20, 30), size=(0.1, 0.04, "LINEAR"), col=("WHITE", "$c"), a=(1, 0, 0.5), glow=True),
        debris(3, 10, col="SCORCH", speed=(0.3, 0.6)),
        dust_ring(3, 14, r=1.0, speed=(0.45, 0.65), col="SMOKE", size=(0.5, 1.4)),
        # 3 s: red-black wisps rising over the scorch
        P(t=(8, 60), rate=0.7, spr="WISP", fr="age", shape=("disc", 0, 3.5), ground=True, vu=(0.03, 0.06), vj=0.01,
          curl=0.6, drag=0.95, life=(24, 34), size=(0.3, 0.1, "IN_CUBIC"), col=("$c", "CERO_BLACK"),
          a=(0.8, 0.1, 0.5), glow=True),
        P(t=(8, 60), rate=0.5, spr="WISP", fr="age", shape=("disc", 0, 3.5), ground=True, vu=(0.02, 0.05), vj=0.01,
          curl=0.6, drag=0.95, life=(24, 34), size=(0.35, 0.12, "IN_CUBIC"), col="CERO_BLACK", a=(0.7, 0.1, 0.5),
          sec=True),
      ]),

    # ==================================================================================== Resurreccion
    E("REL_RESURRECCION", 78, "HUGE", "HOLLOW_RED",
      doc="Resurreccion (a Hollow player): the blade held point down before the chest, Reiatsu wound in along a helix; "
          "six still ticks and a glint at the guard; the blade bursts into a column with one flat shock ring; bone "
          "plates fly in out of the column in three waves and lock on; a yellow glint at the eyes; bone dust, red "
          "wisps on the limbs, a crack in the ground", layers=[
        # wind-up 0-18
        snd(0, T + "pressure_drone", 0.9, 1.2), snd(15, T + "bankai", 1.0, 1.0),       # detonates on tick 24
        P(t=(0, 1), spr="BLADE", fr=0, fc="y", at=(0, 1.05, 0.4), life=25, size=(0.5, 0.5, "LINEAR"),
          col=("HOLLOW_BONE", "WHITE"), a=(0.95, 0.1, 0.05), bright=True, roll=(False, 180, 0), nofirst=True),
        M("helix", t=0, r=(1.6, 0.22), len=1.7, turns=3.0, w=0.08, reveal=16, life=20, band="NOISE",
          at=(0, 0.3, 0.4), col=("HOLLOW_RED", "CERO_RED", "BANKAI_BLACK"), alpha=0.95),
        M("helix", t=2, r=(1.6, 0.22), len=1.7, turns=3.0, roll=(180, 0), w=0.06, reveal=14, life=18, band="NOISE",
          at=(0, 0.3, 0.4), col=("CERO_RED", "WHITE", "NONE"), alpha=0.7, sec=True),
        gather((0, 18), 2, ("CERO_RED", "HOLLOW_RED"), r=(2.0, 3.0), at=(0, 1.05, 0.4), pull=0.1, life=(5, 7)),
        M("ring", t=0, r=(4.2, 0.6), w=0.3, life=18, ease="IN_CUBIC", ground=True,
          col=("HOLLOW_RED", "NONE", "BANKAI_BLACK"), alpha=0.8),
        fov(1, -0.07, 18), shake(4, 0.3, 10, 14),
        # still 18-24: nothing moves; one glint at the guard (the blade is point down, the guard on top)
        snd(18, T + "pressure_heartbeat", 0.9, 0.9),
        glint(21, (0, 1.55, 0.4), 0.45, "WHITE", 3),
        # release 24: the column and the ring
        snd(24, "entity.ravager.roar", 1.0, 0.6), snd(24, T + "cero_impact", 0.8, 0.7),
        scr(24, "fangs", "HOLLOW_BONE", 1.0, 22, r=16), scr(24, "pulse", "CERO_RED", 0.8, 5, r=16),
        shake(24, 2.2, 22, 14), fov(24, 0.12, 12),
        big(24, "pillar", 1.0, 8, 26, "CERO_RED", "HOLLOW_BONE", ("dim",)),
        flash(24, 2.0, col="HOLLOW_BONE", at=(0, 1, 0)),
        M("beam", t=24, len=8, w=0.75, life=22, grow=2, vertical=True, col=("CERO_RED", "WHITE", "BANKAI_BLACK"),
          band="NOISE", scroll=-2.0, alpha=0.95, nofirst=True),
        M("beam", t=24, len=8.5, w=1.0, life=18, grow=2, vertical=True, col=("BANKAI_BLACK", "HOLLOW_RED", "NONE"),
          band="SOFT", scroll=-1.2, alpha=0.5, blend=True, nofirst=True, sec=True),
        ground_ring(24, (0.6, 9.0), w=0.9, life=16, lead="HOLLOW_BONE", trail="HOLLOW_RED"),
        dust_ring(24, 14, r=0.8, speed=(0.35, 0.5), col="HOLLOW_BONE", alpha=0.5),
        decal(25, 2.4, "crack", col="BANKAI_BLACK", life=80, alpha=0.9),
        # the plates fly in out of the column in three waves and lock on (the form effect holds them after 36)
        [P(t=(w, w + 1), n=n, spr=HM, fr=fr, shape=("sphere", 1.6, 2.4), at=(0, 1.2, 0), attract=0.16, drag=0.7,
           life=(4, 5), size=(0.24, 0.16, "LINEAR"), col=("HOLLOW_BONE", "WHITE"), a=(1, 0.1, 0.1), bright=True,
           roll=(True, 0, 0.35)) for w, fr, n in ((26, PLATE, 4), (30, ARM_BLADE, 4), (34, SPINE, 2), (34, HELM, 1))],
        [snd(w + 4, "block.bone_block.place", 1.0, p) for w, p in ((26, 0.7), (30, 0.8), (34, 0.9))],
        [P(t=(w + 4, w + 5), spr="GLOW", fr=1, at=(0, 1.2, 0), life=3, size=(0.45, 0.6, "OUT_CUBIC"), col="HOLLOW_BONE",
           a=(0.8, 0, 0.5), glow=True, nofirst=True) for w in (26, 30, 34)],
        # 36: the eyes, two ticks of yellow
        P(t=(37, 38), n=2, spr="GLOW", fr=1, shape=("ring", 0.11, 0.11), even=0, face=True, at=(0, 0.03, 0.3),
          life=3, size=(0.1, 0.06, "LINEAR"), col="HOLLOW_EYE", a=(1, 0, 0.3), glow=True, follow=True, nofirst=True),
        # afterglow: bone dust settles, red wisps cling to the limbs
        P(t=(26, 50), rate=0.7, spr="DUST", fr="age", shape=("ring", 0.3, 1.3), h=(1.0, 2.4), vu=-0.02, vj=0.01,
          drag=0.95, life=(20, 28), size=(0.14, 0.3, "OUT_CUBIC"), col="HOLLOW_BONE", a=(0.5, 0.1, 0.5), sec=True),
        wisps((38, 74), 0.8, r=0.42, h=(0.2, 1.8), size=0.16, life=(14, 20), col=("HOLLOW_RED", "CERO_RED"),
              alpha=0.7, follow=True, sec=True),
      ]),
    E("RESURRECCION_FORM", 20, "MEDIUM", "HOLLOW_RED", loop=True,
      doc="Resurreccion held: bone plates on the body (shoulders, forearm blades, a spine ridge, a half-helm with one "
          "horn) that snap on in the first cycle, a faint red glow at the eyes, two red wisps a second off the "
          "shoulders", layers=[
        _form_pieces(),
        P(t=(0, 1), n=2, spr="GLOW", fr=1, shape=("ring", 0.11, 0.11), even=0, face=True, at=(0, 0.03, 0.3),
          life=22, size=(0.06, 0.06, "LINEAR"), col="CERO_RED", a=(0.55, 0.08, 0.08), glow=True, follow=True,
          nofirst=True),
        P(t=(0, 20), rate=0.1, spr="WISP", fr="age", shape=("box", 0.3, 0.42), h=(1.35, 1.5), vu=(0.03, 0.05),
          drag=0.92, curl=0.8, life=(14, 18), size=(0.16, 0.04, "IN_CUBIC"), col=("HOLLOW_RED", "CERO_RED"),
          a=(0.75, 0.15, 0.45), glow=True, later=True, nofirst=True),
        # first person: a little red low at the edges of the view only
        wisps((0, 20), 0.2, r=0.65, h=(0, 0.7), size=0.16, life=(12, 16), col=("HOLLOW_RED", "CERO_RED"), alpha=0.3,
              onlyfirst=True),
      ]),

    # ==================================================================================== variants (graphFor)
    _encroach("ENCROACHMENT_MID", "(variant) the Broken Chain trial past a third: the links circle tighter and "
              "faster", 0.2, 0.45, 0.55),
    _encroach("ENCROACHMENT_LATE", "(variant) the Broken Chain trial past two thirds: the links race close round the "
              "chest, a red pulse", 0.34, 0.34, 0.8, pulse=True),
    E("ENCROACHMENT_FAIL", 24, "MEDIUM", "CHAIN_RUST",
      doc="(variant) the Broken Chain trial failed: the links stop, fall and break into grey sparks", layers=[
        near_snd(0, "block.chain.break", 1.0, 0.7),
        P(t=(0, 1), n=3, spr=HM, fr=LINK, shape=("ring", 0.34, 0.34), even=0, vu=(0.02, 0.05), grav=0.03,
          drag=0.97, life=(10, 12), size=(0.2, 0.16, "LINEAR"), col=("$cl", "SEKKI_GREY"), a=(1, 0, 0.4),
          bright=True, roll=(True, 0, 0.2)),
        P(t=(9, 10), n=10, spr="SPARK", fr="rand", shape=("ring", 0.3, 0.4), at=(0, -0.3, 0), v=(0.08, 0.16),
          vu=(0.05, 0.12), grav=0.02, drag=0.9, life=(6, 10), size=(0.08, 0.03, "LINEAR"),
          col=("SEKKI_GREY", "DEBRIS"), a=(1, 0, 0.5), bright=True, fc="vel"),
        P(t=(9, 11), n=2, spr="DUST", fr="age", shape=("ring", 0.2, 0.4), at=(0, -0.3, 0), vu=0.01, drag=0.9,
          life=(12, 16), size=(0.15, 0.35, "OUT_CUBIC"), col="SEKKI_GREY", a=(0.4, 0.1, 0.6), sec=True),
      ]),
    E("EMPOWERED_HIT_HOLLOW", HITS_LENGTH, "SMALL", "CERO_RED",
      doc="(variant) an empowered Hollow hit (claws or the Sealed Blade): a dark Cero-red heart under a bone-white "
          "rim, a three-score claw rake across it, a thin ring, sparks and a fleck of bone", layers=[
        # bone-white rim (additive) round a dark red heart (alpha-blended, full bright)
        P(t=(0, 1), spr="GLOW", fr=0, life=4, size=(0.24, 0.4, "OUT_CUBIC"), col="HOLLOW_BONE", a=(0.8, 0, 0.6),
          glow=True),
        P(t=(0, 1), spr="GLOW", fr=0, life=4, size=(0.19, 0.3, "OUT_CUBIC"), col="$cd", a=(0.95, 0, 0.6),
          bright=True),
        P(t=(0, 1), spr="GLOW", fr=1, life=4, size=(0.12, 0.04, "IN_CUBIC"), col="$c", a=(1, 0, 0.4), glow=True),
        P(t=(0, 1), spr=HM, fr=CLAW, fc="plane", life=5, size=(0.26, 0.36, "OUT_CUBIC"), col=("HOLLOW_BONE", "$c"),
          a=(1, 0, 0.5), glow=True, roll=(True, 0, 0)),
        _ring(lead="HOLLOW_BONE", trail="$cd"),
        _streaks(col=("HOLLOW_BONE", "$c")),
        P(t=(1, 2), n=2, spr="SHARD", fr="rand", shape=("sphere", 0, 0.05), v=(0.08, 0.14), vu=(0.03, 0.08),
          grav=0.03, drag=0.92, life=(5, 7), size=(0.04, 0.03, "LINEAR"), col="WHITE", a=(1, 0, 0.4),
          roll=(True, 0, 0.4), sec=True),
        _hair(),
      ]),
]

# Effects that exist only as variants (not VfxKinds), picked by VfxTimeline.graphFor.
HOLLOW_VARIANTS = {"ENCROACHMENT_MID", "ENCROACHMENT_LATE", "ENCROACHMENT_FAIL", "EMPOWERED_HIT_HOLLOW"}
