"""Pass 6: an effect of its own for every move still borrowing one, Kido Shakkaho's ball, and harder impacts.

Each move kind is played the way Combat plays the call it replaces (same position, direction and scale; the scale noted
where it changed), so swapping the kind is the only change on the combat side. Imported at the bottom of vfx_defs.py:
MOVES6 is merged like every other list; augment(EFFECTS) then adds the pass-6 punch to existing impacts in place.

Punch (every big impact): a hard flash frame, a shaped shock ring (thin, hard, white leading edge, the move's dark
trailing edge), shards in the move's material, and a short lingering mark.
"""
import math

from vfx_defs import P, M, E, hot, sparks, ground_ring, decal
from vfx_releases import shake, fov, glint, scr, T
from vfx_attacks import impact_frame, debris, near_snd


def ring_burst(t, r, w=0.1, life=6, col=("WHITE", "NONE", "$cd"), at=(0, 0, 0), alpha=1.0, normal=True, sec=False):
    return M("ring", t=t, r=r, w=w, life=life, normal=normal, at=at, col=col, alpha=alpha, ease="OUT_QUART", sec=sec)


def shards(t, n, col, spr="SHARD", fr="rand", speed=(0.25, 0.5), at=(0, 0, 0), end=False, size=0.12, life=(10, 16),
           grav=0.035, sec=False, glow=True):
    kw = dict(t=(t, t + 1), n=n, spr=spr, fr=fr, shape=("sphere", 0, 0.3), at=at, end=end, v=speed, vu=(0.05, 0.25),
              grav=grav, drag=0.9, life=life, size=(size, size * 0.6, "LINEAR"), col=col, a=(1, 0, 0.4),
              roll=(True, 0, 0.4), sec=sec)
    kw["glow" if glow else "bright"] = True
    return P(**kw)


