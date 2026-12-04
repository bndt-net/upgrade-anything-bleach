"""Pass 5: charges that follow their caster, and real effects for the moves that borrowed another's.

Charges (Vfx.charge from Combat's Delayed.charge): origin = the caster's charge point (an arm's length along the look,
a little under the eyes; lower right in first person), forward = the look. Every charge is written over CH ticks of
wind-up with its release beat on tick CH; the game stretches ticks 0 to CH over the real wind-up (8 to 30 ticks) and
carries everything emitted before CH with the caster. Each family has its own shape, not a tinted Cero:

    beat        what it is in every family
    gather      things drawn in (motes, streaks, flakes, shards), arriving on the point
    swell       the primary shape grows on the point to the release (an orb, a crescent, a sigil, a cross, a hexagon)
    tighten     two or three thin hard rings close on the point
    stillness   the last two ticks: nothing new, one glint
    release     a white impact frame, a recoil ring thrown forward, a few sparks along the look

Moves: one kind per move that had a stand-in, played the way Combat plays the stand-in (same position, direction and
scale), so swapping the kind is the only change on the combat side. Imported at the bottom of vfx_defs.py.
"""
import math

from vfx_defs import P, M, E, hot, flash, sparks, dust_ring, ground_ring, decal, wisps
from vfx_releases import snd, scr, shake, fov, glint, T
from vfx_attacks import impact_frame, debris, near_snd

CH = 20            # every charge's wind-up in graph ticks; the release beat is on this tick
END = CH + 2       # the instance ends two ticks after the release (what it left keeps living)


# ------------------------------------------------------------------------------------------------ charge beats


def swell(spr, fr, size, col, every=2, life=3, alpha=0.95, glow=True, fc="camera", at=(0, 0, 0), ease="OUT_CUBIC",
          nofirst=False, roll=None, sec=False):
    """The primary shape on the point, re-emitted every few ticks at the size the wind-up has reached (follows the look)."""
    kw = dict(t=(0, CH - 1), every=every, spr=spr, fr=fr, at=at, life=life, size=(size[0], size[1], ease), swell=True,
              col=col, a=(alpha, 0, 0.5), fc=fc, nofirst=nofirst, sec=sec)
    if glow:
        kw["glow"] = True
    if roll:
        kw["roll"] = roll
    return P(**kw)


def orb(size, col="$c", rim="$cd", core="$core"):
    """Hot-cored orb, swelling: a dark alpha rim (not in first person), the colour, a white core."""
    return [swell("GLOW", 0, (size * 0.25, size * 1.6), rim, glow=False, alpha=0.55, nofirst=True),
            swell("GLOW", 0, (size * 0.2, size), col, alpha=0.9),
            swell("GLOW", 1, (size * 0.08, size * 0.55), core, every=1, life=2, ease="IN_CUBIC")]


def inward(t, rate, spr, fr, r, col, size=(0.08, 0.03), life=8, fc="camera", glow=True, sec=False, a=0.95):
    """Things on a sphere round the point travelling straight in, arriving as they die."""
    v = (r[0] + r[1]) * 0.5 / life
    kw = dict(t=t, rate=rate, spr=spr, fr=fr, shape=("sphere", r[0], r[1]), v=(-v * 1.05, -v * 0.95), life=life,
              size=(size[0], size[1], "IN_CUBIC"), col=col, a=(a, 0.25, 0.15), fc=fc, sec=sec)
    if glow:
        kw["glow"] = True
    else:
        kw["bright"] = True
    return P(**kw)


def tighten(r, col=("$cl", "NONE", "NONE"), w=0.07, times=(0, 7, 13), alpha=0.8):
    return [M("ring", t=t, r=(r * (1 - 0.15 * i), 0.15), w=w * (1 - 0.15 * i), life=7, ease="IN_CUBIC", normal=True,
              col=col, alpha=alpha, sec=i > 0) for i, t in enumerate(times)]


def release(size, col="$cl", ring_col=("WHITE", "NONE", "$cd"), sparks_col=("WHITE", "$c"), n_sparks=7, shake_deg=0.35):
    """The release beat on tick CH: the impact frame, a recoil ring thrown forward, sparks along the look."""
    return impact_frame(CH, size, col) + [
        M("ring", t=CH, r=(0.15, 1.5 * size + 0.4), w=0.12, life=6, normal=True, at=(0, 0, 0.25), col=ring_col, alpha=0.95),
        M("ring", t=CH + 1, r=(0.3, 2.4 * size + 0.6), w=0.05, life=7, normal=True, at=(0, 0, 0.6),
          col=(ring_col[0], "NONE", "NONE"), alpha=0.6, sec=True),
        sparks(CH, n_sparks, col=sparks_col, speed=(0.35, 0.7), cone=22, life=(4, 7), size=0.11, sec=False),
        shake(CH, shake_deg, 4, 4, self=True),
    ]


