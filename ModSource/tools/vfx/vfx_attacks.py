"""Pass 4: the attacks, rebuilt to hit. Imported at the bottom of vfx_defs.py; an effect here replaces the older one of
the same name.

What every attack here has, in the order a player sees them most often:

    silhouette    a world-space shape you can name from across a field (crescent blade, lance, dome, serpent, petal stream)
    anticipation  a tick or two of gathering before it
    impact frame  one or two ticks of white at the point of contact (world space, never the screen)
    sound         the mod's own technique one-shot (T + "...") at the beat, with a vanilla sound under it only where
                  no technique sound fits; pitched so each attack has its own chord
    camera        a short shake or field-of-view kick for whoever is close
    aftermath     a mark on the ground, drifting pieces, a patch of light that takes a second to go

Direction = the look or travel direction; its length is the reach for lashes and beams.
"""
from vfx_defs import P, M, E, hot, flash, sparks, dust_ring, ground_ring, decal, wisps
from vfx_releases import snd, scr, shake, fov, big, glint, gather, petals, rising, T


def near_snd(t, name, vol=1.0, pitch=1.0, once=False, min_scale=0.0):
    return snd(t, name, vol, pitch, at=(0, 0, 0), once=once, min_scale=min_scale)


def impact_frame(t, size, col="WHITE", at=(0, 0, 0), end=False):
    """Two ticks of white at the point of contact, then the star: the frame the eye keeps."""
    return [P(t=(t, t + 1), spr="GLOW", fr=1, size=(size * 1.2, size * 1.5, "OUT_CUBIC"), col="WHITE", a=(1, 0, 0.6),
              glow=True, life=2, reduced=True, at=at, end=end),
            P(t=(t, t + 1), spr="BURST", fr="age", size=(size * 0.7, size * 1.3, "OUT_CUBIC"), col=col, a=(1, 0, 0.45),
              glow=True, life=7, at=at, end=end, roll=(True, 0, 0))]


def debris(t, n, col="DEBRIS", speed=(0.2, 0.45), at=(0, 0, 0), size=0.1, end=False, sec=True):
    """Chunks thrown up and falling back."""
    return P(t=(t, t + 1), n=n, spr="SHARD", fr="rand", shape=("sphere", 0, 0.3), at=at, end=end, v=speed,
             vu=(0.15, 0.4), grav=0.045, drag=0.96, life=(16, 26), size=(size, size * 0.7, "LINEAR"), col=col,
             a=(1, 0, 0.3), roll=(True, 0, 0.4), sec=sec)


