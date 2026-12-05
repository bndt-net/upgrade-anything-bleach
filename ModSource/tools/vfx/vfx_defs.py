"""Every Bleach VFX effect as data: the one source for the game (generated into VfxGraphData.java by gen_vfx.py) and
for the offline previewer (preview_vfx.py). Semantics are documented on com.bleachmod.client.vfx.VfxGraph.

Units: blocks and client ticks (20 a second). Sizes are particle half-widths. Positions, radii, sizes and speeds are
multiplied by the instance scale (except layers marked ns=True). Local frame: x = side, y = up, z = forward (the
direction passed to Vfx.play). Colours: names from VfxTune (the palette lives there and is parsed from the Java), or
'$c' (the caller's colour, else the effect's), '$cd' darkened, '$cl' lightened, '$cdeep' slightly darker, '$core'
(white, or black for black energy), 'NONE'.
"""

# ------------------------------------------------------------------------------------------------ constructors


def P(**kw):
    return ("P", kw)


def M(kind, **kw):
    return ("M", kind, kw)


def E(kind, length, budget="MEDIUM", color="WHITE", layers=(), shake=None, fov=None, loop=False, moving=False, doc="",
      charge=0, travel=None, flat=False):
    """charge: the release tick of a wind-up. Played through Vfx.charge, ticks 0 to it are stretched over the caller's
    wind-up and the layers emitted before it are carried with the caster's hand.
    travel: (from, out, back) ticks (pass 8): the origin runs the whole direction (length = reach) from tick `from`
    over `out` ticks, then back to the start over `back` ticks (0 = it stays at the end).
    flat: the direction is laid flat, its length kept (pass 8: moves that run along the ground)."""
    flat_layers = []
    for layer in layers:
        if isinstance(layer, list):
            flat_layers.extend(layer)
        else:
            flat_layers.append(layer)
    return dict(kind=kind, length=length, budget=budget, color=color, layers=flat_layers, shake=shake, fov=fov, loop=loop,
                moving=moving, doc=doc, charge=charge, travel=travel, flat=flat)


# ------------------------------------------------------------------------------------------------ building blocks


def hot(t, size, life, at=(0, 0, 0), col="$c", face=False, follow=False, ease="OUT_CUBIC", grow=True, sec=False,
        alpha=1.0, end=False, nofirst=False, shrink=False):
    """Hot-core colour ramp for an orb or flash: dark rim (alpha-blended), saturated mid (additive), white core."""
    s0 = 0.1 * size if grow else size
    s1 = size * 0.15 if shrink else size
    common = dict(t=(t, t + 1), at=at, face=face, follow=follow, end=end, nofirst=nofirst, sec=sec, life=life)
    return [
        P(spr="GLOW", fr=0, size=(s0 * 1.7, s1 * 1.7, ease), col="$cd", a=(0.5 * alpha, 0.1, 0.5), **common),
        P(spr="GLOW", fr=0, size=(s0, s1, ease), col=col, a=(0.95 * alpha, 0.1, 0.4), glow=True, **common),
        P(spr="GLOW", fr=1, size=(s0 * 0.5, s1 * 0.55, ease), col="$core", a=(alpha, 0.05, 0.4), glow=True, **common),
    ]


def flash(t, size, col="WHITE", at=(0, 0, 0), end=False, face=False, star=True, sec=False):
    """The one-frame impact flash (off under reducedMotion) and the impact star flipbook."""
    out = [P(t=(t, t + 1), spr="GLOW", fr=1, size=(size, size * 1.25, "OUT_CUBIC"), col=col, a=(1, 0, 0.7), glow=True,
             life=2, reduced=True, at=at, end=end, face=face)]
    if star:
        out.append(P(t=(t, t + 1), spr="BURST", fr="age", size=(size * 0.6, size * 1.05, "OUT_CUBIC"), col=col,
                     a=(1, 0, 0.45), glow=True, life=7, at=at, end=end, face=face, roll=(True, 0, 0), sec=sec))
    return out


def sparks(t, n, col=("WHITE", "$c"), speed=(0.25, 0.5), at=(0, 0, 0), end=False, sec=True, life=(6, 10), size=0.12,
           grav=0.025, shape=("sphere", 0, 0.1), vu=(0.05, 0.15), cone=None, face=False):
    kw = dict(t=(t, t + 1), n=n, spr="SPARK", fr="rand", shape=shape, v=speed, vu=vu, grav=grav, drag=0.86, life=life,
              size=(size, 0.04, "LINEAR"), col=col, a=(1, 0, 0.5), glow=True, fc="vel", at=at, end=end, sec=sec,
              face=face)
    if cone:
        kw["cone"] = cone
        kw["shape"] = ("cone", 0, 0.1)
        kw["v"] = (0, 0)
        kw["vf"] = speed
    return P(**kw)


def dust_ring(t, n, r=0.6, speed=(0.3, 0.45), col="DUST", size=(0.35, 0.9), life=(24, 32), sec=True, alpha=0.55):
    return P(t=(t, t + 1), n=n, spr="DUST", fr="age", shape=("ring", r, r), even=0, ground=True, at=(0, 0.1, 0),
             v=speed, vu=0.02, drag=0.86, life=life, size=(size[0], size[1], "OUT_CUBIC"), col=col,
             a=(alpha, 0.05, 0.6), roll=(True, 0, 0.02), sec=sec)


def ground_ring(t, r, w=0.5, life=14, lead="$cl", trail="$cdeep", alpha=0.9, ease="OUT_CUBIC", sec=False):
    return M("ring", t=t, r=r, w=w, life=life, col=(lead, "NONE", trail), alpha=alpha, ground=True, ease=ease, sec=sec)


def decal(t, size, kind="scorch", col="SCORCH", life=80, glow=False, alpha=0.75, at=(0, 0, 0), sec=True):
    return M("decal", t=t, r=(size, size), decal=kind, col=(col, "NONE", "NONE"), life=life, blend=not glow,
             alpha=alpha, at=at, sec=sec)


def wisps(t, rate, r=0.45, h=(0, 1.9), size=0.22, life=(20, 28), col=("$c", "$cl"), alpha=0.7, glow=True, follow=False,
          sec=False, vu=(0.03, 0.05), nofirst=False, onlyfirst=False):
    return P(t=t, rate=rate, spr="WISP", fr="age", shape=("ring", r * 0.6, r), h=h, v=(0.005, 0.012), vu=vu,
             drag=0.92, curl=1.0, life=life, size=(size, size * 0.25, "IN_CUBIC"), col=col, a=(alpha, 0.15, 0.45),
             glow=glow, bright=not glow, follow=follow, sec=sec, nofirst=nofirst, onlyFirst=onlyfirst)


# ------------------------------------------------------------------------------------------------ the effects

