"""Pass 8: the mob and boss attacks (Design/MobAttacks.md sections 3 to 5): one effect kind per attack, 41 in all.

Every kind takes its colour from the call (the mob's own); the colour named on each is only what it shows with none.
Unless a row says otherwise (Design/VFX.md "Pass 8" wiring table): position = where the effect starts, direction points
along the attack and its length is the reach in blocks, scale 1 = drawn for a person-sized mob.

New in the graph for this pass (VfxGraph):
  travel=(from, out, back)  the origin runs the whole reach from tick `from` over `out` ticks, then back over `back`
                            (a crescent skimming the ground, a thrown blade wrenched back on its chain); a ribbon fed by
                            the origin draws the path, a following blade rides it
  flat=True                 the direction is laid flat (its length kept): ground runs stay on the ground
  turn=deg (P and M)        the layer's frame turned about the world up: fans of blades, beams or feathers
  end=True on a mesh        placed at the far end of the reach, as particles already could be
  l=(-a, -b) on a line      particles only between a and b of the reach (a cone of fog widening with distance)
and a sprite family, MOBMARK (draw_particles.mobmark): wolf head, clawed hand, fist, ring blade, feather blade, double
crescent axe head, barbed spear tip, bat wing. Hard-edged, tintable.

Look: hard shapes first (crescents, rods, rings, cut sprites); soft glow only as a thin core or a one-tick flash. The
three tells (BOSS_CASCADA, BOSS_SENNEN_HYORO, BOSS_FLAME_PILLAR) draw their ground warning from tick 0 and strike on
TELL_HIT = 24, the Channel class's hit tick, from the one call made when the move starts.
"""
import math

from vfx_defs import P, M, E, sparks, ground_ring, decal
from vfx_releases import shake, fov
from vfx_attacks import impact_frame, debris
from vfx_pass6 import ring_burst, shards

TELL_HIT = 24        # Design/MobAttacks.md section 1: a Channel move hits on tick 24


def mark(fr, t, size, life, col=("WHITE", "$c"), at=(0, 0, 0), fc="camera", a=(1, 0, 0.4), roll=None, end=False,
         ease="OUT_BACK", glow=False, n=1, **kw):
    """One MOBMARK sprite: a hard cut shape (wolf, hand, fist, ring blade, feather, axe, spear tip, bat wing)."""
    p = dict(t=(t, t + 1), n=n, spr="MOBMARK", fr=fr, at=at, life=life, size=(size[0], size[1], ease), col=col, a=a,
             fc=fc, end=end)
    p["glow" if glow else "bright"] = True
    if roll is not None:
        p["roll"] = roll
    p.update(kw)
    return P(**p)


def crack_run(t0, t1, col="$c", every=1):
    """Ground spikes thrown up on the travelling origin, tick by tick (a shock running along the ground)."""
    return [
        P(t=(t0, t1), every=every, n=3, spr="SHARD", fr="rand", shape=("disc", 0, 0.5), ground=True, v=(0.05, 0.15),
          vu=(0.25, 0.4), grav=0.05, drag=0.95, life=(10, 16), size=(0.13, 0.09, "LINEAR"), col=("DEBRIS", "DUST"),
          a=(1, 0, 0.3), roll=(True, 0, 0.4)),
        P(t=(t0, t1), every=every, n=2, spr="BLADE", fr=1, fc="y", shape=("disc", 0, 0.45), ground=True, life=(6, 9),
          size=(0.18, 0.42, "OUT_BACK"), col=("WHITE", col), a=(1, 0, 0.5), bright=True),
        P(t=(t0, t1), every=every * 2, n=1, spr="DUST", fr="age", shape=("disc", 0, 0.4), ground=True, vu=(0.03, 0.06),
          drag=0.9, life=(14, 20), size=(0.35, 0.8, "OUT_CUBIC"), col="DUST", a=(0.5, 0.05, 0.6), sec=True),
    ]