ATTACKS = [
    # ==================================================================================== every swing, every step
    E("SLASH", 9, "SMALL", "SHIKAI_PALE", doc="a sword hit: a crescent cut through the point of contact, an impact frame, "
                                             "sparks along the cut", layers=[
        near_snd(0, T + "slash", 0.5, 1.2),       # quiet: the game's own hit sound plays as well
        M("blade", t=0, r=(0.7, 1.15), grow=2, ease="OUT_QUART", w=0.42, span=150, sweep=2, roll=(35, 55), life=7,
          at=(0, 0, 0.35), col=("$c", "WHITE", "$cd"), alpha=1.0),
        impact_frame(0, 0.42, "$cl"),
        P(t=(0, 1), n=7, spr="SPARK", fr="rand", shape=("sphere", 0, 0.1), v=(0.18, 0.4), vu=(0.02, 0.12), grav=0.03,
          drag=0.86, life=(5, 9), size=(0.11, 0.04, "LINEAR"), col=("WHITE", "$c"), a=(1, 0, 0.5), glow=True, fc="vel"),
        P(t=(1, 2), n=3, spr="STREAK", fr=1, shape=("sphere", 0, 0.15), fc="vel", v=(0.3, 0.5), drag=0.75,
          life=(3, 5), size=(0.4, 0.1, "LINEAR"), col=("WHITE", "$c"), a=(0.8, 0, 0.6), glow=True, sec=True),
        shake(0, 0.35, 3, 3),
      ]),
    E("SHUNPO", 12, "MEDIUM", "SHIKAI_PALE", doc="flash step: the body is gone, three afterimages mark the line, "
                                                "the arrival cracks the air", layers=[
        near_snd(0, T + "shunpo", 1.0, 1.0),
        scr(0, "speed", "$c", 0.7, 6, r=2.5),
        # departure: a standing afterimage and a kick of dust
        P(t=(0, 1), spr="SILHOUETTE", fc="y", at=(0, 1.0, 0), life=14, size=(1.0, 0.92, "LINEAR"),
          col=("$c", "SHIKAI_BLUE"), a=(0.6, 0, 0.85), glow=True),
        P(t=(0, 1), n=3, spr="SILHOUETTE", fc="y", shape=("line", 0, 0), l=(0, -0.75), even=0, at=(0, 1.0, 0),
          life=9, size=(0.95, 0.85, "LINEAR"), col=("$c", "SHIKAI_BLUE"), a=(0.3, 0, 0.8), glow=True, sec=True),
        M("lash", t=0, r=(0, 0), w=0.4, life=6, reveal=1, at=(0, 1.0, 0), col=("$c", "WHITE", "NONE"), band="SOFT",
          alpha=0.75),
        M("lash", t=0, r=(0, 0), w=0.1, life=8, reveal=1, at=(0, 0.1, 0), col=("WHITE", "WHITE", "NONE"), band="SOFT",
          alpha=0.5, sec=True),
        P(t=(0, 2), n=6, spr="STREAK", fr=1, shape=("line", 0, 0.3), l=(0, -1), fc="dir", life=(5, 8), vf=0.1,
          drag=0.7, size=(0.45, 0.3, "LINEAR"), col=("WHITE", "$c"), a=(0.6, 0, 0.8), glow=True),
        P(t=(0, 1), n=7, spr="DUST", fr="age", shape=("ring", 0.2, 0.2), even=0, ground=True, v=(0.08, 0.12),
          vf=-0.12, drag=0.85, life=12, size=(0.15, 0.4, "OUT_CUBIC"), col="DUST", a=(0.4, 0.05, 0.7), sec=True),
        # arrival: a ring at chest height and dust thrown forward
        M("ring", t=1, r=(0.2, 1.3), w=0.12, life=6, normal=True, at=(0, 1.0, 0), col=("$cl", "NONE", "NONE"),
          alpha=0.8),
        P(t=(1, 2), n=9, spr="DUST", fr="age", shape=("ring", 0.3, 0.3), even=0, end=True, ground=True,
          v=(0.1, 0.14), vf=0.12, drag=0.85, life=14, size=(0.2, 0.5, "OUT_CUBIC"), col="DUST", a=(0.45, 0.05, 0.7),
          sec=True),
      ]),

    # ==================================================================================== getsuga
    E("GETSUGA_TRAIL", 12, "MEDIUM", "SHIKAI_BLUE", moving=True,
      doc="Getsuga Tensho in flight: a standing crescent of light three blocks tall, shedding sparks", layers=[
        near_snd(0, T + "getsuga_launch", 1.0, 1.0, once=True), near_snd(0, T + "slash", 0.8, 0.7, once=True),
        M("blade", t=0, follow=True, r=(1.55, 1.55), w=0.95, span=152, roll=(78, 0), col=("$c", "WHITE", "$cd"),
          alpha=1.0),
        M("ribbon", t=0, w=0.7, points=6, normal=True, band="NOISE", scroll=0.5, col=("$c", "$core", "$cd"),
          alpha=0.55),
        P(t=(0, 12), n=1, spr="SPARK", fr="rand", shape=("box", 0, 0.15), h=(-1.4, 1.4), v=(0.05, 0.12), vf=-0.2,
          grav=0.02, drag=0.86, life=(6, 10), size=(0.13, 0.05, "LINEAR"), col=("WHITE", "$c"), a=(0.95, 0, 0.6),
          glow=True, fc="vel"),
        P(t=(0, 12), every=2, n=1, spr="GLOW", fr=0, shape=("box", 0, 0.05), h=(-1.2, 1.2), life=6,
          size=(0.5, 0.15, "IN_CUBIC"), col="$c", a=(0.45, 0, 0.8), glow=True, sec=True),
        P(t=(0, 12), every=3, n=1, spr="DUST", fr="age", shape=("point", 0, 0), ground=True, vj=0.02, life=(12, 16),
          size=(0.2, 0.5, "OUT_CUBIC"), col="DUST", a=(0.35, 0.05, 0.7), sec=True),
      ]),
    E("GETSUGA_BLACK_TRAIL", 12, "MEDIUM", "BANKAI_BLACK", moving=True,
      doc="the black Getsuga: a crescent of nothing with a red edge, taller and dragging black fire", layers=[
        near_snd(0, T + "getsuga_launch", 1.0, 0.7, once=True), near_snd(0, T + "slash", 0.8, 0.5, once=True),
        M("blade", t=0, follow=True, r=(1.75, 1.75), w=1.1, span=156, roll=(78, 0), blend=True,
          col=("TENSA_RED", "BANKAI_CRIMSON", "BANKAI_BLACK"), alpha=1.0),
        M("ribbon", t=0, w=0.8, points=7, normal=True, band="NOISE", scroll=0.5,
          col=("TENSA_RED", "BANKAI_BLACK", "BANKAI_BLACK"), alpha=0.5),
        P(t=(0, 12), n=1, spr="WISP", fr="age", shape=("box", 0, 0.2), h=(-1.5, 1.5), vf=-0.12, vu=0.03, drag=0.9,
          life=(8, 12), size=(0.4, 0.1, "IN_CUBIC"), col="BANKAI_BLACK", a=(0.9, 0.05, 0.5)),
        P(t=(0, 12), n=1, spr="EMBER", fr="age", shape=("box", 0, 0.2), h=(-1.5, 1.5), vj=0.03, vf=-0.1, curl=0.4,
          life=(10, 16), size=(0.08, 0.03, "LINEAR"), col=("TENSA_RED", "BANKAI_BLACK"), a=(1, 0, 0.5), glow=True),
        P(t=(0, 12), every=3, n=1, spr="BOLT", fr="rand", shape=("box", 0, 0.3), h=(-1.2, 1.2), life=(2, 3),
          size=(0.4, 0.3, "LINEAR"), col=("TENSA_RED", "WHITE"), a=(1, 0, 0.5), glow=True, roll=(True, 0, 0),
          sec=True),
      ]),
    E("GETSUGA_IMPACT", 18, "MEDIUM", "SHIKAI_BLUE", doc="the crescent lands: it stops, flares to twice its size and "
                                                        "breaks, leaving a gouge", layers=[
        near_snd(0, T + "getsuga_impact", 1.0, 1.1),
        shake(0, 0.9, 9, 7), fov(0, 0.04, 6, self=False, r=5),
        impact_frame(0, 1.1, "$cl"),
        M("blade", t=0, r=(1.55, 2.8), grow=5, ease="OUT_QUART", w=1.1, span=155, roll=(78, 0), life=10,
          col=("$c", "WHITE", "$cd"), alpha=1.0),
        M("ring", t=0, r=(0.3, 3.2), w=0.4, life=9, normal=True, col=("$cl", "NONE", "$cd"), alpha=0.85),
        hot(0, 1.0, 7, grow=False, shrink=True),
        P(t=(0, 1), n=12, spr="SPARK", fr="rand", shape=("sphere", 0, 0.2), v=(0.3, 0.6), vu=(0.0, 0.2), grav=0.03,
          drag=0.88, life=(8, 14), size=(0.14, 0.05, "LINEAR"), col=("WHITE", "$c"), a=(1, 0, 0.5), glow=True,
          fc="vel"),
        debris(1, 6),
        dust_ring(1, 8, r=0.4, speed=(0.2, 0.35), sec=True),
        decal(1, 2.0, "crack", col="SCORCH", life=100),
        decal(1, 1.4, "scorch", col="$c", glow=True, life=40, alpha=0.5),
      ]),
    E("GETSUGA_BLACK_IMPACT", 20, "MEDIUM", "BANKAI_BLACK", doc="the black crescent lands: a dark bloom with a red rim, "
                                                               "then red lightning over the scar", layers=[
        near_snd(0, T + "getsuga_impact", 1.0, 0.7),
        shake(0, 1.3, 11, 9), fov(0, 0.06, 7, self=False, r=6), scr(0, "ink", "BANKAI_BLACK", 0.6, 10, r=5),
        impact_frame(0, 1.3, "TENSA_RED"),
        M("blade", t=0, r=(1.75, 3.3), grow=5, ease="OUT_QUART", w=1.3, span=158, roll=(78, 0), life=11, blend=True,
          col=("TENSA_RED", "BANKAI_CRIMSON", "BANKAI_BLACK"), alpha=1.0),
        M("dome", t=0, r=(0.5, 3.4), life=10, ease="OUT_QUART", col=("BANKAI_BLACK", "NONE", "TENSA_RED"), alpha=0.75,
          blend=True),
        M("ring", t=0, r=(0.3, 4.0), w=0.5, life=10, normal=True, col=("TENSA_RED", "NONE", "BANKAI_BLACK"),
          alpha=0.9),
        sparks(0, 12, col=("TENSA_RED", "BANKAI_CRIMSON"), speed=(0.3, 0.65), sec=False),
        P(t=(2, 12), every=2, n=1, spr="BOLT", fr="rand", shape=("sphere", 0.3, 1.6), life=(2, 4),
          size=(0.5, 0.4, "LINEAR"), col=("TENSA_RED", "WHITE"), a=(1, 0, 0.5), glow=True, roll=(True, 0, 0)),
        P(t=(1, 8), n=1, spr="WISP", fr="age", shape=("sphere", 0.2, 1.0), vu=(0.03, 0.07), life=(12, 18),
          size=(0.5, 0.15, "IN_CUBIC"), col="BANKAI_BLACK", a=(0.85, 0.05, 0.5), sec=True),
        debris(1, 7, col="SCORCH"),
        decal(1, 2.6, "crack", col="BANKAI_BLACK", life=120),
        decal(1, 1.8, "scorch", col="TENSA_RED", glow=True, life=50, alpha=0.5),
      ]),

    # ==================================================================================== cero
    E("CERO_CHARGE", 20, "MEDIUM", "CERO_RED", doc="a Cero charging: motes fall into an orb, two rings tighten on it, "
                                                  "and it shrinks to a point just before it fires", layers=[
        near_snd(0, T + "cero_charge", 0.9, 1.7),         # 1.7 s at pitch 1.7 = the 20 ticks of the charge
        P(t=(0, 18), rate=2.2, spr="MOTE", fr="rand", shape=("sphere", 1.3, 1.8), attract=0.045, drag=0.8, life=10,
          size=(0.09, 0.04, "LINEAR"), col=("$c", "WHITE"), a=(0.9, 0.2, 0.1), glow=True),
        hot(0, 0.8, 22, ease="OUT_CUBIC"),
        M("ring", t=0, r=(2.0, 0.4), w=0.12, life=10, ease="IN_CUBIC", normal=True, col=("$c", "NONE", "NONE"),
          alpha=0.7),
        M("ring", t=9, r=(1.6, 0.3), w=0.1, life=9, ease="IN_CUBIC", normal=True, col=("$cl", "NONE", "NONE"),
          alpha=0.7),
        M("dome", t=0, r=(1.5, 0.5), life=18, ease="IN_CUBIC", col=("$c", "NONE", "NONE"), alpha=0.35, sec=True),
        P(t=(4, 18), every=3, n=1, spr="BOLT", fr="rand", shape=("sphere", 0.3, 0.8), life=(2, 3),
          size=(0.3, 0.25, "LINEAR"), col=("WHITE", "$c"), a=(1, 0, 0.5), glow=True, roll=(True, 0, 0), sec=True),
        P(t=(18, 19), spr="GLOW", fr=1, life=3, size=(1.1, 0.2, "IN_CUBIC"), col="$core", a=(1, 0, 0.3), glow=True),
      ]),
    E("CERO_TRAIL", 12, "MEDIUM", "CERO_RED", moving=True, doc="a Cero in flight: a hot-cored bolt punching rings "
                                                              "out of the air behind it", layers=[
        near_snd(0, T + "cero_fire", 1.0, 1.0, once=True),
        M("ribbon", t=0, w=0.55, points=10, band="NOISE", scroll=1.2, col=("$c", "$core", "$cd"), alpha=0.95),
        M("ring", t=0, r=(0.3, 1.4), w=0.12, life=7, normal=True, col=("$cl", "NONE", "NONE"), alpha=0.7),
        M("ring", t=6, r=(0.3, 1.4), w=0.12, life=7, normal=True, col=("$cl", "NONE", "NONE"), alpha=0.7),
        P(t=(0, 12), n=1, spr="GLOW", fr=1, life=2, size=(0.5, 0.45, "LINEAR"), col="$core", a=(1, 0, 0.4), glow=True),
        P(t=(0, 12), every=2, spr="GLOW", fr=0, life=5, size=(0.75, 0.25, "IN_CUBIC"), col="$c", a=(0.6, 0, 0.7),
          glow=True),
        P(t=(0, 12), n=0.6, spr="EMBER", fr="age", shape=("sphere", 0, 0.3), vj=0.03, vu=0.02, curl=0.4,
          life=(10, 14), size=(0.07, 0.03, "LINEAR"), col=("$c", "$cd"), a=(0.9, 0, 0.5), glow=True, sec=True),
      ]),
    E("CERO_IMPACT", 24, "MEDIUM", "CERO_RED", doc="a Cero landing: a shell of light, a ring thrown flat along the "
                                                  "ground, and a scorch that glows for two seconds", layers=[
        near_snd(0, T + "cero_impact", 1.0, 1.0),
        shake(0, 1.3, 13, 10), fov(0, 0.05, 7, self=False, r=6), scr(0, "pulse", "$c", 0.7, 5, r=7),
        impact_frame(0, 1.8, "$cl"),
        # stray thin red lines criss-crossing the blast (the anime's Cero impact)
        P(t=(0, 3), n=3, spr="STREAK", fr=1, shape=("sphere", 0.4, 1.6), v=(0.05, 0.12), life=(3, 5),
          size=(1.4, 0.9, "LINEAR"), col=("$cl", "$cd"), a=(1, 0, 0.5), glow=True, fc="vel"),
        M("dome", t=0, r=(0.4, 3.6), life=10, ease="OUT_QUART", col=("$c", "NONE", "$cd"), alpha=0.8),
        M("dome", t=1, r=(0.3, 2.2), life=8, ease="OUT_CUBIC", col=("WHITE", "NONE", "NONE"), alpha=0.5, sec=True),
        M("ring", t=0, r=(0.3, 3.6), w=0.55, life=12, normal=True, col=("$cl", "NONE", "$cd"), alpha=0.95),
        ground_ring(0, (0.4, 4.6), w=0.6, life=14, lead="$c", trail="$cd"),
        P(t=(0, 2), n=10, spr="EMBER", fr="age", shape=("sphere", 0, 0.2), v=(0.25, 0.5), vu=0.05, grav=0.01,
          drag=0.88, life=(20, 30), size=(0.08, 0.03, "LINEAR"), col=("WHITE", "$c"), a=(1, 0, 0.5), glow=True),
        debris(1, 7, col="SCORCH"),
        P(t=(3, 13), rate=1, spr="DUST", fr="age", shape=("sphere", 0.3, 1.0), vj=0.02, vu=0.03, drag=0.95,
          life=(30, 38), size=(0.5, 1.3, "OUT_CUBIC"), col="SMOKE", a=(0.45, 0.1, 0.6), roll=(True, 0, 0.03),
          sec=True),
        decal(1, 2.4, "scorch", life=110),
        decal(1, 1.6, "scorch", col="$c", glow=True, life=44, alpha=0.55),
      ]),

    # ==================================================================================== senbonzakura
    E("PETAL_CONE", 26, "LARGE", "SAKURA_PINK",
      doc="Scatter: the blade's petals go out as two streams that wind round each other down the cone, like a flock",
      layers=[
        near_snd(0, T + "petal_swarm", 1.0, 1.4), near_snd(0, T + "slash", 0.6, 1.4),
        # the first handful leaves the hilt
        petals((0, 2), 6, ("sphere", 0, 0.25), v=(0.05, 0.12), vf=(0.3, 0.6), drag=0.92, life=(8, 12),
               size=(0.13, 0.1), roll=(True, 0, 0.2)),
        # two streams, each a spiral round the look direction that widens as it goes
        petals((1, 17), 4, ("pring", 0.15, 0.3), even=24, vf=(0.62, 0.78), v=(0.028, 0.04), vt=(0.09, 0.11),
               drag=0.965, life=(13, 17), size=(0.25, 0.18), roll=(True, 0, 0.12)),
        petals((2, 17), 3, ("pring", 0.2, 0.4), even=-31, vf=(0.55, 0.7), v=(0.035, 0.05), vt=(-0.1, -0.08),
               drag=0.965, life=(13, 17), size=(0.17, 0.12), roll=(True, 0, 0.12), spr="PETAL2"),
        # the glint of each petal's edge: they are blades
        P(t=(2, 16), every=2, n=2, spr="MOTE", fr=2, shape=("cone", 1.0, 7.0), cone=20, life=(3, 5),
          size=(0.09, 0.02, "LINEAR"), col=("WHITE", "SAKURA_PALE"), a=(1, 0, 0.5), glow=True, sec=True),
        M("helix", t=1, r=(0.25, 2.4), len=8.5, turns=1.6, w=0.11, reveal=9, life=14, band="SOFT", normal=True,
          col=("$c", "SAKURA_PALE", "NONE"), alpha=0.6),
        M("helix", t=2, r=(0.3, 2.0), len=8.0, turns=-1.4, roll=(180, 0), w=0.07, reveal=9, life=13, band="SOFT",
          normal=True, col=("SAKURA_PALE", "WHITE", "NONE"), alpha=0.45, sec=True),
        fov(0, 0.03, 6, self=False, r=2),
      ]),
    E("PETAL_STORM", 60, "LARGE", "SAKURA_PINK",
      doc="Kageyoshi: a wheel of petals over the target area (scale = radius), four arms turning inward, a second "
          "ring going the other way above", layers=[
        near_snd(0, T + "petal_swarm", 1.0, 0.8),         # 2.4 s at pitch 0.8 = the 60 ticks of the storm
        petals((0, 54), 4, ("ring", 0.95, 1.0), even=13, h=(0.05, 0.12), orbit=(0.19, -0.03, 0.006),
               life=(20, 26), size=(0.22, 0.16), roll=(True, 0, 0.12), ns=True),
        petals((2, 54), 2, ("ring", 0.5, 0.55), even=-19, h=(0.3, 0.42), orbit=(-0.15, 0.012, -0.004),
               life=(20, 26), size=(0.15, 0.11), roll=(True, 0, 0.12), ns=True, spr="PETAL2", every=2),
        P(t=(0, 56), every=2, n=1, spr="MOTE", fr=2, shape=("disc", 0, 1.0), h=(0.05, 0.5), life=(3, 5),
          size=(0.09, 0.02, "LINEAR"), col=("WHITE", "SAKURA_PALE"), a=(1, 0, 0.5), glow=True, ns=True, sec=True),
        M("ring", t=0, r=(1.0, 0.25), w=0.03, life=22, ease="IN_CUBIC", ground=True, col=("$c", "NONE", "NONE"),
          alpha=0.5),
        M("ring", t=28, r=(1.0, 0.25), w=0.03, life=22, ease="IN_CUBIC", ground=True, col=("$c", "NONE", "NONE"),
          alpha=0.5, sec=True),
        scr(0, "petals", "$c", 0.7, 50, r=0.9),
      ]),
    E("SENKEI_AURA", 20, "MEDIUM", "SAKURA_PINK", loop=True, doc="Senkei standing: tiers of pink blades turning slowly "
                                                               "round the wielder, petals shed from their edges",
      layers=[
        P(t=(0, 1), n=8, spr="BLADE", fr=0, shape=("ring", 1.9, 1.9), even=22, h=(1.1, 1.1), orbit=(0.04, 0, 0),
          fc="y", life=22, size=(0.75, 0.75, "LINEAR"), col=("$c", "SAKURA_PALE"), a=(0.7, 0.12, 0.12), glow=True,
          noFirst=True),
        P(t=(0, 1), n=10, spr="BLADE", fr=0, shape=("ring", 2.7, 2.7), even=-22, h=(1.5, 1.5), orbit=(-0.03, 0, 0),
          fc="y", life=22, size=(0.95, 0.95, "LINEAR"), col=("$c", "SAKURA_DEEP"), a=(0.5, 0.12, 0.12), glow=True,
          sec=True),
        petals((0, 20), 1, ("ring", 1.9, 2.7), h=(0.3, 2.4), orbit=(0.05, 0, -0.012), life=(18, 24),
               size=(0.12, 0.09), roll=(True, 0, 0.12), every=3, sec=True),
      ]),
    E("SENKEI_CAST", 44, "LARGE", "SAKURA_PINK", doc="Senkei cast: the petals draw together into four tiers of blades "
                                                    "that rise in a ring and lock", layers=[
        near_snd(0, T + "petal_swarm", 0.9, 1.2),
        near_snd(10, "block.anvil.place", 0.3, 1.6), near_snd(14, "block.anvil.place", 0.3, 1.8),
        near_snd(18, "block.amethyst_block.chime", 1.0, 0.9),
        petals((0, 10), 6, ("ring", 3.2, 4.2), h=(0, 2.6), orbit=(0.16, -0.12, 0.01), life=(8, 10),
               size=(0.16, 0.1), roll=(True, 0, 0.12)),
        M("ring", t=0, r=(4.5, 2.4), w=0.2, life=10, ease="IN_CUBIC", ground=True, col=("$c", "NONE", "NONE"),
          alpha=0.7),
        [P(t=(8 + 3 * k, 9 + 3 * k), n=8 + 2 * k, spr="BLADE", fr=0, fc="y", shape=("ring", 2.0 + 0.5 * k, 2.0 + 0.5 * k),
           even=0, at=(0, -1.2, 0), vu=0.3 + 0.07 * k, drag=0.85, life=34 - 3 * k,
           size=(0.8 + 0.1 * k, 0.8 + 0.1 * k, "LINEAR"), col=("$c", "SAKURA_PALE"), a=(0.85, 0.1, 0.25), glow=True)
         for k in range(4)],
        scr(8, "petals", "$c", 0.8, 24, r=4), shake(8, 0.6, 8, 10), fov(8, -0.04, 10, self=False, r=4),
        impact_frame(20, 0.8, "SAKURA_PALE", at=(0, 2.4, 0)),
        ground_ring(20, (2.0, 5.0), w=0.3, life=12, lead="SAKURA_PALE", trail="SAKURA_DEEP"),
        P(t=(10, 40), every=2, n=1, spr="MOTE", fr=2, shape=("ring", 2.0, 3.5), h=(0.3, 3.0), life=(3, 5),
          size=(0.08, 0.02, "LINEAR"), col=("WHITE", "SAKURA_PALE"), a=(1, 0, 0.5), glow=True, sec=True),
      ]),

    # ==================================================================================== ice
    E("ICE_DRAGON_TRAIL", 12, "MEDIUM", "ICE_CYAN", moving=True, doc="Hyorinmaru's dragon in flight: a horned head "
                                                                    "of ice on a twisting body of water", layers=[
        near_snd(0, "entity.ender_dragon.growl", 0.5, 1.7, once=True),
        near_snd(0, T + "ice_freeze", 0.8, 1.3, once=True),
        M("ribbon", t=0, w=0.7, points=12, band="NOISE", scroll=0.7, col=("$c", "WHITE", "ICE_DEEP"), alpha=0.95),
        P(t=(0, 12), n=1, spr="SEGMENT", fr=3, life=2, size=(0.8, 0.8, "LINEAR"), col=("ICE_WHITE", "$c"),
          a=(1, 0, 0.5), glow=True),
        P(t=(0, 12), n=2, spr="FLAKE", fr="rand", shape=("sphere", 0.1, 0.5), vj=0.04, grav=0.008, drag=0.92,
          life=(12, 18), size=(0.1, 0.05, "LINEAR"), col=("WHITE", "$c"), a=(0.95, 0, 0.5), glow=True,
          roll=(True, 0, 0.2)),
        P(t=(0, 12), n=1, spr="MOTE", fr=0, shape=("pring", 0.5, 0.6), even=47, vt=0.08, life=(6, 9),
          size=(0.09, 0.04, "LINEAR"), col=("WATER_BLUE", "WHITE"), a=(0.9, 0, 0.5), glow=True),
        P(t=(0, 12), rate=0.5, spr="DUST", fr="age", shape=("sphere", 0.1, 0.4), vj=0.015, drag=0.93, life=(16, 22),
          size=(0.3, 0.6, "OUT_CUBIC"), col="ICE_WHITE", a=(0.35, 0.1, 0.6), sec=True),
      ]),
    E("RYUSENKA_TRAIL", 12, "MEDIUM", "ICE_CYAN", moving=True, doc="Ryusenka: a lance of ice, spinning, a hard white "
                                                                  "line with frost peeling off it", layers=[
        near_snd(0, T + "lance_extend", 0.9, 1.0, once=True), near_snd(0, T + "ice_crack", 0.7, 1.4, once=True),
        M("ribbon", t=0, w=0.22, points=14, band="EDGE", scroll=1.6, col=("ICE_WHITE", "WHITE", "ICE_DEEP"),
          alpha=1.0),
        P(t=(0, 12), n=1, spr="GLOW", fr=1, life=2, size=(0.35, 0.3, "LINEAR"), col="WHITE", a=(1, 0, 0.4), glow=True),
        P(t=(0, 12), n=2, spr="SHARD", fr="rand", shape=("pring", 0.3, 0.35), even=61, vt=0.12, v=0.04, life=(5, 8),
          size=(0.1, 0.04, "LINEAR"), col=("WHITE", "$c"), a=(1, 0, 0.5), glow=True, roll=(True, 0, 0.3)),
        P(t=(0, 12), every=2, n=1, spr="FLAKE", fr=2, shape=("sphere", 0, 0.2), vj=0.02, grav=0.01, life=(10, 14),
          size=(0.1, 0.05, "LINEAR"), col=("WHITE", "$c"), a=(0.9, 0, 0.5), glow=True, sec=True),
      ]),
    E("ICE_IMPACT", 22, "MEDIUM", "ICE_CYAN", doc="ice landing: the point of contact flashes white and a crown of "
                                                 "spires stands up out of a frozen patch", layers=[
        near_snd(0, T + "ice_shatter", 1.0, 0.9), near_snd(1, T + "ice_crack", 0.8, 1.2),
        shake(0, 0.8, 9, 7), impact_frame(0, 1.2, "ICE_WHITE"),
        P(t=(0, 1), n=6, spr="BLADE", fr=1, fc="y", shape=("ring", 0.7, 1.1), even=0, at=(0, -0.9, 0), vu=0.3,
          drag=0.75, life=(26, 34), size=(0.7, 0.7, "LINEAR"), col=("ICE_WHITE", "$c"), a=(0.95, 0, 0.25),
          bright=True),
        M("dome", t=0, r=(0.3, 2.6), life=9, ease="OUT_QUART", col=("ICE_WHITE", "NONE", "NONE"), alpha=0.6),
        P(t=(0, 1), n=14, spr="FLAKE", fr=2, shape=("sphere", 0, 0.2), v=(0.2, 0.42), vu=(0.05, 0.15), grav=0.03,
          drag=0.9, life=(14, 20), size=(0.16, 0.1, "LINEAR"), col=("WHITE", "$c"), a=(1, 0, 0.4), glow=True,
          fc="vel"),
        ground_ring(0, (0.3, 3.2), w=0.4, life=12, lead="ICE_WHITE", trail="ICE_DEEP"),
        decal(1, 2.4, "frost", col="ICE_CYAN", glow=True, life=110, alpha=0.85),
        P(t=(0, 4), n=2, spr="DUST", fr="age", shape=("sphere", 0.2, 0.8), vj=0.02, drag=0.93, life=(18, 26),
          size=(0.4, 0.9, "OUT_CUBIC"), col="ICE_WHITE", a=(0.4, 0.1, 0.6), sec=True),
      ]),
    E("FREEZE_ENCASE", 30, "MEDIUM", "ICE_CYAN", doc="a target frozen: frost closes over it from the feet up and "
                                                    "holds as a block of ice, then cracks", layers=[
        near_snd(0, T + "ice_freeze", 1.0, 1.1),          # its final clink (tick 24) is the ice closing
        M("helix", t=0, r=(0.6, 0.5), len=2.0, turns=2.5, w=0.14, reveal=4, life=24, band="EDGE",
          col=("ICE_WHITE", "WHITE", "$c"), alpha=0.9, at=(0, -1.0, 0)),
        M("dome", t=3, r=(1.25, 1.25), life=22, ease="LINEAR", col=("ICE_WHITE", "NONE", "ICE_DEEP"), alpha=0.55),
        P(t=(0, 5), n=3, spr="FLAKE", fr=2, shape=("ring", 0.5, 0.7), h=(-1.0, 1.0), life=(18, 24),
          size=(0.14, 0.14, "LINEAR"), col=("WHITE", "$c"), a=(0.95, 0.1, 0.3), glow=True),
        impact_frame(3, 0.6, "ICE_WHITE"),
        P(t=(24, 25), n=10, spr="SHARD", fr="rand", shape=("sphere", 0.8, 1.2), vj=0.06, grav=0.03, life=(10, 16),
          size=(0.12, 0.07, "LINEAR"), col=("WHITE", "$c"), a=(1, 0, 0.4), glow=True, roll=(True, 0, 0.3)),
        decal(1, 1.4, "frost", col="ICE_CYAN", glow=True, life=70, at=(0, -1.0, 0)),
      ]),
    E("TSUKISHIRO", 38, "LARGE", "ICE_WHITE", doc="Tsukishiro: a white circle is drawn on the ground, holds for a "
                                                 "breath, and everything above it to the sky freezes", layers=[
        near_snd(0, T + "ice_crack", 0.7, 1.3), near_snd(0, "block.snow.break", 0.8, 1.2),
        # the circle is drawn, not flashed: a line running round, then the sigil inside it
        M("helix", t=0, r=(2.5, 2.5), len=0.02, turns=1.0, w=0.12, reveal=8, life=30, band="SOFT",
          col=("WHITE", "WHITE", "ICE_CYAN"), alpha=1.0, at=(0, 0.08, 0)),
        decal(4, 2.6, "sigil", col="ICE_CYAN", glow=True, life=34, alpha=0.95, sec=False),
        P(t=(0, 10), rate=1.5, spr="MOTE", fr="rand", shape=("disc", 0, 2.4), ground=True, vu=(0.02, 0.05),
          life=(12, 18), size=(0.06, 0.03, "LINEAR"), col=("WHITE", "ICE_CYAN"), a=(0.9, 0.2, 0.5), glow=True),
        # 10: the pillar. It stands as ice (spires), not as a beam of light
        near_snd(10, T + "ice_shatter", 1.0, 0.6), near_snd(10, T + "ice_freeze", 0.8, 1.5),
        shake(10, 1.1, 12, 9), fov(10, 0.05, 7, self=False, r=6), scr(10, "frost", "ICE_CYAN", 0.7, 20, r=5),
        impact_frame(10, 1.6, "ICE_WHITE", at=(0, 1.0, 0)),
        M("beam", t=10, len=9, w=2.3, life=22, grow=2, vertical=True, col=("ICE_CYAN", "WHITE", "ICE_DEEP"),
          band="EDGE", scroll=-0.3, alpha=0.75),
        P(t=(10, 11), n=7, spr="BLADE", fr=1, fc="y", shape=("ring", 1.2, 2.2), even=0, at=(0, -1.6, 0), vu=0.55,
          drag=0.78, life=(30, 36), size=(1.5, 1.5, "LINEAR"), col=("ICE_WHITE", "ICE_CYAN"), a=(0.95, 0, 0.25),
          bright=True),
        P(t=(10, 11), n=1, spr="BLADE", fr=1, fc="y", at=(0, -2.5, 0), vu=0.9, drag=0.78, life=36,
          size=(2.6, 2.6, "LINEAR"), col=("WHITE", "ICE_CYAN"), a=(0.95, 0, 0.25), bright=True),
        P(t=(10, 12), n=10, spr="FLAKE", fr=2, shape=("disc", 0, 1.2), ground=True, vu=(0.35, 0.65), vj=0.06,
          grav=0.04, drag=0.94, life=(16, 22), size=(0.2, 0.12, "LINEAR"), col=("WHITE", "ICE_CYAN"),
          a=(1, 0, 0.4), glow=True, fc="vel"),
        ground_ring(10, (2.5, 4.4), w=0.5, life=14, lead="ICE_WHITE", trail="ICE_DEEP"),
        decal(11, 3.0, "frost", col="ICE_CYAN", glow=True, life=120),
        P(t=(11, 16), n=2, spr="DUST", fr="age", shape=("ring", 0.8, 2.4), ground=True, v=(0.05, 0.12), vu=0.04,
          drag=0.92, life=(22, 30), size=(0.5, 1.1, "OUT_CUBIC"), col="ICE_WHITE", a=(0.4, 0.1, 0.6), sec=True),
      ]),
    E("HAKUREN", 28, "LARGE", "ICE_WHITE", doc="Hakuren: four taps of the ground, then a wall of ice runs out down "
                                              "the cone as rows of spires, each row taller than the last", layers=[
        near_snd(0, "block.snow.break", 1.0, 0.8), near_snd(0, T + "ice_freeze", 0.9, 1.6),
        near_snd(2, T + "ice_crack", 1.0, 0.9), near_snd(9, T + "ice_shatter", 0.7, 1.1),
        shake(0, 0.6, 8, 10), fov(0, 0.04, 8, self=False, r=2),
        [M("blade", t=2 * k, r=(2.4 + 2.3 * k, 2.6 + 2.3 * k), grow=3, w=0.9 + 0.15 * k, span=62 - 2 * k, sweep=2,
           life=9, pivot=True, at=(0, 0.5, 0), col=("ICE_CYAN", "WHITE", "ICE_DEEP"), alpha=0.9) for k in range(4)],
        [P(t=(1 + 2 * k, 2 + 2 * k), n=3 + k, spr="BLADE", fr=1, fc="y", shape=("cone", 2.4 + 2.3 * k, 2.6 + 2.3 * k),
           cone=26, at=(0, -1.0 - 0.2 * k, 0), vu=0.3 + 0.05 * k, drag=0.78, life=(22, 28),
           size=(0.8 + 0.25 * k, 0.8 + 0.25 * k, "LINEAR"), col=("ICE_WHITE", "ICE_CYAN"), a=(0.95, 0, 0.3),
           bright=True) for k in range(4)],
        P(t=(0, 9), n=8, spr="FLAKE", fr="rand", shape=("cone", 0.5, 1.5), cone=28, vf=(0.7, 1.05), vj=0.03,
          drag=0.93, life=(10, 14), size=(0.14, 0.06, "LINEAR"), col=("WHITE", "ICE_CYAN"), a=(1, 0, 0.5),
          glow=True, roll=(True, 0, 0.3)),
        P(t=(0, 8), n=3, spr="DUST", fr="age", shape=("cone", 0.5, 1.2), cone=26, vf=(0.55, 0.8), drag=0.92,
          life=(16, 22), size=(0.5, 1.2, "OUT_CUBIC"), col="ICE_WHITE", a=(0.4, 0.1, 0.6), sec=True),
        decal(3, 1.8, "frost", col="ICE_CYAN", glow=True, life=90, at=(0, 0, 3)),
        decal(5, 2.2, "frost", col="ICE_CYAN", glow=True, life=90, at=(0, 0, 6)),
        decal(7, 2.6, "frost", col="ICE_CYAN", glow=True, life=90, at=(0, 0, 9)),
      ]),
    E("HAKKA_NO_TOGAME", 50, "LARGE", "ICE_WHITE", doc="Hakka no Togame: the air stops; a white shell closes over "
                                                      "the whole radius, holds, and cracks", layers=[
        near_snd(0, "block.powder_snow.break", 1.0, 0.5), near_snd(0, T + "ice_crack", 0.9, 1.5),
        gather((0, 6), 8, ("ICE_CYAN", "WHITE"), r=(3.5, 6.5), spr="MOTE", fr="rand", size=(0.08, 0.04), pull=0.05,
               life=(6, 8)),
        near_snd(6, T + "ice_freeze", 1.0, 0.8), near_snd(6, "block.conduit.activate", 0.8, 0.6),
        scr(6, "frost", "ICE_CYAN", 1.0, 40, r=9), scr(6, "iris", "WHITE", 0.8, 12, r=9),
        scr(6, "pulse", "WHITE", 1.0, 6, r=9), shake(6, 1.2, 14, 10),
        impact_frame(6, 2.4, "ICE_WHITE", at=(0, 1, 0)),
        M("dome", t=6, r=(0.5, 7.0), life=7, ease="OUT_QUART", col=("WHITE", "NONE", "NONE"), alpha=0.75, ground=True),
        M("dome", t=10, r=(7.0, 7.0), life=30, ease="LINEAR", col=("ICE_WHITE", "NONE", "ICE_DEEP"), alpha=0.5,
          ground=True),
        ground_ring(6, (0.5, 7.5), w=1.2, life=20, lead="ICE_WHITE", trail="ICE_DEEP"),
        decal(7, 3.5, "frost", col="ICE_CYAN", glow=True, life=120, sec=False),
        decal(8, 2.8, "frost", col="ICE_CYAN", glow=True, life=110, at=(3.5, 0, 2)),
        decal(8, 2.8, "frost", col="ICE_CYAN", glow=True, life=110, at=(-3.5, 0, -2)),
        P(t=(6, 8), n=14, spr="FLAKE", fr=1, shape=("sphere", 1.0, 6.5), at=(0, 1.5, 0), life=(26, 32),
          size=(0.1, 0.1, "LINEAR"), col="WHITE", a=(0.9, 0.2, 0.2), glow=True),
        near_snd(33, T + "ice_crack", 1.0, 0.7),
        P(t=(34, 36), n=14, spr="SHARD", fr="rand", shape=("sphere", 5.5, 7.0), at=(0, 0.5, 0), vj=0.05, grav=0.03,
          drag=0.97, life=(14, 20), size=(0.2, 0.12, "LINEAR"), col=("WHITE", "ICE_CYAN"), a=(1, 0, 0.4), glow=True,
          roll=(True, 0, 0.3)),
        dust_ring(6, 16, r=1.0, speed=(0.4, 0.6), col="ICE_WHITE", size=(0.6, 1.6), alpha=0.45),
      ]),

    # ==================================================================================== zabimaru
    E("ZABIMARU_LASH", 16, "MEDIUM", "ZABIMARU_RED",
      doc="Howl, Zabimaru: the segmented blade thrown out along the direction (its length = reach), teeth showing, "
          "and a bite at the end", layers=[
        near_snd(0, T + "chain_lash", 1.0, 1.3),
        M("lash", t=0, r=(1.0, 1.0), w=0.3, life=11, reveal=3, col=("$c", "BONE_WHITE", "BANKAI_BLACK"), band="EDGE",
          alpha=1.0),
        P(t=(0, 3), n=4, spr="SEGMENT", fr=0, shape=("line", 0, 0.1), l=(0.1, -1.0), life=(8, 10),
          size=(0.34, 0.3, "LINEAR"), col=("BONE_WHITE", "$c"), a=(1, 0, 0.4), bright=True),
        impact_frame(3, 0.7, "$cl", end=True),
        M("blade", t=3, r=(0.6, 1.2), grow=3, w=0.4, span=170, sweep=2, roll=(0, 90), life=7, col=("$c", "WHITE", "$cd"),
          alpha=0.95, at=(0, 0, 0)),
        sparks(3, 7, col=("WHITE", "$c"), speed=(0.2, 0.4), end=True, sec=False),
        P(t=(3, 4), n=3, spr="DUST", fr="age", shape=("sphere", 0, 0.3), end=True, vj=0.03, drag=0.9, life=14,
          size=(0.2, 0.5, "OUT_CUBIC"), col="DUST", a=(0.45, 0.05, 0.6), sec=True),
        shake(3, 0.7, 6, 5),
      ]),
    E("HIKOTSU_TAIHO_CHARGE", 20, "MEDIUM", "HIKOTSU_RED", doc="Hikotsu Taiho charging: a red orb in the serpent's "
                                                              "jaws, bone circling in, the skull over it", layers=[
        near_snd(0, "entity.ravager.roar", 0.5, 1.4), near_snd(0, T + "cero_charge", 0.8, 1.5),
        P(t=(0, 1), spr="SEGMENT", fr=2, at=(0, 0.7, -0.6), life=22, size=(0.5, 1.2, "OUT_BACK"),
          col=("BONE_WHITE", "HOLLOW_BONE"), a=(0.95, 0.1, 0.1), bright=True),
        P(t=(0, 18), rate=2.5, spr="MOTE", fr="rand", shape=("sphere", 1.6, 2.4), attract=0.045, drag=0.8, life=10,
          size=(0.1, 0.04, "LINEAR"), col=("$c", "WHITE"), a=(0.9, 0.2, 0.1), glow=True),
        hot(0, 1.0, 22),
        M("ring", t=0, r=(2.6, 0.5), w=0.16, life=10, ease="IN_CUBIC", normal=True, col=("$c", "NONE", "NONE"),
          alpha=0.7),
        M("ring", t=8, r=(2.0, 0.4), w=0.14, life=10, ease="IN_CUBIC", normal=True, col=("$cl", "NONE", "NONE"),
          alpha=0.7),
        P(t=(0, 18), every=4, n=4, spr="SEGMENT", fr=1, shape=("pring", 1.4, 1.4), even=30, orbit=(0.2, -0.05, 0),
          life=8, size=(0.16, 0.1, "LINEAR"), col="BONE_WHITE", a=(0.9, 0.2, 0.3), bright=True, sec=True),
        P(t=(18, 19), spr="GLOW", fr=1, life=3, size=(1.3, 0.35, "IN_CUBIC"), col="$core", a=(1, 0, 0.3), glow=True),
        shake(10, 0.3, 6, 9),
      ]),
    E("HIKOTSU_TAIHO_BEAM", 26, "LARGE", "HIKOTSU_RED", doc="Hikotsu Taiho: a red beam (direction length = range) "
                                                           "wound with bone, rings blown off it", layers=[
        near_snd(0, "entity.ravager.roar", 1.0, 0.8), near_snd(0, T + "cero_fire", 1.0, 0.8),
        shake(0, 1.6, 16, 14), fov(0, 0.07, 8, self=False, r=4), scr(0, "fangs", "$c", 0.7, 14, r=4),
        M("beam", t=0, w=1.0, life=22, grow=2, col=("$c", "WHITE", "$cd"), band="NOISE", scroll=1.6),
        M("helix", t=0, r=(1.2, 1.2), len=14, turns=4.0, w=0.14, reveal=3, life=20, band="EDGE", normal=True,
          col=("BONE_WHITE", "WHITE", "BANKAI_BLACK"), alpha=0.9),
        hot(0, 1.4, 22, grow=False),
        M("ring", t=0, r=(0.4, 2.8), w=0.3, life=10, normal=True, col=("$cl", "NONE", "NONE"), alpha=0.8),
        M("ring", t=2, r=(0.4, 2.4), w=0.2, life=10, normal=True, at=(0, 0, 5), col=("$cl", "NONE", "NONE"),
          alpha=0.7),
        M("ring", t=4, r=(0.4, 2.4), w=0.2, life=10, normal=True, at=(0, 0, 10), col=("$cl", "NONE", "NONE"),
          alpha=0.6, sec=True),
        impact_frame(1, 2.0, "$cl", end=True),
        P(t=(1, 18), every=2, n=3, spr="EMBER", fr="age", shape=("sphere", 0, 0.5), end=True, v=(0.15, 0.35),
          vu=0.05, drag=0.88, life=(14, 20), size=(0.08, 0.03, "LINEAR"), col=("WHITE", "$c"), a=(1, 0, 0.5),
          glow=True, sec=True),
        P(t=(0, 20), every=2, n=2, spr="SPARK", fr="rand", shape=("line", 0.3, 0.6), l=(0, -1), vj=0.05, drag=0.85,
          life=(5, 8), size=(0.1, 0.04, "LINEAR"), col=("WHITE", "$c"), a=(1, 0, 0.5), glow=True, fc="vel",
          sec=True),
      ]),
    E("HIKOTSU_TRAIL", 12, "MEDIUM", "HIKOTSU_RED", moving=True, doc="Hikotsu Taiho's blast in flight: a red ball "
                                                                    "ringed with turning vertebrae", layers=[
        near_snd(0, "entity.ravager.roar", 0.7, 1.1, once=True), near_snd(0, T + "cero_fire", 0.9, 0.8, once=True),
        M("ribbon", t=0, w=0.7, points=10, band="NOISE", scroll=1.3, col=("$c", "WHITE", "$cd"), alpha=0.95),
        P(t=(0, 12), n=1, spr="GLOW", fr=1, life=2, size=(0.7, 0.6, "LINEAR"), col="WHITE", a=(1, 0, 0.4), glow=True),
        P(t=(0, 12), n=1, spr="GLOW", fr=0, life=3, size=(1.1, 0.8, "LINEAR"), col="$c", a=(0.8, 0, 0.5), glow=True),
        P(t=(0, 12), n=2, spr="SEGMENT", fr=1, shape=("pring", 0.9, 0.9), even=37, life=3, size=(0.24, 0.2, "LINEAR"),
          col="BONE_WHITE", a=(1, 0, 0.5), bright=True),
        P(t=(0, 12), n=1, spr="EMBER", fr="age", shape=("sphere", 0, 0.4), vj=0.03, curl=0.4, life=(10, 14),
          size=(0.08, 0.03, "LINEAR"), col=("$c", "$cd"), a=(0.9, 0, 0.5), glow=True, sec=True),
      ]),
    E("HIKOTSU_IMPACT", 26, "LARGE", "HIKOTSU_RED", doc="Hikotsu Taiho landing: a red shell, bone thrown outward, a "
                                                       "crater mark", layers=[
        near_snd(0, T + "cero_impact", 1.0, 0.75), near_snd(0, "block.bone_block.break", 1.0, 0.6),
        shake(0, 1.8, 16, 12), fov(0, 0.06, 8, self=False, r=7), scr(0, "pulse", "$c", 0.8, 5, r=8),
        impact_frame(0, 2.2, "$cl"),
        M("dome", t=0, r=(0.5, 4.6), life=11, ease="OUT_QUART", col=("$c", "NONE", "$cd"), alpha=0.8),
        ground_ring(0, (0.5, 6.0), w=0.8, life=15, lead="$c", trail="$cd"),
        P(t=(0, 1), n=12, spr="SEGMENT", fr=1, shape=("sphere", 0, 0.4), v=(0.3, 0.6), vu=(0.15, 0.4), grav=0.04,
          drag=0.96, life=(16, 24), size=(0.2, 0.14, "LINEAR"), col="BONE_WHITE", a=(1, 0, 0.3), bright=True,
          roll=(True, 0, 0.4)),
        P(t=(0, 2), n=10, spr="EMBER", fr="age", shape=("sphere", 0, 0.3), v=(0.3, 0.6), vu=0.08, grav=0.01,
          drag=0.9, life=(20, 30), size=(0.09, 0.03, "LINEAR"), col=("WHITE", "$c"), a=(1, 0, 0.5), glow=True),
        P(t=(2, 14), rate=1.2, spr="DUST", fr="age", shape=("sphere", 0.4, 1.6), vu=(0.03, 0.07), drag=0.95,
          life=(28, 38), size=(0.6, 1.5, "OUT_CUBIC"), col="SMOKE", a=(0.5, 0.1, 0.6), sec=True),
        decal(1, 3.0, "scorch", life=130), decal(1, 2.4, "crack", col="BANKAI_BLACK", life=130),
      ]),

    # ==================================================================================== fire
    E("FLAME_WAVE_TRAIL", 12, "MEDIUM", "FIRE_ORANGE", moving=True, doc="Ryujin Jakka's wave in flight: a level "
                                                                       "crescent of fire four blocks wide", layers=[
        near_snd(0, T + "flame_whoosh", 1.0, 0.9, once=True), near_snd(0, T + "flame_roar", 0.7, 1.2, once=True),
        M("blade", t=0, follow=True, r=(2.2, 2.2), w=1.2, span=130, roll=(4, 0), col=("$c", "FIRE_WHITE", "FIRE_DARK"),
          alpha=1.0),
        M("ribbon", t=0, w=0.9, points=8, normal=True, band="FLAME", scroll=0.9, col=("$c", "FIRE_WHITE", "FIRE_DARK"),
          alpha=0.7),
        P(t=(0, 12), n=2, spr="FLAME", fr="age", shape=("box", 0, 1.9), h=(-0.2, 0.3), vu=(0.04, 0.08), vf=-0.1,
          drag=0.92, life=(10, 14), size=(0.34, 0.12, "LINEAR"), col=("FIRE_WHITE", "$c"), a=(0.95, 0.05, 0.4),
          glow=True),
        P(t=(0, 12), rate=0.8, spr="EMBER", fr="age", shape=("sphere", 0.1, 0.8), vj=0.03, vu=0.04, curl=0.5,
          life=(14, 22), size=(0.06, 0.03, "LINEAR"), col=("FIRE_WHITE", "FIRE_RED"), a=(1, 0, 0.5), glow=True,
          sec=True),
        P(t=(0, 12), rate=0.4, spr="DUST", fr="age", shape=("sphere", 0.1, 0.5), vu=0.04, drag=0.95, life=(22, 30),
          size=(0.4, 0.9, "OUT_CUBIC"), col="SMOKE", a=(0.35, 0.1, 0.6), sec=True),
      ]),
    E("FLAME_IMPACT", 26, "MEDIUM", "FIRE_ORANGE", doc="the flame wave striking: fire fans up and to both sides, "
                                                      "and the ground keeps burning for a second", layers=[
        near_snd(0, T + "flame_whoosh", 1.0, 0.7), near_snd(1, T + "flame_roar", 0.8, 1.3),
        shake(0, 1.0, 10, 8), impact_frame(0, 1.4, "FIRE_WHITE"), scr(0, "heat", "$c", 0.6, 14, r=5),
        M("blade", t=0, r=(2.2, 3.6), grow=5, ease="OUT_QUART", w=1.4, span=140, roll=(4, 0), life=10,
          col=("$c", "FIRE_WHITE", "FIRE_DARK"), alpha=1.0),
        P(t=(0, 3), n=7, spr="FLAME", fr="age", shape=("box", 0, 2.2), h=(-0.4, 0.2), vu=(0.12, 0.3), drag=0.9,
          life=(12, 18), size=(0.55, 0.2, "LINEAR"), col=("FIRE_WHITE", "$c"), a=(1, 0.05, 0.4), glow=True, fc="y"),
        P(t=(0, 2), n=8, spr="EMBER", fr="age", shape=("sphere", 0, 0.4), v=(0.2, 0.45), vu=(0.1, 0.25), grav=0.012,
          drag=0.92, life=(20, 30), size=(0.08, 0.03, "LINEAR"), col=("FIRE_WHITE", "FIRE_RED"), a=(1, 0, 0.5),
          glow=True),
        P(t=(4, 22), every=2, n=1, spr="FLAME", fr="age", shape=("disc", 0, 1.6), ground=True, at=(0, 0.3, 0),
          life=(8, 12), size=(0.3, 0.1, "LINEAR"), col=("FIRE_WHITE", "FIRE_RED"), a=(0.9, 0.1, 0.5), glow=True,
          fc="y", sec=True),
        P(t=(4, 14), rate=0.8, spr="DUST", fr="age", shape=("sphere", 0.2, 1.2), vu=(0.04, 0.08), drag=0.95,
          life=(24, 32), size=(0.5, 1.2, "OUT_CUBIC"), col="SMOKE", a=(0.4, 0.1, 0.6), sec=True),
        decal(1, 2.6, "scorch", life=130), decal(1, 1.8, "scorch", col="$c", glow=True, life=50, alpha=0.5),
      ]),
    E("KYOKUJITSUJIN", 36, "LARGE", "FIRE_ORANGE", doc="Kyokujitsujin (Zanka no Tachi, East): all the heat is in the "
                                                      "edge. One thin white-hot cut, no flame, and whatever it "
                                                      "crossed is simply charred", layers=[
        # anticipation 0-4: the edge brightens; the air is pulled toward it
        near_snd(0, "block.fire.extinguish", 0.8, 0.6),
        gather((0, 4), 5, ("ZANKA_GLOW", "FIRE_WHITE"), r=(1.5, 2.5), at=(0.4, 1.2, 0.4), spr="EMBER", fr="age",
               size=(0.08, 0.03), pull=0.12, life=(3, 4)),
        fov(0, -0.05, 5, self=False, r=2),
        # 4: the cut
        near_snd(1, T + "slash", 1.0, 0.5),               # peaks on the cut (tick 4)
        near_snd(5, "block.basalt.break", 1.0, 0.5), near_snd(6, "block.lava.extinguish", 0.8, 0.6),
        shake(4, 1.5, 16, 10), fov(4, 0.08, 9, self=False, r=3), scr(4, "shimmer", "ZANKA_GLOW", 0.9, 24, r=6),
        M("blade", t=4, pivot=True, r=(6.0, 6.2), w=0.5, span=172, sweep=3, roll=(8, 0), life=20, at=(0, 1.0, 0),
          col=("FIRE_WHITE", "WHITE", "ZANKA_CHAR"), alpha=1.0),
        M("blade", t=4, pivot=True, r=(5.6, 5.8), w=1.6, span=172, sweep=3, roll=(8, 0), life=16, at=(0, 1.0, 0),
          blend=True, col=("ZANKA_GLOW", "FIRE_WHITE", "ZANKA_CHAR"), alpha=0.8),
        impact_frame(4, 1.2, "FIRE_WHITE", at=(0, 1.0, 5.8)),
        # heat standing over the path of the cut; ash where it passed
        P(t=(5, 26), n=3, spr="STREAK", fr=1, fc="y", shape=("cone", 2.0, 6.0), cone=80, at=(0, 0.2, 0),
          vu=(0.1, 0.18), life=(9, 13), size=(0.5, 0.25, "LINEAR"), col=("ZANKA_GLOW", "FIRE_WHITE"),
          a=(0.25, 0.3, 0.5), glow=True),
        P(t=(6, 24), n=2, spr="MOTE", fr=1, shape=("cone", 1.0, 6.0), cone=80, at=(0, 1.6, 0), vu=(-0.05, -0.02),
          vj=0.01, life=(24, 34), size=(0.06, 0.05, "LINEAR"), col="DEBRIS", a=(0.9, 0.1, 0.3), sec=True),
        P(t=(5, 12), n=4, spr="EMBER", fr="age", shape=("cone", 1.0, 6.0), cone=80, ground=True, life=(20, 30),
          size=(0.07, 0.03, "LINEAR"), col=("ZANKA_GLOW", "FIRE_RED"), a=(0.9, 0.2, 0.6), glow=True, sec=True),
        decal(5, 2.6, "scorch", col="ZANKA_CHAR", at=(0, 0, 3.5), life=150, alpha=0.95),
        decal(6, 2.6, "scorch", col="ZANKA_CHAR", at=(3.4, 0, 1.8), life=150, alpha=0.95),
        decal(6, 2.6, "scorch", col="ZANKA_CHAR", at=(-3.4, 0, 1.8), life=150, alpha=0.95),
        decal(7, 2.0, "crack", col="ZANKA_GLOW", glow=True, at=(0, 0, 4.5), life=70, alpha=0.7),
      ]),

    # ==================================================================================== shinso
    E("SHINSO_EXTEND", 10, "MEDIUM", "SHINSO_WHITE", doc="Shoot to kill: the blade is at full length in one tick "
                                                        "(direction length = reach). A hair of white, a punched "
                                                        "ring at the muzzle, a star where it stops", layers=[
        near_snd(0, T + "lance_extend", 1.0, 1.3),
        M("beam", t=0, w=0.12, life=5, grow=1, col=("$c", "WHITE", "NONE"), band="SOFT", scroll=0),
        M("beam", t=0, w=0.05, life=7, grow=1, col=("WHITE", "WHITE", "NONE"), band="SOFT", scroll=0),
        M("ring", t=0, r=(0.1, 1.0), w=0.08, life=6, normal=True, at=(0, 0, 0.6), col=("WHITE", "NONE", "NONE"),
          alpha=0.9),
        impact_frame(0, 0.8, "WHITE", end=True),
        P(t=(0, 1), spr="BLADE", fr=5, fc="y", end=True, life=4, size=(0.6, 0.6, "LINEAR"), col="WHITE",
          a=(1, 0, 0.5), glow=True, roll=(False, 90, 0)),
        sparks(0, 6, col=("WHITE", "$c"), end=True, speed=(0.15, 0.35), sec=False),
        P(t=(3, 4), n=8, spr="STREAK", fr=1, shape=("line", 0, 0.04), l=(0, -1), fc="dir", vf=-0.4, drag=0.8,
          life=(3, 5), size=(0.45, 0.2, "LINEAR"), col="WHITE", a=(0.8, 0, 0.6), glow=True),
        shake(0, 0.4, 3, 3),
      ]),
    E("KAMISHINI_EXTEND", 16, "LARGE", "SHINSO_WHITE", doc="Kamishini no Yari: the blade crosses the whole reach in "
                                                          "one tick and the air breaks along it in rings; violet "
                                                          "dust is left on the line", layers=[
        near_snd(0, T + "lance_extend", 1.0, 0.7), near_snd(0, "entity.warden.sonic_boom", 0.6, 1.6),
        shake(0, 1.2, 8, 7), fov(0, 0.1, 7, self=False, r=3), scr(0, "speed", "$c", 1.0, 10, r=3),
        M("beam", t=0, w=0.2, life=8, grow=1, col=("$c", "WHITE", "SHINSO_VIOLET"), band="SOFT", scroll=0),
        M("beam", t=0, w=0.07, life=11, grow=1, col=("WHITE", "WHITE", "NONE"), band="SOFT", scroll=0),
        P(t=(0, 1), n=5, spr="RING", fr=1, shape=("line", 0, 0), l=(0.08, -0.9), even=0, fc="dir", life=(7, 9),
          size=(0.3, 1.5, "OUT_CUBIC"), col=("WHITE", "$c"), a=(0.8, 0, 0.6), glow=True),
        impact_frame(0, 1.4, "WHITE", end=True),
        sparks(0, 10, col=("WHITE", "SHINSO_VIOLET"), end=True, speed=(0.2, 0.5), sec=False),
        P(t=(2, 4), n=10, spr="MOTE", fr=2, shape=("line", 0, 0.12), l=(0, -1), vj=0.008, life=(14, 22),
          size=(0.07, 0.02, "LINEAR"), col=("SHINSO_VIOLET", "WHITE"), a=(0.9, 0.1, 0.5), glow=True),
        P(t=(5, 6), n=10, spr="STREAK", fr=1, shape=("line", 0, 0.04), l=(0, -1), fc="dir", vf=-0.6, drag=0.8,
          life=(3, 5), size=(0.5, 0.2, "LINEAR"), col="WHITE", a=(0.8, 0, 0.6), glow=True, sec=True),
      ]),

    # ==================================================================================== benihime
    E("NAKE_TRAIL", 12, "MEDIUM", "BENI_CRIMSON", moving=True, doc="Nake, Benihime: a crimson crescent, tilted, "
                                                                  "trailing blood-mist and drops", layers=[
        near_snd(0, T + "slash", 1.0, 0.8, once=True), near_snd(0, "entity.vex.charge", 0.7, 0.8, once=True),
        M("blade", t=0, follow=True, r=(1.3, 1.3), w=0.85, span=148, roll=(55, 0), col=("$c", "$cl", "BENI_MIST"),
          alpha=1.0),
        M("ribbon", t=0, w=0.55, points=8, normal=True, band="NOISE", scroll=0.6, col=("BENI_MIST", "$c", "NONE"),
          alpha=0.6),
        P(t=(0, 12), n=1, spr="DUST", fr="age", shape=("sphere", 0, 0.6), vj=0.015, drag=0.93, life=(14, 20),
          size=(0.3, 0.7, "OUT_CUBIC"), col=("$c", "BENI_MIST"), a=(0.45, 0.05, 0.6)),
        P(t=(0, 12), n=1, spr="MOTE", fr=0, shape=("sphere", 0, 0.7), vj=0.03, grav=0.02, life=(8, 12),
          size=(0.08, 0.04, "LINEAR"), col=("$cl", "$c"), a=(1, 0, 0.5), glow=True, sec=True),
      ]),
    E("NAKE_IMPACT", 22, "MEDIUM", "BENI_CRIMSON", doc="Nake landing: the crescent bursts into a crown of red and a "
                                                      "bloom of mist that hangs", layers=[
        near_snd(0, T + "getsuga_impact", 0.8, 1.4), near_snd(1, "entity.vex.charge", 0.7, 1.2),
        shake(0, 1.0, 10, 8), impact_frame(0, 1.5, "$cl"), scr(0, "mist", "BENI_MIST", 0.6, 16, r=5),
        M("blade", t=0, r=(1.3, 2.6), grow=5, ease="OUT_QUART", w=1.0, span=150, roll=(55, 0), life=10,
          col=("$c", "$cl", "BENI_MIST"), alpha=1.0),
        M("dome", t=0, r=(0.4, 3.0), life=12, ease="OUT_CUBIC", col=("BENI_MIST", "NONE", "NONE"), alpha=0.6),
        M("ring", t=0, r=(0.3, 3.0), w=0.45, life=11, normal=True, col=("$cl", "NONE", "$cd"), alpha=0.9),
        P(t=(0, 1), n=10, spr="MOTE", fr=0, shape=("sphere", 0, 0.2), v=(0.25, 0.5), vu=(0.1, 0.3), grav=0.04,
          drag=0.94, life=(14, 22), size=(0.1, 0.05, "LINEAR"), col=("$cl", "$c"), a=(1, 0, 0.4), glow=True,
          fc="vel"),
        P(t=(2, 10), rate=0.8, spr="DUST", fr="age", shape=("sphere", 0.2, 0.8), vu=0.03, drag=0.95, life=(24, 30),
          size=(0.4, 1.0, "OUT_CUBIC"), col="BENI_MIST", a=(0.4, 0.1, 0.6), sec=True),
        decal(1, 1.8, "scorch", life=90), decal(1, 1.3, "scorch", col="$c", glow=True, life=40, alpha=0.5),
      ]),
    E("BLOOD_MIST_SHIELD", 36, "MEDIUM", "BENI_MIST", doc="Chikasumi no Tate: a shell of blood-mist snaps shut round "
                                                         "the wielder, six-sided where it is thickest, and holds",
      layers=[
        near_snd(0, "block.brewing_stand.brew", 1.0, 0.6), near_snd(0, "item.armor.equip_chain", 0.8, 0.6),
        near_snd(2, "block.beacon.activate", 0.4, 1.8),
        M("dome", t=0, r=(2.4, 1.6), life=5, ease="OUT_CUBIC", col=("BENI_CRIMSON", "NONE", "NONE"), alpha=0.7,
          at=(0, 1.0, 0)),
        M("dome", t=4, r=(1.6, 1.6), life=30, ease="LINEAR", col=("$c", "NONE", "BENI_CRIMSON"), alpha=0.6,
          at=(0, 1.0, 0)),
        P(t=(2, 3), n=7, spr="SEGMENT", fr=5, shape=("sphere", 1.55, 1.6), at=(0, 1.0, 0), life=30,
          size=(0.4, 0.4, "LINEAR"), col=("BENI_CRIMSON", "$c"), a=(0.55, 0.1, 0.3), glow=True),
        P(t=(0, 24), rate=1.5, spr="MOTE", fr=0, shape=("sphere", 1.4, 1.6), at=(0, 1.0, 0), orbit=(0.08, 0, 0),
          life=(10, 16), size=(0.08, 0.04, "LINEAR"), col=("BENI_CRIMSON", "$c"), a=(0.85, 0.1, 0.5), glow=True),
        M("ring", t=0, r=(2.4, 1.6), w=0.2, life=6, col=("BENI_CRIMSON", "NONE", "BENI_MIST"), alpha=0.8,
          ground=True),
        impact_frame(2, 0.6, "BENI_CRIMSON", at=(0, 1.0, 1.6)),
      ]),

    # ==================================================================================== suzumebachi
    E("FLASH_STING", 14, "MEDIUM", "SUZU_GOLD", doc="Flash Sting: a gold needle of a dash (direction length = the "
                                                   "dash), and the sting itself: a point of white, a ring, the crest",
      layers=[
        near_snd(0, T + "shunpo", 1.0, 1.2), near_snd(1, T + "sting_hit", 1.0, 1.1),
        P(t=(0, 1), spr="SILHOUETTE", fc="y", at=(0, 0, 0), life=10, size=(1.0, 0.92, "LINEAR"), col=("$c", "SUZU_DARK"),
          a=(0.5, 0, 0.85), glow=True),
        M("beam", t=0, w=0.1, life=6, grow=1, col=("$c", "WHITE", "NONE"), band="SOFT", scroll=0),
        M("lash", t=0, r=(0, 0), w=0.3, life=5, reveal=1, col=("$c", "WHITE", "NONE"), band="SOFT", alpha=0.5),
        impact_frame(1, 0.7, "WHITE", end=True),
        P(t=(1, 2), spr="BLADE", fr=2, fc="y", end=True, life=6, size=(0.5, 0.35, "LINEAR"), col=("WHITE", "$c"),
          a=(1, 0, 0.5), glow=True, roll=(False, 90, 0)),
        M("ring", t=1, r=(0.1, 1.3), w=0.08, life=7, normal=True, col=("$c", "NONE", "NONE"), alpha=0.9),
        P(t=(2, 3), spr="CREST", end=True, life=10, size=(0.2, 0.6, "OUT_BACK"), col="$c", a=(0.9, 0.05, 0.5),
          glow=True),
        sparks(1, 7, col=("WHITE", "$c"), end=True, speed=(0.15, 0.35), size=0.09, sec=False),
        scr(0, "rays", "$c", 0.5, 7, r=2), shake(1, 0.5, 3, 3),
      ]),
    E("RAIKOBEN_LAUNCH", 20, "LARGE", "SUZU_GOLD", doc="Jakuho Raikoben firing: the back-blast throws the wielder's "
                                                      "dust behind, a gold ring stands at the muzzle", layers=[
        near_snd(0, T + "missile_launch", 1.0, 1.0),
        shake(0, 2.0, 12, 12), fov(0, 0.12, 9, self=False, r=3), scr(0, "rays", "$c", 1.0, 16, r=4),
        scr(0, "pulse", "FIRE_WHITE", 0.9, 5, r=4),
        impact_frame(0, 1.6, "FIRE_WHITE", at=(0, 0, 1.0)),
        M("ring", t=0, r=(0.3, 3.0), w=0.3, life=9, normal=True, at=(0, 0, 1.2), col=("$c", "NONE", "SUZU_DARK"),
          alpha=1.0),
        M("ring", t=2, r=(0.3, 2.0), w=0.16, life=9, normal=True, at=(0, 0, 2.6), col=("WHITE", "NONE", "NONE"),
          alpha=0.7),
        P(t=(0, 4), n=9, spr="FLAME", fr="age", shape=("cone", 0, 0.4), cone=24, at=(0, 0, -0.6), vf=(-1.1, -0.6),
          drag=0.88, life=(8, 12), size=(0.45, 0.14, "LINEAR"), col=("FIRE_WHITE", "$c"), a=(1, 0, 0.4), glow=True),
        P(t=(1, 12), n=3, spr="DUST", fr="age", shape=("cone", 0.5, 3.0), cone=30, at=(0, -0.3, -1.0),
          vf=(-0.4, -0.15), vu=0.03, drag=0.93, life=(24, 34), size=(0.6, 1.6, "OUT_CUBIC"), col="SMOKE",
          a=(0.55, 0.1, 0.6)),
        P(t=(0, 6), every=2, n=2, spr="BOLT", fr="rand", shape=("sphere", 0.4, 1.4), life=(3, 4),
          size=(0.5, 0.4, "LINEAR"), col=("WHITE", "$c"), a=(1, 0, 0.5), glow=True, roll=(True, 0, 0)),
        dust_ring(0, 12, r=0.6, speed=(0.3, 0.5)),
        decal(1, 2.0, "scorch", at=(0, 0, -1.5), life=110),
      ]),
    E("RAIKOBEN_EXPLOSION", 50, "HUGE", "SUZU_GOLD", doc="Jakuho Raikoben landing: a white point, a beat of two "
                                                        "ticks, then a fireball that climbs into a column, a "
                                                        "ground wave, and lightning in the smoke", layers=[
        # 0-2: a point of white and silence (the impact frame)
        near_snd(0, T + "sting_hit", 0.9, 0.6),           # the white point: one needle of sound before the blast
        impact_frame(0, 3.5, "FIRE_WHITE"),
        scr(0, "pulse", "FIRE_WHITE", 1.0, 6, r=26), fov(0, -0.06, 3, self=False, r=20),
        # 2: the blast
        near_snd(2, T + "missile_blast", 1.0, 0.9), near_snd(2, T + "getsuga_impact", 0.7, 0.6),
        scr(2, "rays", "$c", 1.0, 30, r=26), scr(2, "heat", "FIRE_ORANGE", 0.7, 36, r=18),
        shake(2, 3.0, 34, 30), fov(2, 0.12, 12, self=False, r=20),
        big(2, "sphere", 6.5, 6.5, 30, "FIRE_ORANGE", "FIRE_WHITE", ("rings",)),
        M("dome", t=2, r=(0.8, 8.5), life=14, ease="OUT_QUART", col=("$c", "NONE", "SMOKE"), alpha=0.85),
        M("dome", t=3, r=(0.5, 5.5), life=11, ease="OUT_CUBIC", col=("FIRE_WHITE", "NONE", "NONE"), alpha=0.6),
        M("dome", t=4, r=(1.0, 13.0), life=14, ease="OUT_QUART", col=("FIRE_WHITE", "NONE", "NONE"), alpha=0.3,
          ground=True, sec=True),
        M("beam", t=5, len=11, w=2.4, life=30, grow=6, vertical=True, col=("$c", "FIRE_WHITE", "SMOKE"),
          band="FLAME", scroll=-1.2, alpha=0.8),
        ground_ring(2, (1.0, 11.0), w=1.4, life=20, lead="$c", trail="SMOKE"),
        ground_ring(6, (1.5, 14.0), w=0.6, life=22, lead="FIRE_WHITE", trail="NONE", alpha=0.6, sec=True),
        P(t=(2, 14), every=2, n=2, spr="BOLT", fr="rand", shape=("sphere", 1.0, 5.0), life=(3, 5),
          size=(0.9, 0.7, "LINEAR"), col=("WHITE", "$c"), a=(1, 0, 0.5), glow=True, roll=(True, 0, 0)),
        P(t=(2, 4), n=14, spr="EMBER", fr="age", shape=("sphere", 0, 0.5), v=(0.35, 0.8), vu=0.1, grav=0.012,
          drag=0.9, life=(26, 40), size=(0.1, 0.04, "LINEAR"), col=("FIRE_WHITE", "FIRE_RED"), a=(1, 0, 0.5),
          glow=True),
        debris(3, 14, col="SCORCH", speed=(0.3, 0.7), size=0.16, sec=False),
        P(t=(4, 30), rate=2, spr="DUST", fr="age", shape=("sphere", 0.5, 3.5), vu=(0.05, 0.12), drag=0.95,
          life=(34, 50), size=(0.8, 2.0, "OUT_CUBIC"), col="SMOKE", a=(0.55, 0.1, 0.6), roll=(True, 0, 0.02),
          sec=True),
        decal(3, 4.5, "scorch", life=180), decal(4, 3.4, "crack", col="BANKAI_BLACK", life=180),
        decal(3, 3.0, "scorch", col="$c", glow=True, life=70, alpha=0.55),
      ]),
    E("HOMONKA_MARK", 26, "SMALL", "SUZU_GOLD", doc="the hornet crest stamps onto the target", layers=[
        near_snd(0, T + "sting_hit", 0.9, 1.3),
        P(t=(0, 1), spr="CREST", life=26, size=(0.9, 0.32, "OUT_BACK"), col="SUZU_DARK", a=(0.85, 0.05, 0.35)),
        P(t=(0, 1), spr="CREST", life=26, size=(0.85, 0.3, "OUT_BACK"), col="$c", a=(0.95, 0.05, 0.35), glow=True),
        impact_frame(2, 0.4, "WHITE"),
        M("ring", t=2, r=(0.2, 0.9), w=0.08, life=8, col=("$c", "NONE", "NONE"), alpha=0.8, normal=True),
      ]),
    E("HOMONKA_TRIGGER", 18, "MEDIUM", "SUZU_GOLD", doc="the second sting: the crest flares, goes black, and bursts",
      layers=[
        near_snd(0, T + "sting_hit", 1.0, 0.8), near_snd(2, T + "homonka_toll", 1.0, 1.0),
        P(t=(0, 1), spr="CREST", life=4, size=(0.35, 1.0, "OUT_CUBIC"), col="$c", a=(1, 0, 0.3), glow=True),
        P(t=(2, 3), spr="CREST", life=10, size=(1.0, 1.5, "OUT_CUBIC"), col="SUZU_DARK", a=(0.95, 0, 0.6)),
        impact_frame(2, 1.3, "WHITE"),
        P(t=(2, 4), n=4, spr="BOLT", fr="rand", shape=("sphere", 0.2, 0.6), life=(3, 5), size=(0.35, 0.3, "LINEAR"),
          col=("WHITE", "$c"), a=(1, 0, 0.5), glow=True, roll=(True, 0, 0)),
        sparks(2, 10, col=("WHITE", "$c"), speed=(0.25, 0.5), sec=False),
        M("ring", t=2, r=(0.3, 2.4), w=0.25, life=9, normal=True, col=("$cl", "NONE", "SUZU_DARK"), alpha=0.9),
        M("dome", t=2, r=(0.3, 1.8), life=8, ease="OUT_QUART", col=("$c", "NONE", "NONE"), alpha=0.5, sec=True),
        shake(2, 0.9, 7, 6),
      ]),

    # ==================================================================================== terrain
    E("TERRAIN_DEBRIS", 20, "MEDIUM", "DEBRIS", doc="terrain broken: chunks and grit of the given colour thrown up, "
                                                   "a puff where they came from", layers=[
        near_snd(0, "block.stone.break", 0.9, 0.7), near_snd(0, "block.gravel.break", 0.8, 0.8),
        # the big ones (a crater, a bore: played at scale 2 or more) also get the mod's own boom
        near_snd(0, T + "getsuga_impact", 0.8, 0.9, min_scale=2.0),
        # the hit itself: one white frame at the ground, so the chunks have something to come out of
        P(t=(0, 1), spr="BURST", fr="age", at=(0, 0.2, 0), life=4, size=(0.3, 1.1, "OUT_CUBIC"), col="WHITE",
          a=(0.9, 0, 0.5), glow=True, roll=(True, 0, 0), reduced=True),
        # big chunks thrown high, lit from the side so they read against dark stone
        P(t=(0, 1), n=12, spr="SHARD", fr="rand", shape=("sphere", 0, 0.35), v=(0.14, 0.42), vu=(0.28, 0.62),
          grav=0.05, drag=0.97, life=(18, 28), size=(0.24, 0.15, "LINEAR"), col=("$cl", "$c"), a=(1, 0, 0.25),
          bright=True, roll=(True, 0, 0.4)),
        P(t=(0, 1), n=10, spr="MOTE", fr=1, shape=("sphere", 0, 0.3), v=(0.1, 0.34), vu=(0.1, 0.4), grav=0.04,
          drag=0.96, life=(12, 20), size=(0.09, 0.05, "LINEAR"), col=("$c", "$cd"), a=(1, 0, 0.3), sec=True),
        # the kick of dust running out along the ground, and the puff over the hole
        P(t=(0, 1), n=7, spr="DUST", fr="age", shape=("ring", 0.2, 0.4), even=0, ground=True, at=(0, 0.12, 0),
          v=(0.16, 0.24), vu=0.02, drag=0.86, life=(14, 20), size=(0.35, 0.9, "OUT_CUBIC"), col=("$cl", "$c"),
          a=(0.55, 0.05, 0.6), roll=(True, 0, 0.02)),
        P(t=(0, 2), n=2, spr="DUST", fr="age", shape=("sphere", 0, 0.3), vj=0.03, vu=0.05, drag=0.9, life=(16, 22),
          size=(0.4, 1.1, "OUT_CUBIC"), col="$c", a=(0.5, 0.05, 0.6), roll=(True, 0, 0.02)),
        shake(0, 0.4, 5, 4),
      ]),
    E("TERRAIN_SCORCH", 60, "MEDIUM", "FIRE_ORANGE", doc="terrain burnt: a black patch with a glowing heart that "
                                                        "fades over three seconds, embers and a thread of smoke",
      layers=[
        near_snd(0, "block.fire.extinguish", 0.6, 0.8),
        decal(0, 2.0, "scorch", col="SCORCH", life=160, alpha=0.95, sec=False),
        decal(0, 1.3, "scorch", col="$c", glow=True, life=60, alpha=0.6, sec=False),
        P(t=(0, 40), every=4, n=1, spr="EMBER", fr="age", shape=("disc", 0, 1.6), ground=True, vu=(0.03, 0.07),
          curl=0.5, life=(16, 24), size=(0.07, 0.03, "LINEAR"), col=("FIRE_WHITE", "$c"), a=(0.95, 0.1, 0.5),
          glow=True),
        P(t=(2, 50), every=5, n=1, spr="DUST", fr="age", shape=("disc", 0, 1.0), ground=True, vu=(0.04, 0.07),
          drag=0.97, life=(26, 36), size=(0.25, 0.8, "OUT_CUBIC"), col="SMOKE", a=(0.4, 0.1, 0.6), sec=True),
      ]),
    E("TERRAIN_FROST", 50, "MEDIUM", "ICE_CYAN", doc="terrain frozen: frost runs out over the ground, a few spires "
                                                    "of rime stand up, a breath of cold mist", layers=[
        near_snd(0, T + "ice_crack", 0.6, 1.3), near_snd(0, "block.powder_snow.break", 0.7, 1.0),
        decal(0, 2.0, "frost", col="$c", glow=True, life=140, alpha=0.85, sec=False),
        M("ring", t=0, r=(0.3, 2.0), w=0.2, life=10, col=("ICE_WHITE", "NONE", "ICE_DEEP"), alpha=0.7, ground=True),
        P(t=(1, 2), n=4, spr="BLADE", fr=1, fc="y", shape=("disc", 0.3, 1.5), ground=True, at=(0, -0.5, 0), vu=0.16,
          drag=0.75, life=(34, 44), size=(0.4, 0.4, "LINEAR"), col=("ICE_WHITE", "$c"), a=(0.9, 0, 0.3), bright=True),
        P(t=(0, 6), n=2, spr="DUST", fr="age", shape=("disc", 0, 1.6), ground=True, vj=0.01, vu=0.015, life=(18, 26),
          size=(0.3, 0.8, "OUT_CUBIC"), col="ICE_WHITE", a=(0.4, 0.15, 0.6)),
        P(t=(0, 30), every=4, n=1, spr="FLAKE", fr="rand", shape=("disc", 0, 1.6), ground=True, vu=(0.02, 0.05),
          life=(12, 18), size=(0.08, 0.04, "LINEAR"), col=("WHITE", "$c"), a=(0.9, 0.1, 0.5), glow=True, sec=True),
      ]),
    E("TERRAIN_CUT", 30, "MEDIUM", "SHIKAI_BLUE", doc="terrain cut: a gouge along the direction with a hot edge "
                                                     "(the attack's colour), sparks and grit off both lips", layers=[
        near_snd(0, "block.stone.break", 0.9, 0.5), near_snd(0, T + "slash", 0.6, 0.7),
        M("beam", t=0, len=2.0, w=0.14, life=26, grow=1, col=("$c", "WHITE", "SCORCH"), band="SOFT", scroll=0,
          at=(0, 0.06, -1.0), alpha=0.9),
        M("beam", t=0, len=2.0, w=0.3, life=30, grow=1, col=("SCORCH", "SCORCH", "NONE"), band="SOFT", scroll=0,
          at=(0, 0.04, -1.0), alpha=0.9, blend=True),
        P(t=(0, 1), n=8, spr="SPARK", fr="rand", shape=("line", 0, 0.05), l=(-1, 1), v=(0.1, 0.25), vu=(0.1, 0.3),
          grav=0.035, drag=0.9, life=(8, 14), size=(0.11, 0.04, "LINEAR"), col=("WHITE", "$c"), a=(1, 0, 0.5),
          glow=True, fc="vel"),
        P(t=(0, 1), n=5, spr="SHARD", fr="rand", shape=("line", 0, 0.1), l=(-1, 1), v=(0.08, 0.2), vu=(0.15, 0.35),
          grav=0.05, drag=0.97, life=(14, 22), size=(0.1, 0.07, "LINEAR"), col="DEBRIS", a=(1, 0, 0.3),
          roll=(True, 0, 0.4), sec=True),
        P(t=(0, 2), n=3, spr="DUST", fr="age", shape=("line", 0, 0.2), l=(-1, 1), vj=0.02, vu=0.03, life=(14, 20),
          size=(0.25, 0.6, "OUT_CUBIC"), col="DUST", a=(0.4, 0.05, 0.6), sec=True),
      ]),
    E("TERRAIN_DUST", 30, "MEDIUM", "DUST", doc="terrain shaken: a low rolling cloud of dust in the given colour",
      layers=[
        near_snd(0, "block.gravel.break", 0.7, 0.6),
        P(t=(0, 2), n=7, spr="DUST", fr="age", shape=("ring", 0.3, 0.8), ground=True, at=(0, 0.15, 0), v=(0.12, 0.26),
          vu=(0.01, 0.04), drag=0.88, life=(22, 32), size=(0.4, 1.1, "OUT_CUBIC"), col=("$c", "$cd"),
          a=(0.55, 0.05, 0.6), roll=(True, 0, 0.02)),
        P(t=(0, 6), n=1, spr="DUST", fr="age", shape=("disc", 0, 1.0), ground=True, vu=(0.03, 0.07), drag=0.95,
          life=(24, 34), size=(0.4, 1.0, "OUT_CUBIC"), col="$c", a=(0.4, 0.1, 0.6), sec=True),
        P(t=(0, 1), n=6, spr="MOTE", fr=1, shape=("disc", 0, 1.0), ground=True, vu=(0.1, 0.3), grav=0.04, drag=0.97,
          life=(12, 20), size=(0.05, 0.04, "LINEAR"), col="$cd", a=(1, 0, 0.3), sec=True),
      ]),
    E("ICE_ERUPTION", 30, "MEDIUM", "ICE_CYAN", doc="ice standing up out of the ground: a crack of white, a spire "
                                                   "thrown up with smaller ones round it, rime and cold falling "
                                                   "back (scale 1 = three blocks tall)", layers=[
        near_snd(0, T + "ice_crack", 0.9, 0.9), near_snd(1, T + "ice_freeze", 0.7, 1.6),
        impact_frame(0, 0.9, "ICE_WHITE", at=(0, 0.3, 0)),
        P(t=(0, 1), n=1, spr="BLADE", fr=1, fc="y", at=(0, -1.6, 0), vu=0.66, drag=0.78, life=28,
          size=(1.5, 1.5, "LINEAR"), col=("WHITE", "$c"), a=(0.95, 0, 0.3), bright=True),
        P(t=(1, 2), n=4, spr="BLADE", fr=1, fc="y", shape=("ring", 0.7, 1.1), even=0, at=(0, -0.8, 0), vu=0.26,
          drag=0.75, life=(22, 28), size=(0.6, 0.6, "LINEAR"), col=("ICE_WHITE", "$c"), a=(0.95, 0, 0.3),
          bright=True, sec=True),
        P(t=(0, 2), n=7, spr="FLAKE", fr=2, shape=("disc", 0, 0.6), ground=True, v=(0.05, 0.2), vu=(0.3, 0.55),
          grav=0.04, drag=0.94, life=(14, 20), size=(0.16, 0.09, "LINEAR"), col=("WHITE", "$c"), a=(1, 0, 0.4),
          glow=True, fc="vel"),
        ground_ring(0, (0.3, 2.2), w=0.3, life=10, lead="ICE_WHITE", trail="ICE_DEEP"),
        P(t=(1, 6), n=1, spr="DUST", fr="age", shape=("ring", 0.4, 1.2), ground=True, v=(0.03, 0.08), vu=0.03,
          life=(18, 26), size=(0.4, 0.9, "OUT_CUBIC"), col="ICE_WHITE", a=(0.4, 0.1, 0.6), sec=True),
        shake(0, 0.5, 6, 5),
      ]),
    E("ICE_SHATTER", 16, "SMALL", "ICE_CYAN", doc="a block of spirit ice breaking: one glint, shards thrown out and "
                                                 "falling, a breath of cold where it stood", layers=[
        near_snd(0, T + "ice_shatter", 0.8, 1.2),
        P(t=(0, 1), spr="BURST", fr="age", life=5, size=(0.25, 0.7, "OUT_CUBIC"), col="WHITE", a=(1, 0, 0.5),
          glow=True, roll=(True, 0, 0)),
        P(t=(0, 1), n=9, spr="SHARD", fr="rand", shape=("sphere", 0.1, 0.45), v=(0.08, 0.22), vu=(0.02, 0.16),
          grav=0.04, drag=0.96, life=(12, 20), size=(0.13, 0.07, "LINEAR"), col=("WHITE", "$c"), a=(1, 0, 0.35),
          glow=True, roll=(True, 0, 0.35)),
        P(t=(0, 2), n=2, spr="DUST", fr="age", shape=("sphere", 0, 0.3), vj=0.015, life=(12, 18),
          size=(0.3, 0.7, "OUT_CUBIC"), col="ICE_WHITE", a=(0.35, 0.1, 0.6)),
        P(t=(0, 1), n=4, spr="FLAKE", fr="rand", shape=("sphere", 0, 0.4), vj=0.03, grav=0.01, life=(12, 18),
          size=(0.09, 0.05, "LINEAR"), col=("WHITE", "$c"), a=(0.9, 0, 0.5), glow=True, sec=True),
      ]),
    E("FROST_SPREAD", 34, "MEDIUM", "ICE_CYAN", doc="frost racing outward along the ground: a white front, the "
                                                   "crystals it leaves behind it, mist lifting off them (scale 1 = "
                                                   "four blocks radius)", layers=[
        near_snd(0, T + "ice_freeze", 0.8, 1.5), near_snd(2, T + "ice_crack", 0.6, 1.2),
        M("ring", t=0, r=(0.3, 4.0), w=0.45, life=12, ease="OUT_CUBIC", col=("WHITE", "NONE", "ICE_DEEP"), alpha=0.95,
          ground=True),
        M("ring", t=3, r=(0.3, 3.6), w=0.18, life=13, ease="OUT_CUBIC", col=("$c", "NONE", "NONE"), alpha=0.6,
          ground=True, sec=True),
        decal(1, 1.6, "frost", col="$c", glow=True, life=120, alpha=0.85, sec=False),
        decal(4, 2.8, "frost", col="$c", glow=True, life=116, alpha=0.8, sec=False),
        decal(8, 4.0, "frost", col="$c", glow=True, life=110, alpha=0.75, sec=False),
        P(t=(0, 10), n=4, spr="FLAKE", fr=2, shape=("ring", 0.3, 0.4), even=23, ground=True, at=(0, 0.1, 0),
          v=(0.36, 0.4), drag=0.93, life=(8, 11), size=(0.14, 0.06, "LINEAR"), col=("WHITE", "$c"), a=(1, 0, 0.5),
          glow=True, fc="vel"),
        P(t=(4, 24), n=1, spr="DUST", fr="age", shape=("disc", 0.5, 4.0), ground=True, vu=(0.015, 0.035),
          life=(18, 26), size=(0.4, 0.9, "OUT_CUBIC"), col="ICE_WHITE", a=(0.35, 0.15, 0.6), sec=True),
      ]),
    E("SCORCH_EMBERS", 60, "MEDIUM", "FIRE_ORANGE", doc="scorched ground still hot: embers lifting, heat standing "
                                                       "in pale streaks, one thread of smoke. No flame. (scale 1 = "
                                                       "two blocks radius)", layers=[
        near_snd(0, T + "flame_whoosh", 0.4, 0.7),
        decal(0, 1.4, "scorch", col="$c", glow=True, life=60, alpha=0.5, sec=False),
        P(t=(0, 50), every=3, n=1, spr="EMBER", fr="age", shape=("disc", 0, 2.0), ground=True, vu=(0.03, 0.08),
          vj=0.01, curl=0.5, life=(18, 28), size=(0.07, 0.03, "LINEAR"), col=("FIRE_WHITE", "$c"),
          a=(0.95, 0.1, 0.5), glow=True),
        P(t=(0, 50), every=4, n=1, spr="STREAK", fr=1, fc="y", shape=("disc", 0, 2.0), ground=True, vu=(0.08, 0.14),
          life=(10, 14), size=(0.5, 0.25, "LINEAR"), col=("ZANKA_GLOW", "FIRE_WHITE"), a=(0.2, 0.3, 0.5), glow=True),
        P(t=(4, 50), every=6, n=1, spr="DUST", fr="age", shape=("disc", 0, 1.2), ground=True, vu=(0.04, 0.07),
          drag=0.97, life=(26, 36), size=(0.25, 0.8, "OUT_CUBIC"), col="SMOKE", a=(0.35, 0.1, 0.6), sec=True),
      ]),
    E("PETAL_SETTLE", 60, "MEDIUM", "SAKURA_PINK", doc="after Senbonzakura: petals come down in a slow turning drift "
                                                      "and lie on the ground a moment (scale 1 = three blocks "
                                                      "radius)", layers=[
        near_snd(0, "block.cherry_leaves.break", 0.5, 1.3),
        petals((0, 30), 1, ("ring", 0.6, 3.0), at=(0, 2.6, 0), orbit=(0.04, 0, -0.06), curl=0.4, life=(38, 44),
               size=(0.15, 0.12), roll=(True, 0, 0.1), loop=4),
        petals((0, 30), 1, ("ring", 0.4, 2.6), at=(0, 2.0, 0), orbit=(-0.03, 0, -0.05), curl=0.4, life=(36, 42),
               size=(0.11, 0.09), roll=(True, 0, 0.1), loop=4, spr="PETAL2", every=2, sec=True),
        # the ones already down: lying flat, not turning
        P(t=(14, 46), every=2, n=1, spr="PETAL", fr="rand", shape=("disc", 0, 3.0), ground=True, at=(0, 0.04, 0),
          life=(26, 34), size=(0.13, 0.13, "LINEAR"), col="WHITE", a=(0.95, 0.1, 0.4), bright=True, fc="flat",
          roll=(True, 0, 0)),
      ]),
]