MOVES6 = [
    # ================================================================================ Zanjutsu (steel)
    E("COUNTER_GUARD", 20, "SMALL", "STEEL_GREY",
      doc="Counter Stance raised (position = feet): a steel blade-glint runs up the sword line, a thin hard ring settles "
          "round the feet and holds for the window",
      layers=[
          near_snd(0, "item.armor.equip_iron", 0.8, 1.6),
          P(t=(0, 1), spr="BLADE", fr=5, fc="y", at=(0.35, 1.2, 0.3), life=7, size=(0.3, 1.0, "OUT_QUART"),
            col=("WHITE", "$c"), a=(1, 0, 0.5), glow=True),
          glint(2, (0.35, 1.75, 0.3), 0.6),
          M("ring", t=0, r=(1.6, 0.9), w=0.05, life=18, ease="OUT_QUART", at=(0, 0.05, 0), col=("WHITE", "NONE", "$cd"),
            alpha=0.9),
          M("ring", t=2, r=(1.2, 0.9), w=0.03, life=16, ease="OUT_QUART", at=(0, 0.9, 0), col=("$cl", "NONE", "NONE"),
            alpha=0.6, sec=True),
      ]),
    E("COUNTER_FLASH", 12, "SMALL", "STEEL_GREY",
      doc="the counter lands (position = the defender's chest, direction = toward the attacker): a hard glint where the "
          "blow was turned, a ring thrown at the attacker, sparks off the edge",
      layers=[
          near_snd(0, T + "sting_hit", 0.9, 1.6),
          impact_frame(0, 0.6, "WHITE", at=(0, 0, 0.5)),
          P(t=(0, 1), spr="HITMARK", fr=0, fc="plane", at=(0, 0, 0.5), life=5, size=(0.5, 1.1, "OUT_QUART"),
            col=("WHITE", "$c"), a=(1, 0, 0.5), glow=True, roll=(True, 0, 0)),
          ring_burst(0, (0.1, 1.3), w=0.06, life=6, at=(0, 0, 0.6), col=("WHITE", "NONE", "$cd")),
          sparks(0, 7, col=("WHITE", "$c"), speed=(0.3, 0.55), cone=35, life=(4, 7), size=0.1, sec=False,
                 at=(0, 0, 0.5)),
          shake(0, 0.5, 4, 4),
      ]),
    E("ZANJUTSU_CUT", 12, "SMALL", "STEEL_GREY",
      doc="Zanjutsu Cut (position = chest, direction = look): one heavy steel crescent, a white edge on a grey body with "
          "a dark back, a ring cut into the air in front, sparks thrown along the swing",
      layers=[
          near_snd(0, T + "slash", 1.0, 0.8),
          M("blade", t=0, r=(1.6, 2.0), grow=2, ease="OUT_QUART", w=0.55, span=150, sweep=2, roll=(20, 14), life=7,
            at=(0, 0, 0.3), col=("$c", "WHITE", "$cd"), alpha=1.0),
          M("arc", t=0, r=(2.2, 2.2), w=0.06, span=130, sweep=2, roll=(20, 14), life=5, at=(0, 0, 0.3),
            col=("WHITE", "NONE", "NONE"), alpha=0.9),
          ring_burst(1, (0.3, 1.6), w=0.05, life=5, at=(0, 0, 2.2), col=("WHITE", "NONE", "$cd"), alpha=0.8),
          sparks(1, 6, col=("WHITE", "$c"), speed=(0.25, 0.5), cone=40, life=(4, 7), size=0.1, at=(0, 0, 1.8)),
          shake(1, 0.4, 4, 4),
      ]),
    E("SENKA_STRIKE", 14, "SMALL", "STEEL_GREY",
      doc="Senka (position = where the player stood, direction = the step to the foe's back): a thin afterimage line "
          "along the step, then two quick pierce flashes at the back, crossed, a tick apart",
      layers=[
          near_snd(0, T + "shunpo", 1.0, 1.4), near_snd(1, T + "sting_hit", 1.0, 1.5),
          M("beam", t=0, w=0.06, life=4, grow=1, at=(0, 1.1, 0), col=("$c", "WHITE", "NONE"), band="EDGE", scroll=0),
          P(t=(0, 1), spr="SILHOUETTE", fc="y", at=(0, 0, 0), life=6, size=(1.0, 0.92, "LINEAR"), col=("$c", "$cd"),
            a=(0.5, 0, 0.85), glow=True),
          [P(t=(t, t + 1), spr="BLADE", fr=5, fc="camera", end=True, at=(0, 1.1, 0), life=4,
             size=(0.4, 1.3, "OUT_QUART"), col=("WHITE", "$c"), a=(1, 0, 0.5), glow=True, roll=(False, ang, 0))
           for t, ang in ((1, 45), (2, -45))],
          impact_frame(1, 0.6, "WHITE", at=(0, 1.1, 0), end=True),
          sparks(2, 6, col=("WHITE", "$c"), speed=(0.2, 0.4), end=True, at=(0, 1.1, 0), life=(4, 7), size=0.09,
                 sec=False),
      ]),
    E("RUSHING_CUT", 14, "MEDIUM", "SHIKAI_BLUE",
      doc="Rushing Cut (position = start, direction = the dash): a straight cut of the blade's colour along the dash, "
          "white at its core, rings punched along it and a crescent at the end",
      layers=[
          near_snd(0, T + "shunpo", 1.0, 1.1), near_snd(0, T + "slash", 1.0, 1.1),
          M("beam", t=0, w=0.22, life=7, grow=1, at=(0, 1.1, 0), col=("$c", "WHITE", "$cd"), band="EDGE", scroll=1.0),
          P(t=(0, 1), n=4, spr="RING", fr=1, shape=("line", 0, 0), l=(0.1, -0.9), even=0, at=(0, 1.1, 0), fc="dir",
            life=(6, 8), size=(0.2, 1.1, "OUT_CUBIC"), col=("WHITE", "$c"), a=(0.9, 0, 0.6), glow=True),
          P(t=(1, 2), n=8, spr="STREAK", fr=1, shape=("line", 0, 0.2), l=(0, -1), at=(0, 1.1, 0), fc="dir", vf=-0.4,
            drag=0.8, life=(3, 5), size=(0.5, 0.2, "LINEAR"), col="WHITE", a=(0.8, 0, 0.6), glow=True),
          impact_frame(1, 0.8, "$cl", at=(0, 1.1, 0), end=True),
      ]),

    # ================================================================================ Hyorinmaru, Sode no Shirayuki
    E("TSURARA_VOLLEY", 14, "MEDIUM", "ICE_CYAN",
      doc="Guncho Tsurara, one volley (position = feet, direction = flat look; three volleys four ticks apart): a "
          "narrow fan of icicles flies out from the blade, frost puffs at the muzzle",
      layers=[
          near_snd(0, T + "ice_crack", 0.8, 1.6),
          P(t=(0, 1), n=9, spr="BLADE", fr=0, shape=("cone", 0, 0.2), cone=25, at=(0, 1.2, 0.6), vf=(0.9, 1.2),
            drag=0.97, life=(9, 11), size=(0.6, 0.5, "LINEAR"), col=("ICE_WHITE", "$c"), a=(1, 0, 0.3), bright=True,
            fc="vel"),
          P(t=(0, 1), n=9, spr="STREAK", fr=1, shape=("cone", 0, 0.2), cone=25, at=(0, 1.2, 0.6), vf=(0.9, 1.2),
            drag=0.97, life=(4, 6), size=(0.5, 0.2, "LINEAR"), col=("WHITE", "$c"), a=(0.7, 0, 0.5), glow=True,
            fc="vel", sec=True),
          P(t=(0, 2), n=3, spr="DUST", fr="age", shape=("sphere", 0, 0.3), at=(0, 1.2, 0.7), vf=0.06, drag=0.9,
            life=(10, 14), size=(0.3, 0.7, "OUT_CUBIC"), col="ICE_WHITE", a=(0.5, 0.05, 0.6), sec=True),
          ring_burst(0, (0.1, 0.8), w=0.05, life=5, at=(0, 1.2, 0.7), col=("ICE_WHITE", "NONE", "ICE_DEEP")),
          # the fan itself, drawn as a hard frost arc thrown out ahead of the volley
          M("arc", t=0, r=(2.2, 2.2), w=0.07, span=50, sweep=1, life=5, at=(0, 1.2, 0.4), col=("ICE_WHITE", "NONE", "ICE_DEEP"),
            alpha=0.9),
          M("arc", t=1, r=(4.0, 4.0), w=0.05, span=50, sweep=1, life=5, at=(0, 1.2, 0.4), col=("$c", "NONE", "NONE"),
            alpha=0.7, sec=True),
      ]),
    E("SENNEN_HYORO_MARK", 24, "MEDIUM", "ICE_CYAN",
      doc="Sennen Hyoro marked (position = the spot, scale = radius / 2.5): a frost ring drawn on the ground, the first "
          "short ice stubs standing round it, cold mist pulled in",
      layers=[
          near_snd(0, T + "ice_crack", 0.9, 0.9),
          M("helix", t=0, r=(2.5, 2.5), len=0.02, turns=1.0, w=0.08, reveal=5, life=22, band="EDGE",
            col=("ICE_WHITE", "WHITE", "ICE_DEEP"), alpha=1.0, at=(0, 0.06, 0)),
          P(t=(2, 3), n=10, spr="BLADE", fr=1, fc="y", shape=("ring", 2.5, 2.5), even=0, life=22,
            size=(0.2, 0.55, "OUT_BACK"), col=("ICE_WHITE", "$c"), a=(0.95, 0.05, 0.3), bright=True),
          P(t=(0, 14), rate=0.8, spr="DUST", fr="age", shape=("ring", 2.6, 3.6), ground=True, attract=0.05, drag=0.85,
            life=(10, 14), size=(0.35, 0.15, "LINEAR"), col="ICE_WHITE", a=(0.4, 0.1, 0.4), sec=True),
          decal(1, 2.8, "frost", col="ICE_CYAN", glow=True, life=40, alpha=0.6),
      ]),
    E("SENNEN_HYORO_CLOSE", 30, "LARGE", "ICE_CYAN",
      doc="Sennen Hyoro closing (position = the spot, scale = radius / 2): a ring of tall ice pillars shoots up round "
          "the spot and slams shut over it, a white flash, ice shards and frost thrown out",
      layers=[
          near_snd(0, T + "ice_shatter", 1.0, 0.6), near_snd(3, T + "ice_crack", 1.0, 0.7),
          shake(3, 1.2, 12, 9), fov(3, 0.05, 6, self=False, r=6),
          [M("beam", t=i % 2, w=0.11, len=3.6, life=24, grow=3, vertical=True,
             at=(2.0 * math.sin(i * math.pi / 4), 0, 2.0 * math.cos(i * math.pi / 4)),
             col=("$c", "ICE_WHITE", "ICE_DEEP"), band="EDGE", scroll=0.4, alpha=1.0) for i in range(8)],
          M("dome", t=3, r=(2.4, 1.6), life=22, ease="OUT_QUART", at=(0, 1.2, 0), col=("ICE_WHITE", "NONE", "ICE_DEEP"),
            alpha=0.7),
          impact_frame(3, 1.6, "ICE_WHITE", at=(0, 1.6, 0)),
          ring_burst(3, (0.5, 3.6), w=0.16, life=9, normal=False, at=(0, 0.1, 0), col=("WHITE", "NONE", "ICE_DEEP")),
          shards(3, 14, ("WHITE", "$c"), speed=(0.25, 0.55), at=(0, 1.4, 0)),
          P(t=(3, 5), n=4, spr="DUST", fr="age", shape=("ring", 1.8, 2.4), ground=True, v=(0.1, 0.2), drag=0.9,
            life=(20, 28), size=(0.5, 1.2, "OUT_CUBIC"), col="ICE_WHITE", a=(0.5, 0.1, 0.6), sec=True),
          decal(3, 3.0, "frost", col="ICE_CYAN", glow=True, life=120, alpha=0.85),
      ]),
    E("SHIRAFUNE_BLADE", 14, "MEDIUM", "ICE_WHITE",
      doc="Shirafune (position = eye, direction = to the end): the broken blade regrown in ice, a white blade extending "
          "along the whole reach with a cyan rim, frost flaking off it, a burst of ice at the tip",
      layers=[
          near_snd(0, T + "lance_extend", 1.0, 1.2), near_snd(1, T + "ice_crack", 0.8, 1.4),
          M("beam", t=0, w=0.18, life=9, grow=2, col=("ICE_CYAN", "WHITE", "ICE_DEEP"), band="EDGE", scroll=0.2),
          M("beam", t=0, w=0.06, life=10, grow=2, col=("WHITE", "WHITE", "NONE"), band="SOFT", scroll=0),
          P(t=(1, 2), n=10, spr="SHARD", fr="rand", shape=("line", 0, 0.15), l=(0, -1), vj=0.03, grav=0.02,
            life=(10, 14), size=(0.1, 0.05, "LINEAR"), col=("WHITE", "ICE_CYAN"), a=(1, 0, 0.4), glow=True,
            roll=(True, 0, 0.3)),
          impact_frame(2, 0.8, "ICE_WHITE", end=True),
          P(t=(2, 3), spr="BLADE", fr=1, fc="y", end=True, life=10, size=(0.3, 0.8, "OUT_BACK"),
            col=("ICE_WHITE", "ICE_CYAN"), a=(1, 0.05, 0.4), bright=True),
          sparks(2, 6, col=("WHITE", "ICE_CYAN"), end=True, speed=(0.15, 0.35), sec=False),
      ]),

    # ================================================================================ Senbonzakura
    E("GOKEI_SPHERE", 26, "LARGE", "SAKURA_PINK",
      doc="Gokei (position = the spot, scale = radius): a sphere of petals forms round the spot and closes in on it "
          "three times, six ticks apart, a pink flash at each close",
      layers=[
          near_snd(0, T + "petal_swarm", 1.0, 1.2),
          [P(t=(t, t + 1), n=24, spr="PETAL", fr="rand", shape=("sphere", 1.0, 1.05), at=(0, 1, 0), attract=0.09,
             drag=0.82, life=(5, 6), size=(0.2, 0.1, "LINEAR"), col=("$cl", "$c"), a=(1, 0.02, 0.2), bright=True,
             roll=(True, 0, 0.5)) for t in (0, 6, 12)],
          [M("dome", t=t, r=(1.05, 0.15), life=6, ease="IN_CUBIC", at=(0, 1, 0), col=("$c", "NONE", "$cd"), alpha=0.45)
           for t in (0, 6, 12)],
          [layer for t in (0, 6, 12) for layer in impact_frame(t + 5, 0.5, "$cl", at=(0, 1, 0))],
          [ring_burst(t + 5, (0.1, 1.1), w=0.05, life=5, at=(0, 1, 0), col=("WHITE", "NONE", "$cd"), sec=t > 0)
           for t in (0, 6, 12)],
          P(t=(18, 19), n=12, spr="PETAL", fr="rand", shape=("sphere", 0, 0.2), at=(0, 1, 0), v=(0.08, 0.2), grav=0.004,
            drag=0.9, life=(16, 24), size=(0.12, 0.08, "LINEAR"), col=("$cl", "$c"), a=(1, 0.1, 0.4), bright=True,
            roll=(True, 0, 0.3)),
      ]),

    # ================================================================================ Zabimaru
    E("WHIP_SWEEP", 14, "MEDIUM", "ZABIMARU_RED",
      doc="Whip Sweep (position = chest, direction = look, scale = reach / 3.5): the segmented blade swung in a wide "
          "flat arc, its bone-white segments showing along a red cut, dust thrown off the end",
      layers=[
          near_snd(0, T + "slash", 1.0, 0.6), near_snd(1, "item.armor.equip_chain", 0.8, 0.7),
          M("blade", t=0, r=(3.0, 3.5), grow=3, ease="OUT_QUART", w=0.35, span=150, sweep=3, roll=(4, 0), life=8,
            col=("$c", "WHITE", "$cd"), alpha=1.0),
          P(t=(1, 2), n=7, spr="SEGMENT", fr=0, shape=("cone", 3.0, 3.4), cone=70, life=(5, 7),
            size=(0.34, 0.26, "LINEAR"), col=("HOLLOW_BONE", "BONE_WHITE"), a=(1, 0, 0.4), bright=True,
            roll=(True, 0, 0.3)),
          P(t=(2, 4), n=6, spr="DUST", fr="age", shape=("cone", 3.0, 3.5), cone=70, at=(0, -0.9, 0), vu=0.03,
            drag=0.92, life=(14, 20), size=(0.4, 0.9, "OUT_CUBIC"), col="DUST", a=(0.45, 0.1, 0.6), sec=True),
          sparks(2, 6, col=("WHITE", "$c"), speed=(0.2, 0.4), at=(0, 0, 3.3), life=(5, 8), size=0.1),
      ]),
    E("HIGA_ZEKKO", 16, "MEDIUM", "ZABIMARU_RED",
      doc="Higa Zekko, one strike (position = 1 above the spot, scale 0.8; three strikes five ticks apart): the snake's "
          "bone segments rain down on the spot like fangs, a hard red ring and bone splinters where they bite",
      layers=[
          near_snd(2, "block.bone_block.break", 1.0, 0.8),
          P(t=(0, 1), n=8, spr="BLADE", fr=0, shape=("ring", 2.5, 4.5), at=(0, 4.5, 0), attract=0.28, drag=0.7,
            vu=(-0.5, -0.3), life=(3, 4), size=(0.45, 0.4, "LINEAR"), col=("BONE_WHITE", "HOLLOW_BONE"), a=(1, 0, 0.2),
            bright=True, fc="vel"),
          P(t=(0, 1), n=6, spr="STREAK", fr=1, shape=("ring", 2.5, 4.5), at=(0, 4.5, 0), attract=0.28, drag=0.7,
            vu=(-0.5, -0.3), life=(2, 3), size=(0.6, 0.2, "LINEAR"), col=("WHITE", "$c"), a=(0.8, 0, 0.5), glow=True,
            fc="vel", sec=True),
          impact_frame(3, 1.0, "$cl"),
          ring_burst(3, (0.3, 4.2), w=0.14, life=8, normal=False, at=(0, -0.9, 0), col=("$cl", "NONE", "$cd")),
          shards(3, 8, ("BONE_WHITE", "HOLLOW_BONE"), spr="SEGMENT", fr=1, speed=(0.2, 0.4), glow=False),
          shake(3, 0.7, 9, 6),
          decal(3, 1.8, "crack", col="SCORCH", life=70, at=(0, -0.95, 0)),
      ]),

    # ================================================================================ Ryujin Jakka
    E("JOKAKU_ENJO", 24, "LARGE", "FIRE_ORANGE",
      doc="Jokaku Enjo, one beat (position = the centre, scale = radius / 3; played every second while it stands): a "
          "wall of flame standing in a ring round the wielder, tongues licking up, a hard ring of heat on the ground",
      layers=[
          near_snd(0, T + "flame_roar", 0.9, 0.8),
          P(t=(0, 20), every=2, n=8, spr="FLAME", fr="age", shape=("ring", 3.0, 3.0), even=6, vu=(0.1, 0.18),
            drag=0.92, life=(8, 11), size=(0.8, 0.3, "LINEAR"), col=("FIRE_WHITE", "$c"), a=(1, 0.05, 0.4),
            glow=True, fc="y"),
          P(t=(0, 20), rate=1.0, spr="EMBER", fr="age", shape=("ring", 2.8, 3.2), vu=(0.08, 0.16), curl=0.6,
            life=(14, 20), size=(0.08, 0.03, "LINEAR"), col=("FIRE_WHITE", "FIRE_RED"), a=(1, 0, 0.5), glow=True,
            sec=True),
          M("ring", t=0, r=(3.0, 3.0), w=0.35, life=22, ease="LINEAR", at=(0, 0.05, 0), col=("$c", "NONE", "FIRE_DARK"),
            alpha=0.9),
          M("ring", t=0, r=(2.6, 3.0), w=0.08, life=6, ease="OUT_QUART", at=(0, 0.1, 0), col=("FIRE_WHITE", "NONE", "NONE"),
            alpha=1.0),
          decal(0, 3.4, "scorch", life=40, alpha=0.5),
      ]),
    E("TENCHI_KAIJIN_CUT", 18, "LARGE", "FIRE_ORANGE",
      doc="Tenchi Kaijin (position = chest, direction = to the end, 16 blocks): one white-hot cut along the whole line, "
          "a char-black rim, heat shimmer standing on it and ash falling; the end is marked by the flame impact",
      layers=[
          near_snd(0, T + "slash", 1.0, 0.5),
          shake(0, 1.4, 12, 10), fov(0, 0.07, 8, self=False, r=4), scr(0, "shimmer", "ZANKA_GLOW", 0.8, 16, r=5),
          M("beam", t=0, w=0.35, life=12, grow=1, col=("ZANKA_GLOW", "FIRE_WHITE", "ZANKA_CHAR"), band="EDGE",
            scroll=0.6),
          M("beam", t=0, w=0.1, life=14, grow=1, col=("WHITE", "WHITE", "NONE"), band="SOFT", scroll=0),
          P(t=(1, 10), n=2, spr="STREAK", fr=1, shape=("line", 0, 0.25), l=(0, -1), fc="y", vu=(0.08, 0.14),
            life=(6, 9), size=(0.45, 0.2, "LINEAR"), col=("ZANKA_GLOW", "FIRE_WHITE"), a=(0.3, 0.3, 0.5), glow=True),
          P(t=(2, 12), n=2, spr="MOTE", fr=1, shape=("line", 0, 0.3), l=(0, -1), vu=(-0.04, -0.02), vj=0.01,
            life=(18, 26), size=(0.06, 0.05, "LINEAR"), col="DEBRIS", a=(0.9, 0.1, 0.3), sec=True),
      ]),

    # ================================================================================ Shinso
    E("EXTENDING_SWEEP", 12, "MEDIUM", "SHINSO_WHITE",
      doc="Extending Sweep, one edge of the arc (position = eye, direction = to the edge's end, 10 blocks; played at "
          "both edges): the blade shot out to its length as a hair of white, a sweep of silver turning through the arc",
      layers=[
          near_snd(0, T + "lance_extend", 0.8, 1.4),
          M("beam", t=0, w=0.08, life=5, grow=1, col=("$c", "WHITE", "NONE"), band="SOFT", scroll=0),
          M("arc", t=1, r=(9.0, 9.0), w=0.12, span=60, sweep=3, roll=(0, 0), life=6, col=("WHITE", "NONE", "$cd"),
            alpha=0.85),
          P(t=(1, 3), n=5, spr="STREAK", fr=1, shape=("line", 0, 0.1), l=(0.4, -1), fc="dir", vf=-0.3, drag=0.8,
            life=(3, 5), size=(0.5, 0.2, "LINEAR"), col="WHITE", a=(0.8, 0, 0.6), glow=True),
          impact_frame(0, 0.6, "WHITE", end=True),
          sparks(0, 4, col=("WHITE", "$c"), end=True, speed=(0.15, 0.3), sec=False),
      ]),

    # ================================================================================ Suzumebachi
    E("NIGEKI_FIRST", 26, "SMALL", "SUZU_GOLD",
      doc="Nigeki Kessatsu, the first sting (position = the target): a needle of white, the Homonka butterfly crest "
          "flashes onto the target and stays, waiting for the second",
      layers=[
          near_snd(0, T + "sting_hit", 1.0, 1.4),
          impact_frame(0, 0.4, "WHITE"),
          P(t=(0, 1), spr="CREST", life=4, size=(0.3, 1.0, "OUT_QUART"), col="WHITE", a=(1, 0, 0.5), glow=True),
          P(t=(1, 2), spr="CREST", life=24, size=(0.75, 0.6, "OUT_BACK"), col="SUZU_DARK", a=(0.85, 0.05, 0.3)),
          P(t=(1, 2), spr="CREST", life=24, size=(0.7, 0.55, "OUT_BACK"), col="$c", a=(1, 0.05, 0.3), glow=True),
          ring_burst(0, (0.1, 0.9), w=0.05, life=6, col=("$c", "NONE", "SUZU_DARK")),
      ]),
    E("NIGEKI_SECOND", 18, "MEDIUM", "SUZU_GOLD",
      doc="Nigeki Kessatsu, the second sting on the crest (position = the target): the crest flashes white a second "
          "time, turns black and bursts in a gold ring",
      layers=[
          near_snd(0, T + "sting_hit", 1.0, 0.9), near_snd(1, T + "homonka_toll", 1.0, 1.0),
          P(t=(0, 1), spr="CREST", life=3, size=(0.8, 1.3, "OUT_CUBIC"), col="WHITE", a=(1, 0, 0.3), glow=True),
          P(t=(2, 3), spr="CREST", life=10, size=(1.2, 1.7, "OUT_CUBIC"), col="SUZU_DARK", a=(0.95, 0, 0.6)),
          impact_frame(2, 1.2, "WHITE"),
          ring_burst(2, (0.3, 2.4), w=0.12, life=8, col=("$cl", "NONE", "SUZU_DARK")),
          sparks(2, 8, col=("WHITE", "$c"), speed=(0.25, 0.5), sec=False),
          shake(2, 0.8, 7, 6),
      ]),
    E("SHUNKO_STRIKE", 20, "LARGE", "SUZU_GOLD",
      doc="Shunko strike (position = feet, direction = flat look, scale 1.2): Kido and Hakuda burst from the back and "
          "shoulders: two white wing-sheets of force off the shoulders, a hard ground ring, wind streaks thrown outward, "
          "lightning in it",
      layers=[
          near_snd(0, "entity.lightning_bolt.impact", 0.8, 1.6), near_snd(0, T + "getsuga_impact", 0.7, 1.4),
          shake(0, 1.2, 10, 8), fov(0, 0.06, 6, self=False, r=5),
          impact_frame(0, 1.2, "WHITE", at=(0, 1.3, -0.2)),
          [P(t=(0, 1), spr="WING", fr=1, fc="y", at=(0.5 * sd, 1.5, -0.3), life=8, size=(0.5, 1.0, "OUT_QUART"),
             col=("WHITE", "$c"), a=(0.7, 0, 0.6), glow=True, flip=sd < 0) for sd in (1, -1)],
          ground_ring(0, (0.4, 3.4), w=0.4, life=10, lead="WHITE", trail="$cd"),
          ring_burst(1, (0.6, 3.0), w=0.08, life=7, normal=False, at=(0, 1.0, 0), col=("$cl", "NONE", "NONE"),
                     alpha=0.8),
          P(t=(0, 2), n=12, spr="STREAK", fr=1, shape=("ring", 0.5, 0.8), at=(0, 1.0, 0), v=(0.5, 0.8), drag=0.8,
            life=(4, 6), size=(0.6, 0.2, "LINEAR"), col=("WHITE", "$c"), a=(0.9, 0, 0.5), glow=True, fc="vel"),
          P(t=(0, 8), every=2, n=2, spr="BOLT", fr="rand", shape=("sphere", 0.5, 2.2), at=(0, 1.0, 0), life=(2, 3),
            size=(0.45, 0.35, "LINEAR"), col=("WHITE", "$c"), a=(1, 0, 0.5), glow=True, roll=(True, 0, 0)),
          P(t=(1, 3), n=6, spr="DUST", fr="age", shape=("ring", 0.8, 1.2), ground=True, v=(0.25, 0.4), drag=0.88,
            life=(18, 24), size=(0.4, 1.0, "OUT_CUBIC"), col="DUST", a=(0.5, 0.1, 0.6), sec=True),
      ]),

    # ================================================================================ Kido Shakkaho (its own projectile)
    E("SHAKKAHO_TRAIL", 12, "MEDIUM", "SHAKKAHO_RED", moving=True,
      doc="Hado 31 Shakkaho in flight: a red ball with an orange-white heart and a dark rim, a short hard tail of red "
          "fire, sparks shed behind",
      layers=[
          near_snd(0, "item.firecharge.use", 0.9, 1.1, once=True),
          M("ribbon", t=0, w=0.32, points=3, band="EDGE", scroll=1.4, col=("$c", "FIRE_WHITE", "$cd"), alpha=1.0),
          P(t=(0, 12), n=1, spr="GLOW", fr=0, life=2, size=(0.95, 0.9, "LINEAR"), col="$cd", a=(0.6, 0, 0.4)),
          P(t=(0, 12), n=1, spr="GLOW", fr=0, life=2, size=(0.7, 0.65, "LINEAR"), col="$c", a=(1, 0, 0.4), glow=True),
          P(t=(0, 12), n=1, spr="GLOW", fr=1, life=2, size=(0.35, 0.3, "LINEAR"), col="FIRE_WHITE", a=(1, 0, 0.4),
            glow=True),
          P(t=(0, 12), n=1, spr="FLAME", fr="age", shape=("sphere", 0, 0.2), vf=-0.15, vj=0.02, life=(4, 6),
            size=(0.35, 0.1, "LINEAR"), col=("FIRE_WHITE", "$c"), a=(0.9, 0, 0.5), glow=True, sec=True),
          P(t=(0, 12), every=2, n=1, spr="EMBER", fr="age", shape=("sphere", 0.2, 0.35), vj=0.05, vf=-0.05, drag=0.9,
            life=(5, 8), size=(0.06, 0.03, "LINEAR"), col=("FIRE_WHITE", "$c"), a=(1, 0, 0.5), glow=True, sec=True),
      ]),
    E("SHAKKAHO_IMPACT", 22, "MEDIUM", "SHAKKAHO_RED",
      doc="Shakkaho bursting (position = where it lands): a white frame, a red fireball dome with a dark rim, a hard "
          "shock ring, embers and grit thrown, a scorch that glows for a moment",
      layers=[
          near_snd(0, "entity.generic.explode", 0.7, 1.3), near_snd(0, T + "flame_whoosh", 0.8, 1.2),
          shake(0, 1.0, 10, 8),
          impact_frame(0, 1.4, "FIRE_WHITE"),
          M("dome", t=0, r=(0.3, 2.5), life=9, ease="OUT_QUART", col=("$c", "NONE", "$cd"), alpha=0.85),
          ring_burst(0, (0.3, 3.0), w=0.14, life=8, col=("FIRE_WHITE", "NONE", "$cd")),
          ground_ring(0, (0.3, 3.2), w=0.4, life=12, lead="$c", trail="FIRE_DARK"),
          P(t=(0, 2), n=10, spr="EMBER", fr="age", shape=("sphere", 0, 0.3), v=(0.25, 0.5), vu=0.08, grav=0.012,
            drag=0.9, life=(16, 24), size=(0.08, 0.03, "LINEAR"), col=("FIRE_WHITE", "$c"), a=(1, 0, 0.5), glow=True),
          debris(1, 6, col="SCORCH"),
          P(t=(2, 10), rate=0.6, spr="DUST", fr="age", shape=("sphere", 0.2, 0.8), vu=(0.03, 0.06), drag=0.95,
            life=(22, 30), size=(0.4, 1.0, "OUT_CUBIC"), col="SMOKE", a=(0.45, 0.1, 0.6), sec=True),
          decal(1, 2.2, "scorch", life=100), decal(1, 1.5, "scorch", col="$c", glow=True, life=40, alpha=0.55),
      ]),

    # ================================================================================ Quincy arrow striking
    E("REISHI_IMPACT", 10, "SMALL", "QUINCY_BLUE",
      doc="a Heilig Pfeil striking (position = where it hit, direction = its flight; played by the client when an arrow "
          "ends against something, so every arrow of Licht Regen lands): a blue-white star, a thin ring, a few shards",
      layers=[
          P(t=(0, 1), spr="GLOW", fr=1, size=(0.6, 0.75, "OUT_CUBIC"), col="WHITE", a=(1, 0, 0.6), glow=True, life=2,
            reduced=True),
          P(t=(0, 1), spr="HITMARK", fr=1, fc="plane", life=6, size=(0.4, 0.95, "OUT_QUART"), col=("WHITE", "$c"),
            a=(1, 0, 0.5), glow=True),
          P(t=(0, 1), spr="GLOW", fr=0, life=4, size=(0.7, 0.3, "IN_CUBIC"), col="$c", a=(0.7, 0, 0.6), glow=True,
            sec=True),
          ring_burst(0, (0.1, 1.1), w=0.05, life=6, col=("QUINCY_WHITE", "NONE", "BLUT_BLUE"), alpha=0.9),
          P(t=(0, 1), n=7, spr="HITMARK", fr=3, shape=("sphere", 0, 0.1), v=(0.15, 0.32), vu=(0.05, 0.12), grav=0.02,
            drag=0.9, life=(6, 10), size=(0.13, 0.05, "LINEAR"), col=("WHITE", "$c"), a=(1, 0, 0.4), glow=True,
            fc="vel"),
          P(t=(1, 2), n=4, spr="MOTE", fr="rand", shape=("sphere", 0, 0.25), vu=(0.02, 0.05), drag=0.92, life=(8, 12),
            size=(0.06, 0.02, "LINEAR"), col=("WHITE", "$c"), a=(0.9, 0, 0.5), glow=True, sec=True),
          M("light", t=0, life=4, r=(0, 2.4), alpha=0.45, grow=1, fx="point"),
      ]),
]