MOB = [
    # ================================================================================ regular hostile mobs
    E("MOB_CLEAVER_SHOCK", 20, "MEDIUM", "MOB_BONE", flat=True, travel=(0, 5, 0),
      doc="Fishbone D's Skull Cleaver (position = where the arms hit the ground, direction = flat, length = the run, 4): a "
          "hard crack runs straight ahead, bone-white spikes and grit kicked up along it, a ring where it starts",
      layers=[
          impact_frame(0, 0.9, "$cl"),
          ground_ring(0, (0.2, 1.8), w=0.25, life=8, lead="WHITE", trail="$cdeep"),
          M("beam", t=0, w=0.1, grow=5, life=16, at=(0, 0.06, 0), col=("$c", "WHITE", "$cd"), band="EDGE", scroll=0),
          decal(0, 1.3, "crack", col="SCORCH", life=60),
          crack_run(0, 6),
          shake(0, 0.8, 10, 6),
      ]),
    E("MOB_LEG_STAB_RING", 16, "MEDIUM", "MOB_BONE",
      doc="Hexapodus landing (position = the landing point, scale 1 = 2 blocks): six bone legs driven into the ground "
          "round it at once, a puff and a crack at each, a hard ring out to 2 blocks",
      layers=[
          P(t=(0, 1), n=6, spr="HOLLOWMARK", fr=3, fc="y", shape=("ring", 1.55, 1.55), even=0, at=(0, 1.3, 0),
            vu=(-0.34, -0.34), drag=0.8, life=5, size=(0.5, 0.45, "LINEAR"), col=("WHITE", "$c"), a=(1, 0, 0.3),
            roll=(False, 180, 0), bright=True),
          P(t=(3, 4), n=6, spr="BURST", fr="age", shape=("ring", 1.55, 1.55), even=0, ground=True, life=6,
            size=(0.2, 0.55, "OUT_CUBIC"), col=("WHITE", "$c"), a=(1, 0, 0.45), glow=True),
          P(t=(3, 4), n=12, spr="SHARD", fr="rand", shape=("ring", 1.5, 1.6), ground=True, v=(0.05, 0.12),
            vu=(0.18, 0.3), grav=0.05, drag=0.95, life=(10, 14), size=(0.1, 0.07, "LINEAR"), col=("DEBRIS", "DUST"),
            a=(1, 0, 0.3), roll=(True, 0, 0.4), sec=True),
          ground_ring(3, (0.4, 2.1), w=0.2, life=8, lead="$cl", trail="$cdeep"),
          decal(3, 2.0, "crack", col="SCORCH", life=60),
          shake(3, 0.6, 8, 5),
      ]),
    E("MOB_ACID_SPLASH", 80, "LARGE", "ACID",
      doc="Acidwire's spit landing (position = where it lands; lasts 4 s): a splash of green droplets, then a bubbling "
          "pool that hisses and smokes until it dries",
      layers=[
          impact_frame(0, 0.5, "$cl"),
          P(t=(0, 1), n=14, spr="MOTE", fr=1, shape=("disc", 0, 0.3), v=(0.08, 0.2), vu=(0.2, 0.35), grav=0.04,
            drag=0.97, life=(10, 14), size=(0.1, 0.06, "LINEAR"), col=("$cl", "$c"), a=(1, 0, 0.3), bright=True),
          ground_ring(0, (0.2, 1.4), w=0.12, life=8, lead="$cl", trail="$cd"),
          decal(0, 1.4, "scorch", col="$cd", life=80, alpha=0.7),
          decal(1, 1.1, "scorch", col="$c", glow=True, life=78, alpha=0.5),
          # bubbles: a hard ring sprite that swells and pops on the pool
          P(t=(2, 76), rate=0.5, spr="RING", fr=1, fc="flat", shape=("disc", 0, 1.1), ground=True, life=(8, 12),
            size=(0.05, 0.18, "OUT_BACK"), col=("$cl", "$c"), a=(1, 0.05, 0.2), bright=True),
          P(t=(2, 76), rate=0.25, spr="MOTE", fr=2, shape=("disc", 0, 1.0), ground=True, vu=(0.03, 0.06), drag=0.95,
            life=(6, 9), size=(0.08, 0.04, "LINEAR"), col=("WHITE", "$c"), a=(1, 0, 0.4), bright=True, sec=True),
          # thin acid fumes
          P(t=(4, 70), rate=0.18, spr="DUST", fr="age", shape=("disc", 0, 1.0), ground=True, vu=(0.02, 0.04),
            drag=0.96, curl=0.4, life=(20, 30), size=(0.2, 0.55, "OUT_CUBIC"), col=("$c", "SMOKE"), a=(0.35, 0.1, 0.6),
            sec=True),
      ]),
    E("MOB_SCREECH_RING", 20, "MEDIUM", "LEECH",
      doc="The Shrieker's Detonating Screech (position = its mouth): hard rings of sound thrown out flat one after "
          "another, the air round the mouth shaking, a pulse on the screens of those near",
      layers=[
          [M("ring", t=t, r=(0.4, 6.0), w=0.18 - 0.03 * i, life=10, ease="OUT_QUART", col=("WHITE", "NONE", "$cd"),
             alpha=0.95 - 0.15 * i, sec=i > 1) for i, t in enumerate((0, 3, 6, 9))],
          [M("ring", t=t, r=(0.3, 3.2), w=0.08, life=8, ease="OUT_QUART", normal=True, col=("$cl", "NONE", "NONE"),
             alpha=0.8, turn=a) for t, a in ((1, 0), (4, 90))],
          P(t=(0, 10), every=2, n=3, spr="RING", fr=1, shape=("sphere", 0.2, 0.4), life=(5, 7),
            size=(0.2, 0.9, "OUT_CUBIC"), col=("WHITE", "$c"), a=(0.9, 0, 0.6), glow=True),
          P(t=(0, 8), every=2, n=4, spr="STREAK", fr=1, shape=("ring", 0.5, 0.8), v=(0.45, 0.7), drag=0.85, life=(4, 6),
            size=(0.5, 0.18, "LINEAR"), col=("WHITE", "$c"), a=(0.85, 0, 0.5), glow=True, fc="vel"),
          M("screen", t=0, fx="pulse", r=8, col=("$c", "NONE", "NONE"), alpha=0.4, life=10, at=(0, 0, 0)),
          shake(0, 0.5, 10, 8),
      ]),
    E("MOB_HAIR_TENDRIL", 22, "MEDIUM", "SMOKE",
      doc="Grand Fisher's Hair Lash (position = the head, direction = to the target, length = the reach, up to 12): "
          "three strands whip out along the reach, coil round the target and pull back",
      layers=[
          [M("lash", t=t, r=(0, amp), w=0.07, reveal=3, life=16, col=("$c", "$cl", "$cd"), band="EDGE", alpha=1.0,
             blend=True) for t, amp in ((0, 0.8), (0, 1.3), (1, 0.5))],
          M("lash", t=0, r=(0, 1.0), w=0.025, reveal=3, life=12, col=("$cl", "WHITE", "NONE"), band="SOFT", alpha=0.8),
          # the coil closing round the target at the far end
          M("helix", t=3, r=(0.9, 0.5), len=1.8, turns=2.5, w=0.06, reveal=3, life=14, end=True, at=(0, -0.9, 0),
            col=("$c", "$cl", "$cd"), band="EDGE", alpha=1.0, blend=True),
          P(t=(3, 12), every=2, n=2, spr="STREAK", fr=1, end=True, shape=("ring", 0.6, 0.8), h=(-0.6, 0.6),
            orbit=(0.35, -0.03, 0), life=(4, 6), size=(0.35, 0.12, "LINEAR"), col=("$cl", "$c"), a=(0.9, 0, 0.5),
            bright=True, fc="vel"),
          impact_frame(3, 0.5, "$cl", end=True),
          # pulled back: strands of hair streaming toward the head along the line
          P(t=(10, 16), n=2, spr="STREAK", fr=1, shape=("line", 0.05, 0.2), l=(0, -1), vf=(-0.6, -0.4), drag=0.9,
            life=(4, 6), size=(0.4, 0.12, "LINEAR"), col=("$c", "$cd"), a=(0.8, 0, 0.5), bright=True, fc="vel"),
      ]),
    E("MOB_STOMP_QUAKE", 32, "LARGE", "DUST",
      doc="Forest Gillian's Quake Stomp (position = the foot, scale = radius / 6): a ring of cracks races out six "
          "blocks, rock and dust thrown up along it, the ground shaking",
      layers=[
          impact_frame(0, 1.6, "$cl"),
          ground_ring(0, (0.4, 6.0), w=0.55, life=12, lead="WHITE", trail="$cdeep"),
          ground_ring(1, (0.3, 5.0), w=0.22, life=12, lead="$cl", trail="NONE", sec=False),
          decal(0, 3.0, "crack", col="SCORCH", life=90),
          decal(2, 5.0, "crack", col="SCORCH", life=80, alpha=0.6),
          [P(t=(t, t + 1), n=10, spr="SHARD", fr="rand", shape=("ring", r, r + 0.4), ground=True, v=(0.05, 0.12),
             vu=(0.3, 0.5), grav=0.05, drag=0.96, life=(14, 22), size=(0.2, 0.14, "LINEAR"), col=("DEBRIS", "DUST"),
             a=(1, 0, 0.3), roll=(True, 0, 0.4), sec=i > 1) for i, (t, r) in enumerate(((1, 1.2), (3, 2.8), (5, 4.4),
                                                                                    (7, 5.6)))],
          [P(t=(t, t + 1), n=8, spr="BLADE", fr=1, fc="y", shape=("ring", r, r + 0.3), ground=True, life=(8, 11),
             size=(0.3, 0.6, "OUT_BACK"), col=("WHITE", "$c"), a=(1, 0, 0.4), bright=True)
           for t, r in ((1, 1.4), (3, 3.0), (5, 4.6))],
          P(t=(2, 8), every=2, n=6, spr="DUST", fr="age", shape=("ring", 1.5, 5.5), ground=True, v=(0.08, 0.15),
            vu=(0.03, 0.06), drag=0.9, life=(22, 30), size=(0.5, 1.3, "OUT_CUBIC"), col="$c", a=(0.5, 0.05, 0.6),
            sec=True),
          shake(0, 2.0, 18, 14),
      ]),
    E("MOB_TONGUE_SPEAR", 16, "MEDIUM", "LEECH",
      doc="Evolving Gillian's Tongue Spear (position = the mouth, direction = to the target, length = the reach, up "
          "to 10): the tongue shoots straight out with a barbed tip, strikes, and the stolen life runs back up it",
      layers=[
          M("beam", t=0, w=0.22, grow=2, life=9, col=("$c", "$cl", "$cd"), band="EDGE", scroll=0.3, alpha=1.0),
          M("beam", t=0, w=0.06, grow=2, life=8, col=("WHITE", "WHITE", "NONE"), band="SOFT", scroll=0),
          mark(6, 2, (0.55, 0.5), 6, end=True, fc="dir", ease="LINEAR"),
          impact_frame(2, 0.7, "$cl", end=True),
          ring_burst(2, (0.1, 1.2), w=0.07, life=6, col=("WHITE", "NONE", "$cd")),
          sparks(2, 6, col=("WHITE", "$c"), speed=(0.2, 0.4), end=True, sec=False),
          P(t=(2, 3), n=6, spr="MOTE", fr=1, end=True, shape=("sphere", 0, 0.2), v=(0.05, 0.12), vu=(0.0, 0.05),
            grav=0.04, life=(10, 14), size=(0.08, 0.05, "LINEAR"), col=("$c", "BLOOD"), a=(1, 0, 0.3), bright=True),
          # the heal: bright motes running back along the tongue to the mouth
          P(t=(3, 10), n=2, spr="MOTE", fr=0, shape=("line", 0, 0.08), l=(0, -1), vf=(-0.9, -0.7), life=(4, 7),
            size=(0.12, 0.05, "LINEAR"), col=("WHITE", "$cl"), a=(1, 0, 0.5), glow=True),
      ]),
    E("MOB_ABYSS_BREATH", 32, "LARGE", "BANKAI_BLACK",
      doc="Hooleer's Abyssal Breath (position = the eye, direction = along the cone, length = the reach, 14): a cone of "
          "black fog rolling out and widening with distance, withered motes falling out of it",
      layers=[
          ring_burst(0, (0.2, 1.6), w=0.1, life=8, col=("$cl", "NONE", "$cd")),
          [P(t=(0, 22), rate=rate, spr="DUST", fr="age", shape=("line", w * 0.5, w), l=l, vf=(0.08, 0.16), drag=0.94,
             curl=0.5, life=(16, 24), size=(w * 0.5, w * 1.1, "OUT_CUBIC"), col=("$cd", "BANKAI_BLACK"),
             a=(0.8, 0.15, 0.5), roll=(True, 0, 0.03), sec=i == 3)
           for i, (l, w, rate) in enumerate((((-0.001, -0.25), 0.5, 0.9), ((-0.25, -0.5), 1.1, 0.9),
                                             ((-0.5, -0.75), 1.7, 0.8), ((-0.75, -1.0), 2.3, 0.7)))],
          # the rim of the fog catches the mob's colour: thin hard wisps along the edges
          [P(t=(0, 22), rate=0.5, spr="WISP", fr="age", shape=("line", w, w * 1.1), l=l, vf=(0.05, 0.1), drag=0.94,
             life=(10, 14), size=(0.35, 0.1, "IN_CUBIC"), col=("$c", "$cd"), a=(0.8, 0.1, 0.5), glow=True)
           for l, w in (((-0.25, -0.6), 0.9), ((-0.6, -1.0), 1.9))],
          P(t=(4, 26), rate=0.6, spr="MOTE", fr=2, shape=("line", 0.2, 1.6), l=(-0.1, -1.0), vu=(-0.04, -0.02),
            grav=0.004, life=(18, 26), size=(0.06, 0.04, "LINEAR"), col=("$c", "DEBRIS"), a=(1, 0.1, 0.3),
            bright=True, sec=True),
      ]),
    E("MOB_SAND_HAND", 36, "LARGE", "SAND",
      doc="Runuganga's Sand Grab (position = the target's feet, direction = toward Runuganga): a hand of sand bursts up "
          "under the target, closes on it, and slides it toward the body, sand pouring off its fingers",
      layers=[
          P(t=(0, 1), n=12, spr="DUST", fr="age", shape=("ring", 0.3, 0.9), ground=True, v=(0.12, 0.2), vu=(0.1, 0.2),
            drag=0.88, life=(16, 22), size=(0.4, 0.9, "OUT_CUBIC"), col=("$c", "SAND_DARK"), a=(0.7, 0.05, 0.5)),
          ground_ring(0, (0.3, 1.8), w=0.3, life=10, lead="$cl", trail="SAND_DARK"),
          # the hand: a dark backing and the lit hand over it, rising out of the ground and closing
          mark(1, 1, (0.3, 1.4), 26, col=("SAND_DARK", "SAND_DARK"), at=(0, 1.0, 0), fc="y", a=(1, 0.05, 0.2),
               vu=(0.012, 0.012), vf=(0.03, 0.03), drag=0.98),
          mark(1, 1, (0.28, 1.3), 26, col=("$cl", "$c"), at=(0, 1.0, 0.02), fc="y", a=(1, 0.05, 0.2),
               vu=(0.012, 0.012), vf=(0.03, 0.03), drag=0.98),
          # the column of sand round the target, turning
          M("helix", t=1, r=(1.1, 0.6), len=2.4, turns=2.0, w=0.12, reveal=4, life=24, col=("$c", "$cl", "SAND_DARK"),
            band="NOISE", alpha=1.0, blend=True),
          P(t=(2, 28), rate=1.2, spr="DUST", fr="rand", shape=("ring", 0.4, 1.0), h=(0.4, 2.4), vu=(-0.06, -0.03),
            grav=0.01, drag=0.96, life=(12, 18), size=(0.12, 0.08, "LINEAR"), col=("$c", "SAND_DARK"),
            a=(1, 0.05, 0.3), roll=(True, 0, 0.1)),
          P(t=(14, 30), rate=0.6, spr="DUST", fr="age", shape=("disc", 0, 0.8), ground=True, vf=(0.06, 0.1),
            drag=0.95, life=(16, 22), size=(0.4, 1.0, "OUT_CUBIC"), col="$c", a=(0.5, 0.1, 0.6), sec=True),
          decal(2, 1.5, "scorch", col="SAND_DARK", life=60, alpha=0.6),
      ]),
    E("MOB_PANTHER_STREAK", 16, "MEDIUM", "GRIMMJOW_BLUE", travel=(0, 3, 0),
      doc="Grimmjow's Panther Pounce (position = the start, direction = to the end of the spring): a flat blue streak "
          "low along the spring, claw-lit afterimages, then three rapid bites flashing at the end",
      layers=[
          M("ribbon", t=0, w=0.45, points=6, band="EDGE", scroll=1.6, col=("$c", "WHITE", "$cd"), alpha=1.0),
          M("beam", t=0, w=0.08, grow=3, life=8, col=("WHITE", "WHITE", "NONE"), band="SOFT", scroll=0),
          P(t=(0, 3), n=3, spr="STREAK", fr=1, shape=("sphere", 0, 0.35), vf=(-0.3, -0.2), drag=0.8,
            life=(4, 6), size=(0.6, 0.2, "LINEAR"), col=("WHITE", "$c"), a=(0.9, 0, 0.5), glow=True, fc="dir"),
          [P(t=(t, t + 1), spr="HOLLOWMARK", fr=0, at=(0, 0, 0.3), life=4,
             size=(0.4, 0.8, "OUT_QUART"), col=("WHITE", "$c"), a=(1, 0, 0.4), bright=True, roll=(False, ang, 0))
           for t, ang in ((3, 20), (5, -35), (7, 70))],
          [impact_frame(t, 0.55, "$cl", at=(0, 0, 0.3))[1] for t in (3, 5, 7)],
          sparks(3, 6, col=("WHITE", "$c"), speed=(0.2, 0.4), at=(0, 0, 0.3)),
          P(t=(3, 4), n=4, spr="DUST", fr="age", shape=("disc", 0, 0.5), ground=True, v=(0.1, 0.2), drag=0.88,
            life=(14, 20), size=(0.35, 0.8, "OUT_CUBIC"), col="DUST", a=(0.5, 0.05, 0.6), sec=True),
      ]),
    E("MOB_LONG_RAKE", 16, "MEDIUM", "HOLLOW_RED",
      doc="Shawlong's Reaching Rake (position = the shoulder, direction = facing, scale 1 = 5 blocks out): one long claw "
          "arm swept flat through 120 degrees, its four claw tips cutting four thin arcs, blood thrown off the end",
      layers=[
          M("blade", t=0, r=(3.8, 4.6), grow=3, ease="OUT_QUART", w=0.5, span=120, sweep=3, roll=(6, 0), life=8,
            col=("$c", "WHITE", "$cd"), alpha=0.9),
          [M("arc", t=0, r=(r, r), w=0.035, span=120, sweep=3, roll=(6, 0), life=7, col=("WHITE", "NONE", "$cd"),
             alpha=1.0, sec=i == 3) for i, r in enumerate((4.3, 4.6, 4.9, 5.2))],
          P(t=(1, 4), n=4, spr="MOTE", fr=1, shape=("cone", 4.6, 5.1), cone=60, vu=(0.05, 0.12), grav=0.04,
            life=(10, 14), size=(0.09, 0.05, "LINEAR"), col=("BLOOD", "BLOOD"), a=(1, 0, 0.3), bright=True),
          sparks(2, 6, col=("WHITE", "$c"), speed=(0.2, 0.35), at=(0, 0, 4.6), life=(4, 7)),
      ]),
    E("MOB_CHARGE_DUST", 12, "SMALL", "DUST",
      doc="Yylfordt's Bull Charge, one step (position = the feet, direction = the run; played every 2 ticks): dust "
          "kicked back off the hooves, one streak of speed. Cheap: five particles a call",
      layers=[
          P(t=(0, 1), n=3, spr="DUST", fr="age", shape=("box", 0.2, 0.45), ground=True, vf=(-0.12, -0.06),
            vu=(0.02, 0.05), drag=0.9, life=(12, 16), size=(0.3, 0.7, "OUT_CUBIC"), col=("$c", "DUST"),
            a=(0.6, 0.05, 0.6)),
          P(t=(0, 1), n=1, spr="SHARD", fr="rand", shape=("box", 0.2, 0.35), ground=True, vf=(-0.12, -0.08),
            vu=(0.12, 0.18), grav=0.05, life=(8, 10), size=(0.08, 0.06, "LINEAR"), col=("DEBRIS", "DUST"),
            a=(1, 0, 0.3), roll=(True, 0, 0.4), sec=True),
          P(t=(0, 1), n=1, spr="STREAK", fr=1, at=(0, 0.9, -0.4), vf=(-0.25, -0.2), life=3, size=(0.6, 0.25, "LINEAR"),
            col=("WHITE", "$c"), a=(0.6, 0, 0.5), glow=True, fc="dir", sec=True),
      ]),
    E("MOB_HORN_IMPACT", 12, "MEDIUM", "MOB_BONE",
      doc="Yylfordt's horns striking (position = the hit, direction = the run): two horn crescents crossed on the "
          "point, a flash, a hard ring blown forward, chips of bone",
      layers=[
          impact_frame(0, 0.9, "$cl"),
          [P(t=(0, 1), spr="HITMARK", fr=0, fc="plane", life=6, size=(0.6, 1.1, "OUT_QUART"), col=("WHITE", "$c"),
             a=(1, 0, 0.4), bright=True, roll=(False, ang, 0), flip=ang < 0) for ang in (35, -35)],
          ring_burst(0, (0.2, 1.8), w=0.1, life=6, at=(0, 0, 0.3), col=("WHITE", "NONE", "$cd")),
          sparks(0, 8, col=("WHITE", "$c"), speed=(0.3, 0.55), cone=35, life=(4, 7), size=0.11, sec=False),
          shards(0, 6, ("MOB_BONE", "HOLLOW_BONE"), spr="SHARD", speed=(0.2, 0.4), glow=False),
          shake(0, 0.7, 8, 5),
      ]),
    E("MOB_KICK_BURST", 12, "MEDIUM", "CERO_RED",
      doc="Apacci's Buck Kick (position = where the hooves meet the foe, direction = the kick): two hoof flashes side by "
          "side, a fan of force thrown along the kick, a ring and a puff of dust",
      layers=[
          [impact_frame(0, 0.55, "$cl", at=(x, 0, 0))[0] for x in (0.3, -0.3)],
          [P(t=(0, 1), spr="BURST", fr="age", at=(x, 0, 0), life=6, size=(0.3, 0.7, "OUT_CUBIC"), col=("WHITE", "$c"),
             a=(1, 0, 0.45), glow=True, roll=(True, 0, 0)) for x in (0.3, -0.3)],
          M("arc", t=0, r=(2.2, 2.2), w=0.12, span=70, sweep=1, life=5, col=("WHITE", "NONE", "$cd"), alpha=1.0),
          M("arc", t=1, r=(3.2, 3.2), w=0.06, span=60, sweep=1, life=5, col=("$c", "NONE", "NONE"), alpha=0.8, sec=True),
          ring_burst(0, (0.2, 1.4), w=0.08, life=5, at=(0, 0, 0.2), col=("WHITE", "NONE", "$cd")),
          P(t=(0, 2), n=6, spr="STREAK", fr=1, shape=("cone", 0, 0.2), cone=25, vf=(0.5, 0.8), drag=0.8, life=(3, 5),
            size=(0.55, 0.2, "LINEAR"), col=("WHITE", "$c"), a=(0.9, 0, 0.5), glow=True, fc="vel"),
          P(t=(0, 1), n=3, spr="DUST", fr="age", shape=("sphere", 0, 0.3), at=(0, -0.8, -0.4), v=(0.05, 0.1),
            drag=0.9, life=(14, 18), size=(0.35, 0.8, "OUT_CUBIC"), col="DUST", a=(0.45, 0.05, 0.6), sec=True),
          shake(0, 0.6, 8, 5),
      ]),
    E("MOB_COIL_BIND", 40, "MEDIUM", "MOB_BONE",
      doc="Sung-Sun's Constrict (position = the target's middle, scale = its height / 2; lasts 2 s): a serpent's body "
          "coils up round the target, its head over the coil, and squeezes every half second, poison dripping",
      layers=[
          M("helix", t=0, r=(0.85, 0.7), len=2.0, turns=3.0, w=0.22, reveal=4, life=40, at=(0, -1.0, 0),
            col=("$c", "$cl", "$cd"), band="EDGE", alpha=1.0, blend=True),
          M("helix", t=0, r=(0.9, 0.75), len=2.0, turns=3.0, w=0.05, reveal=4, life=40, at=(0, -1.0, 0),
            col=("$cl", "WHITE", "NONE"), band="SOFT", alpha=0.7),
          P(t=(4, 5), spr="SEGMENT", fr=2, at=(0.3, 1.25, 0), life=36, size=(0.25, 0.45, "OUT_BACK"),
            col=("$cl", "$c"), a=(1, 0.05, 0.2), bright=True),
          # the squeeze every half second: a hard ring tightening on the body and a spit of poison
          [M("ring", t=t, r=(1.1, 0.55), w=0.07, life=5, ease="IN_CUBIC", at=(0, h, 0), col=("WHITE", "NONE", "$cd"),
             alpha=0.95) for t in (10, 20, 30, 39) for h in (-0.4, 0.4)],
          [sparks(t, 4, col=("WHITE", "$c"), speed=(0.12, 0.25), life=(4, 6), size=0.08) for t in (10, 20, 30, 39)],
          P(t=(4, 40), rate=0.25, spr="MOTE", fr=1, shape=("ring", 0.6, 0.8), h=(-0.8, 0.8), vu=(-0.05, -0.02),
            grav=0.03, life=(10, 14), size=(0.07, 0.05, "LINEAR"), col=("ACID", "ACID"), a=(1, 0, 0.3), bright=True),
      ]),
    E("MOB_AXE_SLAM", 28, "LARGE", "STEEL_GREY",
      doc="Jidanbo's Banzai Jidanda Matsuri (position = where the two axes land, scale 1 = a 4.5-block burst): two axe "
          "blades bite the ground side by side, a double flash, a heavy ring out to 4.5, cracks, rock thrown",
      layers=[
          [P(t=(0, 1), spr="BLADE", fr=4, fc="y", at=(x, 0.7, 0), life=10, size=(0.6, 0.85, "OUT_QUART"),
             col=("WHITE", "$c"), a=(1, 0, 0.4), bright=True, roll=(False, 180, 0)) for x in (0.9, -0.9)],
          [layer for x in (0.9, -0.9) for layer in impact_frame(0, 1.1, "$cl", at=(x, 0.3, 0))],
          ground_ring(0, (0.6, 4.5), w=0.5, life=11, lead="WHITE", trail="$cdeep"),
          ground_ring(2, (0.4, 3.4), w=0.15, life=10, lead="$cl", trail="NONE"),
          decal(0, 2.6, "crack", col="SCORCH", life=90),
          shards(0, 14, ("DEBRIS", "DUST"), spr="SHARD", speed=(0.25, 0.5), glow=False),
          P(t=(1, 5), every=2, n=6, spr="DUST", fr="age", shape=("ring", 0.8, 3.8), ground=True, v=(0.08, 0.15),
            vu=(0.03, 0.06), drag=0.9, life=(20, 28), size=(0.5, 1.2, "OUT_CUBIC"), col="DUST", a=(0.5, 0.05, 0.6),
            sec=True),
          shake(0, 1.6, 16, 10),
      ]),
]