EFFECTS = [
    # ==================================================================================== releases and auras
    E("RELEASE_SHIKAI", 44, "LARGE", "SHIKAI_BLUE", doc="pillar of the sword's colour", fov=(0.07, 14, True), layers=[
        # anticipation: Reiatsu gathers inward and the ground ring squeezes in
        P(t=(0, 3), n=6, spr="MOTE", fr="rand", shape=("sphere", 1.8, 2.4), at=(0, 1, 0), attract=0.09, drag=0.78,
          life=(4, 5), size=(0.09, 0.04, "LINEAR"), col=("$cl", "WHITE"), a=(0.9, 0.2, 0.1), glow=True),
        M("ring", t=0, r=(2.6, 0.5), w=0.35, life=4, ease="IN_CUBIC", col=("$cl", "NONE", "NONE"), alpha=0.7,
          ground=True),
        # release: flash, pillar (primary), shockwave
        flash(3, 1.5, col="$cl", at=(0, 1, 0)),
        M("beam", t=3, len=7, w=0.75, life=22, grow=3, vertical=True, col=("$c", "WHITE", "NONE"), band="NOISE",
          scroll=-1.4, alpha=0.95),
        P(t=(3, 17), every=2, n=8, spr="STREAK", fr=0, shape=("ring", 0.7, 0.7), even=12.6, at=(0, 0.1, 0),
          vu=(0.27, 0.37), drag=0.9, life=18, size=(0.32, 0.16, "OUT_CUBIC"), col=("WHITE", "$c"), a=(0.8, 0.1, 0.5),
          glow=True, fc="y", follow=True),
        ground_ring(3, (0.5, 4.5), w=0.6, life=14),
        ground_ring(6, (0.8, 6.2), w=0.3, life=16, alpha=0.55, sec=True),
        wisps((5, 40), 1.5, r=0.45, h=(0, 1.9), size=0.22, life=(20, 28), sec=True),
        P(t=(5, 24), every=3, n=2, spr="STREAK", fr=1, shape=("ring", 0.8, 0.8), at=(0, 0.3, 0),
          orbit=(0.32, 0.02, 0.11), life=18, size=(0.3, 0.12, "LINEAR"), col=("$cl", "WHITE"), a=(0.65, 0.15, 0.5),
          glow=True, fc="vel", sec=True),
    ]),
    E("RELEASE_BANKAI", 62, "LARGE", "BANKAI_CRIMSON", doc="black pillar with a crimson edge",
      shake=(1.3, 16, 20, False), layers=[
        # anticipation: darkness pulled in, the ground cracks
        P(t=(0, 6), n=5, spr="WISP", fr="age", shape=("sphere", 2.4, 3.2), at=(0, 1, 0), attract=0.07, drag=0.78,
          life=(5, 7), size=(0.35, 0.08, "IN_CUBIC"), col=("BANKAI_BLACK", "BANKAI_BLACK"), a=(0.85, 0.1, 0.2)),
        decal(0, 2.6, "crack", col="BANKAI_BLACK", life=90, alpha=0.85),
        M("ring", t=0, r=(3.6, 0.6), w=0.4, life=6, ease="IN_CUBIC", col=("BANKAI_CRIMSON", "NONE", "BANKAI_BLACK"),
          alpha=0.8, ground=True),
        # release
        M("flash", t=6, r=(16, 16), col=("BANKAI_CRIMSON", "NONE", "NONE"), alpha=0.35, life=6, reduced=True),
        flash(6, 2.2, col="BANKAI_CRIMSON", at=(0, 1, 0)),
        M("beam", t=6, len=11, w=1.3, life=28, grow=3, vertical=True, col=("$c", "BANKAI_BLACK", "BANKAI_BLACK"),
          band="NOISE", scroll=-1.8, alpha=0.55),
        P(t=(6, 22), every=2, n=12, spr="STREAK", fr=0, shape=("ring", 1.0, 1.25), even=-10.3, at=(0, 0.1, 0),
          vu=(0.4, 0.55), drag=0.9, life=22, size=(0.42, 0.25, "OUT_CUBIC"), col=("BANKAI_CRIMSON", "BANKAI_BLACK"),
          a=(0.9, 0.05, 0.5), fc="y", follow=True),
        ground_ring(6, (1.0, 7.5), w=0.9, life=18, lead="BANKAI_CRIMSON", trail="BANKAI_BLACK"),
        ground_ring(10, (1.5, 10.0), w=0.4, life=20, lead="BANKAI_CRIMSON", trail="BANKAI_BLACK", alpha=0.6, sec=True),
        dust_ring(6, 16, speed=(0.3, 0.46)),
        # follow-through: the pillar collapses inward
        P(t=(28, 29), n=16, spr="WISP", fr="age", shape=("pring", 2.0, 2.0), at=(0, 1, 0), attract=0.05, drag=0.8,
          life=12, size=(0.35, 0.08, "IN_CUBIC"), col=("BANKAI_BLACK", "BANKAI_BLACK"), a=(0.85, 0.1, 0.3)),
        hot(28, 2.0, 12, at=(0, 1, 0), col="BANKAI_CRIMSON", follow=True, grow=False, shrink=True, nofirst=True),
        P(t=(10, 34), every=2, n=1, spr="MOTE", fr=1, shape=("disc", 0, 2.2), ground=True, vu=(0.015, 0.035),
          drag=0.99, curl=0.2, life=(40, 55), size=(0.07, 0.05, "LINEAR"), col="DEBRIS", a=(0.9, 0.1, 0.3), sec=True),
        P(t=(14, 56), rate=0.8, spr="EMBER", fr="age", shape=("ring", 0.3, 0.9), h=(0, 1.8), vj=0.02, vu=0.04,
          drag=0.95, curl=0.6, life=(28, 40), size=(0.07, 0.03, "LINEAR"), col=("BANKAI_CRIMSON", "BANKAI_BLACK"),
          a=(0.95, 0.05, 0.5), glow=True, follow=True, sec=True),
    ]),
    E("RELEASE_SEAL", 14, "SMALL", "SHIKAI_BLUE", doc="aura snuffs out downward", layers=[
        P(t=(0, 4), n=3, spr="WISP", fr="age", shape=("ring", 0.4, 0.4), at=(0, 1.7, 0), vu=-0.06, drag=0.9,
          life=(10, 14), size=(0.2, 0.02, "IN_CUBIC"), col="$c", a=(0.6, 0, 0.7), roll=(False, 180, 0), glow=True,
          follow=True),
        M("ring", t=0, r=(1.4, 0.15), w=0.2, life=10, ease="IN_CUBIC", col=("$c", "NONE", "NONE"), alpha=0.6,
          ground=True),
        P(t=(4, 5), n=5, spr="MOTE", fr=1, shape=("ring", 0.4, 0.4), h=(0.2, 0.8), vu=-0.01, life=(14, 20),
          size=(0.06, 0.02, "LINEAR"), col="$c", a=(0.7, 0.1, 0.7), glow=True, sec=True),
    ]),
    E("AURA", 20, "MEDIUM", "SHIKAI_BLUE", loop=True, doc="flame-like Reiatsu licking up the body", layers=[
        wisps((0, 20), 0.9, r=0.45, h=(0, 1.75), size=0.3, life=(18, 26), col=("$c", "$cl"), alpha=0.75,
              nofirst=True),
        wisps((0, 20), 0.4, r=0.5, h=(0, 1.5), size=0.34, life=(16, 22), col=("$cd", "$cd"), alpha=0.5, glow=False,
              nofirst=True),
        P(t=(0, 20), rate=0.2, spr="MOTE", fr=2, shape=("ring", 0.3, 0.6), h=(0.3, 1.6), vu=(0.03, 0.06),
          life=(18, 26), size=(0.08, 0.03, "LINEAR"), col=("WHITE", "$c"), a=(0.9, 0.1, 0.5), glow=True, sec=True,
          nofirst=True),
        # first person: low and faint, away from the crosshair
        wisps((0, 20), 0.3, r=0.65, h=(0, 0.8), size=0.22, life=(14, 20), col=("$c", "$cl"), alpha=0.3, onlyfirst=True),
    ]),
    E("AURA_SELF", 20, "MEDIUM", "SHIKAI_BLUE", loop=True, doc="(variant) own aura in first person", layers=[
        wisps((0, 20), 0.3, r=0.7, h=(0, 0.8), size=0.22, life=(14, 20), col=("$c", "$cl"), alpha=0.3),
    ]),
    E("MASK_ON", 32, "MEDIUM", "HOLLOW_RED", doc="bone shards converge on the face", shake=(0.55, 0, 10, True),
      layers=[
        P(t=(0, 8), n=2, spr="SHARD", fr="rand", shape=("sphere", 1.2, 1.4), face=True, attract=0.035, drag=0.82,
          life=(8, 11), size=(0.13, 0.07, "IN_CUBIC"), col="WHITE", a=(1, 0.2, 0.1), roll=(True, 0, 0.4),
          follow=False),
        P(t=(9, 10), spr="RING", fr=1, face=True, life=12, size=(0.2, 1.5, "OUT_CUBIC"), col=("HOLLOW_RED", "BANKAI_BLACK"),
          a=(0.85, 0, 0.6), nofirst=True, sec=True),
        flash(10, 0.8, col="HOLLOW_BONE", face=True, star=True, sec=True),
        P(t=(11, 12), n=2, spr="GLOW", fr=1, shape=("ring", 0.11, 0.11), even=0, face=True, at=(0, 0.03, 0.3),
          life=22, size=(0.1, 0.06, "LINEAR"), col="HOLLOW_EYE", a=(0.95, 0.1, 0.5), glow=True, follow=True,
          nofirst=True, sec=True),
        M("press", t=10, r=(2, 2), w=1, life=8),
    ]),
    E("MASK_BREAK", 8, "SMALL", "HOLLOW_BONE", doc="shards burst from the face", layers=[
        P(t=(0, 1), n=8, spr="SHARD", fr="rand", face=True, shape=("sphere", 0, 0.1), v=(0.12, 0.22),
          vu=(0.05, 0.15), grav=0.03, drag=0.96, life=(14, 19), size=(0.11, 0.07, "LINEAR"), col="WHITE",
          a=(1, 0, 0.35), roll=(True, 0, 0.5)),
        flash(0, 0.5, col="HOLLOW_BONE", face=True, sec=True),
        P(t=(0, 3), n=2, spr="DUST", fr="age", face=True, shape=("sphere", 0, 0.3), vj=0.03, drag=0.9, life=16,
          size=(0.15, 0.35, "OUT_CUBIC"), col="HOLLOW_BONE", a=(0.5, 0.05, 0.7), sec=True),
    ]),

    # ==================================================================================== getsuga and cero
    E("GETSUGA_IMPACT", 16, "MEDIUM", "SHIKAI_BLUE", doc="crescent burst along the travel direction",
      shake=(0.6, 8, 8, False), layers=[
        flash(0, 1.4, col="$cl"),
        M("arc", t=0, r=(2.6, 2.6), w=0.7, span=150, sweep=3, life=13, at=(0, 0, -2.2), col=("$c", "WHITE", "NONE"),
          alpha=1.0),
        M("arc", t=1, r=(3.4, 3.4), w=0.35, span=120, sweep=4, life=12, at=(0, 0, -2.6), col=("$cl", "WHITE", "NONE"),
          alpha=0.6, sec=True),
        P(t=(0, 1), spr="CRESCENT", fr="age", fc="dir", vf=0.15, drag=0.8, life=12, size=(0.5, 2.6, "OUT_QUART"),
          col=("WHITE", "$c"), a=(0.95, 0, 0.6), glow=True),
        sparks(0, 10, speed=(0.25, 0.5)),
        decal(1, 1.6, "scorch", life=80),
    ]),
    E("GETSUGA_BLACK_IMPACT", 18, "MEDIUM", "BANKAI_BLACK", doc="black crescent with a crimson edge",
      shake=(0.9, 10, 10, False), layers=[
        flash(0, 1.8, col="BANKAI_CRIMSON"),
        M("arc", t=0, r=(3.2, 3.2), w=0.95, span=155, sweep=3, life=15, at=(0, 0, -2.7),
          col=("BANKAI_CRIMSON", "SUZU_DARK", "BANKAI_BLACK"), alpha=1.0),
        M("arc", t=1, r=(4.2, 4.2), w=0.4, span=125, sweep=4, life=13, at=(0, 0, -3.2),
          col=("BANKAI_CRIMSON", "BANKAI_CRIMSON", "NONE"), alpha=0.6, sec=True),
        P(t=(0, 1), spr="CRESCENT", fr="age", fc="dir", vf=0.15, drag=0.8, life=12, size=(0.6, 3.3, "OUT_QUART"),
          col="BANKAI_BLACK", a=(0.9, 0, 0.6)),
        sparks(0, 10, col=("BANKAI_CRIMSON", "BANKAI_BLACK"), speed=(0.25, 0.55)),
        decal(1, 2.0, "crack", col="BANKAI_BLACK", life=90),
    ]),
    E("GETSUGA_TRAIL", 12, "MEDIUM", "SHIKAI_BLUE", moving=True, doc="swept sheet of light behind the crescent", layers=[
        M("ribbon", t=0, w=0.95, points=7, normal=True, band="NOISE", scroll=0.5, col=("$c", "$core", "$cd"),
          alpha=0.85),
        P(t=(0, 12), every=2, spr="CRESCENT", fr="age", fc="dir", life=6, size=(0.85, 0.6, "OUT_CUBIC"),
          col=("WHITE", "$c"), a=(0.55, 0, 0.8), glow=True),
        P(t=(0, 12), n=0.6, spr="SPARK", fr="rand", shape=("box", 0.3, 0.9), h=(-0.4, 0.4), v=(0.12, 0.2), vu=0.04,
          grav=0.02, drag=0.85, life=(6, 9), size=(0.12, 0.05, "LINEAR"), col=("WHITE", "$c"), a=(0.9, 0, 0.6),
          glow=True, fc="vel", sec=True),
    ]),
    E("CERO_CHARGE", 20, "MEDIUM", "CERO_RED", doc="motes stream into a growing orb", layers=[
        P(t=(0, 18), rate=2.2, spr="MOTE", fr="rand", shape=("sphere", 1.3, 1.8), attract=0.045, drag=0.8, life=10,
          size=(0.09, 0.04, "LINEAR"), col=("$c", "WHITE"), a=(0.9, 0.2, 0.1), glow=True),
        hot(0, 0.8, 22, ease="OUT_CUBIC"),
        M("ring", t=0, r=(2.0, 0.4), w=0.12, life=10, ease="IN_CUBIC", normal=True, col=("$c", "NONE", "NONE"),
          alpha=0.6, sec=True),
        M("ring", t=9, r=(1.6, 0.3), w=0.1, life=9, ease="IN_CUBIC", normal=True, col=("$cl", "NONE", "NONE"),
          alpha=0.6, sec=True),
        # squeeze just before the shot
        P(t=(18, 19), spr="GLOW", fr=1, life=3, size=(1.1, 0.3, "IN_CUBIC"), col="$core", a=(1, 0, 0.3), glow=True),
    ]),
    E("CERO_TRAIL", 12, "MEDIUM", "CERO_RED", moving=True, doc="a beam-like ribbon with a hot core", layers=[
        M("ribbon", t=0, w=0.5, points=9, band="NOISE", scroll=1.2, col=("$c", "$core", "$cd"), alpha=0.95),
        P(t=(0, 12), every=3, spr="GLOW", fr=0, life=5, size=(0.6, 0.2, "IN_CUBIC"), col="$c", a=(0.6, 0, 0.7),
          glow=True),
        P(t=(0, 12), n=0.5, spr="EMBER", fr="age", shape=("sphere", 0, 0.25), vj=0.02, vu=0.02, curl=0.4,
          life=(10, 14), size=(0.06, 0.03, "LINEAR"), col=("$c", "$cd"), a=(0.9, 0, 0.5), glow=True, sec=True),
    ]),
    E("CERO_IMPACT", 22, "MEDIUM", "CERO_RED", doc="expanding ring explosion", shake=(1.0, 12, 12, False), layers=[
        flash(0, 2.2, col="$cl"),
        M("flash", t=0, r=(10, 10), col=("$c", "NONE", "NONE"), alpha=0.25, life=5, reduced=True),
        hot(0, 2.0, 9, grow=False, shrink=True),
        M("ring", t=0, r=(0.3, 3.6), w=0.55, life=12, normal=True, col=("$cl", "NONE", "$cd"), alpha=0.95),
        M("ring", t=2, r=(0.5, 5.0), w=0.25, life=14, normal=True, col=("$c", "NONE", "NONE"), alpha=0.6, sec=True),
        ground_ring(0, (0.4, 4.2), w=0.6, life=14, lead="$c", trail="$cd"),
        P(t=(0, 2), n=10, spr="EMBER", fr="age", shape=("sphere", 0, 0.2), v=(0.25, 0.5), vu=0.05, grav=0.01,
          drag=0.88, life=(20, 30), size=(0.08, 0.03, "LINEAR"), col=("WHITE", "$c"), a=(1, 0, 0.5), glow=True,
          sec=True),
        P(t=(3, 13), rate=1, spr="DUST", fr="age", shape=("sphere", 0.3, 1.0), vj=0.02, vu=0.03, drag=0.95,
          life=(30, 38), size=(0.5, 1.3, "OUT_CUBIC"), col="SMOKE", a=(0.45, 0.1, 0.6), roll=(True, 0, 0.03),
          sec=True),
        decal(1, 2.2, "scorch", life=100),
    ]),

    # ==================================================================================== movement, hits, souls
    E("SHUNPO", 8, "MEDIUM", "SHIKAI_PALE", doc="afterimage at the start, a speed line to the end", layers=[
        P(t=(0, 1), spr="SILHOUETTE", fc="y", at=(0, 1.0, 0), life=14, size=(1.0, 0.92, "LINEAR"),
          col=("$c", "SHIKAI_BLUE"), a=(0.55, 0, 0.85), glow=True),
        M("lash", t=0, r=(0, 0), w=0.35, life=6, reveal=1, at=(0, 1.0, 0), col=("$c", "WHITE", "NONE"),
          band="SOFT", alpha=0.7),
        P(t=(0, 2), n=6, spr="STREAK", fr=1, shape=("line", 0, 0.3), l=(0, -1), h=(0.3, 1.6), fc="dir",
          life=(5, 8), vf=0.1, drag=0.7, size=(0.45, 0.3, "LINEAR"), col=("WHITE", "$c"), a=(0.6, 0, 0.8),
          glow=True),
        P(t=(1, 2), n=8, spr="DUST", fr="age", shape=("ring", 0.3, 0.3), even=0, end=True, ground=True,
          v=(0.12, 0.12), vu=0.02, drag=0.85, life=14, size=(0.2, 0.45, "OUT_CUBIC"), col="DUST",
          a=(0.45, 0.05, 0.7), sec=True),
        P(t=(0, 1), n=6, spr="DUST", fr="age", shape=("ring", 0.2, 0.2), even=0, ground=True, v=(0.08, 0.1),
          drag=0.85, life=10, size=(0.15, 0.35, "OUT_CUBIC"), col="DUST", a=(0.35, 0.05, 0.7), sec=True),
    ]),
    E("SLASH", 8, "SMALL", "SHIKAI_PALE", doc="a short swept arc at the hit point", layers=[
        M("arc", t=0, r=(0.95, 0.95), w=0.28, span=130, sweep=2, life=7, at=(0, 0, -0.85), roll=(0, 40),
          col=("$c", "WHITE", "NONE"), alpha=1.0),
        P(t=(0, 1), spr="CRESCENT", fr=0, fc="dir", life=2, size=(0.75, 0.9, "LINEAR"), col="WHITE",
          a=(0.85, 0, 0.5), glow=True, reduced=True),
        sparks(0, 4, speed=(0.15, 0.3), size=0.1),
        P(t=(0, 1), spr="GLOW", fr=1, life=2, size=(0.35, 0.5, "LINEAR"), col="WHITE", a=(0.9, 0, 0.6), glow=True,
          reduced=True, sec=True),
    ]),
    E("HOLLOW_PURIFY", 14, "MEDIUM", "PURIFY_GOLD", doc="the body breaks into rising motes of light", layers=[
        P(t=(0, 10), n=4, spr="MOTE", fr="rand", shape=("box", 0, 0.5), h=(0, 2), l=(-0.5, 0.5),
          vu=(0.03, 0.08), vj=0.015, drag=0.98, curl=0.3, life=(28, 40), size=(0.08, 0.03, "LINEAR"),
          col=("PURIFY_WHITE", "PURIFY_GOLD"), a=(0.95, 0.1, 0.5), glow=True),
        M("beam", t=0, len=3, w=0.55, life=14, grow=2, vertical=True, col=("PURIFY_GOLD", "WHITE", "NONE"),
          band="SOFT", alpha=0.55),
        ground_ring(0, (0.3, 2.0), w=0.3, life=12, lead="PURIFY_WHITE", trail="NONE", alpha=0.6),
        P(t=(0, 1), n=8, spr="SHARD", fr="rand", shape=("sphere", 0, 0.3), at=(0, 1.7, 0), vj=0.04, vu=0.05,
          grav=0.035, drag=0.97, life=(24, 34), size=(0.06, 0.05, "LINEAR"), col="WHITE", a=(0.9, 0, 0.4),
          roll=(True, 0, 0.3), sec=True),
    ]),
    E("KONSO", 24, "MEDIUM", "PURIFY_GOLD", doc="a column of warm light, the soul rising", layers=[
        M("beam", t=0, len=5, w=0.5, life=30, grow=4, vertical=True, col=("PURIFY_GOLD", "WHITE", "NONE"),
          band="NOISE", scroll=-0.8, alpha=0.8),
        hot(0, 0.35, 40, at=(0, 0.8, 0), col="PURIFY_GOLD", grow=False),
        P(t=(0, 1), spr="GLOW", fr=1, at=(0, 0.8, 0), vu=0.1, drag=0.99, life=40, size=(0.25, 0.12, "LINEAR"),
          col="WHITE", a=(1, 0.15, 0.35), glow=True),
        P(t=(0, 20), rate=2, spr="MOTE", fr="rand", shape=("ring", 0.1, 0.45), h=(0, 1.2), vu=(0.06, 0.12),
          drag=0.99, life=(20, 28), size=(0.06, 0.03, "LINEAR"), col=("PURIFY_WHITE", "PURIFY_GOLD"),
          a=(0.9, 0.1, 0.5), glow=True),
        decal(0, 1.2, "sigil", col="PURIFY_GOLD", glow=True, life=30, alpha=0.7),
        P(t=(4, 5), spr="BUTTERFLY", fr=("loop", 3), at=(0.4, 1.0, 0), vu=0.05, curl=0.5, drag=0.97, life=40,
          size=(0.16, 0.16, "LINEAR"), col="WHITE", a=(1, 0.1, 0.25), sec=True),
    ]),
    E("IMPRINT_COMPLETE", 10, "MEDIUM", "SHIKAI_BLUE", doc="sword-shaped flare in the hand", layers=[
        P(t=(0, 1), spr="SWORD", fc="dir", life=24, size=(0.15, 0.7, "OUT_BACK"), col=("WHITE", "$c"),
          a=(1, 0, 0.5), glow=True),
        flash(0, 0.9, col="$cl"),
        M("ring", t=0, r=(0.2, 1.8), w=0.2, life=10, normal=True, col=("$cl", "NONE", "NONE"), alpha=0.8),
        P(t=(0, 1), n=12, spr="STREAK", fr=1, shape=("sphere", 0, 0.05), v=(0.2, 0.3), drag=0.85, life=(12, 16),
          size=(0.3, 0.1, "LINEAR"), col=("WHITE", "$c"), a=(0.8, 0, 0.6), glow=True, fc="vel", sec=True),
        P(t=(4, 5), n=16, spr="MOTE", fr="rand", shape=("ring", 0.4, 0.4), even=0, at=(0, -0.3, 0),
          orbit=(0.12, 0.05, 0.01), life=(24, 30), size=(0.07, 0.03, "LINEAR"), col=("SHIKAI_PALE", "WHITE"),
          a=(0.9, 0.1, 0.5), glow=True, sec=True),
    ]),
    E("LEVEL_UP", 8, "SMALL", "SHIKAI_PALE", doc="a small Reishi swirl up the body", layers=[
        P(t=(0, 8), n=2, spr="MOTE", fr="rand", shape=("ring", 0.6, 0.6), even=46, at=(0, 0.1, 0),
          orbit=(0.3, -0.012, 0.09), life=20, size=(0.07, 0.03, "LINEAR"), col=("SHIKAI_PALE", "WHITE"),
          a=(0.95, 0.1, 0.4), glow=True, follow=False),
        ground_ring(0, (0.2, 1.4), w=0.15, life=10, lead="$c", trail="NONE", alpha=0.6, sec=True),
    ]),
    E("GARGANTA_OPEN", 40, "MEDIUM", "GARGANTA_TEAL", doc="a black jagged tear splitting open", layers=[
        M("lash", t=0, r=(0.4, 0.4), w=0.06, life=4, reveal=2, at=(0, -1.6, 0), len=3.2, vertical=True,
          col=("GARGANTA_TEAL", "WHITE", "NONE"), band="ELECTRIC", alpha=0.9),
        P(t=(2, 3), spr="RIFT", fr=("open", 10), fc="plane", life=38, size=(0.4, 1.5, "OUT_BACK"), col="WHITE",
          a=(1, 0.05, 0.25), bright=True),
        P(t=(2, 3), spr="GLOW", fr=0, life=38, size=(1.0, 2.6, "OUT_CUBIC"), col="GARGANTA_BLACK",
          a=(0.45, 0.1, 0.4), sec=True),
        M("ring", t=2, r=(0.4, 3.0), w=0.25, life=12, normal=True, col=("GARGANTA_PURPLE", "NONE", "GARGANTA_BLACK"),
          alpha=0.7, sec=True),
        P(t=(2, 40), rate=1, spr="STREAK", fr=1, shape=("pring", 2.0, 2.8), attract=0.02, drag=0.88, life=14,
          size=(0.3, 0.1, "LINEAR"), col=("GARGANTA_TEAL", "GARGANTA_PURPLE"), a=(0.75, 0.2, 0.3), glow=True,
          fc="vel", sec=True),
    ]),
    E("GARGANTA_DRIFT", 40, "MEDIUM", "GARGANTA_TEAL", doc="slow drift while a rift is open", layers=[
        P(t=(0, 40), rate=0.45, spr="STREAK", fr=1, shape=("pring", 2.4, 3.3), attract=0.02, drag=0.88, life=14,
          size=(0.3, 0.1, "LINEAR"), col=("GARGANTA_TEAL", "GARGANTA_PURPLE"), a=(0.75, 0.2, 0.3), glow=True,
          fc="vel"),
        P(t=(0, 40), every=7, spr="MOTE", fr=1, shape=("sphere", 0.5, 1.5), attract=0.004, drag=0.95, life=30,
          size=(0.06, 0.02, "LINEAR"), col=("GARGANTA_PURPLE", "GARGANTA_TEAL"), a=(0.8, 0.2, 0.4), glow=True),
    ]),
    E("SENKAIMON_OPEN", 34, "MEDIUM", "PURIFY_GOLD", doc="paper-door light sliding open", layers=[
        P(t=(0, 1), n=2, spr="SHOJI", shape=("box", 0.93, 0.93), h=(0.95, 0.95), fc="plane", v=(0.16, 0.16),
          drag=0.86, life=36, size=(0.95, 0.95, "LINEAR"), col=("PURIFY_WHITE", "PURIFY_GOLD"), a=(0.6, 0.1, 0.35),
          bright=True),
        P(t=(0, 1), n=2, spr="SHOJI", shape=("box", 0.93, 0.93), h=(2.85, 2.85), fc="plane", v=(0.16, 0.16),
          drag=0.86, life=36, size=(0.95, 0.95, "LINEAR"), col=("PURIFY_WHITE", "PURIFY_GOLD"), a=(0.6, 0.1, 0.35),
          bright=True),
        P(t=(0, 1), spr="GLOW", fr=0, at=(0, 1.9, 0), life=30, size=(1.2, 2.6, "OUT_CUBIC"), col="PURIFY_GOLD",
          a=(0.55, 0.15, 0.5), glow=True),
        flash(0, 1.2, col="PURIFY_WHITE", at=(0, 1.9, 0), star=False),
        ground_ring(0, (0.5, 3.2), w=0.3, life=14, lead="PURIFY_GOLD", trail="NONE", alpha=0.6, sec=True),
        P(t=(2, 3), n=4, spr="BUTTERFLY", fr=("loop", 3), shape=("ring", 1.7, 1.7), even=0, h=(1.2, 2.7),
          orbit=(0.09, 0, 0.012), curl=0.8, life=38, size=(0.16, 0.16, "LINEAR"), col="WHITE", a=(1, 0.15, 0.25),
          sec=True),
        P(t=(0, 30), rate=1, spr="MOTE", fr="rand", shape=("box", 0, 1.6), h=(0, 3.5), l=(-1.6, 1.6), vu=0.025,
          curl=0.2, life=(20, 28), size=(0.06, 0.02, "LINEAR"), col=("PURIFY_GOLD", "PURIFY_WHITE"),
          a=(0.85, 0.15, 0.5), glow=True, sec=True),
    ]),
    E("BOSS_ROAR", 16, "LARGE", "BANKAI_CRIMSON", doc="an expanding shock ring in the boss's colour",
      shake=(1.6, 24, 26, False), layers=[
        ground_ring(0, (1.0, 8.5), w=1.1, life=18, lead="$c", trail="$cd", alpha=0.95),
        ground_ring(4, (1.5, 11.5), w=0.5, life=22, lead="$c", trail="$cd", alpha=0.6),
        M("ring", t=0, r=(0.5, 6.5), w=0.5, life=14, at=(0, 1.5, 0), col=("$cl", "NONE", "NONE"), alpha=0.55,
          sec=True),
        P(t=(0, 6), n=6, spr="DUST", fr="age", shape=("ring", 1.2, 3.5), ground=True, at=(0, 0.15, 0),
          v=(0.35, 0.55), vu=0.03, drag=0.87, life=(30, 40), size=(0.45, 1.2, "OUT_CUBIC"), col="DUST",
          a=(0.55, 0.05, 0.6), roll=(True, 0, 0.03), sec=True),
    ]),

    # ==================================================================================== Zanpakuto (pass 2)
    E("ICE_DRAGON_TRAIL", 12, "MEDIUM", "ICE_CYAN", moving=True, doc="an icy ribbon shedding flakes and mist", layers=[
        M("ribbon", t=0, w=0.6, points=10, band="NOISE", scroll=0.7, col=("$c", "WHITE", "ICE_DEEP"), alpha=0.9),
        P(t=(0, 12), rate=1.5, spr="FLAKE", fr="rand", shape=("sphere", 0.1, 0.5), vj=0.04, grav=0.008, drag=0.92,
          life=(12, 18), size=(0.1, 0.05, "LINEAR"), col=("WHITE", "$c"), a=(0.95, 0, 0.5), glow=True,
          roll=(True, 0, 0.2)),
        P(t=(0, 12), rate=0.5, spr="DUST", fr="age", shape=("sphere", 0.1, 0.4), vj=0.015, drag=0.93, life=(16, 22),
          size=(0.3, 0.6, "OUT_CUBIC"), col="ICE_WHITE", a=(0.35, 0.1, 0.6), sec=True),
    ]),
    E("ICE_IMPACT", 18, "MEDIUM", "ICE_CYAN", doc="a freeze burst and a frost decal", shake=(0.5, 8, 8, False), layers=[
        flash(0, 1.3, col="ICE_WHITE"),
        hot(0, 1.2, 8, grow=False, shrink=True),
        P(t=(0, 1), n=14, spr="FLAKE", fr=2, shape=("sphere", 0, 0.2), v=(0.2, 0.42), vu=(0.05, 0.15), grav=0.03,
          drag=0.9, life=(14, 20), size=(0.16, 0.1, "LINEAR"), col=("WHITE", "$c"), a=(1, 0, 0.4), glow=True,
          fc="vel"),
        ground_ring(0, (0.3, 2.8), w=0.4, life=12, lead="ICE_WHITE", trail="ICE_DEEP"),
        decal(1, 2.0, "frost", col="ICE_CYAN", glow=True, life=90, alpha=0.8),
        P(t=(0, 4), n=2, spr="DUST", fr="age", shape=("sphere", 0.2, 0.8), vj=0.02, drag=0.93, life=(18, 26),
          size=(0.4, 0.9, "OUT_CUBIC"), col="ICE_WHITE", a=(0.4, 0.1, 0.6), sec=True),
    ]),
    E("TSUKISHIRO", 34, "MEDIUM", "ICE_WHITE", doc="a glowing circle on the ground, then an ice pillar erupts",
      shake=(0.7, 10, 10, False), layers=[
        decal(0, 2.6, "sigil", col="ICE_CYAN", glow=True, life=34, alpha=0.95, sec=False),
        M("ring", t=0, r=(2.5, 2.5), w=0.22, life=12, col=("ICE_CYAN", "NONE", "NONE"), alpha=0.9, ground=True),
        P(t=(0, 10), rate=1.5, spr="MOTE", fr="rand", shape=("disc", 0, 2.4), ground=True, vu=(0.02, 0.05),
          life=(12, 18), size=(0.06, 0.03, "LINEAR"), col=("WHITE", "ICE_CYAN"), a=(0.9, 0.2, 0.5), glow=True),
        # the eruption at half a second
        flash(10, 1.6, col="ICE_WHITE", at=(0, 1.0, 0)),
        M("beam", t=10, len=6, w=1.25, life=18, grow=2, vertical=True, col=("ICE_CYAN", "WHITE", "ICE_DEEP"),
          band="NOISE", scroll=-1.0),
        P(t=(10, 12), n=10, spr="FLAKE", fr=2, shape=("disc", 0, 1.2), ground=True, vu=(0.35, 0.65), vj=0.06,
          grav=0.04, drag=0.94, life=(16, 22), size=(0.2, 0.12, "LINEAR"), col=("WHITE", "ICE_CYAN"),
          a=(1, 0, 0.4), glow=True, fc="vel"),
        ground_ring(10, (0.8, 3.6), w=0.5, life=14, lead="ICE_WHITE", trail="ICE_DEEP"),
        P(t=(11, 16), n=2, spr="DUST", fr="age", shape=("ring", 0.8, 1.6), ground=True, v=(0.05, 0.12), vu=0.04,
          drag=0.92, life=(22, 30), size=(0.5, 1.1, "OUT_CUBIC"), col="ICE_WHITE", a=(0.4, 0.1, 0.6), sec=True),
    ]),
    E("HAKUREN", 26, "LARGE", "ICE_WHITE", doc="a wave of ice in a 10-block cone", shake=(0.5, 10, 8, True), layers=[
        M("arc", t=0, r=(2.2, 2.2), w=0.6, span=60, sweep=2, life=8, col=("ICE_CYAN", "WHITE", "ICE_DEEP"), at=(0, 0.6, 0)),
        M("arc", t=2, r=(4.4, 4.4), w=0.8, span=60, sweep=2, life=9, col=("ICE_CYAN", "WHITE", "ICE_DEEP"), at=(0, 0.6, 0)),
        M("arc", t=4, r=(6.8, 6.8), w=0.9, span=58, sweep=2, life=10, col=("ICE_CYAN", "WHITE", "ICE_DEEP"), at=(0, 0.6, 0)),
        M("arc", t=6, r=(9.2, 9.2), w=1.0, span=55, sweep=2, life=10, col=("ICE_CYAN", "WHITE", "ICE_DEEP"), at=(0, 0.6, 0)),
        P(t=(0, 9), n=10, spr="FLAKE", fr="rand", shape=("cone", 0.5, 1.5), cone=28, vf=(0.7, 1.05), vj=0.03,
          drag=0.93, life=(10, 14), size=(0.14, 0.06, "LINEAR"), col=("WHITE", "ICE_CYAN"), a=(1, 0, 0.5),
          glow=True, roll=(True, 0, 0.3)),
        P(t=(0, 8), n=3, spr="DUST", fr="age", shape=("cone", 0.5, 1.2), cone=26, vf=(0.55, 0.8), drag=0.92,
          life=(16, 22), size=(0.5, 1.2, "OUT_CUBIC"), col="ICE_WHITE", a=(0.4, 0.1, 0.6), sec=True),
        decal(3, 1.8, "frost", col="ICE_CYAN", glow=True, life=80, at=(0, 0, 3)),
        decal(5, 2.2, "frost", col="ICE_CYAN", glow=True, life=80, at=(0, 0, 6)),
        decal(7, 2.6, "frost", col="ICE_CYAN", glow=True, life=80, at=(0, 0, 9)),
    ]),
    E("HAKKA_NO_TOGAME", 44, "LARGE", "ICE_WHITE", doc="absolute zero: everything goes still, then white-out",
      shake=(1.0, 14, 16, False), layers=[
        P(t=(0, 6), n=8, spr="MOTE", fr="rand", shape=("sphere", 3.5, 6.5), at=(0, 1, 0), attract=0.05, drag=0.8,
          life=(6, 8), size=(0.08, 0.04, "LINEAR"), col=("ICE_CYAN", "WHITE"), a=(0.9, 0.2, 0.1), glow=True),
        M("flash", t=6, r=(9, 9), col=("WHITE", "NONE", "NONE"), alpha=0.85, life=20, reduced=True),
        flash(6, 3.0, col="ICE_WHITE", at=(0, 1, 0)),
        ground_ring(6, (0.5, 7.5), w=1.2, life=20, lead="ICE_WHITE", trail="ICE_DEEP"),
        M("ring", t=6, r=(0.5, 7.0), w=0.6, life=18, at=(0, 1.2, 0), col=("ICE_CYAN", "NONE", "NONE"), alpha=0.6),
        decal(7, 3.5, "frost", col="ICE_CYAN", glow=True, life=120, sec=False),
        decal(8, 2.8, "frost", col="ICE_CYAN", glow=True, life=110, at=(3.5, 0, 2)),
        decal(8, 2.8, "frost", col="ICE_CYAN", glow=True, life=110, at=(-3.5, 0, -2)),
        P(t=(6, 8), n=20, spr="FLAKE", fr="rand", shape=("sphere", 0.5, 1.5), at=(0, 1, 0), v=(0.3, 0.6),
          drag=0.9, life=(18, 28), size=(0.16, 0.06, "LINEAR"), col=("WHITE", "ICE_CYAN"), a=(1, 0, 0.5),
          glow=True, roll=(True, 0, 0.3)),
        P(t=(8, 30), rate=1.2, spr="FLAKE", fr=1, shape=("disc", 0, 6.5), ground=True, vu=(0.01, 0.03),
          life=(26, 34), size=(0.12, 0.08, "LINEAR"), col="WHITE", a=(0.85, 0.2, 0.5), glow=True,
          roll=(True, 0, 0.05), sec=True),
        dust_ring(6, 20, r=1.0, speed=(0.4, 0.6), col="ICE_WHITE", size=(0.6, 1.6), alpha=0.45),
    ]),
    E("PETAL_CONE", 22, "LARGE", "SAKURA_PINK", doc="the blade scatters into a cone of petals", layers=[
        P(t=(0, 3), n=6, spr="PETAL", fr="rand", shape=("sphere", 0, 0.3), vj=0.05, drag=0.9, life=(8, 12),
          size=(0.1, 0.08, "LINEAR"), col=("WHITE", "$c"), a=(1, 0, 0.5), glow=True, roll=(True, 0, 0.4)),
        P(t=(1, 16), n=7, spr="PETAL", fr="rand", shape=("cone", 0.2, 0.8), cone=24, vf=(0.45, 0.85), vj=0.04,
          drag=0.93, curl=0.4, life=(14, 20), size=(0.2, 0.14, "LINEAR"), col=("$c", "SAKURA_DEEP"),
          a=(1, 0.05, 0.4), bright=True, roll=(True, 0, 0.45)),
        P(t=(1, 14), n=2, spr="MOTE", fr=2, shape=("cone", 0.5, 2.0), cone=24, vf=(0.4, 0.7), drag=0.93,
          life=(8, 12), size=(0.08, 0.04, "LINEAR"), col=("WHITE", "$c"), a=(1, 0, 0.5), glow=True, sec=True),
        M("arc", t=1, r=(1.4, 1.4), w=0.4, span=50, sweep=3, life=8, col=("$c", "WHITE", "NONE"), alpha=0.6, sec=True),
    ]),
    E("PETAL_STORM", 60, "LARGE", "SAKURA_PINK", doc="petals swirling in a radius (scale = radius)", layers=[
        P(t=(0, 60), n=3, spr="PETAL", fr="rand", shape=("ring", 0.25, 1.0), h=(0.1, 0.6), orbit=(0.22, 0, 0.012),
          curl=0.6, life=(22, 30), size=(0.22, 0.16, "LINEAR"), col=("$c", "SAKURA_DEEP"), a=(1, 0.1, 0.4),
          bright=True, roll=(True, 0, 0.4), ns=True),
        P(t=(0, 60), every=2, spr="MOTE", fr=2, shape=("ring", 0.2, 1.0), h=(0.1, 0.5), orbit=(0.25, 0, 0.015),
          life=(14, 20), size=(0.08, 0.04, "LINEAR"), col=("WHITE", "$c"), a=(1, 0.1, 0.5), glow=True, ns=True,
          sec=True),
        M("ring", t=0, r=(0.3, 1.0), w=0.08, life=20, ground=True, col=("$c", "NONE", "NONE"), alpha=0.5, sec=True),
    ]),
    E("SENKEI_AURA", 20, "MEDIUM", "SAKURA_PINK", loop=True, doc="rows of glowing blades circling the wielder", layers=[
        P(t=(0, 1), n=8, spr="SWORD", shape=("ring", 1.8, 1.8), even=22, h=(0.2, 0.2), orbit=(0.04, 0, 0), fc="y",
          life=22, size=(0.5, 0.5, "LINEAR"), col=("$c", "WHITE"), a=(0.55, 0.12, 0.12), glow=True, noFirst=True),
        P(t=(0, 1), n=8, spr="SWORD", shape=("ring", 2.4, 2.4), even=-22, h=(0.4, 0.4), orbit=(-0.03, 0, 0), fc="y",
          life=22, size=(0.55, 0.55, "LINEAR"), col=("$c", "SAKURA_DEEP"), a=(0.4, 0.12, 0.12), glow=True,
          sec=True),
        P(t=(0, 20), rate=0.3, spr="PETAL", fr="rand", shape=("ring", 0.6, 2.4), h=(0, 2.2), vj=0.01, grav=0.004,
          curl=0.4, life=(20, 28), size=(0.1, 0.08, "LINEAR"), col=("$c", "SAKURA_DEEP"), a=(0.9, 0.1, 0.4),
          bright=True, roll=(True, 0, 0.3), sec=True),
    ]),
    E("ZABIMARU_LASH", 14, "MEDIUM", "ZABIMARU_RED", doc="a segmented whip line along the direction (its length = reach)",
      layers=[
        M("lash", t=0, r=(1.0, 1.0), w=0.22, life=10, reveal=3, col=("$c", "HOLLOW_BONE", "BANKAI_BLACK"),
          band="EDGE", alpha=1.0),
        P(t=(1, 2), n=9, spr="SHARD", fr="rand", shape=("line", 0, 0.12), l=(0.1, -1.0), even=0, fc="dir",
          life=(8, 11), size=(0.14, 0.1, "LINEAR"), col="WHITE", a=(1, 0, 0.5), roll=(True, 0, 0.1)),
        sparks(3, 5, col=("WHITE", "$c"), speed=(0.15, 0.3), end=True, sec=False),
        flash(3, 0.6, col="$cl", end=True, star=True, sec=True),
        P(t=(3, 4), n=3, spr="DUST", fr="age", shape=("sphere", 0, 0.3), end=True, vj=0.03, drag=0.9, life=14,
          size=(0.2, 0.5, "OUT_CUBIC"), col="DUST", a=(0.45, 0.05, 0.6), sec=True),
    ]),
    E("HIKOTSU_TAIHO_CHARGE", 20, "MEDIUM", "HIKOTSU_RED", doc="a red orb charging in the snake's jaws", layers=[
        P(t=(0, 18), rate=2.5, spr="MOTE", fr="rand", shape=("sphere", 1.6, 2.4), attract=0.045, drag=0.8, life=10,
          size=(0.1, 0.04, "LINEAR"), col=("$c", "WHITE"), a=(0.9, 0.2, 0.1), glow=True),
        hot(0, 1.0, 22),
        M("ring", t=0, r=(2.6, 0.5), w=0.16, life=10, ease="IN_CUBIC", normal=True, col=("$c", "NONE", "NONE"), alpha=0.7),
        M("ring", t=8, r=(2.0, 0.4), w=0.14, life=10, ease="IN_CUBIC", normal=True, col=("$cl", "NONE", "NONE"),
          alpha=0.7, sec=True),
        P(t=(0, 18), every=4, n=4, spr="SHARD", fr="rand", shape=("pring", 1.4, 1.4), even=30, orbit=(0.2, -0.05, 0),
          life=8, size=(0.09, 0.05, "LINEAR"), col="WHITE", a=(0.9, 0.2, 0.3), roll=(True, 0, 0.3), sec=True),
        P(t=(18, 19), spr="GLOW", fr=1, life=3, size=(1.3, 0.35, "IN_CUBIC"), col="$core", a=(1, 0, 0.3), glow=True),
    ]),
    E("HIKOTSU_TAIHO_BEAM", 26, "LARGE", "HIKOTSU_RED", doc="a red beam (direction length = range)",
      shake=(1.1, 14, 14, False), layers=[
        M("beam", t=0, w=0.95, life=22, grow=2, col=("$c", "WHITE", "$cd"), band="NOISE", scroll=1.6),
        M("flash", t=0, r=(10, 10), col=("$c", "NONE", "NONE"), alpha=0.25, life=5, reduced=True),
        hot(0, 1.4, 22, grow=False),
        M("ring", t=0, r=(0.4, 2.6), w=0.3, life=10, normal=True, col=("$cl", "NONE", "NONE"), alpha=0.8),
        flash(1, 2.2, col="$cl", end=True),
        M("ring", t=1, r=(0.5, 4.0), w=0.5, life=14, normal=True, col=("$c", "NONE", "$cd"), alpha=0.9,
          at=(0, 0, 0)),
        P(t=(1, 18), every=2, n=3, spr="EMBER", fr="age", shape=("sphere", 0, 0.5), end=True, v=(0.15, 0.35),
          vu=0.05, drag=0.88, life=(14, 20), size=(0.08, 0.03, "LINEAR"), col=("WHITE", "$c"), a=(1, 0, 0.5),
          glow=True, sec=True),
        P(t=(0, 20), every=2, n=2, spr="SPARK", fr="rand", shape=("line", 0.3, 0.6), l=(0, -1), vj=0.05,
          drag=0.85, life=(5, 8), size=(0.1, 0.04, "LINEAR"), col=("WHITE", "$c"), a=(1, 0, 0.5), glow=True,
          fc="vel", sec=True),
    ]),
    E("FLAME_WAVE_TRAIL", 12, "MEDIUM", "FIRE_ORANGE", moving=True, doc="a sheet of fire behind the crescent", layers=[
        M("ribbon", t=0, w=0.9, points=8, normal=True, band="FLAME", scroll=0.9, col=("$c", "FIRE_WHITE", "FIRE_DARK"),
          alpha=0.95),
        P(t=(0, 12), rate=2, spr="FLAME", fr="age", shape=("box", 0, 0.9), h=(-0.3, 0.3), vu=(0.04, 0.08),
          drag=0.92, life=(10, 14), size=(0.3, 0.12, "LINEAR"), col=("FIRE_WHITE", "$c"), a=(0.95, 0.05, 0.4),
          glow=True),
        P(t=(0, 12), rate=0.8, spr="EMBER", fr="age", shape=("sphere", 0.1, 0.8), vj=0.03, vu=0.04, curl=0.5,
          life=(14, 22), size=(0.06, 0.03, "LINEAR"), col=("FIRE_WHITE", "FIRE_RED"), a=(1, 0, 0.5), glow=True,
          sec=True),
        P(t=(0, 12), rate=0.4, spr="DUST", fr="age", shape=("sphere", 0.1, 0.5), vu=0.04, drag=0.95, life=(22, 30),
          size=(0.4, 0.9, "OUT_CUBIC"), col="SMOKE", a=(0.35, 0.1, 0.6), sec=True),
    ]),
    E("KYOKUJITSUJIN", 32, "LARGE", "FIRE_ORANGE", doc="one enormous slash of fire", shake=(1.2, 16, 14, False), layers=[
        # anticipation: heat drawn into the blade
        P(t=(0, 3), n=6, spr="EMBER", fr="age", shape=("sphere", 1.5, 2.5), at=(0.4, 1.2, 0.4), attract=0.12,
          drag=0.75, life=4, size=(0.08, 0.04, "LINEAR"), col=("FIRE_WHITE", "$c"), a=(1, 0.2, 0.1), glow=True),
        M("flash", t=3, r=(14, 14), col=("FIRE_ORANGE", "NONE", "NONE"), alpha=0.3, life=6, reduced=True),
        M("arc", t=3, r=(6.0, 6.0), w=1.7, span=170, sweep=4, life=22, at=(0, 1.0, 0), roll=(8, 0),
          col=("$c", "FIRE_WHITE", "FIRE_DARK")),
        M("arc", t=4, r=(5.0, 5.0), w=0.8, span=160, sweep=4, life=18, at=(0, 1.2, 0), roll=(14, 0),
          col=("FIRE_RED", "FIRE_WHITE", "NONE"), alpha=0.75),
        P(t=(4, 12), n=8, spr="FLAME", fr="age", shape=("cone", 2.5, 6.0), cone=80, at=(0, 0.8, 0), vu=(0.05, 0.12),
          drag=0.9, life=(14, 20), size=(0.5, 0.2, "LINEAR"), col=("FIRE_WHITE", "$c"), a=(1, 0.05, 0.4), glow=True),
        P(t=(4, 10), n=6, spr="EMBER", fr="age", shape=("cone", 1.0, 5.0), cone=80, vf=(0.2, 0.4), vu=(0.05, 0.15),
          grav=0.01, drag=0.9, life=(20, 30), size=(0.08, 0.03, "LINEAR"), col=("FIRE_WHITE", "FIRE_RED"),
          a=(1, 0, 0.5), glow=True, sec=True),
        P(t=(8, 20), rate=1, spr="DUST", fr="age", shape=("cone", 2.0, 5.5), cone=80, vu=0.05, drag=0.95,
          life=(26, 34), size=(0.6, 1.4, "OUT_CUBIC"), col="SMOKE", a=(0.4, 0.1, 0.6), sec=True),
        decal(5, 2.4, "scorch", at=(0, 0, 3), life=120),
        decal(6, 2.4, "scorch", at=(3, 0, 1.5), life=120),
        decal(6, 2.4, "scorch", at=(-3, 0, 1.5), life=120),
    ]),
    E("ZANKA_HEAT", 20, "MEDIUM", "FIRE_ORANGE", loop=True, doc="heat shimmer and embers, no flame", layers=[
        P(t=(0, 20), rate=1.2, spr="EMBER", fr="age", shape=("ring", 0.3, 0.7), h=(0, 1.8), vu=(0.03, 0.06),
          curl=0.5, life=(20, 30), size=(0.09, 0.03, "LINEAR"), col=("FIRE_WHITE", "FIRE_RED"), a=(0.95, 0.05, 0.5),
          glow=True, noFirst=True),
        P(t=(0, 20), rate=0.25, spr="STREAK", fr=1, shape=("ring", 0.2, 0.6), h=(0.2, 1.8), vu=(0.03, 0.05),
          curl=0.8, life=(12, 18), size=(0.4, 0.2, "LINEAR"), col=("FIRE_WHITE", "$c"), a=(0.25, 0.2, 0.5),
          glow=True, fc="y", sec=True, noFirst=True),
        P(t=(0, 20), rate=0.15, spr="EMBER", fr="age", shape=("ring", 0.5, 0.8), h=(0, 0.6), vu=(0.03, 0.05),
          curl=0.5, life=(16, 22), size=(0.05, 0.03, "LINEAR"), col=("FIRE_WHITE", "FIRE_RED"), a=(0.7, 0.05, 0.5),
          glow=True, onlyFirst=True),
    ]),
    E("SHINSO_EXTEND", 8, "MEDIUM", "SHINSO_WHITE", doc="an instant white line along the direction (length = reach)",
      layers=[
        M("beam", t=0, w=0.11, life=5, grow=1, col=("$c", "WHITE", "NONE"), band="SOFT", scroll=0),
        M("beam", t=0, w=0.05, life=3, grow=1, col=("WHITE", "WHITE", "NONE"), band="SOFT", scroll=0, sec=True),
        flash(0, 0.9, col="WHITE", end=True),
        sparks(0, 5, col=("WHITE", "$c"), end=True, speed=(0.15, 0.35), sec=False),
        P(t=(0, 2), n=5, spr="STREAK", fr=1, shape=("line", 0, 0.08), l=(0, -1), fc="dir", vf=0.3, drag=0.7,
          life=(3, 5), size=(0.4, 0.2, "LINEAR"), col="WHITE", a=(0.8, 0, 0.6), glow=True, sec=True),
    ]),
    E("NAKE_IMPACT", 20, "MEDIUM", "BENI_CRIMSON", doc="a crimson blast", shake=(0.8, 10, 10, False), layers=[
        flash(0, 1.6, col="$cl"),
        hot(0, 1.6, 9, grow=False, shrink=True),
        M("ring", t=0, r=(0.3, 3.0), w=0.45, life=11, normal=True, col=("$cl", "NONE", "$cd"), alpha=0.9),
        ground_ring(0, (0.3, 3.2), w=0.5, life=12, lead="$c", trail="$cd"),
        P(t=(0, 2), n=8, spr="EMBER", fr="age", shape=("sphere", 0, 0.2), v=(0.2, 0.45), vu=0.04, drag=0.88,
          life=(16, 24), size=(0.07, 0.03, "LINEAR"), col=("WHITE", "$c"), a=(1, 0, 0.5), glow=True, sec=True),
        P(t=(2, 10), rate=0.8, spr="DUST", fr="age", shape=("sphere", 0.2, 0.8), vu=0.03, drag=0.95, life=(24, 30),
          size=(0.4, 1.0, "OUT_CUBIC"), col="BENI_MIST", a=(0.4, 0.1, 0.6), sec=True),
        decal(1, 1.6, "scorch", life=80),
    ]),
    E("BLOOD_MIST_SHIELD", 32, "MEDIUM", "BENI_MIST", doc="a dome of crimson mist around the wielder", layers=[
        P(t=(0, 12), n=4, spr="DUST", fr="age", shape=("sphere", 1.3, 1.5), at=(0, 1.0, 0), orbit=(0.05, 0, 0.004),
          life=(22, 28), size=(0.45, 0.8, "OUT_CUBIC"), col=("$c", "BANKAI_BLACK"), a=(0.55, 0.15, 0.5),
          roll=(True, 0, 0.02), follow=False),
        P(t=(0, 20), rate=1.5, spr="MOTE", fr=0, shape=("sphere", 1.2, 1.5), at=(0, 1.0, 0), orbit=(0.08, 0, 0),
          life=(10, 16), size=(0.08, 0.04, "LINEAR"), col=("BENI_CRIMSON", "$c"), a=(0.85, 0.1, 0.5), glow=True),
        M("ring", t=0, r=(0.4, 1.6), w=0.2, life=12, col=("BENI_CRIMSON", "NONE", "BENI_MIST"), alpha=0.8,
          ground=True),
        flash(0, 1.0, col="BENI_CRIMSON", at=(0, 1.0, 0), star=False),
    ]),
    E("RESTRUCTURE", 40, "LARGE", "BENI_CRIMSON", doc="crimson stitches closing, then a healing glow", layers=[
        ground_ring(0, (6.0, 0.6), w=0.35, life=12, ease="IN_CUBIC", lead="BENI_CRIMSON", trail="NONE", alpha=0.7),
        P(t=(0, 10), n=3, spr="STITCH", fr="rand", shape=("sphere", 1.2, 1.8), at=(0, 1.0, 0), attract=0.05,
          drag=0.82, life=(10, 12), size=(0.16, 0.08, "IN_CUBIC"), col=("$c", "WHITE"), a=(1, 0.1, 0.3), glow=True,
          roll=(True, 0, 0.1)),
        P(t=(10, 22), every=3, n=2, spr="STITCH", fr=1, shape=("ring", 0.35, 0.45), h=(0.4, 1.6), life=10,
          size=(0.16, 0.16, "LINEAR"), col="$c", a=(1, 0.1, 0.6), glow=True, fc="y", follow=True),
        hot(12, 1.4, 18, at=(0, 1.0, 0), col="HEAL_GOLD", grow=True),
        P(t=(12, 36), rate=1.5, spr="MOTE", fr="rand", shape=("ring", 0.2, 0.6), h=(0, 1.8), vu=(0.04, 0.08),
          life=(18, 26), size=(0.07, 0.03, "LINEAR"), col=("HEAL_GOLD", "WHITE"), a=(0.95, 0.1, 0.5), glow=True),
        ground_ring(12, (0.5, 6.0), w=0.5, life=16, lead="HEAL_GOLD", trail="NONE", alpha=0.7),
    ]),
    E("HOMONKA_MARK", 26, "SMALL", "SUZU_GOLD", doc="the hornet crest stamps onto the target", layers=[
        P(t=(0, 1), spr="CREST", life=26, size=(0.9, 0.32, "OUT_BACK"), col="SUZU_DARK", a=(0.85, 0.05, 0.35)),
        P(t=(0, 1), spr="CREST", life=26, size=(0.85, 0.3, "OUT_BACK"), col="$c", a=(0.95, 0.05, 0.35), glow=True),
        P(t=(2, 3), spr="GLOW", fr=1, life=3, size=(0.5, 0.6, "LINEAR"), col="WHITE", a=(0.9, 0, 0.6), glow=True,
          reduced=True),
        M("ring", t=2, r=(0.2, 0.9), w=0.08, life=8, col=("$c", "NONE", "NONE"), alpha=0.8, normal=True),
    ]),
    E("HOMONKA_TRIGGER", 16, "MEDIUM", "SUZU_GOLD", doc="the crest flares and bursts: death in two steps",
      shake=(0.6, 8, 8, False), layers=[
        P(t=(0, 1), spr="CREST", life=8, size=(0.35, 1.3, "OUT_CUBIC"), col="$c", a=(1, 0, 0.6), glow=True),
        flash(0, 1.4, col="WHITE"),
        P(t=(0, 2), n=4, spr="BOLT", fr="rand", shape=("sphere", 0.2, 0.6), life=(3, 5), size=(0.35, 0.3, "LINEAR"),
          col=("WHITE", "$c"), a=(1, 0, 0.5), glow=True, roll=(True, 0, 0)),
        sparks(0, 10, col=("WHITE", "$c"), speed=(0.25, 0.5), sec=False),
        M("ring", t=0, r=(0.3, 2.2), w=0.25, life=9, normal=True, col=("$cl", "NONE", "SUZU_DARK"), alpha=0.9),
    ]),
    E("RAIKOBEN_TRAIL", 12, "MEDIUM", "SUZU_GOLD", moving=True, doc="a missile's gold exhaust and smoke", layers=[
        M("ribbon", t=0, w=0.4, points=12, band="NOISE", scroll=1.5, col=("$c", "WHITE", "SMOKE"), alpha=0.95),
        P(t=(0, 12), rate=1.2, spr="DUST", fr="age", shape=("sphere", 0, 0.3), vj=0.02, vu=0.01, drag=0.95,
          life=(26, 34), size=(0.4, 1.1, "OUT_CUBIC"), col="SMOKE", a=(0.5, 0.05, 0.6), roll=(True, 0, 0.02)),
        P(t=(0, 12), every=3, spr="BOLT", fr="rand", shape=("sphere", 0.2, 0.5), life=3, size=(0.3, 0.3, "LINEAR"),
          col=("WHITE", "$c"), a=(1, 0, 0.5), glow=True, roll=(True, 0, 0), sec=True),
    ]),
    E("RAIKOBEN_EXPLOSION", 44, "LARGE", "SUZU_GOLD", doc="a huge blast, no block damage", shake=(2.0, 32, 30, False),
      layers=[
        M("flash", t=0, r=(24, 24), col=("FIRE_WHITE", "NONE", "NONE"), alpha=0.7, life=12, reduced=True),
        flash(0, 4.5, col="FIRE_WHITE"),
        hot(0, 4.5, 14, grow=True, ease="OUT_QUART"),
        M("ring", t=0, r=(0.5, 7.0), w=1.0, life=14, normal=True, col=("$cl", "NONE", "SMOKE"), alpha=0.95),
        ground_ring(0, (1.0, 10.0), w=1.4, life=20, lead="$c", trail="SMOKE"),
        ground_ring(4, (1.5, 13.0), w=0.6, life=22, lead="FIRE_WHITE", trail="NONE", alpha=0.6, sec=True),
        P(t=(0, 4), n=4, spr="BOLT", fr="rand", shape=("sphere", 1.0, 4.0), life=(3, 5), size=(0.8, 0.6, "LINEAR"),
          col=("WHITE", "$c"), a=(1, 0, 0.5), glow=True, roll=(True, 0, 0)),
        P(t=(0, 2), n=14, spr="EMBER", fr="age", shape=("sphere", 0, 0.5), v=(0.35, 0.8), vu=0.1, grav=0.012,
          drag=0.9, life=(26, 40), size=(0.1, 0.04, "LINEAR"), col=("FIRE_WHITE", "FIRE_RED"), a=(1, 0, 0.5),
          glow=True),
        P(t=(2, 24), rate=2, spr="DUST", fr="age", shape=("sphere", 0.5, 3.5), vu=(0.04, 0.09), drag=0.95,
          life=(34, 50), size=(0.8, 2.0, "OUT_CUBIC"), col="SMOKE", a=(0.55, 0.1, 0.6), roll=(True, 0, 0.02),
          sec=True),
        decal(1, 4.0, "scorch", life=160),
        decal(2, 3.0, "crack", col="BANKAI_BLACK", life=160),
    ]),
    E("ICE_WINGS", 20, "MEDIUM", "ICE_CYAN", loop=True,
      doc="Daiguren Hyorinmaru: two ice wings unfold from the back, an ice tail hangs behind, three ice flowers float "
          "over the shoulders; frost drifts off them",
      layers=[
        # Body planes (FACE_BODY): local +X of the quad is the body's LEFT, and the sprites are right wings with the
        # root at the texture's left, so the right wing (x > 0) is flipped and turned +yaw; the left one is not.
        # ---- opening, first cycle only: a frost burst at the back and the wings unfolding over 8 ticks
        P(t=(0, 1), once=True, spr="GLOW", fr=1, at=(0, 1.4, -0.3), life=6, size=(0.35, 0.7, "OUT_CUBIC"),
          col="ICE_WHITE", a=(0.8, 0, 0.6), glow=True, reduced=True, noFirst=True),
        P(t=(0, 2), once=True, n=4, spr="FLAKE", fr="rand", shape=("box", 0.1, 0.55), h=(1.1, 1.8), l=(-0.45, -0.2),
          v=(0.08, 0.16), vu=(0.02, 0.06), grav=0.01, drag=0.9, life=(14, 20), size=(0.08, 0.04, "LINEAR"),
          col=("WHITE", "ICE_CYAN"), a=(1, 0, 0.5), glow=True, roll=(True, 0, 0.2), sec=True, noFirst=True),
        P(t=(0, 1), once=True, spr="ICEWING", fr=("open", 8), body=28, flip=True, at=(0.6, 1.45, -0.35), life=22,
          size=(0.95, 0.95, "LINEAR"), col=("ICE_WHITE", "ICE_CYAN"), a=(0.7, 0.04, 0.08), glow=True, noFirst=True),
        P(t=(0, 1), once=True, spr="ICEWING", fr=("open", 8), body=-28, at=(-0.6, 1.45, -0.35), life=22,
          size=(0.95, 0.95, "LINEAR"), col=("ICE_WHITE", "ICE_CYAN"), a=(0.7, 0.04, 0.08), glow=True, noFirst=True),
        P(t=(0, 1), once=True, spr="ICEWING", fr=("open", 8), body=28, flip=True, at=(0.62, 1.45, -0.37), life=22,
          size=(1.02, 1.02, "LINEAR"), col="ICE_DEEP", a=(0.3, 0.04, 0.08), noFirst=True, sec=True),
        P(t=(0, 1), once=True, spr="ICEWING", fr=("open", 8), body=-28, at=(-0.62, 1.45, -0.37), life=22,
          size=(1.02, 1.02, "LINEAR"), col="ICE_DEEP", a=(0.3, 0.04, 0.08), noFirst=True, sec=True),
        # ---- held open: the spread wings (glowing body over a deep alpha-blended rim so they read on snow and sky)
        P(t=(0, 1), later=True, spr="ICEWING", fr=3, body=28, flip=True, at=(0.6, 1.45, -0.35), life=22,
          size=(0.95, 0.95, "LINEAR"), col="ICE_CYAN", a=(0.7, 0.08, 0.08), glow=True, noFirst=True),
        P(t=(0, 1), later=True, spr="ICEWING", fr=3, body=-28, at=(-0.6, 1.45, -0.35), life=22,
          size=(0.95, 0.95, "LINEAR"), col="ICE_CYAN", a=(0.7, 0.08, 0.08), glow=True, noFirst=True),
        P(t=(0, 1), later=True, spr="ICEWING", fr=3, body=28, flip=True, at=(0.62, 1.45, -0.37), life=22,
          size=(1.02, 1.02, "LINEAR"), col="ICE_DEEP", a=(0.3, 0.08, 0.08), noFirst=True, sec=True),
        P(t=(0, 1), later=True, spr="ICEWING", fr=3, body=-28, at=(-0.62, 1.45, -0.37), life=22,
          size=(1.02, 1.02, "LINEAR"), col="ICE_DEEP", a=(0.3, 0.08, 0.08), noFirst=True, sec=True),
        # ---- the tail: crossed planes from the small of the back, root at y 1.0. Side plane (body 90, local +X =
        # forward) rolled -45 so it slopes back and down to the ground; back plane hangs straight down.
        P(t=(0, 1), once=True, spr="WING", fr=2, body=90, at=(0, 0.54, -0.71), roll=(False, -45, 0), life=22,
          size=(0.65, 0.65, "LINEAR"), col=("ICE_WHITE", "ICE_CYAN"), a=(0.7, 0.35, 0.08), glow=True, noFirst=True),
        P(t=(0, 1), once=True, spr="WING", fr=2, body=0, at=(0, 0.54, -0.5), life=22, size=(0.46, 0.46, "LINEAR"),
          col=("ICE_WHITE", "ICE_CYAN"), a=(0.7, 0.35, 0.08), glow=True, noFirst=True),
        P(t=(0, 1), later=True, spr="WING", fr=2, body=90, at=(0, 0.54, -0.71), roll=(False, -45, 0), life=22,
          size=(0.65, 0.65, "LINEAR"), col="ICE_CYAN", a=(0.7, 0.08, 0.08), glow=True, noFirst=True),
        P(t=(0, 1), later=True, spr="WING", fr=2, body=0, at=(0, 0.54, -0.5), life=22, size=(0.46, 0.46, "LINEAR"),
          col="ICE_CYAN", a=(0.7, 0.08, 0.08), glow=True, noFirst=True),
        # ---- the three ice flowers (four purple diamond petals each) floating in an arc over the shoulders
        P(t=(0, 1), spr="WING", fr=3, body=0, at=(0.42, 1.98, -0.55), life=22, size=(0.13, 0.13, "LINEAR"),
          col="ICE_LOTUS", a=(0.85, 0.08, 0.08), glow=True, noFirst=True, sec=True),
        P(t=(0, 1), spr="WING", fr=3, body=0, at=(0, 2.14, -0.6), life=22, size=(0.13, 0.13, "LINEAR"),
          col="ICE_LOTUS", a=(0.85, 0.08, 0.08), glow=True, noFirst=True, sec=True),
        P(t=(0, 1), spr="WING", fr=3, body=0, at=(-0.42, 1.98, -0.55), life=22, size=(0.13, 0.13, "LINEAR"),
          col="ICE_LOTUS", a=(0.85, 0.08, 0.08), glow=True, noFirst=True, sec=True),
        # ---- frost drifting off the wings and the tail
        P(t=(0, 20), rate=0.35, spr="FLAKE", fr="rand", shape=("box", 0.3, 1.3), h=(0.9, 1.9), l=(-0.6, -0.2),
          grav=0.006, drag=0.95, life=(16, 24), size=(0.07, 0.04, "LINEAR"), col=("WHITE", "ICE_CYAN"),
          a=(0.9, 0.1, 0.5), glow=True, roll=(True, 0, 0.2), sec=True),
        P(t=(0, 20), rate=0.15, spr="MOTE", fr=2, shape=("box", 0, 0.15), h=(0.1, 0.9), l=(-1.0, -0.4), vu=0.004,
          drag=0.95, life=(14, 20), size=(0.05, 0.02, "LINEAR"), col=("WHITE", "ICE_CYAN"), a=(0.85, 0.1, 0.5),
          glow=True, sec=True),
    ]),
    E("NAME_SLIP", 34, "SMALL", "SHIKAI_BLUE", doc="the slip burns away and its name becomes a sword", layers=[
        P(t=(0, 1), spr="PAPER", fr="age", life=22, size=(0.4, 0.4, "LINEAR"), col="WHITE", a=(1, 0, 0.1)),
        P(t=(2, 20), every=2, spr="EMBER", fr="age", shape=("sphere", 0, 0.2), vu=(0.03, 0.06), curl=0.4,
          life=(12, 18), size=(0.05, 0.02, "LINEAR"), col=("FIRE_WHITE", "FIRE_ORANGE"), a=(1, 0, 0.5), glow=True),
        P(t=(10, 20), every=2, spr="MOTE", fr="rand", shape=("pring", 0.8, 1.0), attract=0.08, drag=0.8, life=8,
          size=(0.06, 0.03, "LINEAR"), col=("$cl", "WHITE"), a=(0.9, 0.2, 0.2), glow=True),
        flash(22, 0.8, col="$cl", star=True),
        P(t=(22, 23), spr="SWORD", life=14, size=(0.1, 0.6, "OUT_BACK"), col=("WHITE", "$c"), a=(1, 0, 0.5),
          glow=True),
    ]),

    # ==================================================================================== world
    E("DANGAI_KORYU", 20, "MEDIUM", "KORYU_PURPLE", loop=True, doc="the Restrictive Current flowing along the walls",
      layers=[
        P(t=(0, 20), rate=0.55, spr="STREAK", fr=1, shape=("box", 3.4, 4.4), h=(0, 7.5), l=(-12, 14),
          vf=(-0.45, -0.25), life=(14, 20), size=(0.6, 0.3, "LINEAR"), col=("$c", "KORYU_DARK"),
          a=(0.55, 0.2, 0.4), glow=True, fc="dir"),
        P(t=(0, 20), rate=0.3, spr="DUST", fr="age", shape=("box", 3.8, 4.6), h=(0, 8), l=(-10, 12),
          vf=(-0.2, -0.1), life=(26, 34), size=(0.8, 1.4, "OUT_CUBIC"), col="KORYU_DARK", a=(0.5, 0.2, 0.5),
          roll=(True, 0, 0.02)),
        P(t=(0, 20), rate=0.2, spr="MOTE", fr="rand", shape=("box", 0, 4), h=(0.2, 7.5), l=(-8, 10),
          vf=(-0.15, -0.05), life=(20, 30), size=(0.06, 0.03, "LINEAR"), col=("$c", "WHITE"), a=(0.8, 0.2, 0.5),
          glow=True, sec=True),
    ]),
    E("KOTOTSU_APPROACH", 40, "LARGE", "KORYU_DARK", doc="the Cleaner's churning wall and headlight (direction = its travel)",
      shake=(0.6, 24, 30, False), layers=[
        P(t=(0, 40), rate=3, spr="DUST", fr="age", shape=("box", 0, 4.4), h=(0, 8), l=(-1, 0.5), vf=(0.1, 0.25),
          vj=0.04, drag=0.95, life=(16, 24), size=(0.9, 1.8, "OUT_CUBIC"), col=("KORYU_DARK", "BANKAI_BLACK"),
          a=(0.75, 0.15, 0.5), roll=(True, 0, 0.05)),
        P(t=(0, 40), rate=1.2, spr="STREAK", fr=1, shape=("box", 0, 4.4), h=(0, 8), l=(0, 1), vf=(0.4, 0.7),
          life=(8, 12), size=(0.6, 0.3, "LINEAR"), col=("KORYU_PURPLE", "KOTOTSU_LIGHT"), a=(0.7, 0.2, 0.4), glow=True, fc="dir"),
        P(t=(0, 1), spr="GLOW", fr=1, at=(0, 4, 0.8), life=40, size=(2.2, 2.4, "LINEAR"), col="KOTOTSU_LIGHT",
          a=(0.9, 0.1, 0.2), glow=True),
        P(t=(0, 1), spr="GLOW", fr=0, at=(0, 4, 0.8), life=40, size=(4.0, 4.4, "LINEAR"), col="KORYU_PURPLE",
          a=(0.5, 0.1, 0.2), glow=True, sec=True),
    ]),
    E("CANNON_CHARGE", 60, "LARGE", "PURIFY_GOLD", doc="the cannonball barrier forming around the riders (3 s)",
      shake=(0.35, 8, 60, False), layers=[
        P(t=(0, 50), rate=3, spr="MOTE", fr="rand", shape=("sphere", 2.2, 2.4), at=(0, 1.2, 0), orbit=(0.08, 0, 0),
          life=(10, 16), size=(0.08, 0.04, "LINEAR"), col=("$c", "WHITE"), a=(0.9, 0.1, 0.5), glow=True),
        hot(0, 2.6, 60, at=(0, 1.2, 0), ease="OUT_CUBIC", alpha=0.45),
        M("ring", t=0, r=(0.5, 3.0), w=0.3, life=20, ground=True, col=("$c", "NONE", "NONE"), alpha=0.7),
        M("ring", t=20, r=(0.5, 3.0), w=0.3, life=20, ground=True, col=("$c", "NONE", "NONE"), alpha=0.7, sec=True),
        M("ring", t=40, r=(0.5, 3.0), w=0.3, life=20, ground=True, col=("$c", "NONE", "NONE"), alpha=0.7, sec=True),
        P(t=(0, 58), rate=0.8, spr="STREAK", fr=1, shape=("ring", 1.5, 2.6), ground=True, vu=(0.25, 0.4),
          life=(8, 12), size=(0.4, 0.2, "LINEAR"), col=("WHITE", "$c"), a=(0.7, 0.1, 0.5), glow=True, fc="vel",
          sec=True),
    ]),
    E("CANNON_FIRE", 30, "LARGE", "PURIFY_GOLD", doc="the launch: a column of light skyward", shake=(1.4, 16, 20, False),
      layers=[
        M("flash", t=0, r=(10, 10), col=("PURIFY_WHITE", "NONE", "NONE"), alpha=0.6, life=10, reduced=True),
        flash(0, 3.0, col="PURIFY_WHITE", at=(0, 1.2, 0)),
        M("beam", t=0, len=40, w=2.0, life=26, grow=2, vertical=True, col=("$c", "WHITE", "NONE"), band="NOISE",
          scroll=-3.0),
        ground_ring(0, (1.0, 9.0), w=1.2, life=18, lead="$cl", trail="DUST"),
        dust_ring(0, 24, r=1.2, speed=(0.45, 0.7), size=(0.6, 1.6), sec=False),
        P(t=(0, 8), n=4, spr="STREAK", fr=1, shape=("ring", 0.5, 2.0), vu=(0.8, 1.4), life=(8, 12),
          size=(0.6, 0.3, "LINEAR"), col=("WHITE", "$c"), a=(0.9, 0, 0.5), glow=True, fc="vel"),
    ]),
    E("HEALING_SPRING", 40, "MEDIUM", "STEAM", loop=True, doc="steam rising off the hot spring", layers=[
        P(t=(0, 40), rate=0.5, spr="DUST", fr="age", shape=("disc", 0, 2.2), vu=(0.025, 0.045), curl=0.3, drag=0.98,
          life=(34, 46), size=(0.5, 1.2, "OUT_CUBIC"), col="$c", a=(0.3, 0.2, 0.6), roll=(True, 0, 0.01)),
        P(t=(0, 40), rate=0.1, spr="MOTE", fr=2, shape=("disc", 0, 2.0), vu=(0.01, 0.03), life=(16, 24),
          size=(0.06, 0.03, "LINEAR"), col=("HEAL_GOLD", "WHITE"), a=(0.8, 0.2, 0.5), glow=True, sec=True),
    ]),
    E("REFORGE", 40, "LARGE", "FIRE_ORANGE", doc="forge sparks, then the sword flares in its new spirit's colour (color)",
      layers=[
        P(t=(0, 16), n=4, spr="SPARK", fr="rand", shape=("sphere", 0, 0.2), v=(0.1, 0.3), vu=(0.2, 0.4), grav=0.04,
          drag=0.92, life=(10, 16), size=(0.12, 0.04, "LINEAR"), col=("FIRE_WHITE", "FIRE_ORANGE"), a=(1, 0, 0.5),
          glow=True, fc="vel"),
        hot(0, 0.9, 18, col="FIRE_ORANGE"),
        flash(18, 1.6, col="$cl"),
        P(t=(18, 19), spr="SWORD", life=22, size=(0.15, 0.8, "OUT_BACK"), col=("WHITE", "$c"), a=(1, 0, 0.5),
          glow=True),
        M("ring", t=18, r=(0.2, 2.5), w=0.25, life=12, col=("$c", "NONE", "NONE"), alpha=0.8, normal=True),
        ground_ring(18, (0.3, 3.0), w=0.4, life=14, lead="$c", trail="NONE"),
        P(t=(18, 19), n=14, spr="STREAK", fr=1, shape=("sphere", 0, 0.05), v=(0.2, 0.32), drag=0.85, life=(12, 16),
          size=(0.3, 0.1, "LINEAR"), col=("WHITE", "$c"), a=(0.8, 0, 0.6), glow=True, fc="vel", sec=True),
    ]),

    # ==================================================================================== pressure and paths
    E("PRESSURE_CRUSH", 20, "MEDIUM", "SHIKAI_BLUE", doc="downward streaks on a player being crushed (+ vignette pulse)",
      layers=[
        M("press", t=0, r=(2.0, 2.0), w=2, life=20),
        P(t=(0, 16), n=3, spr="STREAK", fr=1, shape=("ring", 0.3, 1.1), h=(2.6, 3.4), vu=(-0.45, -0.3), life=(6, 9),
          size=(0.5, 0.3, "LINEAR"), col=("$c", "$cd"), a=(0.7, 0.1, 0.5), glow=True, fc="vel"),
        P(t=(0, 16), every=2, n=2, spr="STREAK", fr=1, shape=("ring", 0.4, 1.2), h=(2.4, 3.2), vu=(-0.4, -0.3),
          life=(6, 9), size=(0.55, 0.35, "LINEAR"), col="$cd", a=(0.5, 0.1, 0.5), fc="vel", sec=True),
        M("ring", t=0, r=(1.8, 0.4), w=0.25, life=10, ease="IN_CUBIC", ground=True, col=("$c", "NONE", "$cd"), alpha=0.7),
        dust_ring(2, 8, r=0.4, speed=(0.15, 0.25), size=(0.25, 0.6), alpha=0.45),
        decal(2, 1.4, "crack", col="BANKAI_BLACK", life=60),
    ]),
    E("QUINCY_ARROW_TRAIL", 12, "MEDIUM", "QUINCY_BLUE", moving=True,
      doc="Heilig Pfeil in flight: a hard white arrowhead over a blue-white bloom, a blue streak behind it shedding "
          "motes", layers=[
        M("ribbon", t=0, w=0.15, points=6, band="SOFT", scroll=0, col=("$c", "WHITE", "NONE"), alpha=0.95),
        # the head: a white streak pointing along the flight and a blue bloom round it
        P(t=(0, 12), n=1, spr="STREAK", fr=1, fc="dir", life=2, size=(0.42, 0.36, "LINEAR"), col=("WHITE", "$cl"),
          a=(1, 0, 0.4), glow=True, follow=True),
        P(t=(0, 12), every=2, n=1, spr="GLOW", fr=0, life=3, size=(0.34, 0.14, "IN_CUBIC"), col="$c",
          a=(0.75, 0, 0.6), glow=True),
        P(t=(0, 12), rate=0.9, spr="MOTE", fr="rand", shape=("sphere", 0, 0.1), vj=0.01, life=(6, 10),
          size=(0.06, 0.02, "LINEAR"), col=("WHITE", "$c"), a=(0.9, 0, 0.5), glow=True, sec=True),
    ]),
    E("LICHT_REGEN", 22, "LARGE", "QUINCY_BLUE", doc="a volley of arrows in a cone", fov=(0.04, 8, True), layers=[
        hot(0, 0.9, 10, grow=False, shrink=True),
        M("ring", t=0, r=(0.3, 1.8), w=0.12, life=10, normal=True, col=("$cl", "NONE", "NONE"), alpha=0.9),
        M("ring", t=0, r=(0.2, 1.1), w=0.08, life=8, normal=True, col=("WHITE", "NONE", "NONE"), alpha=0.7, sec=True),
        P(t=(0, 8), n=2, spr="STREAK", fr=1, shape=("cone", 0.2, 0.6), cone=18, vf=(1.3, 1.7), life=(8, 12),
          size=(0.55, 0.45, "LINEAR"), col=("WHITE", "$c"), a=(1, 0, 0.4), glow=True, fc="vel"),
        P(t=(0, 8), n=2, spr="MOTE", fr=2, shape=("cone", 0.3, 1.5), cone=18, vf=(0.9, 1.2), drag=0.9, life=(6, 10),
          size=(0.07, 0.03, "LINEAR"), col=("WHITE", "$c"), a=(1, 0, 0.5), glow=True, sec=True),
    ]),
    E("VOLLSTANDIG_WINGS", 20, "MEDIUM", "QUINCY_WHITE", loop=True, doc="wings of light and a halo", layers=[
        # right wing flipped and turned +yaw, left wing plain (see ICE_WINGS for the body-plane convention)
        P(t=(0, 1), spr="WING", fr=0, body=22, flip=True, at=(0.65, 1.5, -0.3), life=22, size=(1.15, 1.15, "LINEAR"),
          col=("$c", "QUINCY_BLUE"), a=(0.7, 0.08, 0.08), glow=True, noFirst=True),
        P(t=(0, 1), spr="WING", fr=0, body=-22, at=(-0.65, 1.5, -0.3), life=22,
          size=(1.15, 1.15, "LINEAR"), col=("$c", "QUINCY_BLUE"), a=(0.7, 0.08, 0.08), glow=True, noFirst=True),
        P(t=(0, 1), spr="RING", fr=1, at=(0, 2.25, 0), fc="flat", follow=True, life=22, size=(0.4, 0.4, "LINEAR"),
          col="$c", a=(0.9, 0.08, 0.08), glow=True, noFirst=True),
        P(t=(0, 20), rate=0.4, spr="MOTE", fr="rand", shape=("box", 0.4, 1.6), h=(0.8, 2.2), l=(-0.6, -0.2),
          vu=(-0.02, -0.005), life=(14, 22), size=(0.06, 0.03, "LINEAR"), col=("WHITE", "$c"), a=(0.9, 0.1, 0.5),
          glow=True, sec=True),
    ]),
    E("BLUT_VENE", 16, "SMALL", "BLUT_BLUE", doc="a flash of veins across the body", layers=[
        P(t=(0, 1), spr="VEIN", fr=0, at=(0, 1.3, 0), follow=True, life=12, size=(0.45, 0.55, "OUT_CUBIC"), col="$c",
          a=(0.85, 0, 0.5), glow=True, nofirst=True),
        P(t=(1, 2), spr="VEIN", fr=1, at=(0, 0.6, 0), follow=True, life=12, size=(0.4, 0.5, "OUT_CUBIC"), col="$c",
          a=(0.75, 0, 0.5), glow=True, nofirst=True),
        P(t=(0, 1), spr="GLOW", fr=0, at=(0, 1.0, 0), follow=True, life=8, size=(0.9, 1.2, "OUT_CUBIC"), col="$c",
          a=(0.35, 0, 0.6), glow=True, sec=True),
    ]),
    E("HIRENKYAKU", 10, "MEDIUM", "QUINCY_BLUE", doc="a flash step riding a Reishi platform", layers=[
        P(t=(0, 1), spr="RING", fr=0, fc="flat", ground=True, life=10, size=(0.6, 0.9, "OUT_CUBIC"), col=("WHITE", "$c"),
          a=(0.9, 0, 0.6), glow=True),
        P(t=(1, 2), spr="RING", fr=0, fc="flat", ground=True, end=True, life=10, size=(0.6, 0.9, "OUT_CUBIC"),
          col=("WHITE", "$c"), a=(0.9, 0, 0.6), glow=True),
        M("lash", t=0, r=(0, 0), w=0.28, life=6, reveal=1, at=(0, 0.2, 0), col=("$c", "WHITE", "NONE"), band="SOFT",
          alpha=0.8),
        P(t=(0, 2), n=6, spr="MOTE", fr="rand", shape=("line", 0, 0.3), l=(0, -1), h=(0.1, 0.4), life=(8, 12),
          size=(0.06, 0.03, "LINEAR"), col=("WHITE", "$c"), a=(0.9, 0, 0.5), glow=True, sec=True),
    ]),
    E("BRINGER_LIGHT", 8, "MEDIUM", "FULLBRING_GREEN", doc="a green flash step", layers=[
        flash(0, 1.1, col="$cl", at=(0, 1, 0)),
        hot(0, 0.9, 6, at=(0, 1, 0), grow=False, shrink=True),
        M("lash", t=0, r=(0, 0), w=0.3, life=5, reveal=1, at=(0, 1.0, 0), col=("$c", "WHITE", "FULLBRING_DARK"),
          band="SOFT", alpha=0.85),
        hot(1, 0.7, 6, at=(0, 1, 0), end=True, grow=False, shrink=True, sec=True),
        P(t=(0, 1), n=8, spr="SPARK", fr="rand", shape=("sphere", 0, 0.3), at=(0, 1, 0), v=(0.15, 0.3), drag=0.85,
          life=(5, 8), size=(0.1, 0.04, "LINEAR"), col=("WHITE", "$c"), a=(1, 0, 0.5), glow=True, fc="vel", sec=True),
    ]),
    E("BRINGER_BLAST", 18, "MEDIUM", "FULLBRING_GREEN", doc="a black-edged green wave", shake=(0.5, 8, 8, True),
      layers=[
        M("arc", t=0, r=(1.8, 1.8), w=0.75, span=140, sweep=3, life=12, at=(0, 1.0, -0.6),
          col=("$c", "WHITE", "FULLBRING_DARK")),
        M("arc", t=2, r=(3.4, 3.4), w=0.55, span=120, sweep=3, life=12, at=(0, 1.0, -0.6),
          col=("$c", "$cl", "FULLBRING_DARK"), alpha=0.8),
        flash(0, 1.0, col="$cl", at=(0, 1, 0.6)),
        P(t=(0, 6), n=3, spr="SPARK", fr="rand", shape=("cone", 0.5, 1.5), cone=55, at=(0, 1, 0), vf=(0.4, 0.7),
          drag=0.88, life=(6, 10), size=(0.12, 0.04, "LINEAR"), col=("WHITE", "$c"), a=(1, 0, 0.5), glow=True,
          fc="vel", sec=True),
        P(t=(1, 5), n=2, spr="DUST", fr="age", shape=("cone", 1.0, 3.0), cone=50, ground=True, vf=(0.2, 0.4),
          drag=0.9, life=(16, 22), size=(0.4, 0.9, "OUT_CUBIC"), col="DUST", a=(0.45, 0.05, 0.6), sec=True),
    ]),
    E("FULLBRING_CLAD", 20, "MEDIUM", "HOLLOW_BONE", loop=True, doc="bone-white armour of light with a green core",
      layers=[
        wisps((0, 20), 0.8, r=0.42, h=(0, 1.8), size=0.26, life=(16, 22), col=("$c", "WHITE"), alpha=0.6,
              nofirst=True),
        P(t=(0, 20), rate=0.25, spr="MOTE", fr="rand", shape=("ring", 0.2, 0.5), h=(0.4, 1.6), vu=(0.02, 0.04),
          life=(14, 20), size=(0.06, 0.03, "LINEAR"), col=("FULLBRING_GREEN", "WHITE"), a=(0.9, 0.1, 0.5),
          glow=True, nofirst=True),
        P(t=(0, 20), rate=0.12, spr="STREAK", fr=1, shape=("ring", 0.5, 0.6), h=(0.2, 1.8), vu=(0.04, 0.06),
          life=(10, 14), size=(0.25, 0.1, "LINEAR"), col="FULLBRING_DARK", a=(0.5, 0.1, 0.5), fc="y", sec=True,
          nofirst=True),
        wisps((0, 20), 0.25, r=0.65, h=(0, 0.8), size=0.18, life=(12, 18), col=("$c", "FULLBRING_GREEN"), alpha=0.3,
              onlyfirst=True),
    ]),
    E("RESURRECCION", 52, "LARGE", "HOLLOW_RED", doc="a boss's release burst (color per boss)",
      shake=(1.8, 32, 26, False), layers=[
        # cocoon of Reiatsu gathers
        P(t=(0, 10), n=6, spr="WISP", fr="age", shape=("sphere", 2.5, 3.5), at=(0, 1.5, 0), attract=0.06, drag=0.8,
          life=(6, 9), size=(0.45, 0.1, "IN_CUBIC"), col=("$c", "$cd"), a=(0.85, 0.1, 0.2), glow=True),
        hot(0, 1.6, 10, at=(0, 1.5, 0), ease="IN_CUBIC"),
        # burst
        M("flash", t=10, r=(24, 24), col=("$cl", "NONE", "NONE"), alpha=0.5, life=10, reduced=True),
        flash(10, 3.5, col="$cl", at=(0, 1.5, 0)),
        M("beam", t=10, len=16, w=2.2, life=30, grow=3, vertical=True, col=("$c", "$core", "$cd"), band="NOISE",
          scroll=-2.2),
        ground_ring(10, (1.0, 11.0), w=1.4, life=22, lead="$c", trail="$cd"),
        ground_ring(14, (1.5, 15.0), w=0.6, life=24, lead="$cl", trail="NONE", alpha=0.6, sec=True),
        P(t=(10, 12), n=10, spr="SHARD", fr="rand", shape=("sphere", 0.3, 1.0), at=(0, 1.5, 0), v=(0.3, 0.6),
          vu=0.1, grav=0.03, drag=0.95, life=(20, 30), size=(0.2, 0.12, "LINEAR"), col="WHITE", a=(1, 0, 0.4),
          roll=(True, 0, 0.4)),
        P(t=(10, 44), rate=1.2, spr="EMBER", fr="age", shape=("ring", 0.5, 2.0), h=(0, 3), vu=(0.04, 0.08),
          curl=0.6, life=(24, 34), size=(0.09, 0.04, "LINEAR"), col=("$cl", "$cd"), a=(1, 0.05, 0.5), glow=True,
          sec=True),
        dust_ring(10, 22, r=1.2, speed=(0.45, 0.7), size=(0.6, 1.6)),
    ]),
    E("DUEL_START", 30, "MEDIUM", "PURIFY_GOLD", doc="two crossed slashes over a sigil", layers=[
        M("arc", t=0, r=(1.3, 1.3), w=0.3, span=120, sweep=3, life=16, at=(0, 1.2, -1.1), roll=(45, 0),
          col=("$c", "WHITE", "NONE")),
        M("arc", t=2, r=(1.3, 1.3), w=0.3, span=120, sweep=3, life=16, at=(0, 1.2, -1.1), roll=(-45, 0),
          col=("BANKAI_CRIMSON", "WHITE", "NONE")),
        flash(4, 1.0, col="WHITE", at=(0, 1.2, 0)),
        decal(0, 3.0, "sigil", col="$c", glow=True, life=30, alpha=0.8, sec=False),
        ground_ring(4, (0.5, 4.0), w=0.35, life=14, lead="$c", trail="NONE"),
        P(t=(4, 24), rate=1, spr="MOTE", fr="rand", shape=("ring", 1.5, 3.0), ground=True, vu=(0.03, 0.06),
          life=(16, 24), size=(0.06, 0.03, "LINEAR"), col=("$c", "WHITE"), a=(0.9, 0.1, 0.5), glow=True, sec=True),
    ]),
    E("DUEL_END", 30, "MEDIUM", "PURIFY_GOLD", doc="the duel settles: a closing ring and falling motes", layers=[
        M("ring", t=0, r=(4.0, 0.3), w=0.3, life=18, ease="IN_CUBIC", ground=True, col=("$c", "NONE", "NONE"), alpha=0.8),
        decal(0, 3.0, "sigil", col="$c", glow=True, life=24, alpha=0.6, sec=False),
        P(t=(0, 16), rate=1.5, spr="MOTE", fr="rand", shape=("disc", 0, 3.0), h=(2.0, 3.0), vu=(-0.06, -0.03),
          life=(18, 26), size=(0.06, 0.03, "LINEAR"), col=("$c", "WHITE"), a=(0.9, 0.1, 0.5), glow=True),
        hot(16, 0.8, 10, at=(0, 0.3, 0), grow=False, shrink=True, sec=True),
    ]),

    # ==================================================================================== pass 3 (requests from other lanes)
    E("SUMMON_COLUMN", 60, "LARGE", "SHIKAI_BLUE",
      doc="the summoning circle: Reishi spirals in and rises as a column of light (3 s), bursting as the summons arrive",
      layers=[
        # the circle wakes: a glowing sigil under the brazier, the 5 x 5 ring drawing in
        decal(0, 2.6, "sigil", col="$c", glow=True, life=72, alpha=0.7, sec=False),
        M("ring", t=0, r=(3.2, 0.8), w=0.3, life=18, ease="IN_CUBIC", ground=True, col=("$cl", "NONE", "$cdeep"),
          alpha=0.8),
        M("ring", t=24, r=(3.0, 0.8), w=0.22, life=18, ease="IN_CUBIC", ground=True, col=("$cl", "NONE", "NONE"),
          alpha=0.55, sec=True),
        # Reishi motes spiralling in from the circle's edge and up into the column
        P(t=(0, 48), rate=1.3, spr="MOTE", fr="rand", shape=("ring", 2.4, 2.9), ground=True, orbit=(0.16, -0.075, 0.05),
          life=(26, 34), size=(0.09, 0.03, "LINEAR"), col=("WHITE", "$c"), a=(0.95, 0.15, 0.4), glow=True),
        # the column (primary): a slow-rising beam with a thin white core
        M("beam", t=2, len=10, w=0.7, life=56, grow=14, vertical=True, col=("$c", "WHITE", "NONE"), band="NOISE",
          scroll=-1.2, alpha=0.75),
        M("beam", t=6, len=12, w=1.0, life=50, grow=16, vertical=True, col=("$cdeep", "$c", "NONE"), band="SOFT",
          scroll=-2.0, alpha=0.3, sec=True),
        # light streaks climbing it, and a base glow that swells as the summons gather
        P(t=(4, 50), every=2, n=2, spr="STREAK", fr=0, shape=("ring", 0.45, 0.6), even=37, at=(0, 0.1, 0),
          vu=(0.3, 0.42), drag=0.94, life=(14, 18), size=(0.3, 0.14, "OUT_CUBIC"), col=("WHITE", "$c"),
          a=(0.75, 0.1, 0.5), glow=True, fc="y"),
        hot(0, 1.0, 58, at=(0, 0.6, 0), alpha=0.55, ease="IN_CUBIC"),
        # arrival: flash, the column flares, a ring rolls out over the circle, motes scatter
        flash(57, 2.0, col="$cl", at=(0, 1.2, 0)),
        M("beam", t=57, len=14, w=1.1, life=10, grow=2, vertical=True, col=("$cl", "WHITE", "NONE"), band="NOISE",
          scroll=-3.0, alpha=0.9),
        ground_ring(57, (0.6, 5.0), w=0.6, life=14),
        P(t=(57, 58), n=12, spr="MOTE", fr=2, shape=("ring", 0.4, 0.6), at=(0, 0.3, 0), v=(0.15, 0.3), vu=(0.05, 0.2),
          drag=0.9, life=(14, 22), size=(0.08, 0.03, "LINEAR"), col=("WHITE", "$c"), a=(1, 0.05, 0.5), glow=True,
          sec=True),
    ]),
    E("SHUNKO_BURST", 18, "MEDIUM", "SHUNKO_WHITE",
      doc="Shunko: white lightning and wind bursting off the shoulders and back, a gust in a cone ahead",
      shake=(0.35, 6, 6, False), layers=[
        # the release: a flash between the shoulder blades
        flash(0, 0.9, col="$c", at=(0, 1.4, -0.2)),
        hot(0, 0.5, 8, at=(0, 1.4, -0.15), col="SHUNKO_BLUE", grow=False, shrink=True),
        # lightning crawling over the shoulders and back (primary): short bolts re-struck every tick
        P(t=(0, 10), n=2, spr="BOLT", fr="rand", shape=("box", 0.18, 0.42), h=(1.15, 1.65), l=(-0.35, -0.05),
          life=(2, 4), size=(0.22, 0.18, "LINEAR"), col=("WHITE", "$c"), a=(0.9, 0, 0.4), glow=True,
          roll=(True, 0, 0)),
        P(t=(0, 8), every=2, n=2, spr="BOLT", fr="rand", shape=("box", 0.3, 0.7), h=(1.3, 2.0), l=(-0.6, -0.2),
          life=(2, 3), size=(0.3, 0.24, "LINEAR"), col=("$c", "SHUNKO_BLUE"), a=(0.8, 0, 0.4), glow=True,
          roll=(True, 0, 0), sec=True),
        P(t=(0, 2), n=3, spr="SPARK", fr="rand", shape=("box", 0.2, 0.4), h=(1.3, 1.5), l=(-0.2, 0), v=(0.08, 0.16),
          vu=(0.12, 0.25), vf=(-0.18, -0.08), grav=0.02, drag=0.88, life=(6, 10), size=(0.12, 0.04, "LINEAR"),
          col=("WHITE", "$c"), a=(1, 0, 0.5), glow=True, fc="vel", sec=True),
        # wind whipping round the body, then the gust ahead
        P(t=(0, 6), n=3, spr="STREAK", fr=1, shape=("ring", 0.55, 0.7), h=(0.4, 1.7), orbit=(0.45, 0.06, 0.02),
          life=(7, 10), size=(0.35, 0.15, "LINEAR"), col=("$c", "SHUNKO_BLUE"), a=(0.7, 0.1, 0.5), glow=True,
          fc="vel"),
        M("arc", t=1, r=(1.8, 1.8), w=0.45, span=110, sweep=2, life=9, at=(0, 1.2, 0.4), col=("$c", "WHITE", "NONE"),
          alpha=0.7),
        M("arc", t=2, r=(3.4, 3.4), w=0.3, span=90, sweep=3, life=10, at=(0, 1.2, 0.4),
          col=("SHUNKO_BLUE", "WHITE", "NONE"), alpha=0.5, sec=True),
        P(t=(1, 4), n=4, spr="STREAK", fr=1, shape=("cone", 0.3, 0.8), cone=30, at=(0, 1.2, 0), vf=(0.55, 0.85),
          drag=0.86, life=(6, 9), size=(0.45, 0.2, "LINEAR"), col=("WHITE", "$c"), a=(0.8, 0, 0.5), glow=True,
          fc="vel"),
        P(t=(1, 4), n=2, spr="DUST", fr="age", shape=("cone", 0.8, 2.2), cone=35, ground=True, vf=(0.25, 0.4),
          drag=0.9, life=(14, 20), size=(0.35, 0.8, "OUT_CUBIC"), col="DUST", a=(0.35, 0.05, 0.6), sec=True),
        ground_ring(0, (0.3, 2.2), w=0.3, life=9, lead="$c", trail="NONE", alpha=0.6, sec=True),
    ]),
    E("SEKKISEKI_FIZZLE", 14, "SMALL", "SEKKI_VIOLET",
      doc="Sekkiseki snuffs a technique: dull grey-violet sparks collapse inward and die in a wisp of grey",
      layers=[
        # a weak flare, the Reiatsu trying to rise (dim, alpha-blended: Sekkiseki never glows white-hot)
        P(t=(0, 1), spr="GLOW", fr=0, at=(0, 1.1, 0), life=5, size=(0.55, 0.3, "IN_CUBIC"), col=("SEKKI_GREY", "$c"),
          a=(0.45, 0.1, 0.6), bright=True),
        # the sparks (primary): thrown out at a radius, pulled in and gone
        P(t=(0, 1), n=8, spr="SPARK", fr="rand", shape=("sphere", 0.75, 1.0), at=(0, 1.1, 0), attract=0.11,
          drag=0.72, life=(7, 9), size=(0.17, 0.04, "IN_CUBIC"), col=("$cl", "SEKKI_GREY"), a=(1, 0, 0.5),
          bright=True, fc="vel"),
        P(t=(2, 3), n=4, spr="SPARK", fr="rand", shape=("sphere", 0.55, 0.7), at=(0, 1.1, 0), attract=0.13,
          drag=0.7, life=(5, 7), size=(0.13, 0.03, "IN_CUBIC"), col=("$c", "SEKKI_GREY"), a=(0.9, 0, 0.5),
          bright=True, fc="vel", sec=True),
        P(t=(1, 4), n=1, spr="MOTE", fr=1, shape=("sphere", 0.8, 0.9), at=(0, 1.1, 0), attract=0.09, drag=0.75,
          life=(6, 8), size=(0.06, 0.02, "LINEAR"), col=("$c", "SEKKI_GREY"), a=(0.8, 0.1, 0.4), glow=True, sec=True),
        M("ring", t=0, r=(0.95, 0.1), w=0.08, life=8, ease="IN_CUBIC", at=(0, 1.1, 0), col=("$c", "NONE", "SEKKI_GREY"),
          alpha=0.35, sec=True),
        # snuffed: a grey wisp where it died
        P(t=(8, 9), n=2, spr="DUST", fr="age", shape=("sphere", 0, 0.1), at=(0, 1.1, 0), vu=(0.015, 0.03), vj=0.01,
          drag=0.95, life=(14, 18), size=(0.15, 0.4, "OUT_CUBIC"), col="SEKKI_GREY", a=(0.4, 0.1, 0.6), sec=True),
    ]),
    E("BONE_SPEAR_TRAIL", 12, "MEDIUM", "HOLLOW_BONE", moving=True,
      doc="a thrown bone spear: a faint pale whoosh and bone grit shed behind it",
      layers=[
        M("ribbon", t=0, w=0.09, points=5, band="SOFT", scroll=0, col=("$c", "WHITE", "NONE"), alpha=0.45),
        P(t=(0, 12), rate=0.25, spr="SHARD", fr=0, shape=("sphere", 0, 0.08), vj=0.02, grav=0.03, drag=0.96,
          life=(10, 16), size=(0.04, 0.03, "LINEAR"), col="WHITE", a=(1, 0, 0.4), roll=(True, 0, 0.3)),
        P(t=(0, 12), rate=0.3, spr="DUST", fr="age", shape=("sphere", 0, 0.1), vj=0.01, drag=0.92, life=(10, 14),
          size=(0.08, 0.22, "OUT_CUBIC"), col="$c", a=(0.3, 0.05, 0.6), roll=(True, 0, 0.02), sec=True),
    ]),
]