CHARGES = [
    # ================================================================================ Cero (red, at the mouth or palm)
    E("CERO_CHARGE", END, "LARGE", "CERO_RED", charge=CH,
      doc="a Cero charging: red motes and streaks pour into a swelling hot-cored orb, two rings close on it, black-red "
          "sparks crackle; two ticks of stillness and a glint, then a white frame and a ring blown forward",
      layers=[
          near_snd(0, T + "cero_charge", 0.8, 1.7),        # 1.7 s at pitch 1.7 = the 20 ticks of the wind-up
          inward((0, CH - 3), 1.4, "MOTE", "rand", (1.3, 1.9), ("$c", "WHITE"), size=(0.1, 0.04), life=9),
          inward((2, CH - 3), 0.6, "STREAK", 1, (1.6, 2.2), ("WHITE", "$c"), size=(0.3, 0.1), life=7, fc="vel"),
          orb(0.75),
          # the air round it darkening toward deep red (an alpha shade, not light; not in first person)
          swell("GLOW", 0, (0.6, 2.6), "$cd", glow=False, alpha=0.4, nofirst=True, every=3, life=4),
          # a thin vertical spike of light through the sphere, growing with it
          swell("HITMARK", 6, (0.1, 0.45), ("WHITE", "$c"), every=3, life=4, alpha=0.8, fc="camera"),
          # one or two thin rings round it like a planet's, flat, re-drawn on the point as it grows
          [M("ring", t=t, r=(0.3 + 0.03 * t, 0.32 + 0.03 * t), w=0.025, life=3, ease="LINEAR",
             col=("$cl", "NONE", "$cd"), alpha=0.95, sec=t % 2 == 1) for t in range(3, CH - 1, 2)],
          tighten(1.8, col=("$c", "NONE", "$cd"), w=0.08),
          P(t=(5, CH - 2), every=3, n=1, spr="BOLT", fr="rand", shape=("sphere", 0.25, 0.55), life=(2, 3),
            size=(0.28, 0.22, "LINEAR"), col=("WHITE", "$c"), a=(1, 0, 0.5), glow=True, roll=(True, 0, 0), sec=True),
          glint(CH - 2, (0, 0, 0), 0.7),
          release(0.9),
      ]),

    # ================================================================================ Getsuga (black, red edge, on the blade)
    E("GETSUGA_CHARGE", END, "MEDIUM", "BANKAI_BLACK", charge=CH,
      doc="Tensa Zangetsu gathering a black Getsuga: a standing crescent of black with a crimson edge grows on the "
          "blade, black Reiatsu licks off it, red sparks are drawn in; it is thrown at the release",
      layers=[
          M("blade", t=0, follow=True, r=(0.25, 1.15), grow=CH, ease="OUT_CUBIC", w=0.5, span=140, roll=(78, 0),
            at=(0.15, 0, 0.1), blend=True, col=("TENSA_RED", "BANKAI_CRIMSON", "BANKAI_BLACK"), alpha=1.0),
          P(t=(0, CH - 2), rate=1.0, spr="WISP", fr="age", shape=("box", 0, 0.12), h=(-0.9, 0.9), at=(0.15, 0, 0.1),
            vu=(0.03, 0.06), vf=-0.03, drag=0.9, life=(7, 10), size=(0.32, 0.08, "IN_CUBIC"), col="BANKAI_BLACK",
            a=(0.9, 0.1, 0.5)),
          inward((0, CH - 3), 1.2, "EMBER", "age", (1.2, 1.8), ("TENSA_RED", "BANKAI_CRIMSON"), size=(0.08, 0.03), life=8),
          inward((3, CH - 3), 0.5, "STREAK", 1, (1.4, 2.0), ("TENSA_RED", "BANKAI_BLACK"), size=(0.3, 0.1), life=7, fc="vel"),
          tighten(1.6, col=("TENSA_RED", "NONE", "BANKAI_BLACK"), w=0.07),
          P(t=(4, CH - 2), every=3, n=1, spr="BOLT", fr="rand", shape=("sphere", 0.3, 0.8), life=(2, 3),
            size=(0.3, 0.25, "LINEAR"), col=("TENSA_RED", "WHITE"), a=(1, 0, 0.5), glow=True, roll=(True, 0, 0)),
          glint(CH - 2, (0.15, 0.9, 0.1), 0.6, "TENSA_RED"),
          release(0.9, col="TENSA_RED", ring_col=("TENSA_RED", "NONE", "BANKAI_BLACK"),
                  sparks_col=("TENSA_RED", "BANKAI_CRIMSON"), shake_deg=0.5),
      ]),

    # ================================================================================ ice (frost gathering)
    E("ICE_CHARGE", END, "LARGE", "ICE_CYAN", charge=CH,
      doc="ice gathering: flakes drift in, six hard crystal shards stand in a ring round the point and close, cold "
          "mist pulls in; the point is a small white heart; the release cracks the shards outward",
      layers=[
          inward((0, CH - 3), 1.1, "FLAKE", "rand", (1.2, 1.8), ("WHITE", "$c"), size=(0.12, 0.06), life=10),
          P(t=(0, CH - 1), every=2, n=6, spr="HITMARK", fr=3, shape=("pring", 0.65, 0.65), even=9, life=3, swell=True,
            size=(0.1, 0.24, "OUT_CUBIC"), col=("ICE_WHITE", "$c"), a=(1, 0, 0.5), bright=True, fc="vel", v=(-0.012, -0.012)),
          swell("GLOW", 1, (0.08, 0.45), "ICE_WHITE", every=1, life=2, ease="IN_CUBIC"),
          swell("GLOW", 0, (0.1, 0.6), "$c", alpha=0.6),
          P(t=(0, CH - 4), rate=0.4, spr="DUST", fr="age", shape=("sphere", 0.9, 1.4), attract=0.06, drag=0.8,
            life=(10, 14), size=(0.3, 0.12, "LINEAR"), col="ICE_WHITE", a=(0.35, 0.2, 0.3), sec=True),
          tighten(1.5, col=("ICE_WHITE", "NONE", "ICE_DEEP"), w=0.06),
          glint(CH - 2, (0, 0, 0), 0.6),
          release(0.8, col="ICE_WHITE", ring_col=("ICE_WHITE", "NONE", "ICE_DEEP"), sparks_col=("WHITE", "$c")),
          P(t=(CH, CH + 1), n=8, spr="SHARD", fr="rand", shape=("pring", 0.4, 0.5), even=0, v=(0.25, 0.4), vf=(0.1, 0.2),
            drag=0.82, life=(6, 10), size=(0.1, 0.05, "LINEAR"), col=("WHITE", "$c"), a=(1, 0, 0.4), glow=True,
            roll=(True, 0, 0.4)),
      ]),

    # ================================================================================ fire
    E("FIRE_CHARGE", END, "LARGE", "FIRE_ORANGE", charge=CH,
      doc="fire gathering: tongues of flame are sucked into the point and embers spiral in; the core goes from orange "
          "to white; the release throws a ring of fire forward",
      layers=[
          inward((0, CH - 3), 1.0, "FLAME", "age", (1.0, 1.5), ("FIRE_WHITE", "$c"), size=(0.3, 0.1), life=8, fc="vel"),
          inward((1, CH - 3), 1.2, "EMBER", "age", (1.3, 2.0), ("FIRE_WHITE", "FIRE_RED"), size=(0.08, 0.03), life=9),
          orb(0.7, rim="FIRE_DARK", core="FIRE_WHITE"),
          tighten(1.7, col=("$c", "NONE", "FIRE_RED"), w=0.08),
          P(t=(2, CH - 2), every=2, n=1, spr="DUST", fr="age", shape=("sphere", 0.2, 0.4), vu=(0.04, 0.07), drag=0.92,
            life=(10, 14), size=(0.3, 0.6, "OUT_CUBIC"), col="SMOKE", a=(0.3, 0.1, 0.6), sec=True),
          glint(CH - 2, (0, 0, 0), 0.6, "FIRE_WHITE"),
          release(0.9, col="FIRE_WHITE", ring_col=("FIRE_WHITE", "NONE", "FIRE_RED"), sparks_col=("FIRE_WHITE", "FIRE_RED")),
      ]),

    # ================================================================================ Quincy Reishi (blue-white lines)
    E("REISHI_CHARGE", END, "MEDIUM", "QUINCY_BLUE", charge=CH,
      doc="Quincy Reishi gathered: straight blue-white lines converge on the point from all round, a five-point cross "
          "swells there and turns, thin hard rings close; the release flashes the cross open",
      layers=[
          inward((0, CH - 3), 1.6, "STREAK", 1, (2.2, 3.0), ("QUINCY_WHITE", "$c"), size=(0.55, 0.12), life=7, fc="vel"),
          inward((0, CH - 3), 0.8, "MOTE", "rand", (1.0, 1.5), ("WHITE", "$c"), size=(0.07, 0.03), life=8),
          swell("HITMARK", 1, (0.12, 0.6), ("QUINCY_WHITE", "$c"), alpha=1.0, fc="plane", roll=(False, 0, 0.12)),
          swell("GLOW", 1, (0.06, 0.35), "WHITE", every=1, life=2, ease="IN_CUBIC"),
          tighten(1.7, col=("QUINCY_WHITE", "NONE", "BLUT_BLUE"), w=0.05),
          glint(CH - 2, (0, 0, 0), 0.6),
          release(0.8, col="QUINCY_WHITE", ring_col=("QUINCY_WHITE", "NONE", "BLUT_BLUE"), sparks_col=("WHITE", "$c")),
          P(t=(CH, CH + 1), spr="HITMARK", fr=1, life=5, size=(0.6, 1.3, "OUT_CUBIC"), col=("WHITE", "$c"),
            a=(1, 0, 0.6), glow=True, fc="plane"),
          P(t=(CH, CH + 1), n=6, spr="HITMARK", fr=3, shape=("cone", 0.1, 0.2), cone=18, vf=(0.45, 0.7), drag=0.85,
            life=(4, 7), size=(0.12, 0.06, "LINEAR"), col=("WHITE", "$c"), a=(1, 0, 0.4), glow=True, fc="vel"),
      ]),

    # ================================================================================ Fullbring (green, black edge)
    E("BRINGER_CHARGE", END, "MEDIUM", "FULLBRING_GREEN", charge=CH,
      doc="Bringer Light gathered: green motes and black streaks pull in, a green hexagon with a black edge swells on "
          "the fist; the release punches the hexagon out",
      layers=[
          inward((0, CH - 3), 1.2, "MOTE", "rand", (1.1, 1.7), ("WHITE", "$c"), size=(0.09, 0.04), life=8),
          inward((1, CH - 3), 0.7, "STREAK", 1, (1.4, 2.0), "FULLBRING_DARK", size=(0.3, 0.1), life=7, fc="vel",
                 glow=False, a=0.9),
          swell("HITMARK", 2, (0.16, 0.75), "FULLBRING_DARK", glow=False, alpha=0.95, fc="plane", nofirst=True),
          swell("HITMARK", 2, (0.12, 0.6), ("WHITE", "$c"), alpha=1.0, fc="plane"),
          swell("GLOW", 1, (0.06, 0.35), "$cl", every=1, life=2, ease="IN_CUBIC"),
          tighten(1.6, col=("$c", "NONE", "FULLBRING_DARK"), w=0.08),
          glint(CH - 2, (0, 0, 0), 0.6, "$cl"),
          release(0.85, col="$cl", ring_col=("$c", "NONE", "FULLBRING_DARK"), sparks_col=("WHITE", "$c")),
          P(t=(CH, CH + 1), spr="HITMARK", fr=2, at=(0, 0, 0.3), life=6, size=(0.5, 1.5, "OUT_QUART"),
            col=("$cl", "FULLBRING_DARK"), a=(1, 0, 0.6), glow=True, fc="plane"),
      ]),

    # ================================================================================ Kido (the spell's colour, a sigil)
    E("KIDO_CHARGE", END, "MEDIUM", "SOKATSUI_BLUE", charge=CH,
      doc="a Kido spoken: a ring is drawn round the palm by one stroke, a sigil (two rings and a six-point star, no "
          "writing) swells inside it in the spell's colour, motes pull in; the release flashes the sigil open",
      layers=[
          M("helix", t=0, r=(0.7, 0.7), len=0.02, turns=1.0, w=0.045, reveal=8, life=CH, normal=True, band="EDGE",
            scroll=0, col=("$cl", "WHITE", "NONE"), alpha=1.0),
          M("helix", t=6, r=(0.95, 0.95), len=0.02, turns=-1.0, roll=(180, 0), w=0.03, reveal=8, life=CH - 6, normal=True,
            band="SOFT", scroll=0, col=("$c", "WHITE", "NONE"), alpha=0.7, sec=True),
          swell("HITMARK", 4, (0.2, 0.62), ("$cl", "$c"), alpha=1.0, fc="plane", roll=(False, 0, 0.06)),
          swell("GLOW", 0, (0.1, 0.45), "$c", alpha=0.6),
          swell("GLOW", 1, (0.05, 0.3), "WHITE", every=1, life=2, ease="IN_CUBIC"),
          inward((0, CH - 3), 1.0, "MOTE", "rand", (1.1, 1.6), ("WHITE", "$c"), size=(0.07, 0.03), life=8),
          glint(CH - 2, (0, 0, 0), 0.5),
          release(0.75, col="$cl", ring_col=("$cl", "NONE", "$cd")),
          P(t=(CH, CH + 1), spr="HITMARK", fr=4, life=6, size=(0.62, 1.4, "OUT_QUART"), col=("WHITE", "$c"),
            a=(1, 0, 0.7), glow=True, fc="plane"),
      ]),

    # ================================================================================ Jakuho Raikoben (reticle rings)
    E("RAIKOBEN_CHARGE", END, "LARGE", "SUZU_GOLD", charge=CH,
      doc="Jakuho Raikoben locking on: three gold reticles stand along the line of fire and narrow on it, plates of "
          "gold slam onto the arm, the muzzle glows; the release is the launch",
      layers=[
          swell("HITMARK", 5, (1.3, 0.5), ("WHITE", "$c"), alpha=0.95, fc="plane", at=(0, 0, 2.5), ease="OUT_QUART"),
          swell("HITMARK", 5, (1.7, 0.6), "$c", alpha=0.8, fc="plane", at=(0, 0, 5.0), ease="OUT_QUART"),
          swell("HITMARK", 5, (2.1, 0.7), "$c", alpha=0.6, fc="plane", at=(0, 0, 8.0), ease="OUT_QUART", sec=True),
          inward((0, CH - 4), 0.8, "SHARD", "rand", (0.9, 1.3), ("WHITE", "$c"), size=(0.12, 0.08), life=6, glow=False),
          orb(0.55, rim="SUZU_DARK"),
          tighten(1.4, col=("$c", "NONE", "SUZU_DARK"), w=0.06, times=(0, 8)),
          glint(CH - 2, (0, 0, 2.5), 0.7, "$c"),
          release(1.0, col="$cl", ring_col=("$cl", "NONE", "SUZU_DARK"), sparks_col=("WHITE", "$c"), shake_deg=0.6),
      ]),

    # ================================================================================ Hikotsu Taiho (kept, now follows)
    E("HIKOTSU_TAIHO_CHARGE", END, "LARGE", "HIKOTSU_RED", charge=CH,
      doc="Hikotsu Taiho charging: a red orb in the serpent's jaws, bone circling in, the skull over it; the release "
          "fires it", layers=[
          near_snd(0, "entity.ravager.roar", 0.5, 1.4), near_snd(0, T + "cero_charge", 0.8, 1.5),
          P(t=(0, 1), spr="SEGMENT", fr=2, at=(0, 0.7, -0.6), life=CH, size=(0.5, 1.2, "OUT_BACK"),
            col=("BONE_WHITE", "HOLLOW_BONE"), a=(0.95, 0.1, 0.1), bright=True, nofirst=True),
          inward((0, CH - 3), 1.6, "MOTE", "rand", (1.6, 2.4), ("$c", "WHITE"), size=(0.1, 0.04), life=10),
          orb(1.0),
          tighten(2.4, col=("$c", "NONE", "$cd"), w=0.12),
          P(t=(0, CH - 2), every=4, n=4, spr="SEGMENT", fr=1, shape=("pring", 1.4, 1.4), even=30, orbit=(0.2, -0.05, 0),
            life=8, size=(0.16, 0.1, "LINEAR"), col="BONE_WHITE", a=(0.9, 0.2, 0.3), bright=True, sec=True),
          glint(CH - 2, (0, 0, 0), 0.8),
          release(1.1, shake_deg=0.6),
      ]),

    # ================================================================================ Gran Rey Cero (heavier)
    E("GRAN_REY_CERO_CHARGE", 32, "LARGE", "BANKAI_CRIMSON", charge=30,
      doc="Gran Rey Cero charging (1.5 s): the blood price rises from the hand, the orb grows with a black band and two "
          "counter-turning rings, a dark shell closes on it and the ground is dragged in; red-black lightning; then "
          "stillness, the orb a third smaller, one glint, and a heavy white frame and two rings at the release",
      layers=[
          snd(0, T + "cero_charge", 1.0, 1.13, at=(0, 0, 0)), snd(8, T + "pressure_heartbeat", 0.8, 0.8, at=(0, 0, 0)),
          snd(20, T + "pressure_heartbeat", 0.9, 0.7, at=(0, 0, 0)),
          # 0-8: the blood price, rising from below into the point
          P(t=(0, 8), n=2, spr="MOTE", fr=0, shape=("box", 0.05, 0.22), h=(-0.7, -0.35), attract=0.12, drag=0.75,
            life=(5, 7), size=(0.07, 0.03, "LINEAR"), col=("HOLLOW_RED", "BANKAI_BLACK"), a=(1, 0.1, 0.2), bright=True),
          # 8-24: the orb, crimson with a white heart, swelling
          P(t=(8, 24), every=2, spr="GLOW", fr=0, life=3, size=(0.4, 1.4, "OUT_CUBIC"), swell=True, col="CERO_BLACK",
            a=(0.6, 0, 0.5), nofirst=True),
          P(t=(8, 24), every=2, spr="GLOW", fr=0, life=3, size=(0.25, 0.85, "OUT_CUBIC"), swell=True, col="$c",
            a=(0.95, 0, 0.5), glow=True),
          P(t=(8, 24), spr="GLOW", fr=1, life=2, size=(0.1, 0.45, "IN_CUBIC"), swell=True, col="WHITE", a=(1, 0, 0.5),
            glow=True),
          P(t=(8, 24), every=2, n=3, spr="STREAK", fr=1, shape=("ring", 0.42, 0.46), even=0, orbit=(0.4, 0, 0),
            life=4, size=(0.16, 0.06, "LINEAR"), col="CERO_BLACK", a=(1, 0, 0.3), fc="vel"),
          M("helix", t=8, r=(0.75, 0.75), len=0.02, turns=1.0, w=0.035, reveal=2, life=16, normal=True, band="NOISE",
            scroll=1.6, col=("$c", "WHITE", "NONE"), alpha=0.9),
          M("helix", t=10, r=(0.62, 0.62), len=0.02, turns=1.0, roll=(90, 0), w=0.03, reveal=2, life=14, normal=True,
            band="NOISE", scroll=-1.6, col=("CERO_BLACK", "$c", "NONE"), alpha=0.9, blend=True),
          M("dome", t=8, r=(2.6, 0.7), life=18, ease="IN_CUBIC", col=("CERO_BLACK", "NONE", "$c"), alpha=0.5, blend=True,
            sec=True),
          M("ring", t=8, r=(4.5, 0.8), w=0.35, life=16, ease="IN_CUBIC", ground=True, col=("$c", "NONE", "CERO_BLACK"),
            alpha=0.75),
          P(t=(8, 24), rate=0.8, spr="DUST", fr="age", shape=("ring", 1.8, 2.8), ground=True, attract=0.06, drag=0.8,
            life=(10, 14), size=(0.2, 0.1, "LINEAR"), col="DUST", a=(0.55, 0.1, 0.3), sec=True),
          P(t=(8, 24), rate=0.4, spr="SHARD", fr="rand", shape=("ring", 1.6, 2.4), ground=True, attract=0.07,
            drag=0.8, life=(10, 14), size=(0.05, 0.03, "LINEAR"), col="DEBRIS", a=(1, 0.1, 0.3),
            roll=(True, 0, 0.3), sec=True),
          P(t=(4, 26), every=3, n=1, spr="BOLT", fr="rand", shape=("sphere", 0.3, 0.9), life=(2, 3),
            size=(0.32, 0.25, "LINEAR"), col=("WHITE", "$c"), a=(1, 0, 0.5), glow=True, roll=(True, 0, 0)),
          P(t=(10, 26), every=4, n=1, spr="BOLT", fr="rand", shape=("sphere", 0.4, 1.1), life=(2, 3),
            size=(0.36, 0.3, "LINEAR"), col=("CERO_BLACK", "$c"), a=(1, 0, 0.5), roll=(True, 0, 0), sec=True),
          shake(8, 0.25, 4, 16, self=True),
          # 24-30: stillness, the orb a third smaller, one glint
          hot(24, 0.55, 6, grow=False),
          glint(27, (0, 0, 0), 0.6, "WHITE", 3),
          # 30: release
          impact_frame(30, 1.5, "$cl"),
          M("ring", t=30, r=(0.2, 2.6), w=0.2, life=7, normal=True, at=(0, 0, 0.3), col=("WHITE", "NONE", "CERO_BLACK"),
            alpha=1.0),
          M("ring", t=31, r=(0.4, 4.0), w=0.08, life=8, normal=True, at=(0, 0, 0.8), col=("$c", "NONE", "NONE"), alpha=0.7),
          sparks(30, 10, col=("WHITE", "$c"), speed=(0.4, 0.8), cone=24, life=(5, 8), size=0.13, sec=False),
          dust_ring(30, 10, r=0.5, speed=(0.3, 0.5)),
          shake(30, 0.9, 6, 7, self=True),
      ]),
]