VASTO = [
    # ================================================================================ Vasto Lordes
    E("BOSS_OLA_AZUL", 22, "LARGE", "HARRIBEL_YELLOW", flat=True, travel=(0, 9, 0),
      doc="Harribel's Ola Azul (position = the blade's start near the ground, direction = flat, length = the run, 18): a "
          "crescent of water skims along the ground, its white crest cutting, spray and foam thrown off, a wake behind",
      layers=[
          M("blade", t=0, follow=True, r=(1.4, 2.1), grow=3, ease="OUT_CUBIC", w=0.55, span=150, roll=(8, 0),
            at=(0, 0.6, 0), col=("$c", "WHITE", "$cd"), alpha=1.0),
          M("blade", t=0, follow=True, r=(1.0, 1.6), grow=3, ease="OUT_CUBIC", w=0.2, span=130, roll=(8, 0),
            at=(0, 0.6, -0.25), col=("WATER_BLUE", "$cl", "NONE"), alpha=0.8),
          M("ribbon", t=0, w=0.7, points=8, band="NOISE", scroll=1.2, normal=True, at=(0, 0.15, 0),
            col=("$c", "WHITE", "WATER_BLUE"), alpha=0.85),
          P(t=(0, 10), n=4, spr="MOTE", fr=1, shape=("ring", 1.0, 1.8), at=(0, 0.4, 0), v=(0.05, 0.12),
            vu=(0.15, 0.3), vf=(-0.05, 0.05), grav=0.04, life=(8, 12), size=(0.1, 0.06, "LINEAR"),
            col=("WHITE", "$c"), a=(1, 0, 0.3), bright=True),
          P(t=(0, 10), n=2, spr="DUST", fr="age", shape=("disc", 0, 1.2), ground=True, vu=(0.02, 0.05), drag=0.9,
            life=(12, 18), size=(0.3, 0.8, "OUT_CUBIC"), col=("WHITE", "WATER_BLUE"), a=(0.5, 0.05, 0.6), sec=True),
          # where it ends: the crest breaks in a splash
          P(t=(9, 10), n=14, spr="MOTE", fr=1, shape=("ring", 0.5, 1.6), at=(0, 0.5, 0), v=(0.1, 0.25), vu=(0.2, 0.4),
            grav=0.04, life=(10, 16), size=(0.12, 0.06, "LINEAR"), col=("WHITE", "$c"), a=(1, 0, 0.3), bright=True),
          ring_burst(9, (0.3, 2.4), w=0.1, life=7, normal=False, at=(0, 0.2, 0), col=("WHITE", "NONE", "$cd")),
      ]),
    E("BOSS_CASCADA", 44, "LARGE", "HARRIBEL_YELLOW",
      doc="Harribel's Cascada (position = the target's spot, scale 1 = 3 blocks; one call when the move starts): a ring "
          "of the boss's colour drawn round the spot with drops falling into it, then on tick 24 a torrent crashes down "
          "on it and throws a wall of water outward",
      layers=[
          # the tell: a hard ring on the ground and a shadow, drops starting to fall
          M("ring", t=0, r=(3.4, 3.0), w=0.1, life=TELL_HIT + 2, ease="OUT_QUART", ground=True,
            col=("$c", "NONE", "$cd"), alpha=0.95),
          M("ring", t=4, r=(0.3, 3.0), w=0.05, life=TELL_HIT - 2, ease="OUT_QUART", ground=True,
            col=("$cl", "NONE", "NONE"), alpha=0.6),
          decal(0, 3.0, "sigil", col="$c", life=TELL_HIT + 4, alpha=0.4, glow=True),
          P(t=(4, TELL_HIT), rate=0.8, spr="STREAK", fr=1, shape=("disc", 0, 2.8), at=(0, 7, 0), vu=(-0.7, -0.6),
            life=(8, 10), size=(0.4, 0.3, "LINEAR"), col=("WHITE", "$c"), a=(0.9, 0.05, 0.3), glow=True, fc="vel"),
          # the torrent: a solid column of water from above, white heart, edged in the colour
          M("beam", t=TELL_HIT - 2, w=1.6, len=9, grow=2, life=12, vertical=True, col=("$c", "WHITE", "$cd"),
            band="NOISE", scroll=-2.0, alpha=1.0),
          [M("beam", t=TELL_HIT - 2, w=0.35, len=9, grow=2, life=10, vertical=True,
             at=(2.0 * math.sin(a), 0, 2.0 * math.cos(a)), col=("$cl", "WHITE", "NONE"), band="EDGE", scroll=-2.5,
             alpha=0.9, sec=True) for a in (0.4, 2.5, 4.6)],
          impact_frame(TELL_HIT, 2.0, "$cl", at=(0, 0.6, 0)),
          ring_burst(TELL_HIT, (1.0, 5.5), w=0.5, life=10, normal=False, at=(0, 0.1, 0), col=("WHITE", "NONE", "$cd")),
          ground_ring(TELL_HIT + 1, (1.0, 4.5), w=0.25, life=10, lead="$cl", trail="NONE"),
          # the wall of water thrown outward
          P(t=(TELL_HIT, TELL_HIT + 3), n=14, spr="MOTE", fr=1, shape=("ring", 1.8, 3.0), at=(0, 0.3, 0),
            v=(0.25, 0.45), vu=(0.25, 0.45), grav=0.045, drag=0.96, life=(12, 18), size=(0.14, 0.07, "LINEAR"),
            col=("WHITE", "$c"), a=(1, 0, 0.3), bright=True),
          P(t=(TELL_HIT, TELL_HIT + 2), n=8, spr="DUST", fr="age", shape=("ring", 2.0, 3.0), ground=True,
            v=(0.15, 0.3), vu=(0.03, 0.08), drag=0.9, life=(16, 22), size=(0.6, 1.4, "OUT_CUBIC"),
            col=("WHITE", "WATER_BLUE"), a=(0.55, 0.05, 0.6), sec=True),
          decal(TELL_HIT, 3.2, "scorch", col="WATER_BLUE", life=60, alpha=0.45),
          shake(TELL_HIT, 1.6, 16, 10),
      ]),
    E("BOSS_RESPIRA", 40, "LARGE", "BARAGGAN_PURPLE",
      doc="Baraggan's Respira (position = the mouth, direction = along the cone, length = the reach, 10): a black-purple "
          "miasma creeps out, low and widening, rot motes and ash drifting down out of it",
      layers=[
          [P(t=(0, 30), rate=rate, spr="DUST", fr="age", shape=("line", w * 0.4, w), l=l, vf=(0.02, 0.06),
             vu=(-0.01, 0.01), drag=0.95, curl=0.6, life=(22, 32), size=(w * 0.4, w * 1.0, "OUT_CUBIC"),
             col=("$cd", "BANKAI_BLACK"), a=(0.75, 0.2, 0.5), roll=(True, 0, 0.02), sec=i == 3)
           for i, (l, w, rate) in enumerate((((-0.001, -0.3), 0.5, 0.6), ((-0.3, -0.6), 1.0, 0.6),
                                             ((-0.6, -0.85), 1.5, 0.55), ((-0.85, -1.0), 1.9, 0.45)))],
          [P(t=(0, 30), rate=0.45, spr="WISP", fr="age", shape=("line", w, w * 1.1), l=l, vf=(0.02, 0.05),
             vu=(0.01, 0.03), drag=0.95, life=(12, 18), size=(0.4, 0.12, "IN_CUBIC"), col=("$c", "$cd"),
             a=(0.85, 0.1, 0.5), glow=True) for l, w in (((-0.1, -0.5), 0.7), ((-0.5, -1.0), 1.5))],
          # ash and rot motes falling out of it, and the ground it passes greying
          P(t=(4, 34), rate=0.6, spr="MOTE", fr=2, shape=("line", 0.3, 1.6), l=(-0.1, -1.0), vu=(-0.03, -0.015),
            vj=0.01, life=(20, 30), size=(0.06, 0.04, "LINEAR"), col=("$cl", "DEBRIS"), a=(1, 0.1, 0.3), bright=True),
          P(t=(6, 30), rate=0.3, spr="DUST", fr="rand", fc="flat", shape=("line", 0.2, 1.4), l=(-0.2, -1.0),
            ground=True, life=(30, 40), size=(0.4, 0.45, "LINEAR"), col=("SMOKE", "SCORCH"), a=(0.5, 0.2, 0.4),
            roll=(True, 0, 0), sec=True),
      ]),
    E("BOSS_SENESCENCIA", 100, "LARGE", "BARAGGAN_PURPLE",
      doc="Baraggan's Senescencia (position = the centre, scale = radius / 8; lasts 5 s): time slows inside a dim dome "
          "eight blocks across: a clock-face ring of twelve standing marks on the ground, its hand sweeping round once, "
          "motes hanging in the air, dust crumbling down",
      layers=[
          M("dome", t=0, r=(1.0, 8.0), life=100, ease="OUT_QUART", ground=True, col=("$cd", "NONE", "$c"), alpha=0.35),
          M("ring", t=0, r=(8.0, 8.0), w=0.18, life=100, ease="LINEAR", ground=True, col=("$c", "NONE", "$cd"),
            alpha=0.95),
          M("ring", t=0, r=(0.5, 6.4), w=0.06, life=20, ease="OUT_QUART", ground=True, col=("$cl", "NONE", "NONE"),
            alpha=0.8),
          M("ring", t=0, r=(6.4, 6.4), w=0.05, life=100, ease="LINEAR", ground=True, col=("$cl", "NONE", "NONE"),
            alpha=0.7),
          decal(0, 8.0, "sigil", col="$c", glow=True, life=100, alpha=0.3),
          # twelve hour marks standing round the ring
          P(t=(2, 3), n=12, spr="HITMARK", fr=6, fc="y", shape=("ring", 7.2, 7.2), even=0, at=(0, 0.5, 0), life=96,
            size=(0.2, 0.5, "OUT_BACK"), col=("$cl", "$c"), a=(1, 0.05, 0.1), bright=True),
          # the hand: a rod lying on the ground, re-laid round the dial every five ticks
          [P(t=(4 + 5 * k, 5 + 5 * k), n=4, spr="MOTE", fr=0, shape=("line", 0, 0), l=(1.2, 6.6), even=0, turn=k * 19,
             ground=True, life=6, size=(0.22, 0.22, "LINEAR"), col=("$cl", "$c"), a=(1, 0, 0.3), glow=True)
           for k in range(19)],
          # motes that hang almost still, and dust crumbling down
          P(t=(4, 96), rate=0.5, spr="MOTE", fr=0, shape=("disc", 0, 7.5), h=(0.3, 3.5), vj=0.004, drag=0.8,
            life=(30, 40), size=(0.08, 0.06, "LINEAR"), col=("$cl", "$c"), a=(1, 0.2, 0.3), glow=True),
          P(t=(6, 96), rate=0.35, spr="DUST", fr="rand", shape=("disc", 0, 7.0), h=(1.5, 4.0), vu=(-0.03, -0.015),
            drag=0.98, life=(30, 40), size=(0.07, 0.05, "LINEAR"), col=("DUST", "DEBRIS"), a=(1, 0.1, 0.3),
            roll=(True, 0, 0.05), sec=True),
      ]),
    E("BOSS_WING_DIVE", 16, "MEDIUM", "CERO_GREEN", travel=(0, 5, 0),
      doc="Ulquiorra's Black Wing Dive (position = the start, direction = to the end of the dive): two black bat wings "
          "folded round a body diving along the line, a black trail with a green edge, a hard green flash at the end",
      layers=[
          M("ribbon", t=0, w=0.6, points=6, band="EDGE", scroll=1.4, col=("BANKAI_BLACK", "$c", "BANKAI_BLACK"),
            alpha=1.0, blend=True),
          M("beam", t=0, w=0.06, grow=5, life=9, col=("$c", "WHITE", "NONE"), band="SOFT", scroll=0),
          [mark(7, t, (0.9, 0.9), 2, col=("BANKAI_BLACK", "$cd"), fc="dir", a=(1, 0, 0.2), ease="LINEAR",
                roll=(False, rl, 0), flip=fl) for t in range(0, 6) for rl, fl in ((-60, False), (60, True))],
          P(t=(0, 6), n=3, spr="WISP", fr="age", shape=("sphere", 0.2, 0.6), vf=(-0.15, -0.05), drag=0.85,
            life=(8, 12), size=(0.35, 0.1, "IN_CUBIC"), col=("BANKAI_BLACK", "$c"), a=(0.9, 0.1, 0.5)),
          impact_frame(5, 1.0, "$cl"),
          ring_burst(5, (0.3, 2.6), w=0.12, life=7, col=("$cl", "NONE", "BANKAI_BLACK")),
          sparks(5, 8, col=("WHITE", "$c"), speed=(0.3, 0.5), cone=40, life=(4, 7), sec=False),
          P(t=(5, 6), n=8, spr="MOBMARK", fr=4, shape=("sphere", 0, 0.4), v=(0.15, 0.3), vu=(0.05, 0.15), grav=0.01,
            drag=0.92, life=(14, 20), size=(0.18, 0.14, "LINEAR"), col=("BANKAI_BLACK", "$cd"), a=(1, 0, 0.4),
            roll=(True, 0, 0.2), bright=True, sec=True),
          shake(5, 0.9, 10, 6),
      ]),
    E("BOSS_BLADE_RUSH", 16, "MEDIUM", "WHITE_CRIMSON", travel=(0, 4, 0),
      doc="White's Blade Rush (position = the start, direction = the dash, 12): the forearm blade leads a crimson streak "
          "straight through, cut marks left hanging along the line, a crescent and sparks where it stops",
      layers=[
          M("ribbon", t=0, w=0.5, points=7, band="EDGE", scroll=1.8, col=("$c", "WHITE", "$cd"), alpha=1.0),
          M("beam", t=0, w=0.07, grow=4, life=10, col=("WHITE", "WHITE", "NONE"), band="SOFT", scroll=0),
          [P(t=(t, t + 1), spr="HOLLOWMARK", fr=3, fc="dir", at=(0, 0, 0.6), life=2, size=(0.7, 0.7, "LINEAR"),
             col=("WHITE", "$c"), a=(1, 0, 0.2), bright=True) for t in range(0, 5)],
          P(t=(0, 4), n=2, spr="HITMARK", fr=0, shape=("sphere", 0, 0.5), life=(8, 12),
            size=(0.4, 0.5, "OUT_QUART"), col=("WHITE", "$c"), a=(1, 0.05, 0.4), bright=True, roll=(True, 0, 0)),
          M("blade", t=4, r=(1.2, 1.8), grow=2, ease="OUT_QUART", w=0.4, span=140, sweep=2, roll=(35, 10), life=7,
            at=(0, 0, 0.4), col=("$c", "WHITE", "$cd"), alpha=1.0),
          sparks(4, 8, col=("WHITE", "$c"), speed=(0.25, 0.5), at=(0, 0, 0.4), cone=40, life=(4, 7), sec=False),
          shake(4, 0.7, 10, 5),
      ]),
    E("BOSS_BLADE_SWEEP", 14, "MEDIUM", "WHITE_CRIMSON",
      doc="White's Kill Sweep (position = the chest, scale 1 = 4 blocks): a full turn of the blade arm, a crimson ring "
          "of cut with a white edge all round, sparks flung off its rim, a ring on the ground",
      layers=[
          [M("blade", t=t, r=(3.2, 4.0), grow=2, ease="OUT_QUART", w=0.45, span=185, sweep=2, roll=(4, 0), life=7,
             turn=turn, col=("$c", "WHITE", "$cd"), alpha=1.0) for t, turn in ((0, 0), (2, 180))],
          [M("arc", t=t, r=(4.1, 4.1), w=0.04, span=185, sweep=2, roll=(4, 0), life=6, turn=turn,
             col=("WHITE", "NONE", "NONE"), alpha=1.0) for t, turn in ((0, 0), (2, 180))],
          P(t=(1, 4), n=4, spr="SPARK", fr="rand", shape=("ring", 3.8, 4.1), v=(0.2, 0.35), vu=(0.05, 0.12),
            grav=0.02, drag=0.86, life=(5, 8), size=(0.12, 0.04, "LINEAR"), col=("WHITE", "$c"), a=(1, 0, 0.5),
            glow=True, fc="vel"),
          ground_ring(1, (0.5, 4.4), w=0.16, life=8, lead="$cl", trail="$cdeep"),
          shake(2, 0.8, 10, 6),
      ]),
    E("BOSS_SONIDO_CUT", 12, "MEDIUM", "CERO_BLACK",
      doc="The Horned Hollow's Sonido Strike, the cut (position = the target's chest, direction = the cut): one heavy "
          "diagonal crescent, dark with a red edge, a white slit through it, the air cracked",
      layers=[
          M("blade", t=0, r=(1.4, 2.0), grow=2, ease="OUT_QUART", w=0.6, span=150, sweep=2, roll=(55, 8), life=8,
            pivot=True, col=("$c", "WHITE", "$cd"), alpha=1.0, blend=True),
          M("arc", t=0, r=(2.0, 2.0), w=0.05, span=140, sweep=2, roll=(55, 8), life=6, col=("WHITE", "NONE", "NONE"),
            alpha=1.0),
          impact_frame(1, 0.9, "$cl"),
          P(t=(1, 2), spr="HITMARK", fr=0, fc="plane", life=6, size=(0.7, 1.3, "OUT_QUART"), col=("WHITE", "$c"),
            a=(1, 0, 0.4), bright=True, roll=(False, 55, 0)),
          sparks(1, 8, col=("WHITE", "$c"), speed=(0.3, 0.55), cone=50, life=(4, 7), size=0.1, sec=False),
          shake(1, 0.8, 8, 5),
      ]),
    E("BOSS_BLADE_THROW", 18, "MEDIUM", "CERO_BLACK", travel=(0, 7, 7),
      doc="The Horned Hollow's Thrown Blade (position = the hand, direction = the throw, 14): the sword spins out along "
          "the line on its chain and is wrenched back, a dark blur of its turning, the chain drawn behind it",
      layers=[
          # the chain: a thin rust-dark line drawn behind the blade all the way out and back
          M("ribbon", t=0, w=0.06, points=16, band="EDGE", scroll=0.2, col=("CHAIN_RUST", "$cl", "SMOKE"), alpha=1.0,
            blend=True),
          # the spinning blade, re-drawn each tick at a new turn, and the dark disc of its spin
          [P(t=(t, t + 1), spr="BLADE", fr=0, life=2, size=(0.75, 0.75, "LINEAR"), col=("$cl", "$c"),
             a=(1, 0, 0.1), bright=True, roll=(False, t * 75, 0)) for t in range(0, 14)],
          P(t=(0, 14), n=1, spr="RING", fr=0, life=2, size=(0.75, 0.75, "LINEAR"), col=("$c", "$cd"), a=(0.5, 0, 0.2),
            glow=True),
          P(t=(0, 14), every=2, n=1, spr="SPARK", fr="rand", shape=("sphere", 0.5, 0.7), v=(0.1, 0.2), drag=0.86,
            life=(4, 6), size=(0.1, 0.04, "LINEAR"), col=("WHITE", "$c"), a=(1, 0, 0.5), glow=True, fc="vel",
            sec=True),
          impact_frame(7, 0.7, "$cl"),
          sparks(7, 6, col=("WHITE", "$c"), speed=(0.2, 0.4), life=(4, 7), sec=False),
      ]),
]