# Effects that exist only as variants (not VfxKinds): referenced by name from the client code.
VARIANTS = {"AURA_SELF"}


# ------------------------------------------------------------------------------------------------ pass 4
# The per-sword releases (vfx_releases.py) and the rebuilt attacks (vfx_attacks.py). An effect defined there replaces
# the one of the same name above, in place, so the older definition stays readable here as history only.

def _merge(newer):
    index = {e["kind"]: i for i, e in enumerate(EFFECTS)}
    for e in newer:
        if e["kind"] in index:
            EFFECTS[index[e["kind"]]] = e
        else:
            index[e["kind"]] = len(EFFECTS)
            EFFECTS.append(e)


from vfx_releases import RELEASES  # noqa: E402
from vfx_attacks import ATTACKS  # noqa: E402

_merge(RELEASES)
_merge(ATTACKS)

# Empowered hits (vfx_hits.py): one kind with a look per role, the role in the direction's length.
from vfx_hits import HITS, HIT_VARIANTS  # noqa: E402

_merge(HITS)
VARIANTS |= HIT_VARIANTS

# The Hollow path (vfx_hollow.py): its techniques, Resurreccion and its form, and the Hollow's empowered hit.
from vfx_hollow import HOLLOW, HOLLOW_VARIANTS  # noqa: E402