# ------------------------------------------------------------------------------------------------ the moves

MOVES = [
    # ================================================================================ Kido
    E("KIDO_BYAKURAI", 10, "MEDIUM", "KIDO_WHITE",
      doc="Hado 4 Byakurai (position = eye, direction = to the end, its length the reach): a hard white bolt, a thin "
          "electric sheath round it, jagged forks along it, a fingertip flash and a spark burst where it stops",
      layers=[
          M("beam", t=0, w=0.07, life=5, grow=1, col=("WHITE", "WHITE", "NONE"), band="EDGE", scroll=2.4, alpha=1.0),
          M("beam", t=0, w=0.26, life=4, grow=1, col=("SHUNKO_BLUE", "$c", "NONE"), band="ELECTRIC", scroll=3.0, alpha=0.7),
          P(t=(0, 3), n=5, spr="BOLT", fr="rand", shape=("line", 0.1, 0.25), l=(0, -1), life=(2, 3),
            size=(0.45, 0.4, "LINEAR"), col=("WHITE", "SHUNKO_BLUE"), a=(1, 0, 0.5), glow=True, roll=(True, 0, 0)),
          P(t=(0, 1), at=(0, 0, 0.55), spr="GLOW", fr=1, life=3, size=(0.45, 0.15, "IN_CUBIC"), col="WHITE",
            a=(1, 0, 0.5), glow=True),
          M("ring", t=0, r=(0.1, 0.7), w=0.05, life=4, normal=True, at=(0, 0, 0.55), col=("WHITE", "NONE", "NONE"),
            alpha=0.9),
          impact_frame(1, 0.55, "SHUNKO_BLUE", end=True),
          sparks(1, 8, col=("WHITE", "SHUNKO_BLUE"), speed=(0.2, 0.45), end=True, sec=False, life=(4, 7)),
          shake(0, 0.3, 5, 3),
      ]),
    E("SOKATSUI_WAVE", 26, "LARGE", "SOKATSUI_BLUE",
      doc="Hado 33 Sokatsui (position = feet, direction = flat look): blue fire bursts from the palm in a widening "
          "fan; a crescent wave-front of blue flame rolls out ten blocks, scorch left on the ground",
      layers=[
          impact_frame(0, 0.8, "$cl", at=(0, 1.3, 0.7)),
          P(t=(0, 5), n=7, spr="FLAME", fr="age", shape=("cone", 0.2, 0.5), cone=32, at=(0, 1.3, 0.6), vf=(0.6, 0.95),
            drag=0.9, life=(9, 13), size=(0.5, 0.25, "LINEAR"), col=("WHITE", "$c"), a=(1, 0.05, 0.4), glow=True),
          P(t=(0, 4), n=4, spr="EMBER", fr="age", shape=("cone", 0.2, 0.5), cone=36, at=(0, 1.3, 0.6), vf=(0.5, 0.9),
            vj=0.05, drag=0.9, life=(12, 18), size=(0.09, 0.03, "LINEAR"), col=("WHITE", "$c"), a=(1, 0, 0.5), glow=True,
            sec=True),
          M("blade", t=1, r=(1.0, 8.5), grow=9, ease="OUT_CUBIC", w=1.3, span=72, roll=(4, 0), life=13, at=(0, 1.1, 0),
            col=("$c", "WHITE", "$cd"), alpha=1.0),
          M("blade", t=3, r=(0.8, 6.8), grow=9, ease="OUT_CUBIC", w=0.9, span=64, roll=(-6, 0), life=12, at=(0, 0.7, 0),
            col=("$cl", "WHITE", "$cd"), alpha=0.7, sec=True),
          M("ring", t=0, r=(0.2, 1.6), w=0.12, life=6, normal=True, at=(0, 1.3, 0.8), col=("WHITE", "NONE", "$cd"),
            alpha=0.9),
          P(t=(3, 14), every=2, n=2, spr="FLAME", fr="age", shape=("cone", 2.0, 8.0), cone=32, ground=True,
            vu=(0.05, 0.1), life=(8, 12), size=(0.35, 0.12, "LINEAR"), col=("WHITE", "$c"), a=(0.9, 0.1, 0.5),
            glow=True, fc="y", sec=True),
          decal(5, 2.2, "scorch", col="$cd", life=80, at=(0, 0, 4.0)),
          decal(5, 1.6, "scorch", col="$c", glow=True, life=36, alpha=0.5, at=(0, 0, 4.0)),
          shake(1, 0.7, 10, 6), fov(0, 0.04, 6),
      ]),
    E("KIDO_ROPE", 16, "SMALL", "BAKUDO_GOLD",
      doc="Bakudo 4 Hainawa (position = eye, direction = to the target's eyes): a gold rope of light pays out to the "
          "target and coils round it",
      layers=[
          M("lash", t=0, r=(0.4, 0.4), w=0.06, life=14, reveal=3, band="EDGE", col=("$c", "WHITE", "NONE"), alpha=1.0),
          M("lash", t=0, r=(0.4, 0.4), w=0.16, life=10, reveal=3, band="SOFT", col=("$c", "$cl", "NONE"), alpha=0.35,
            sec=True),
          P(t=(3, 4), n=8, spr="MOTE", fr=0, shape=("pring", 0.55, 0.55), even=0, end=True, vt=(0.12, 0.12),
            v=(-0.02, -0.02), life=10, size=(0.09, 0.05, "LINEAR"), col=("WHITE", "$c"), a=(1, 0, 0.4), glow=True),
          P(t=(3, 4), spr="HITMARK", fr=4, end=True, life=10, size=(0.9, 0.45, "OUT_QUART"), col=("$cl", "$c"),
            a=(1, 0, 0.5), glow=True, fc="plane", roll=(False, 0, 0.15)),
          impact_frame(3, 0.4, "$cl", end=True),
      ]),
    E("KIDO_BIND", 30, "MEDIUM", "BAKUDO_GOLD",
      doc="a Bakudo hold (position = the target's middle, scale = its height / 2): three gold bands close on the "
          "body, six rods of light strike its middle and lock, a sigil lights under its feet",
      layers=[
          M("ring", t=0, r=(1.7, 0.55), w=0.07, life=22, ease="OUT_QUART", at=(0, 0.5, 0), col=("$cl", "NONE", "$cd"),
            alpha=1.0),
          M("ring", t=1, r=(1.7, 0.6), w=0.07, life=21, ease="OUT_QUART", at=(0, 0.0, 0), col=("$cl", "NONE", "$cd"),
            alpha=1.0),
          M("ring", t=2, r=(1.7, 0.55), w=0.07, life=20, ease="OUT_QUART", at=(0, -0.5, 0), col=("$cl", "NONE", "$cd"),
            alpha=1.0, sec=True),
          P(t=(3, 4), n=6, spr="HITMARK", fr=6, shape=("ring", 1.5, 1.5), even=0, v=(-0.26, -0.26), life=4,
            size=(0.35, 0.35, "LINEAR"), col=("WHITE", "$c"), a=(1, 0, 0), glow=True, fc="vel"),
          P(t=(7, 8), n=6, spr="HITMARK", fr=6, shape=("ring", 0.5, 0.5), even=0, v=(-0.002, -0.002), life=20,
            size=(0.35, 0.3, "LINEAR"), col=("$cl", "$c"), a=(1, 0, 0.35), glow=True, fc="vel"),
          impact_frame(7, 0.45, "$cl"),
          M("decal", t=0, r=(1.3, 1.3), decal="sigil", col=("$c", "NONE", "NONE"), life=30, alpha=0.9, at=(0, -1.0, 0)),
          P(t=(8, 24), every=3, n=1, spr="MOTE", fr="rand", shape=("ring", 0.4, 0.6), h=(-0.6, 0.6), vu=(-0.03, -0.01),
            life=(10, 14), size=(0.06, 0.03, "LINEAR"), col=("WHITE", "$c"), a=(0.9, 0.1, 0.5), glow=True, sec=True),
      ]),

    # ================================================================================ Quincy
    E("SEELE_SLASH", 10, "SMALL", "QUINCY_BLUE",
      doc="Seele Schneider held as a blade (position = chest, direction = look): a thin hard blue-white cut doubled by "
          "its vibrating edge, Reishi shards thrown on, a few motes drunk back into the hilt",
      layers=[
          M("blade", t=0, r=(0.8, 1.25), grow=2, ease="OUT_QUART", w=0.22, span=150, sweep=2, roll=(30, 10), life=6,
            at=(0, 0, 0.35), col=("QUINCY_WHITE", "WHITE", "BLUT_BLUE"), alpha=1.0),
          M("blade", t=1, r=(0.85, 1.32), grow=2, ease="OUT_QUART", w=0.1, span=140, sweep=2, roll=(36, 10), life=5,
            at=(0, 0.04, 0.35), col=("$c", "WHITE", "NONE"), alpha=0.6),
          impact_frame(0, 0.35, "QUINCY_WHITE", at=(0, 0, 0.9)),
          P(t=(0, 1), n=5, spr="HITMARK", fr=3, shape=("sphere", 0, 0.1), at=(0, 0, 0.9), v=(0.15, 0.35), vf=(0.1, 0.2),
            drag=0.85, life=(5, 8), size=(0.1, 0.05, "LINEAR"), col=("WHITE", "$c"), a=(1, 0, 0.4), glow=True, fc="vel"),
          P(t=(2, 6), n=1, spr="MOTE", fr="rand", shape=("sphere", 0.1, 0.3), at=(0, 0, 1.0), vf=(-0.18, -0.12),
            life=(5, 7), size=(0.06, 0.03, "LINEAR"), col=("WHITE", "$c"), a=(0.9, 0.2, 0.3), glow=True),
      ]),
    E("QUINCY_CAGE", 32, "MEDIUM", "QUINCY_BLUE",
      doc="Ginto Gritz (position = the target's middle, scale = its height / 2): five bars of light drop round the "
          "target on a five-point seal, a ring locks the top, white sparks at the lock",
      layers=[
          M("decal", t=0, r=(1.4, 1.4), decal="sigil", col=("$c", "NONE", "NONE"), life=30, alpha=0.5, at=(0, -1.0, 0)),
          P(t=(0, 1), spr="HITMARK", fr=7, at=(0, -0.95, 0), ground=True, life=28, size=(1.0, 1.15, "OUT_QUART"),
            col=("WHITE", "$c"), a=(1, 0.05, 0.4), glow=True, fc="flat"),
          [M("beam", t=1 + (i % 2), w=0.06, len=2.4, life=24, grow=2, vertical=True, at=(0.85 * x, -1.1, 0.85 * z),
             col=("$c", "WHITE", "NONE"), band="EDGE", scroll=1.0, alpha=1.0)
           for i, (x, z) in enumerate([(0.0, 1.0), (0.951, 0.309), (0.588, -0.809), (-0.588, -0.809), (-0.951, 0.309)])],
          M("ring", t=3, r=(1.4, 0.88), w=0.06, life=22, ease="OUT_QUART", at=(0, 1.25, 0), col=("QUINCY_WHITE", "NONE", "BLUT_BLUE"),
            alpha=1.0),
          impact_frame(3, 0.5, "QUINCY_WHITE", at=(0, 1.25, 0)),
          sparks(3, 6, col=("WHITE", "$c"), speed=(0.12, 0.25), at=(0, 1.25, 0), life=(5, 8)),
      ]),
    E("ZWINGER_MARK", 44, "MEDIUM", "QUINCY_BLUE",
      doc="Sankt Zwinger marked (position = the spot on the ground, scale = radius / 2.5): a ring is drawn round the "
          "spot, a five-point seal lights inside it, and eight pillars of Reishi stand up round its edge",
      layers=[
          M("helix", t=0, r=(2.5, 2.5), len=0.02, turns=1.0, w=0.08, reveal=6, life=40, band="SOFT",
            col=("QUINCY_WHITE", "WHITE", "$c"), alpha=1.0, at=(0, 0.08, 0)),
          P(t=(4, 5), spr="HITMARK", fr=7, ground=True, life=38, size=(2.3, 2.6, "OUT_QUART"), col=("WHITE", "$c"),
            a=(0.95, 0.05, 0.3), glow=True, fc="flat"),
          # eight thin hard pillars of Reishi standing round the edge
          [M("beam", t=6 + (i % 2), w=0.05, len=3.0, life=34, grow=3, vertical=True,
             at=(2.5 * math.sin(i * math.pi / 4), 0.05, 2.5 * math.cos(i * math.pi / 4)),
             col=("$c", "WHITE", "NONE"), band="EDGE", scroll=1.0, alpha=1.0) for i in range(8)],
          P(t=(0, 8), rate=1.2, spr="MOTE", fr="rand", shape=("disc", 0, 2.4), ground=True, vu=(0.03, 0.06),
            life=(10, 16), size=(0.07, 0.03, "LINEAR"), col=("WHITE", "$c"), a=(0.9, 0.2, 0.5), glow=True),
          ground_ring(6, (0.5, 2.6), w=0.25, life=10, lead="QUINCY_WHITE", trail="BLUT_BLUE"),
      ]),
    E("ZWINGER_PULSE", 16, "MEDIUM", "QUINCY_BLUE",
      doc="Sankt Zwinger cutting (position = 4 above the spot, direction = down, scale = radius / 2.5): the pillars "
          "flare, three thin cuts flash across the prison at random angles, Reishi rains in",
      layers=[
          # the prison's edge flares: a hard ring on the ground round it (forward = down, so z 3.9 = just above ground)
          M("ring", t=0, r=(2.7, 2.45), w=0.14, life=8, ease="OUT_QUART", normal=True, at=(0, 0, 3.9),
            col=("WHITE", "NONE", "BLUT_BLUE"), alpha=1.0),
          [M("blade", t=t, r=(1.6, 2.4), grow=2, ease="OUT_QUART", w=0.16, span=150, sweep=2, roll=(0, 180), life=6,
             at=(0, 0, 3.0), col=("QUINCY_WHITE", "WHITE", "BLUT_BLUE"), alpha=1.0) for t in (0, 2, 4)],
          P(t=(0, 8), n=2, spr="STREAK", fr=1, shape=("pring", 0, 2.3), vf=(0.6, 0.8), life=(4, 6),
            size=(0.5, 0.2, "LINEAR"), col=("WHITE", "$c"), a=(0.9, 0, 0.5), glow=True, fc="vel"),
          sparks(2, 6, col=("WHITE", "$c"), speed=(0.15, 0.3), at=(0, 0, 3.4), life=(5, 8)),
      ]),

    # ================================================================================ Hollow
    E("HOLLOW_ROAR", 16, "MEDIUM", "HOLLOW_RED",
      doc="the Hollow's Roar (position = the mouth, direction = look, scale = 1 or 1.6 released): hard rings of sound "
          "step out along a cone, dust is torn off the ground under it, bone grit is blown ahead",
      layers=[
          M("ring", t=0, r=(0.3, 1.3), w=0.14, life=7, normal=True, at=(0, 0, 0.7), col=("HOLLOW_BONE", "NONE", "$cd"),
            alpha=1.0),
          M("ring", t=2, r=(0.9, 2.6), w=0.12, life=7, normal=True, at=(0, 0, 2.5), col=("HOLLOW_BONE", "NONE", "$cd"),
            alpha=0.9),
          M("ring", t=4, r=(1.6, 3.8), w=0.1, life=7, normal=True, at=(0, 0, 4.5), col=("$cl", "NONE", "$cd"), alpha=0.75),
          M("ring", t=6, r=(2.2, 5.0), w=0.08, life=7, normal=True, at=(0, 0, 6.5), col=("$cl", "NONE", "$cd"), alpha=0.55,
            sec=True),
          P(t=(0, 6), n=4, spr="STREAK", fr=1, shape=("cone", 0.3, 0.8), cone=36, vf=(0.6, 0.9), drag=0.9, life=(5, 8),
            size=(0.4, 0.15, "LINEAR"), col=("HOLLOW_BONE", "$c"), a=(0.9, 0, 0.5), bright=True, fc="vel"),
          P(t=(1, 8), n=3, spr="DUST", fr="age", shape=("cone", 1.0, 6.5), cone=38, ground=True, vf=(0.2, 0.35), vu=0.03,
            drag=0.88, life=(14, 20), size=(0.3, 0.8, "OUT_CUBIC"), col="DUST", a=(0.5, 0.05, 0.6), sec=True),
          P(t=(0, 3), n=4, spr="SHARD", fr="rand", shape=("cone", 0.2, 0.6), cone=30, vf=(0.4, 0.7), vj=0.05, grav=0.02,
            drag=0.92, life=(10, 14), size=(0.06, 0.04, "LINEAR"), col="HOLLOW_BONE", a=(1, 0, 0.3), bright=True,
            roll=(True, 0, 0.4), sec=True),
          shake(0, 0.9, 10, 8),
      ]),
    E("CERO_DOBLE_OPEN", 18, "SMALL", "CERO_RED",
      doc="Cero Doble opened (position = the mouth, direction = look): a red ring snaps open round a black void, a "
          "flat spiral is drawn into it and red motes are sucked in: the mouth is ready to swallow",
      layers=[
          M("ring", t=0, r=(0.1, 0.65), w=0.08, life=16, ease="OUT_QUART", normal=True, col=("$c", "NONE", "CERO_BLACK"),
            alpha=1.0),
          P(t=(0, 16), every=2, spr="GLOW", fr=0, life=3, size=(0.45, 0.45, "LINEAR"), col="CERO_BLACK", a=(0.9, 0, 0.5),
            nofirst=True),
          M("helix", t=1, r=(1.1, 0.08), len=0.02, turns=1.6, w=0.035, reveal=6, life=14, normal=True, band="EDGE",
            col=("$c", "WHITE", "NONE"), alpha=0.9),
          inward((0, 12), 1.2, "MOTE", "rand", (0.9, 1.4), ("$c", "WHITE"), size=(0.07, 0.03), life=7),
          glint(1, (0, 0, 0), 0.4, "$cl"),
      ]),

    # ================================================================================ Fullbring
    E("DIRTY_BOOTS", 26, "MEDIUM", "FULLBRING_GREEN",
      doc="Dirty Boots (position = feet, scale = radius / 3): the stomp; a green hexagon of force races out over the "
          "ground with a black edge, the ground is thrown up round it in chunks and dust, a crack stays",
      layers=[
          impact_frame(0, 0.7, "$cl", at=(0, 0.2, 0)),
          P(t=(0, 1), spr="HITMARK", fr=2, ground=True, life=10, size=(0.6, 3.4, "OUT_QUART"), col=("$cl", "$c"),
            a=(1, 0, 0.5), glow=True, fc="flat"),
          P(t=(1, 2), spr="HITMARK", fr=2, ground=True, life=11, size=(0.5, 3.9, "OUT_QUART"), col="FULLBRING_DARK",
            a=(0.9, 0, 0.5), fc="flat", roll=(False, 30, 0)),
          ground_ring(0, (0.4, 3.4), w=0.45, life=11, lead="$cl", trail="FULLBRING_DARK"),
          P(t=(1, 2), n=12, spr="SHARD", fr="rand", shape=("ring", 0.8, 2.8), ground=True, v=(0.04, 0.1), vu=(0.3, 0.5),
            grav=0.045, drag=0.96, life=(16, 24), size=(0.13, 0.09, "LINEAR"), col="DEBRIS", a=(1, 0, 0.3),
            roll=(True, 0, 0.4)),
          P(t=(1, 2), n=6, spr="SHARD", fr="rand", shape=("ring", 0.8, 2.6), ground=True, v=(0.04, 0.1), vu=(0.3, 0.5),
            grav=0.045, drag=0.96, life=(14, 20), size=(0.1, 0.07, "LINEAR"), col=("WHITE", "$c"), a=(1, 0, 0.3),
            glow=True, roll=(True, 0, 0.4)),
          dust_ring(1, 10, r=0.8, speed=(0.25, 0.4)),
          decal(1, 2.4, "crack", col="FULLBRING_DARK", life=90),
          shake(0, 1.0, 10, 8),
      ]),
    E("EL_DIRECTO", 14, "MEDIUM", "FULLBRING_GREEN",
      doc="El Directo (position = eye, direction = look; a straight 12-block line): the fist's Reishi leaves as one "
          "hard green beam with a black edge, hexagons punched out along it, a flash at the fist",
      layers=[
          M("beam", t=0, len=12, w=0.3, life=8, grow=2, col=("$c", "WHITE", "FULLBRING_DARK"), band="EDGE", scroll=2.0,
            alpha=1.0),
          M("beam", t=0, len=12, w=0.6, life=5, grow=2, col=("FULLBRING_DARK", "$c", "NONE"), band="SOFT", scroll=2.0,
            alpha=0.45, sec=True),
          impact_frame(0, 0.6, "$cl", at=(0, -0.2, 0.8)),
          [P(t=(k, k + 1), spr="HITMARK", fr=2, at=(0, 0, z), life=6, size=(0.4, 1.0 + 0.15 * k, "OUT_QUART"),
             col=("$cl", "FULLBRING_DARK"), a=(1, 0, 0.6), glow=True, fc="plane") for k, z in enumerate((1.2, 4.0, 7.0, 10.0))],
          P(t=(0, 3), n=3, spr="STREAK", fr=1, shape=("line", 0.1, 0.3), l=(0.5, 11.0), vf=(0.3, 0.5), life=(4, 6),
            size=(0.45, 0.15, "LINEAR"), col=("WHITE", "$c"), a=(0.9, 0, 0.5), glow=True, fc="vel"),
          shake(0, 0.5, 4, 4, self=True), fov(0, 0.05, 6),
      ]),
    E("FULLBRING_IMPACT", 12, "SMALL", "FULLBRING_GREEN",
      doc="a Fullbring blow landing (position = the hit, direction = its travel): a white point, a green hexagon "
          "flashing open with a black hexagon behind it, a ring and green sparks",
      layers=[
          impact_frame(0, 0.6, "$cl"),
          P(t=(0, 1), spr="HITMARK", fr=2, life=7, size=(0.3, 1.4, "OUT_QUART"), col=("$cl", "$c"), a=(1, 0, 0.5),
            glow=True, fc="plane"),
          P(t=(0, 1), spr="HITMARK", fr=2, life=8, size=(0.35, 1.7, "OUT_QUART"), col="FULLBRING_DARK", a=(0.9, 0, 0.5),
            fc="plane", roll=(False, 30, 0)),
          M("ring", t=0, r=(0.2, 1.6), w=0.1, life=6, normal=True, col=("$cl", "NONE", "FULLBRING_DARK"), alpha=0.9),
          sparks(0, 7, col=("WHITE", "$c"), speed=(0.25, 0.5), cone=40, life=(5, 8), sec=False),
          shake(0, 0.4, 5, 4),
      ]),
    E("LA_MUERTE", 30, "LARGE", "FULLBRING_GREEN",
      doc="La Muerte (position = the spot, scale = radius / 2.5): the fist driven into the ground; a green dome with a "
          "black rim blows the spot apart, a column of green light, hexagons racing out over the ground, a crater",
      layers=[
          impact_frame(0, 1.6, "$cl", at=(0, 0.3, 0)),
          M("dome", t=0, r=(0.4, 2.6), life=10, ease="OUT_QUART", ground=True, col=("$c", "NONE", "FULLBRING_DARK"),
            alpha=0.85),
          M("dome", t=1, r=(0.3, 3.0), life=10, ease="OUT_CUBIC", ground=True, blend=True,
            col=("FULLBRING_DARK", "NONE", "$c"), alpha=0.5, sec=True),
          M("beam", t=0, len=5.5, w=0.75, life=9, grow=2, vertical=True, col=("$c", "WHITE", "FULLBRING_DARK"),
            band="NOISE", scroll=-1.4, alpha=0.95),
          P(t=(0, 1), spr="HITMARK", fr=2, ground=True, life=12, size=(0.6, 3.0, "OUT_QUART"), col=("$cl", "$c"),
            a=(1, 0, 0.5), glow=True, fc="flat"),
          P(t=(2, 3), spr="HITMARK", fr=2, ground=True, life=12, size=(0.5, 3.6, "OUT_QUART"), col="FULLBRING_DARK",
            a=(0.9, 0, 0.5), fc="flat", roll=(False, 30, 0)),
          ground_ring(0, (0.5, 5.0), w=0.6, life=13, lead="$cl", trail="FULLBRING_DARK"),
          debris(1, 12, speed=(0.25, 0.5)),
          P(t=(1, 2), n=6, spr="SHARD", fr="rand", shape=("sphere", 0, 0.4), v=(0.2, 0.4), vu=(0.3, 0.5), grav=0.045,
            drag=0.96, life=(14, 20), size=(0.12, 0.08, "LINEAR"), col=("WHITE", "$c"), a=(1, 0, 0.3), glow=True,
            roll=(True, 0, 0.4)),
          dust_ring(1, 12, r=0.8, speed=(0.3, 0.5)),
          P(t=(3, 14), rate=0.8, spr="DUST", fr="age", shape=("sphere", 0.3, 1.2), vu=(0.03, 0.07), drag=0.95,
            life=(26, 34), size=(0.5, 1.3, "OUT_CUBIC"), col="SMOKE", a=(0.45, 0.1, 0.6), sec=True),
          decal(1, 3.0, "crack", col="FULLBRING_DARK", life=120),
          decal(1, 2.0, "scorch", col="$c", glow=True, life=40, alpha=0.5),
          shake(0, 1.5, 14, 12), fov(0, 0.05, 8, self=False, r=6), scr(0, "pixels", "$c", 0.45, 6, r=6),
      ]),

    # ================================================================================ second sword techniques
    E("JUJISHO_CUT", 16, "MEDIUM", "BANKAI_BLACK",
      doc="Getsuga Jujisho, one of its two cuts (position = two blocks ahead of the chest, direction = look for the "
          "first, reversed for the second): a black crescent with a red edge rolled 45 degrees, so the pair crosses "
          "in an X, and a red flare where they cross",
      layers=[
          M("blade", t=0, r=(1.4, 2.4), grow=3, ease="OUT_QUART", w=0.75, span=150, sweep=2, roll=(45, 0),
            life=12, blend=True, col=("TENSA_RED", "BANKAI_CRIMSON", "BANKAI_BLACK"), alpha=1.0),
          impact_frame(1, 0.8, "TENSA_RED"),
          M("ring", t=1, r=(0.2, 2.2), w=0.14, life=7, normal=True, col=("TENSA_RED", "NONE", "BANKAI_BLACK"), alpha=0.9),
          sparks(1, 8, col=("TENSA_RED", "BANKAI_CRIMSON"), speed=(0.3, 0.55), sec=False),
          P(t=(1, 8), every=2, n=1, spr="BOLT", fr="rand", shape=("sphere", 0.3, 1.4), life=(2, 3),
            size=(0.45, 0.35, "LINEAR"), col=("TENSA_RED", "WHITE"), a=(1, 0, 0.5), glow=True, roll=(True, 0, 0)),
          P(t=(1, 6), n=1, spr="WISP", fr="age", shape=("sphere", 0.2, 1.0), vu=(0.03, 0.06), life=(10, 14),
            size=(0.45, 0.12, "IN_CUBIC"), col="BANKAI_BLACK", a=(0.85, 0.05, 0.5), sec=True),
          shake(0, 0.9, 8, 6),
      ]),
]