CAPTAINS = [
    # ================================================================================ captains
    E("BOSS_BYAKURAI", 12, "MEDIUM", "SAKURA_PALE",
      doc="Byakuya's Hado 4 Byakurai (position = the fingertip, direction = to the end, 20): a pale lance of lightning "
          "the whole reach in one tick, forks crackling off it, a ring at the fingers and a burst at the end",
      layers=[
          M("beam", t=0, w=0.32, grow=1, life=6, col=("$c", "WHITE", "$cd"), band="ELECTRIC", scroll=2.0, alpha=1.0),
          M("beam", t=0, w=0.09, grow=1, life=7, col=("WHITE", "WHITE", "NONE"), band="SOFT", scroll=0),
          P(t=(0, 4), n=3, spr="BOLT", fr="rand", shape=("line", 0.1, 0.3), l=(0, -1), life=(2, 3),
            size=(0.35, 0.3, "LINEAR"), col=("WHITE", "$c"), a=(1, 0, 0.5), glow=True, roll=(True, 0, 0)),
          ring_burst(0, (0.1, 0.9), w=0.05, life=5, col=("WHITE", "NONE", "$cd")),
          impact_frame(1, 0.9, "$cl", end=True),
          sparks(1, 8, col=("WHITE", "$c"), speed=(0.25, 0.5), end=True, life=(4, 7), sec=False),
          M("ring", t=1, r=(0.2, 1.6), w=0.08, life=6, normal=True, end=True, col=("WHITE", "NONE", "$cd"), alpha=1.0),
      ]),
    E("BOSS_SENNEN_HYORO", 50, "LARGE", "ICE_CYAN",
      doc="Hitsugaya's Sennen Hyoro (position = the target's spot, scale = ring radius / 5; one call when the move "
          "starts): a frost ring is drawn round the spot and ice pillars stand up on it, they slide in, and on tick 24 "
          "slam shut: a white flash, shards and frost",
      layers=[
          M("helix", t=0, r=(5.0, 5.0), len=0.02, turns=1.0, w=0.1, reveal=5, life=TELL_HIT + 2, band="EDGE",
            col=("ICE_WHITE", "WHITE", "ICE_DEEP"), alpha=1.0, at=(0, 0.06, 0)),
          decal(1, 5.4, "frost", col="$c", glow=True, life=TELL_HIT + 30, alpha=0.5),
          # ten pillars stand up on the ring, then slide in to the middle by the hit
          P(t=(4, 5), n=10, spr="BLADE", fr=1, fc="y", shape=("ring", 5.0, 5.0), even=0, at=(0, 1.3, 0),
            v=(-0.0, -0.0), life=4, size=(0.3, 1.3, "OUT_BACK"), col=("ICE_WHITE", "$c"), a=(1, 0, 0.1), bright=True),
          P(t=(8, 9), n=10, spr="BLADE", fr=1, fc="y", shape=("ring", 5.0, 5.0), even=0, at=(0, 1.3, 0),
            v=(-0.27, -0.27), life=TELL_HIT - 8, size=(1.3, 1.3, "LINEAR"), col=("ICE_WHITE", "$c"),
            a=(1, 0.02, 0.05), bright=True),
          P(t=(8, TELL_HIT), rate=0.8, spr="DUST", fr="age", shape=("ring", 1.0, 5.0), ground=True, attract=0.03,
            drag=0.85, life=(10, 14), size=(0.35, 0.15, "LINEAR"), col="ICE_WHITE", a=(0.4, 0.1, 0.4), sec=True),
          # the crush
          [M("beam", t=TELL_HIT, w=0.16, len=3.6, life=22, grow=2, vertical=True,
             at=(0.9 * math.sin(i * math.pi / 3), 0, 0.9 * math.cos(i * math.pi / 3)),
             col=("$c", "ICE_WHITE", "ICE_DEEP"), band="EDGE", scroll=0.4, alpha=1.0) for i in range(6)],
          M("dome", t=TELL_HIT, r=(2.0, 1.3), life=20, ease="OUT_QUART", at=(0, 1.3, 0),
            col=("ICE_WHITE", "NONE", "ICE_DEEP"), alpha=0.7),
          impact_frame(TELL_HIT, 1.8, "ICE_WHITE", at=(0, 1.5, 0)),
          ring_burst(TELL_HIT, (0.5, 3.6), w=0.16, life=9, normal=False, at=(0, 0.1, 0),
                     col=("WHITE", "NONE", "ICE_DEEP")),
          shards(TELL_HIT, 14, ("WHITE", "$c"), spr="FLAKE", fr=2, speed=(0.25, 0.5), at=(0, 1.4, 0)),
          shake(TELL_HIT, 1.2, 12, 9),
      ]),
    E("BOSS_KENDO_CLEAVE", 26, "LARGE", "KENPACHI_YELLOW", flat=True, travel=(0, 4, 0),
      doc="Kenpachi's two-handed strike (position = where the blade meets the ground, direction = flat, length = the "
          "split, 10): a white blow, then the ground splits straight ahead, a wall of his yellow Reiatsu standing up out "
          "of the split as it runs, rock thrown",
      layers=[
          impact_frame(0, 1.6, "$cl", at=(0, 0.4, 0)),
          P(t=(0, 1), spr="HITMARK", fr=6, fc="y", at=(0, 1.6, 0), life=6, size=(0.6, 2.0, "OUT_QUART"),
            col=("WHITE", "$c"), a=(1, 0, 0.5), glow=True),
          M("beam", t=0, w=0.2, grow=4, life=22, at=(0, 0.06, 0), col=("$c", "WHITE", "SCORCH"), band="EDGE",
            scroll=0),
          [decal(t, 1.0, "crack", col="SCORCH", life=80) for t in (0, 1, 2, 3, 4)],
          P(t=(0, 5), n=3, spr="STREAK", fr=0, fc="y", shape=("box", 0, 0.15), ground=True, life=(6, 9),
            size=(0.35, 1.2, "OUT_QUART"), col=("WHITE", "$c"), a=(0.9, 0, 0.6), glow=True),
          crack_run(0, 5),
          ground_ring(0, (0.4, 2.4), w=0.3, life=9, lead="WHITE", trail="$cdeep"),
          shake(0, 1.8, 16, 10),
      ]),
    E("BOSS_REIATSU_FLARE", 36, "LARGE", "KENPACHI_YELLOW",
      doc="Kenpachi's Reiatsu flare (position = the feet, scale 1 = 7 blocks): his pressure erupts in a tall column of "
          "yellow flame-like Reiatsu, a dome of force and a hard ring thrown out to seven blocks, the screens pressed",
      layers=[
          M("beam", t=0, w=1.1, len=7, grow=2, life=20, vertical=True, col=("$c", "WHITE", "$cd"), band="FLAME",
            scroll=-1.5, alpha=1.0, nofirst=True),
          P(t=(0, 24), rate=3.0, spr="WISP", fr="age", shape=("ring", 0.4, 1.0), h=(0, 1.5), vu=(0.2, 0.35),
            drag=0.92, curl=0.8, life=(10, 16), size=(0.6, 0.15, "IN_CUBIC"), col=("$cl", "$c"), a=(0.9, 0.1, 0.5),
            glow=True),
          impact_frame(0, 2.2, "$cl", at=(0, 1.2, 0)),
          M("dome", t=0, r=(0.5, 7.0), life=10, ease="OUT_QUART", ground=True, col=("$c", "NONE", "$cd"), alpha=0.5),
          ground_ring(0, (0.5, 7.0), w=0.5, life=10, lead="WHITE", trail="$cdeep"),
          ground_ring(3, (0.5, 5.5), w=0.2, life=10, lead="$cl", trail="NONE"),
          P(t=(0, 3), n=10, spr="STREAK", fr=1, shape=("ring", 0.8, 1.2), at=(0, 1.0, 0), v=(0.6, 0.9), drag=0.85,
            life=(5, 7), size=(0.7, 0.25, "LINEAR"), col=("WHITE", "$c"), a=(0.9, 0, 0.5), glow=True, fc="vel"),
          P(t=(1, 4), n=8, spr="DUST", fr="age", shape=("ring", 1.5, 2.5), ground=True, v=(0.3, 0.45), drag=0.9,
            life=(18, 24), size=(0.5, 1.2, "OUT_CUBIC"), col="DUST", a=(0.5, 0.05, 0.6), sec=True),
          M("press", t=0, r=(0, 9), w=2, life=20),
          shake(0, 2.2, 18, 14), fov(0, 0.08, 10, self=False, r=8),
      ]),
    E("BOSS_FLAME_PILLAR", 48, "LARGE", "FIRE_ORANGE",
      doc="Yamamoto's Ennetsu Jigoku, one circle (position = the circle's centre, scale 1 = 1.5 blocks; one call when "
          "the move starts): a burning ring drawn on the ground, small flames licking round it, then on tick 24 a "
          "pillar of fire roars up out of it",
      layers=[
          M("ring", t=0, r=(1.8, 1.5), w=0.14, life=TELL_HIT + 4, ease="OUT_QUART", ground=True,
            col=("$c", "NONE", "FIRE_DARK"), alpha=1.0),
          decal(0, 1.6, "sigil", col="$c", glow=True, life=TELL_HIT + 2, alpha=0.55),
          P(t=(2, TELL_HIT), every=2, n=3, spr="FLAME", fr="age", shape=("ring", 1.5, 1.5), ground=True,
            vu=(0.03, 0.06), life=(6, 9), size=(0.25, 0.12, "LINEAR"), col=("FIRE_WHITE", "$c"), a=(1, 0.05, 0.4),
            glow=True, fc="y"),
          P(t=(10, TELL_HIT), rate=0.5, spr="EMBER", fr="age", shape=("disc", 0, 1.4), ground=True, vu=(0.04, 0.08),
            life=(10, 16), size=(0.07, 0.03, "LINEAR"), col=("FIRE_WHITE", "$c"), a=(1, 0, 0.5), glow=True),
          # the pillar
          M("beam", t=TELL_HIT, w=1.3, len=9, grow=2, life=18, vertical=True, col=("$c", "FIRE_WHITE", "FIRE_DARK"),
            band="FLAME", scroll=-2.2, alpha=1.0),
          P(t=(TELL_HIT, TELL_HIT + 14), rate=3.0, spr="FLAME", fr="age", shape=("disc", 0, 1.2), h=(0, 1.0),
            vu=(0.35, 0.55), drag=0.95, life=(10, 14), size=(0.7, 0.3, "LINEAR"), col=("FIRE_WHITE", "$c"),
            a=(1, 0.05, 0.4), glow=True, fc="y"),
          impact_frame(TELL_HIT, 1.6, "FIRE_WHITE", at=(0, 0.8, 0)),
          ring_burst(TELL_HIT, (0.5, 3.0), w=0.2, life=8, normal=False, at=(0, 0.1, 0),
                     col=("FIRE_WHITE", "NONE", "FIRE_DARK")),
          P(t=(TELL_HIT, TELL_HIT + 2), n=10, spr="EMBER", fr="age", shape=("sphere", 0, 0.6), at=(0, 1, 0),
            v=(0.2, 0.4), vu=(0.2, 0.4), grav=0.01, drag=0.92, life=(16, 24), size=(0.08, 0.03, "LINEAR"),
            col=("FIRE_WHITE", "$c"), a=(1, 0, 0.5), glow=True, sec=True),
          decal(TELL_HIT, 1.8, "scorch", life=100),
          shake(TELL_HIT, 1.2, 12, 8),
      ]),
]