# ------------------------------------------------------------------------------------------------ punch for old impacts

def _punch(t, ring_col, mat_col, size=1.0, spr="SHARD", fr="rand", mark=None, at=(0, 0, 0), end=False, glow=True):
    """The pass-6 additions: a hard thin shock ring (skipped at the far end of a line), shards in the material, a mark."""
    out = []
    if not end:
        out.append(ring_burst(t, (0.2 * size, 3.6 * size), w=0.09 * size, life=6, col=ring_col, at=at))
        out.append(ring_burst(t + 1, (0.4 * size, 2.6 * size), w=0.05 * size, life=7, normal=False, at=at,
                              col=(ring_col[0], "NONE", "NONE"), alpha=0.8, sec=True))
    out.append(shards(t, 8, mat_col, spr=spr, fr=fr, speed=(0.3 * size, 0.6 * size), at=at, end=end,
                      size=0.13 * size, glow=glow))
    if mark:
        out.append(mark)
    return out


PUNCH = {
    "GETSUGA_IMPACT": _punch(0, ("WHITE", "NONE", "$cd"), ("WHITE", "$c")),
    "GETSUGA_BLACK_IMPACT": _punch(0, ("TENSA_RED", "NONE", "BANKAI_BLACK"), ("BANKAI_BLACK", "TENSA_RED"), size=1.2,
                                   glow=False) + [
        P(t=(4, 20), rate=0.6, spr="EMBER", fr="age", shape=("disc", 0, 1.4), ground=True, vu=(0.04, 0.08),
          life=(12, 18), size=(0.07, 0.03, "LINEAR"), col=("TENSA_RED", "BANKAI_CRIMSON"), a=(1, 0.1, 0.5), glow=True,
          sec=True)],
    "ICE_IMPACT": _punch(0, ("WHITE", "NONE", "ICE_DEEP"), ("WHITE", "$c"), spr="BLADE", fr=0, glow=False),
    "HIKOTSU_IMPACT": _punch(0, ("WHITE", "NONE", "$cd"), ("BONE_WHITE", "HOLLOW_BONE"), size=1.4, spr="SEGMENT", fr=0,
                             glow=False),
    "RAIKOBEN_EXPLOSION": _punch(2, ("WHITE", "NONE", "SUZU_DARK"), ("FIRE_WHITE", "$c"), size=2.2),
    "KAMISHINI_EXTEND": _punch(0, ("WHITE", "NONE", "SHINSO_VIOLET"), ("WHITE", "SHINSO_VIOLET"), end=True) + [
        P(t=(0, 1), spr="HITMARK", fr=0, fc="plane", end=True, life=5, size=(0.6, 1.6, "OUT_QUART"),
          col=("WHITE", "SHINSO_VIOLET"), a=(1, 0, 0.5), glow=True, roll=(True, 0, 0))],
    "KYOKUJITSUJIN": [ground_ring(4, (1.0, 7.0), w=0.25, life=10, lead="FIRE_WHITE", trail="ZANKA_CHAR"),
                      shards(4, 8, ("ZANKA_GLOW", "ZANKA_CHAR"), at=(0, 1.0, 5.8), speed=(0.2, 0.45))],
    "FULLBRING_IMPACT": _punch(0, ("WHITE", "NONE", "FULLBRING_DARK"), ("$cl", "FULLBRING_DARK"), size=0.8, spr="HITMARK",
                               fr=2),
    "GRAN_REY_CERO_IMPACT": _punch(2, ("WHITE", "NONE", "CERO_BLACK"), ("CERO_BLACK", "$c"), size=2.0, glow=False),
    "CERO_IMPACT": _punch(0, ("WHITE", "NONE", "$cd"), ("$cl", "$cd"), size=0.9),
}
# budgets raised where the punch would not fit under the old one
PUNCH_BUDGET = {"GETSUGA_IMPACT": "LARGE", "GETSUGA_BLACK_IMPACT": "LARGE", "ICE_IMPACT": "LARGE",
                "CERO_IMPACT": "LARGE", "FULLBRING_IMPACT": "MEDIUM"}


def augment(effects):
    """Adds the pass-6 punch to the impacts listed in PUNCH (in place); fails loudly if one is missing."""
    by = {e["kind"]: e for e in effects}
    for kind, extra in PUNCH.items():
        e = by[kind]
        for layer in extra:
            if isinstance(layer, list):
                e["layers"].extend(layer)
            else:
                e["layers"].append(layer)
        if kind in PUNCH_BUDGET:
            e["budget"] = PUNCH_BUDGET[kind]