# ================================================================================ Cero in flight (VfxTrails)
# scale = the shot's size (PathStats.HOLLOW_CERO_SIZE by stage, GRAN_REY_CERO_SIZE), so the whole trail grows with it.
# A Cero flies 2 blocks a tick: a ribbon point living 4 ticks makes a column about 8 blocks long that is as wide as
# the ball at the head (half width 0.5 = 1 block, the ball's drawn width at size 1) and thins and fades to the tail.
MOVES += [
    E("CERO_TRAIL", 12, "MEDIUM", "CERO_RED", moving=True,
      doc="a Cero in flight: a hot white core in a crimson ball, a straight crimson column behind it as wide as the "
          "ball at the head, thinning and fading over about 8 blocks, thin rings shed along it, sparks off its edges",
      layers=[
          near_snd(0, T + "cero_fire", 1.0, 1.0, once=True),
          M("ribbon", t=0, w=0.5, points=4, band="EDGE", scroll=1.6, col=("$c", "$core", "$cd"), alpha=1.0),
          # the ball, drawn over the projectile's own sprite: a dark rim, the crimson body, the white-hot heart
          P(t=(0, 12), n=1, spr="GLOW", fr=0, life=2, size=(1.4, 1.3, "LINEAR"), col="$cd", a=(0.7, 0, 0.4)),
          P(t=(0, 12), n=1, spr="GLOW", fr=0, life=2, size=(1.1, 1.0, "LINEAR"), col="$c", a=(1, 0, 0.4), glow=True),
          P(t=(0, 12), n=1, spr="GLOW", fr=1, life=2, size=(0.6, 0.55, "LINEAR"), col="$core", a=(1, 0, 0.4), glow=True),
          # a thin spiral ribbon wound round the column just behind the ball, renewed every other tick
          [M("helix", t=t, r=(0.55, 0.55), len=2.6, turns=1.5, roll=(t * 50, 0), w=0.045, reveal=1, life=3, normal=True,
             at=(0, 0, -2.8), band="EDGE", scroll=1.2, col=("$cl", "WHITE", "$cd"), alpha=1.0) for t in range(0, 12, 2)],
          # rings shed into the air behind the ball, staying where they were left
          [M("ring", t=t, r=(0.45, 1.05), w=0.07, life=6, normal=True, at=(0, 0, -0.5), col=("$cl", "NONE", "$cd"),
             alpha=0.8) for t in (0, 3, 6, 9)],
          # hard streaks inside the column and sparks thrown off its edges
          P(t=(0, 12), every=2, n=1, spr="STREAK", fr=1, shape=("sphere", 0, 0.3), vf=-0.25, life=3,
            size=(0.45, 0.2, "LINEAR"), col=("WHITE", "$c"), a=(0.9, 0, 0.5), glow=True, fc="vel"),
          P(t=(0, 12), n=1, spr="EMBER", fr="age", shape=("sphere", 0.4, 0.55), vj=0.06, vf=-0.05, drag=0.9,
            life=(5, 8), size=(0.07, 0.03, "LINEAR"), col=("WHITE", "$c"), a=(1, 0, 0.5), glow=True, sec=True),
      ]),
    E("GRAN_REY_CERO_TRAIL", 12, "MEDIUM", "BANKAI_CRIMSON", moving=True,
      doc="Gran Rey Cero in flight: a wider crimson column with a black rim and a black swirl wound tight inside it, a "
          "white heart in a dark-ringed ball, heavy rings shed behind, red-black sparks",
      layers=[
          near_snd(0, T + "cero_fire", 1.0, 0.7, once=True), near_snd(0, T + "cero_impact", 0.5, 1.4, once=True),
          M("ribbon", t=0, w=0.58, points=5, band="EDGE", scroll=1.2, col=("$c", "WHITE", "CERO_BLACK"), alpha=1.0),
          # the dark inner swirl: a tight black helix inside the column, renewed every other tick so it stays on the shot
          [M("helix", t=t, r=(0.3, 0.3), len=2.4, turns=2.0, roll=(t * 45, 0), w=0.13, reveal=1, life=3, normal=True,
             at=(0, 0, -2.4), band="NOISE", scroll=1.4, col=("CERO_BLACK", "BANKAI_BLACK", "NONE"), alpha=1.0,
             blend=True) for t in (0, 2, 4, 6, 8, 10)],
          [M("helix", t=t, r=(0.62, 0.62), len=3.0, turns=1.5, roll=(t * 50 + k * 180, 0), w=0.05, reveal=1, life=3,
             normal=True, at=(0, 0, -3.2), band="EDGE", scroll=1.2, col=("$cl", "WHITE", "CERO_BLACK"), alpha=1.0)
           for t in range(0, 12, 2) for k in (0, 1)],
          # mottling: dark blue-black blots left hanging in the column (alpha shade, hard sprite)
          P(t=(0, 12), n=1, spr="WISP", fr="age", shape=("sphere", 0, 0.35), vf=-0.05, life=(5, 7),
            size=(0.45, 0.25, "LINEAR"), col=("GRAN_REY_SWIRL", "CERO_BLACK"), a=(0.85, 0, 0.5), roll=(True, 0, 0.3)),
          P(t=(0, 12), n=1, spr="GLOW", fr=0, life=2, size=(1.45, 1.35, "LINEAR"), col="CERO_BLACK", a=(0.8, 0, 0.4)),
          P(t=(0, 12), n=1, spr="GLOW", fr=0, life=2, size=(1.1, 1.0, "LINEAR"), col="$c", a=(1, 0, 0.4), glow=True),
          P(t=(0, 12), n=1, spr="GLOW", fr=1, life=2, size=(0.5, 0.45, "LINEAR"), col="WHITE", a=(1, 0, 0.4), glow=True),
          [M("ring", t=t, r=(0.5, 1.25), w=0.09, life=7, normal=True, at=(0, 0, -0.5), col=("$cl", "NONE", "CERO_BLACK"),
             alpha=0.85) for t in (0, 4, 8)],
          P(t=(0, 12), n=1, spr="EMBER", fr="age", shape=("sphere", 0.45, 0.6), vj=0.06, vf=-0.05, drag=0.9,
            life=(6, 9), size=(0.08, 0.03, "LINEAR"), col=("$c", "CERO_BLACK"), a=(1, 0, 0.5), glow=True, sec=True),
      ]),
]