ESPADA = [
    # ================================================================================ Espada and Privaron
    E("BOSS_DESGARRON", 16, "LARGE", "GRIMMJOW_BLUE",
      doc="Grimmjow's Desgarron (position = the claws, direction = the swipe, 16): five blades of blue light raked out "
          "from the claws in a slight fan the whole length, a claw-swipe arc at the hand, sparks at their ends",
      layers=[
          M("arc", t=0, r=(1.4, 1.4), w=0.12, span=100, sweep=2, roll=(-60, 0), life=6, col=("WHITE", "NONE", "$cd"),
            alpha=1.0),
          [M("beam", t=i % 2, w=0.22, grow=3, life=12, turn=(i - 2) * 4, at=((i - 2) * 0.3, 0.6 - 0.3 * i, 0),
             col=("$c", "WHITE", "$cd"), band="EDGE", scroll=1.2, alpha=1.0) for i in range(5)],
          [M("beam", t=i % 2, w=0.05, grow=3, life=12, turn=(i - 2) * 4, at=((i - 2) * 0.3, 0.6 - 0.3 * i, 0),
             col=("WHITE", "WHITE", "NONE"), band="SOFT", scroll=0, alpha=0.9) for i in range(5)],
          impact_frame(0, 0.9, "$cl"),
          [P(t=(3, 4), n=2, spr="SPARK", fr="rand", end=True, turn=(i - 2) * 4, at=((i - 2) * 0.3, 0.6 - 0.3 * i, 0),
             shape=("sphere", 0, 0.2), v=(0.2, 0.35), drag=0.86, life=(4, 7), size=(0.12, 0.04, "LINEAR"),
             col=("WHITE", "$c"), a=(1, 0, 0.5), glow=True, fc="vel") for i in range(5)],
          shake(0, 1.0, 12, 6),
      ]),
    E("BOSS_CHAIN_AXE", 16, "MEDIUM", "NNOITRA_GOLD", travel=(0, 6, 6),
      doc="Nnoitra's chain axe (position = the hand, direction = the throw, 10): Santa Teresa's double crescent spins "
          "out on its chain and is pulled back, a gold blur of its turn, the chain drawn behind",
      layers=[
          M("ribbon", t=0, w=0.07, points=14, band="EDGE", scroll=0.2, col=("CHAIN_RUST", "$cl", "SMOKE"), alpha=1.0,
            blend=True),
          [mark(5, t, (0.9, 0.9), 2, col=("WHITE", "$c"), a=(1, 0, 0.1), ease="LINEAR", roll=(False, t * 70, 0))
           for t in range(0, 12)],
          P(t=(0, 12), n=1, spr="RING", fr=1, life=2, size=(0.95, 0.95, "LINEAR"), col=("$cl", "$c"), a=(0.6, 0, 0.2),
            glow=True),
          P(t=(0, 12), every=2, n=1, spr="SPARK", fr="rand", shape=("sphere", 0.6, 0.8), v=(0.1, 0.2), drag=0.86,
            life=(4, 6), size=(0.1, 0.04, "LINEAR"), col=("WHITE", "$c"), a=(1, 0, 0.5), glow=True, fc="vel",
            sec=True),
          impact_frame(6, 0.8, "$cl"),
          sparks(6, 6, col=("WHITE", "$c"), speed=(0.2, 0.4), life=(4, 7), sec=False),
      ]),
    E("BOSS_LANZA", 40, "HUGE", "CERO_GREEN",
      doc="Ulquiorra's Lanza del Relampago landing (position = where it lands, scale 1 = a 6-block blast): the green "
          "lance stands in the ground for a beat, then a green dome blows out, a column of light, rings and rock",
      layers=[
          P(t=(0, 1), spr="BLADE", fr=5, fc="y", at=(0, 1.4, 0), life=4, size=(0.6, 0.7, "LINEAR"), col=("WHITE", "$c"),
            a=(1, 0, 0.1), glow=True, roll=(False, 180, 0)),
          impact_frame(0, 1.0, "$cl", at=(0, 0.5, 0)),
          M("flash", t=3, r=(0, 22), col=("$cl", "NONE", "NONE"), alpha=0.5, life=4),
          M("dome", t=3, r=(0.5, 6.0), life=14, ease="OUT_QUART", ground=True, col=("$c", "NONE", "$cd"), alpha=0.8),
          M("beam", t=3, w=1.4, len=14, grow=2, life=16, vertical=True, col=("$c", "WHITE", "$cd"), band="EDGE",
            scroll=-1.0, alpha=1.0),
          impact_frame(3, 3.0, "$cl", at=(0, 1.0, 0)),
          ring_burst(3, (0.6, 8.0), w=0.5, life=10, normal=False, at=(0, 0.1, 0), col=("WHITE", "NONE", "$cd")),
          ground_ring(5, (0.6, 6.5), w=0.25, life=12, lead="$cl", trail="NONE"),
          shards(3, 18, ("DEBRIS", "DUST"), spr="SHARD", speed=(0.35, 0.7), glow=False),
          P(t=(3, 5), n=10, spr="STREAK", fr=1, shape=("sphere", 0.5, 1.0), at=(0, 1, 0), v=(0.6, 1.0), drag=0.85,
            life=(5, 8), size=(0.8, 0.25, "LINEAR"), col=("WHITE", "$c"), a=(0.9, 0, 0.5), glow=True, fc="vel"),
          P(t=(5, 20), rate=1.2, spr="DUST", fr="age", shape=("disc", 1.0, 5.5), ground=True, vu=(0.04, 0.08),
            drag=0.95, life=(24, 32), size=(0.6, 1.6, "OUT_CUBIC"), col=("SMOKE", "DUST"), a=(0.5, 0.1, 0.6),
            sec=True),
          decal(3, 4.5, "scorch", life=120), decal(3, 3.0, "scorch", col="$c", glow=True, life=50, alpha=0.5),
          shake(3, 2.6, 24, 14), fov(3, 0.08, 10, self=False, r=12),
      ]),
    E("BOSS_WOLF", 6, "SMALL", "STARRK_BLUE",
      doc="One of Starrk's wolves, a beat of it (position = the wolf, direction = its run; played every 4 ticks on each "
          "wolf): a wolf's head of blue fire, flames streaming off behind. Cheap: four particles a call",
      layers=[
          mark(0, 0, (0.55, 0.55), 5, col=("WHITE", "$c"), at=(0, 0.6, 0.2), a=(1, 0, 0.3), ease="LINEAR", glow=True),
          P(t=(0, 1), n=2, spr="FLAME", fr="age", shape=("sphere", 0.1, 0.3), at=(0, 0.5, -0.2), vf=(-0.12, -0.06),
            vu=(0.02, 0.05), life=(5, 7), size=(0.4, 0.15, "LINEAR"), col=("WHITE", "$c"), a=(0.9, 0.05, 0.4),
            glow=True),
          P(t=(0, 1), n=1, spr="EMBER", fr="age", at=(0, 0.4, -0.3), vj=0.04, vf=(-0.08, -0.04), life=(6, 9),
            size=(0.07, 0.03, "LINEAR"), col=("WHITE", "$c"), a=(1, 0, 0.5), glow=True, sec=True),
      ]),
    E("BOSS_WOLF_BURST", 20, "MEDIUM", "STARRK_BLUE",
      doc="A wolf of Starrk's bursting (position = the wolf): its head flares white, a blue blast like a small Cero, a "
          "hard ring, blue flame and embers thrown",
      layers=[
          mark(0, 0, (0.6, 0.9), 4, col=("WHITE", "$cl"), at=(0, 0.6, 0), a=(1, 0, 0.5), ease="OUT_CUBIC", glow=True),
          impact_frame(1, 1.2, "$cl", at=(0, 0.6, 0)),
          M("dome", t=1, r=(0.3, 2.2), life=8, ease="OUT_QUART", at=(0, 0.6, 0), col=("$c", "NONE", "$cd"), alpha=0.8),
          ring_burst(1, (0.3, 2.8), w=0.12, life=7, at=(0, 0.6, 0), col=("WHITE", "NONE", "$cd")),
          P(t=(1, 3), n=8, spr="FLAME", fr="age", shape=("sphere", 0.2, 0.5), at=(0, 0.6, 0), v=(0.15, 0.3),
            vu=(0.05, 0.12), drag=0.88, life=(8, 12), size=(0.45, 0.15, "LINEAR"), col=("WHITE", "$c"),
            a=(1, 0.05, 0.4), glow=True),
          P(t=(1, 2), n=8, spr="EMBER", fr="age", shape=("sphere", 0, 0.3), at=(0, 0.6, 0), v=(0.25, 0.45),
            vu=(0.08, 0.15), grav=0.015, drag=0.9, life=(12, 18), size=(0.07, 0.03, "LINEAR"), col=("WHITE", "$c"),
            a=(1, 0, 0.5), glow=True, sec=True),
          decal(1, 1.2, "scorch", life=60, sec=True),
          shake(1, 0.8, 10, 6),
      ]),
    E("BOSS_CYCLONE", 22, "SMALL", "DORDONI_GREEN",
      doc="Dordoni's Remolino, one beat of a cyclone (position = its foot, scale 1 = 5 blocks tall; played every 20 "
          "ticks while it lasts): a funnel of green wind, two turning bands narrow at the foot and wide at the top, "
          "dust whirled up. Cheap: two bands and about a dozen particles a call",
      layers=[
          M("helix", t=0, r=(0.4, 1.9), len=5.0, turns=3.0, w=0.12, reveal=4, life=22, col=("$c", "WHITE", "$cd"),
            band="EDGE", scroll=1.5, alpha=1.0),
          M("helix", t=0, r=(0.3, 1.6), len=5.0, turns=3.0, roll=(180, 0), w=0.07, reveal=4, life=22,
            col=("$cl", "WHITE", "NONE"), band="SOFT", scroll=1.5, alpha=0.8, sec=True),
          P(t=(0, 20), every=2, n=1, spr="STREAK", fr=1, shape=("ring", 0.5, 1.6), h=(0.3, 4.5),
            orbit=(0.4, 0.01, 0.12), life=(8, 10), size=(0.45, 0.15, "LINEAR"), col=("WHITE", "$c"),
            a=(0.85, 0.05, 0.5), glow=True, fc="vel"),
          P(t=(0, 1), n=3, spr="DUST", fr="age", shape=("ring", 0.4, 1.0), ground=True, orbit=(0.3, 0.02, 0.06),
            life=(16, 20), size=(0.35, 0.8, "OUT_CUBIC"), col=("DUST", "$c"), a=(0.5, 0.05, 0.6), sec=True),
      ]),
    E("BOSS_SPIN_KICK", 16, "MEDIUM", "DORDONI_GREEN", travel=(0, 5, 0),
      doc="Dordoni's Unico Tiro (position = the start, direction = through the target): a spinning flying kick drawn as "
          "a drill of green wind, rings punched along the line, a hard impact where it ends",
      layers=[
          M("ribbon", t=0, w=0.55, points=6, band="EDGE", scroll=2.0, col=("$c", "WHITE", "$cd"), alpha=1.0),
          # the drill: a tight spiral wound along the whole line, revealed as the kick passes
          M("helix", t=0, r=(0.55, 0.35), len=1.0, turns=5.0, w=0.07, reveal=5, life=10, normal=True,
            col=("$cl", "WHITE", "$cd"), band="EDGE", scroll=1.4, alpha=1.0),
          [M("ring", t=t, r=(0.3, 1.1), w=0.07, life=6, normal=True, col=("WHITE", "NONE", "$cd"),
             alpha=0.9) for t in (0, 1, 2, 3, 4)],
          P(t=(0, 5), n=3, spr="STREAK", fr=1, shape=("pring", 0.5, 0.7), vt=(0.25, 0.35),
            vf=(-0.1, -0.05), drag=0.85, life=(4, 6), size=(0.45, 0.15, "LINEAR"), col=("WHITE", "$c"),
            a=(0.9, 0, 0.5), glow=True, fc="vel"),
          impact_frame(5, 1.0, "$cl"),
          ring_burst(5, (0.2, 2.2), w=0.1, life=6, col=("WHITE", "NONE", "$cd")),
          sparks(5, 8, col=("WHITE", "$c"), speed=(0.25, 0.5), cone=40, life=(4, 7), sec=False),
          shake(5, 0.8, 10, 6),
      ]),
    E("BOSS_DISC", 4, "SMALL", "CIRUCCI_VIOLET",
      doc="Cirucci's ring blade, a beat of it (position = the disc, direction = its flight; played every 2 ticks): the "
          "toothed ring turning, a glint off its edge. Cheap: two particles a call",
      layers=[
          mark(3, 0, (0.45, 0.45), 3, col=("WHITE", "$c"), a=(1, 0, 0.2), ease="LINEAR", roll=(True, 0, 0.6)),
          P(t=(0, 1), n=1, spr="SPARK", fr="rand", shape=("ring", 0.45, 0.5), v=(0.08, 0.15), life=(3, 5),
            size=(0.1, 0.04, "LINEAR"), col=("WHITE", "$c"), a=(1, 0, 0.5), glow=True, fc="vel", sec=True),
      ]),
    E("BOSS_FEATHER_FAN", 18, "MEDIUM", "CIRUCCI_VIOLET",
      doc="Cirucci's Ala Cortadora (position = the chest, direction = the throw): nine feather blades thrown out in a "
          "flat fan, each a hard pointed feather with a thin streak behind it",
      layers=[
          [mark(4, 0, (0.45, 0.45), 14, col=("WHITE", "$c"), fc="dir", a=(1, 0, 0.2), ease="LINEAR", turn=a,
                vf=(0.95, 0.95), drag=0.99) for a in range(-40, 41, 10)],
          [P(t=(0, 10), every=2, n=1, spr="STREAK", fr=1, turn=a, at=(0, 0, 0), vf=(0.95, 0.95), drag=0.99,
             life=3, size=(0.5, 0.15, "LINEAR"), col=("$cl", "$c"), a=(0.7, 0, 0.5), glow=True, fc="dir", sec=True)
           for a in range(-40, 41, 20)],
          M("arc", t=0, r=(1.4, 1.4), w=0.08, span=90, sweep=1, life=5, col=("WHITE", "NONE", "$cd"), alpha=1.0),
          impact_frame(0, 0.5, "$cl"),
      ]),
    E("BOSS_PUNCH_FLURRY", 22, "LARGE", "GANTEN_ORANGE",
      doc="Gantenbainne's Uno Dos Cientos (position = the target's chest, direction = the punches): a storm of fists "
          "flashing all over the target, a star at each, then one last punch and a ring blown through",
      layers=[
          P(t=(0, 16), rate=1.5, spr="MOBMARK", fr=2, shape=("sphere", 0.2, 0.8), at=(0, 0, -0.3), life=2,
            size=(0.35, 0.3, "LINEAR"), col=("WHITE", "$c"), a=(1, 0, 0.2), bright=True, fc="dir",
            roll=(False, -90, 0)),
          P(t=(0, 16), rate=1.5, spr="BURST", fr="age", shape=("sphere", 0.2, 0.8), life=4, size=(0.15, 0.35, "OUT_CUBIC"),
            col=("WHITE", "$c"), a=(1, 0, 0.45), glow=True, roll=(True, 0, 0)),
          P(t=(0, 16), every=2, n=2, spr="STREAK", fr=1, shape=("sphere", 0.3, 0.9), at=(0, 0, -1.0), vf=(0.4, 0.6),
            drag=0.8, life=3, size=(0.5, 0.2, "LINEAR"), col=("WHITE", "$c"), a=(0.8, 0, 0.5), glow=True, fc="dir",
            sec=True),
          mark(2, 16, (0.6, 0.75), 4, col=("WHITE", "$c"), at=(0, 0, -0.2), fc="dir", roll=(False, -90, 0),
               ease="OUT_QUART"),
          impact_frame(17, 1.3, "$cl"),
          ring_burst(17, (0.3, 2.4), w=0.14, life=7, at=(0, 0, 0.3), col=("WHITE", "NONE", "$cd")),
          sparks(17, 10, col=("WHITE", "$c"), speed=(0.3, 0.6), cone=40, life=(4, 7), sec=False),
          shake(17, 1.0, 10, 6),
      ]),
    E("BOSS_DRAGON_FIST", 24, "LARGE", "GANTEN_ORANGE", travel=(0, 6, 0),
      doc="Gantenbainne's Rugir del Dragon (position = the fist, direction = along the punch, length = the reach; scale "
          "0.5 sealed): a dragon's head of force runs the whole reach at the front of a thick beam, roaring through, "
          "and bursts at the end",
      layers=[
          M("beam", t=0, w=0.7, grow=6, life=14, col=("$c", "WHITE", "$cd"), band="FLAME", scroll=1.8, alpha=1.0),
          M("beam", t=0, w=0.2, grow=6, life=14, col=("WHITE", "WHITE", "NONE"), band="SOFT", scroll=0),
          [P(t=(t, t + 1), spr="SEGMENT", fr=3, life=2, size=(1.1, 1.1, "LINEAR"), col=("$cd", "$cd"),
             a=(0.9, 0, 0.1)) for t in range(0, 7)],
          [P(t=(t, t + 1), spr="SEGMENT", fr=3, life=2, size=(1.0, 1.0, "LINEAR"), col=("WHITE", "$c"),
             a=(1, 0, 0.1), bright=True) for t in range(0, 7)],
          P(t=(0, 6), n=3, spr="FLAME", fr="age", shape=("sphere", 0.3, 0.7), vf=(-0.2, -0.1), drag=0.88, life=(6, 9),
            size=(0.5, 0.15, "LINEAR"), col=("WHITE", "$c"), a=(1, 0.05, 0.4), glow=True),
          [M("ring", t=t, r=(0.4, 1.4), w=0.08, life=6, normal=True, col=("WHITE", "NONE", "$cd"), alpha=0.9)
           for t in (0, 2, 4)],
          impact_frame(6, 1.6, "$cl"),
          M("dome", t=6, r=(0.3, 2.6), life=9, ease="OUT_QUART", col=("$c", "NONE", "$cd"), alpha=0.75),
          ring_burst(6, (0.3, 3.2), w=0.16, life=8, col=("WHITE", "NONE", "$cd")),
          sparks(6, 10, col=("WHITE", "$c"), speed=(0.3, 0.6), life=(5, 8), sec=False),
          shake(0, 0.8, 12, 6), shake(6, 1.4, 14, 8),
      ]),
]

PASS8 = MOB + VASTO + CAPTAINS + ESPADA