_merge(HOLLOW)
VARIANTS |= HOLLOW_VARIANTS

# Pass 5 (vfx_pass5.py): charges that follow their caster and are stretched to its wind-up; the moves that had stand-ins.
from vfx_pass5 import CHARGES, MOVES  # noqa: E402

_merge(CHARGES)
_merge(MOVES)

# Pass 6 (vfx_pass6.py): the last stand-ins, Shakkaho, the Quincy arrow strike; then the punch added to old impacts.
from vfx_pass6 import MOVES6, augment  # noqa: E402

_merge(MOVES6)
augment(EFFECTS)

# Pass 7 (vfx_pass7.py): the weather some Bankai bring, played by VfxAmbient on top of the body aura (variants only).
from vfx_pass7 import AMBIENT, AMBIENT_VARIANTS  # noqa: E402

_merge(AMBIENT)
VARIANTS |= AMBIENT_VARIANTS

# Pass 8 (vfx_pass8.py): the mob and boss attacks of Design/MobAttacks.md, one kind each, coloured by the caller.
from vfx_pass8 import PASS8  # noqa: E402

_merge(PASS8)

# Pass 9 (vfx_pass9.py): attacks that change the picture. Hybrid: appended on top of every layer above, never replacing
# one. Tier A: a railgun-style big moment at a move's peak; tier B: an attack light in the move's colour.
from vfx_pass9 import augment as augment9  # noqa: E402

augment9(EFFECTS)

# Pass 10 (vfx_pass10.py): the Shikai releases and the main Shikai attacks get their own big-moment silhouettes
# (big_moment.fsh shapes 17-32), smaller than the Bankai ones, with rings, arcs and particles for a stronger travel and hit.
from vfx_pass10 import augment as augment10  # noqa: E402

augment10(EFFECTS)

# The spiritual-pressure aura (vfx_pressure.py, 2026-12-05): what Reikaku, the goggles, a guard and an awakening show
# round a being, five tiers by class, played by VfxPressure for the server's plain AURA (variants only).
from vfx_pressure import PRESSURE, PRESSURE_VARIANTS  # noqa: E402

_merge(PRESSURE)
VARIANTS |= PRESSURE_VARIANTS
