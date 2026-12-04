"""Pass 4: a release of its own for every Zanpakuto (Shikai and Bankai), the Quincy and the Fullbringer.

Every release is a short routine with four named beats, and the swords differ in the length of each beat and in the
shapes used, not only in colour:

    wind-up     something is gathered, drawn or wound (sound starts low)
    stillness   a few ticks in which almost nothing is emitted (the sound cuts out)
    release     the sword's own silhouette appears, with its sound stack, one screen treatment and one camera beat
    afterglow   what is left behind: marks on the ground, drifting pieces, a thin aura

Origin = the wielder's feet, forward = where the wielder faces. Imported at the bottom of vfx_defs.py.
"""
from vfx_defs import P, M, E, hot, flash, sparks, dust_ring, ground_ring, decal, wisps


# ------------------------------------------------------------------------------------------------ beats


def snd(t, name, vol=1.0, pitch=1.0, at=(0, 1, 0), once=False, min_scale=0.0):
    """One sound event at a beat: the mod's own (T + "name", bleachmod:technique.*) or a vanilla id; gen_vfx checks
    both. min_scale: only when the effect is played at this scale or more (the boom of a crater, not of a chip)."""
    if min_scale:
        return M("sound", t=t, snd=(name, vol, pitch), at=at, once=once, r=(min_scale, 1))
    return M("sound", t=t, snd=(name, vol, pitch), at=at, once=once)


# The mod's technique one-shots (entity/TechniqueSoundEvents, tools/sounds/synth_sounds.py). Where the beat is inside
# the file, a cue is placed that much earlier (pitch p plays it p times faster):
#   shikai: 2.0 s, blooms into its chime 29 ticks in;  bankai: 3.2 s, detonates 9 ticks in;
#   chain_lash: cracks 5 ticks in;  lance_extend: rings 4 ticks in;  ice_freeze: 1.7 s, final clink 26 ticks in;
#   flame_whoosh: peaks 6 ticks in;  flame_roar: 2.4 s, full after 7 ticks;  petal_swarm: 2.4 s, full after 12 ticks;
#   cero_charge: 1.7 s climbing to its end;  slash: peaks 2 ticks in.
T = "bleachmod:technique."


def scr(t, fx, col, strength=1.0, life=20, r=12, once=False):
    """A screen treatment for cameras within r blocks (and always for the wielder). Edge-only by construction."""
    return M("screen", t=t, fx=fx, r=r, col=(col, "NONE", "NONE"), alpha=strength, life=life, at=(0, 1, 0), once=once)


def shake(t, deg, r=14, life=8, self=False):
    return M("shake", t=t, alpha=deg, r=r, life=life, self=self, at=(0, 1, 0))


def fov(t, frac, life=8, self=True, r=10):
    """Field-of-view beat: negative = punch in (wind-up), positive = kick out (release)."""
    return M("fov", t=t, alpha=frac, life=life, self=self, r=r, at=(0, 1, 0))


def big(t, fx, radius, height, life, body, rim, flags=()):
    return M("big", t=t, fx=fx, r=(radius, height), life=life, col=(body, rim, "NONE"), flags=flags, at=(0, 1, 0))


def glint(t, at, size=0.5, col="WHITE", life=4):
    """The single spark of the still beat."""
    return P(t=(t, t + 1), spr="BURST", fr="age", at=at, life=life, size=(size * 0.25, size, "OUT_CUBIC"), col=col,
             a=(1, 0, 0.5), glow=True, roll=(True, 0, 0))


def gather(t, n, col, r=(2.4, 3.2), at=(0, 1, 0), spr="STREAK", fr=1, size=(0.3, 0.1), pull=0.09, life=(5, 7),
           glow=True, sec=False):
    """Things pulled in toward a point during the wind-up."""
    return P(t=t, n=n, spr=spr, fr=fr, shape=("sphere", r[0], r[1]), at=at, attract=pull, drag=0.79, life=life,
             size=(size[0], size[1], "IN_CUBIC"), col=col, a=(0.9, 0.2, 0.2), glow=glow, fc="vel" if spr == "STREAK" else "camera",
             sec=sec)


def petals(t, n, shape, spr="PETAL", size=(0.2, 0.15), life=(18, 26), every=1, loop=3, **kw):
    """Cherry petals: their own two pinks (white tint), tumbling through the rotation frames from a random one."""
    return P(t=t, every=every, n=n, spr=spr, fr=("loop", loop), phase=True, shape=shape, life=life,
             size=(size[0], size[1], "LINEAR"), col="WHITE", a=(1, 0.08, 0.35), bright=True, **kw)


def rising(t, n, col, r=(0.3, 1.2), h=(0, 2.2), spr="EMBER", rate=None, life=(24, 36), size=(0.08, 0.03), glow=True,
           sec=True, vu=(0.03, 0.06)):
    """Afterglow: small things hanging and climbing around the wielder."""
    kw = dict(t=t, spr=spr, fr="age" if spr in ("EMBER", "WISP", "DUST") else "rand", shape=("ring", r[0], r[1]), h=h,
              vj=0.015, vu=vu, drag=0.96, curl=0.6, life=life, size=(size[0], size[1], "LINEAR"), col=col,
              a=(0.95, 0.05, 0.5), glow=glow, sec=sec)
    if rate is not None:
        kw["rate"] = rate
    else:
        kw["n"] = n
    return P(**kw)


# ------------------------------------------------------------------------------------------------ the releases

RELEASES = [
    # ============================================================================================ Zangetsu
    E("REL_ZANGETSU", 54, "LARGE", "SHIKAI_BLUE",
      doc="Zangetsu: the hilt cloth unwinds, a beat, then a blue-white pillar and one wide sweep of the cleaver",
      layers=[
        # wind-up 0-9: the cloth unwinds around the wielder, Reiatsu is drawn in along the ground
        snd(0, "block.wool.break", 1.0, 0.6), snd(0, T + "shikai", 0.9, 2.0),
        M("helix", t=0, r=(0.5, 1.1), len=2.4, turns=2.3, w=0.1, reveal=9, life=14, band="SOFT",
          col=("CLOTH_WHITE", "WHITE", "NONE"), alpha=0.95),
        M("helix", t=2, r=(0.7, 1.4), len=2.0, turns=1.8, roll=(180, 0), w=0.08, reveal=8, life=12, band="SOFT",
          col=("CLOTH_WHITE", "WHITE", "NONE"), alpha=0.7, sec=True),
        M("ring", t=0, r=(3.4, 0.7), w=0.3, life=9, ease="IN_CUBIC", col=("$cl", "NONE", "NONE"), alpha=0.7,
          ground=True),
        P(t=(0, 9), n=4, spr="STREAK", fr=1, shape=("ring", 2.4, 3.2), h=(0, 0.3), attract=0.09, drag=0.8,
          life=(5, 7), size=(0.3, 0.1, "LINEAR"), col=("$cl", "WHITE"), a=(0.8, 0.2, 0.2), glow=True, fc="vel"),
        fov(1, -0.05, 10),
        # still 9-12: the cloth hangs; the cleaver shows once and a glint runs to its tip
        P(t=(9, 10), spr="BLADE", fr=4, fc="y", at=(0.5, 1.6, 0.6), life=8, size=(0.85, 0.85, "LINEAR"),
          col=("WHITE", "$cl"), a=(0.95, 0.1, 0.3), glow=True, nofirst=True),
        glint(10, (0.5, 2.3, 0.6)),
        # release 12
        snd(12, T + "getsuga_launch", 1.0, 1.1), snd(11, T + "slash", 1.0, 0.6),
        scr(12, "pulse", "$cl", 1.0, 6), scr(12, "speed", "$cl", 0.9, 14),
        shake(12, 1.0, 14, 8), fov(12, 0.08, 10),
        flash(12, 1.6, col="$cl", at=(0, 1, 0)),
        M("beam", t=12, len=10, w=0.85, life=20, grow=2, vertical=True, col=("$c", "WHITE", "$cd"), band="NOISE",
          scroll=-1.6, alpha=0.95),
        M("blade", t=13, pivot=True, r=(1.2, 3.4), grow=5, ease="OUT_QUART", w=0.9, span=300, sweep=5, roll=(8, 0),
          life=14, at=(0, 1.1, 0), col=("$c", "WHITE", "$cd"), alpha=0.95),
        ground_ring(12, (0.6, 5.5), w=0.7, life=13),
        ground_ring(15, (0.8, 7.5), w=0.3, life=16, alpha=0.5, sec=True),
        P(t=(12, 24), every=2, n=8, spr="STREAK", fr=0, shape=("ring", 0.75, 0.75), even=12.6, at=(0, 0.1, 0),
          vu=(0.3, 0.42), drag=0.9, life=16, size=(0.34, 0.14, "OUT_CUBIC"), col=("WHITE", "$c"), a=(0.8, 0.1, 0.5),
          glow=True, fc="y"),
        # the cloth is thrown clear and drifts down
        P(t=(12, 14), n=7, spr="PAPER", fr="rand", shape=("sphere", 0.3, 0.6), at=(0, 1.2, 0), v=(0.25, 0.45),
          vu=(0.1, 0.2), grav=0.012, drag=0.9, curl=0.5, life=(26, 36), size=(0.16, 0.12, "LINEAR"),
          col="CLOTH_WHITE", a=(0.95, 0, 0.3), bright=True, roll=(True, 0, 0.25)),
        dust_ring(12, 12, speed=(0.3, 0.45)),
        decal(13, 2.2, "crack", col="SCORCH", life=90),
        # afterglow
        wisps((16, 48), 1.2, r=0.5, h=(0, 1.9), size=0.24, life=(18, 26), sec=True),
        rising((16, 40), 1, ("WHITE", "$c"), spr="MOTE", rate=0.7, r=(0.4, 1.6), h=(0, 2.4), life=(16, 24),
               size=(0.07, 0.03)),
      ]),
    E("REL_TENSA_ZANGETSU", 74, "HUGE", "BANKAI_BLACK",
      doc="Tensa Zangetsu: everything is pulled in and compressed to a point, a long beat, then one black-red shockwave",
      layers=[
        # wind-up 0-15: a black shell closes in, a spiral winds down to the sword
        snd(0, T + "pressure_drone", 0.9, 1.3), snd(5, "block.beacon.deactivate", 0.8, 0.6),
        snd(11, T + "bankai", 1.0, 1.0),      # its detonation lands on tick 20
        M("dome", t=0, r=(5.5, 0.7), life=16, ease="IN_CUBIC", col=("BANKAI_BLACK", "NONE", "TENSA_RED"), alpha=0.85,
          at=(0, 1, 0), blend=True),
        M("helix", t=0, r=(3.0, 0.3), len=2.0, turns=2.5, w=0.16, reveal=12, life=16, band="NOISE",
          col=("TENSA_RED", "BANKAI_CRIMSON", "BANKAI_BLACK"), alpha=0.9),
        M("ring", t=0, r=(5.0, 0.6), w=0.5, life=15, ease="IN_CUBIC", col=("TENSA_RED", "NONE", "BANKAI_BLACK"),
          alpha=0.85, ground=True),
        M("ring", t=6, r=(4.0, 0.5), w=0.3, life=9, ease="IN_CUBIC", col=("TENSA_RED", "NONE", "NONE"), alpha=0.7,
          ground=True, sec=True),
        P(t=(0, 14), n=5, spr="WISP", fr="age", shape=("sphere", 3.0, 4.5), at=(0, 1, 0), attract=0.08, drag=0.78,
          life=(6, 8), size=(0.4, 0.08, "IN_CUBIC"), col="BANKAI_BLACK", a=(0.9, 0.1, 0.2)),
        gather((2, 14), 3, ("TENSA_RED", "BANKAI_CRIMSON"), r=(3.0, 4.0), pull=0.1, life=(5, 6)),
        decal(2, 2.8, "crack", col="BANKAI_BLACK", life=110, alpha=0.9),
        fov(0, -0.1, 16), shake(4, 0.4, 12, 11),
        # still 15-20: a black point and one red glint; nothing else moves
        snd(15, T + "pressure_heartbeat", 0.9, 1.0),
        P(t=(15, 16), spr="GLOW", fr=0, at=(0, 1.1, 0), life=6, size=(0.35, 0.3, "LINEAR"), col="BANKAI_BLACK",
          a=(1, 0, 0.1), nofirst=True),
        glint(17, (0, 1.1, 0), 0.45, "TENSA_RED", 3),
        # release 20: the compression lets go
        snd(20, T + "getsuga_impact", 0.9, 0.7),
        scr(20, "ink", "BANKAI_BLACK", 1.0, 30, r=16), scr(20, "pulse", "TENSA_RED", 0.8, 5, r=16),
        shake(20, 2.0, 22, 14), fov(20, 0.12, 12),
        big(20, "sphere", 4.5, 4.5, 26, "BANKAI_BLACK", "TENSA_RED", ("dim", "rings")),
        M("dome", t=20, r=(0.8, 9.5), life=11, ease="OUT_QUART", col=("TENSA_RED", "NONE", "NONE"), alpha=0.8,
          at=(0, 1, 0)),
        M("dome", t=20, r=(0.6, 6.0), life=16, ease="OUT_CUBIC", col=("BANKAI_BLACK", "NONE", "TENSA_RED"), alpha=0.7,
          at=(0, 1, 0), blend=True),
        M("beam", t=20, len=13, w=0.5, life=30, grow=2, vertical=True, col=("TENSA_RED", "BANKAI_BLACK", "BANKAI_BLACK"),
          band="NOISE", scroll=-2.2, alpha=0.7),
        M("ring", t=20, r=(0.6, 9.0), w=0.9, life=12, at=(0, 1.0, 0), col=("TENSA_RED", "NONE", "BANKAI_BLACK"),
          alpha=0.9),
        ground_ring(20, (1.0, 9.0), w=1.0, life=16, lead="TENSA_RED", trail="BANKAI_BLACK"),
        ground_ring(24, (1.5, 12.0), w=0.4, life=20, lead="TENSA_RED", trail="BANKAI_BLACK", alpha=0.6, sec=True),
        P(t=(20, 22), n=16, spr="STREAK", fr=0, shape=("ring", 0.6, 0.9), even=11, at=(0, 0.6, 0), v=(0.7, 1.0),
          drag=0.82, life=(9, 12), size=(0.5, 0.15, "LINEAR"), col=("TENSA_RED", "BANKAI_BLACK"), a=(0.95, 0, 0.5),
          glow=True, fc="vel"),
        dust_ring(20, 18, speed=(0.4, 0.6), col="SMOKE"),
        sparks(20, 14, col=("TENSA_RED", "BANKAI_CRIMSON"), speed=(0.4, 0.8), at=(0, 1, 0)),
        decal(21, 4.0, "scorch", life=140),
        # afterglow: thin red lightning climbs the pillar, black-red embers hang
        P(t=(22, 46), every=3, n=1, spr="BOLT", fr="rand", shape=("ring", 0.3, 0.7), h=(0.5, 6), life=(3, 4),
          size=(0.6, 0.5, "LINEAR"), col=("TENSA_RED", "WHITE"), a=(1, 0, 0.5), glow=True, roll=(True, 0, 0)),
        rising((24, 68), 1, ("TENSA_RED", "BANKAI_BLACK"), rate=1.4),
        wisps((24, 66), 1.0, r=0.5, h=(0, 1.8), size=0.3, life=(18, 26), col=("BANKAI_BLACK", "BANKAI_BLACK"),
              alpha=0.6, glow=False),
      ]),

    # ============================================================================================ Senbonzakura
    E("REL_SENBONZAKURA", 52, "LARGE", "SAKURA_PINK",
      doc="Senbonzakura: the blade is held upright, a beat, then it breaks from the tip down into a spiral of petals",
      layers=[
        # wind-up 0-9: the blade stands in front of the wielder and a pink light climbs it
        snd(0, T + "shikai", 0.9, 2.0),
        P(t=(0, 1), spr="BLADE", fr=0, fc="y", at=(0, 1.75, 0.7), life=13, size=(0.9, 0.9, "LINEAR"),
          col=("BLADE_STEEL", "SAKURA_PALE"), a=(0.95, 0.15, 0.05), bright=True, nofirst=True),
        P(t=(1, 9), n=1, spr="GLOW", fr=1, shape=("line", 0, 0), at=(0, 0.95, 0.7), vu=0.19, life=8,
          size=(0.16, 0.1, "LINEAR"), col=("SAKURA_PALE", "$c"), a=(0.9, 0.1, 0.4), glow=True, nofirst=True),
        M("ring", t=0, r=(2.2, 0.5), w=0.14, life=9, ease="IN_CUBIC", col=("$c", "NONE", "NONE"), alpha=0.6,
          ground=True),
        fov(1, -0.04, 10),
        # still 9-13: the blade glows whole; one glint at the tip
        glint(10, (0, 2.6, 0.7), 0.5, "SAKURA_PALE"),
        # release 13: it comes apart from the tip down (three bands, top first), steel flashing as it goes
        snd(13, "block.glass.break", 0.6, 1.8), snd(12, T + "petal_swarm", 1.0, 1.1),
        scr(13, "petals", "$c", 1.0, 34), fov(13, 0.05, 8),
        P(t=(13, 15), n=5, spr="SHARD", fr="rand", shape=("sphere", 0, 0.2), at=(0, 2.4, 0.7), v=(0.1, 0.2),
          life=(4, 6), size=(0.12, 0.05, "LINEAR"), col="BLADE_STEEL", a=(1, 0, 0.5), glow=True, roll=(True, 0, 0.4)),
        petals((13, 15), 9, ("sphere", 0, 0.25), at=(0, 2.4, 0.7), v=(0.08, 0.2), vu=(0.02, 0.1), drag=0.92,
               curl=0.5, life=(16, 22), size=(0.15, 0.12), roll=(True, 0, 0.2)),
        petals((15, 17), 9, ("sphere", 0, 0.25), at=(0, 1.8, 0.7), v=(0.08, 0.2), vu=(0.0, 0.08), drag=0.92,
               curl=0.5, life=(16, 22), size=(0.17, 0.13), roll=(True, 0, 0.2), spr="PETAL2"),
        petals((17, 19), 9, ("sphere", 0, 0.25), at=(0, 1.2, 0.7), v=(0.08, 0.2), vu=(0.0, 0.06), drag=0.92,
               curl=0.5, life=(16, 22), size=(0.15, 0.12), roll=(True, 0, 0.2)),
        # the petals gather into three streams that wind up and around the wielder like a flock
        petals((16, 42), 3, ("ring", 1.0, 1.15), even=19, at=(0, 0.3, 0), orbit=(0.2, 0.035, 0.07), life=(20, 26),
               size=(0.19, 0.14), roll=(True, 0, 0.12)),
        petals((18, 42), 2, ("ring", 1.5, 1.7), even=-23, at=(0, 2.6, 0), orbit=(-0.16, 0.03, -0.05), life=(20, 26),
               size=(0.13, 0.1), roll=(True, 0, 0.12), spr="PETAL2", every=2, sec=True),
        M("helix", t=16, r=(1.0, 2.2), len=3.0, turns=1.6, w=0.07, reveal=10, life=18, band="SOFT",
          col=("$c", "SAKURA_PALE", "NONE"), alpha=0.5, sec=True),
        P(t=(13, 30), every=2, n=1, spr="MOTE", fr=2, shape=("ring", 0.8, 2.0), h=(0.4, 2.6), life=(6, 9),
          size=(0.07, 0.02, "LINEAR"), col=("WHITE", "SAKURA_PALE"), a=(1, 0, 0.5), glow=True, sec=True),
        ground_ring(14, (0.5, 3.6), w=0.2, life=14, lead="$c", trail="NONE", alpha=0.6),
        # afterglow: the last petals sink
        petals((40, 50), 1, ("ring", 0.8, 2.6), h=(1.2, 3.0), vj=0.015, grav=0.005, curl=0.5, life=(24, 32),
               size=(0.14, 0.11), roll=(True, 0, 0.15), sec=True),
      ]),
    E("REL_KAGEYOSHI", 84, "HUGE", "SAKURA_PINK",
      doc="Senbonzakura Kageyoshi: the sword sinks into the ground, two rows of giant blades rise, stand, and scatter "
          "into a storm of petals",
      layers=[
        # wind-up 0-8: the sword is let go and sinks; the ground takes it like water
        snd(0, "block.amethyst_block.chime", 0.8, 0.6),
        P(t=(0, 1), spr="BLADE", fr=0, fc="y", at=(0, 1.5, 0.8), vu=-0.2, life=9, size=(0.7, 0.7, "LINEAR"),
          col=("BLADE_STEEL", "SAKURA_PALE"), a=(0.95, 0.1, 0.2), bright=True, roll=(False, 180, 0), nofirst=True),
        snd(7, "item.bucket.fill", 0.7, 0.6),
        M("ring", t=7, r=(0.2, 2.6), w=0.16, life=12, col=("SAKURA_PALE", "NONE", "NONE"), alpha=0.8, ground=True,
          at=(0, 0, 0.8)),
        M("ring", t=10, r=(0.2, 3.6), w=0.1, life=14, col=("$c", "NONE", "NONE"), alpha=0.6, ground=True,
          at=(0, 0, 0.8), sec=True),
        fov(2, -0.07, 12),
        # 12-36: the rows rise (left then right), and stand. This is the long beat of the release.
        snd(12, "block.beacon.activate", 0.8, 0.7), snd(15, "block.anvil.place", 0.35, 0.5),
        snd(18, "block.anvil.place", 0.35, 0.6), shake(12, 0.5, 16, 12),
        P(t=(12, 13), n=7, spr="BLADE", fr=0, fc="y", shape=("line", 0, 0), l=(-7, 7), even=0, at=(2.6, -1.9, 0),
          vu=0.5, drag=0.853, life=28, size=(1.7, 1.7, "LINEAR"), col=("BLADE_STEEL", "SAKURA_PALE"),
          a=(0.95, 0.08, 0.12), bright=True),
        P(t=(15, 16), n=7, spr="BLADE", fr=0, fc="y", shape=("line", 0, 0), l=(-7, 7), even=0, at=(-2.6, -1.9, 0),
          vu=0.5, drag=0.853, life=25, size=(1.7, 1.7, "LINEAR"), col=("BLADE_STEEL", "SAKURA_PALE"),
          a=(0.95, 0.08, 0.12), bright=True, flip=True),
        P(t=(12, 20), n=2, spr="DUST", fr="age", shape=("box", 2.4, 2.8), l=(-7, 7), ground=True, vu=(0.03, 0.07),
          vj=0.02, drag=0.92, life=(14, 20), size=(0.3, 0.7, "OUT_CUBIC"), col="DUST", a=(0.45, 0.05, 0.6), sec=True),
        P(t=(14, 36), every=2, n=2, spr="MOTE", fr=2, shape=("box", 2.5, 2.7), l=(-7, 7), h=(0.3, 3.2), life=(5, 8),
          size=(0.08, 0.02, "LINEAR"), col=("WHITE", "SAKURA_PALE"), a=(1, 0, 0.5), glow=True, sec=True),
        # still 32-38: the blades stand and hum
        snd(29, T + "bankai", 1.0, 1.0),      # its swell fills the still beat, its detonation lands on tick 38
        # release 38: every blade comes apart at once
        snd(38, "block.glass.break", 0.9, 1.3), snd(37, T + "petal_swarm", 1.0, 0.9),
        scr(38, "petals", "$c", 1.0, 44, r=18), scr(38, "iris", "$c", 0.7, 18, r=18), scr(38, "pulse", "SAKURA_PALE", 0.7, 5),
        shake(38, 1.2, 18, 10), fov(38, 0.09, 10),
        P(t=(38, 39), n=10, spr="SHARD", fr="rand", shape=("box", 2.4, 2.8), l=(-7, 7), h=(0.4, 3.0), v=(0.1, 0.25),
          life=(4, 7), size=(0.2, 0.06, "LINEAR"), col="BLADE_STEEL", a=(1, 0, 0.5), glow=True, roll=(True, 0, 0.4)),
        petals((38, 40), 22, ("box", 2.3, 2.9), l=(-7, 7), h=(0.2, 3.3), v=(0.05, 0.16), vu=(0.0, 0.08), drag=0.9,
               curl=0.7, life=(12, 18), size=(0.2, 0.15), roll=(True, 0, 0.2)),
        # the storm: four streams winding outward and up around the wielder, a counter-stream above
        petals((40, 74), 4, ("ring", 1.6, 1.8), even=17, at=(0, 0.2, 0), orbit=(0.17, 0.11, 0.075), life=(22, 28),
               size=(0.21, 0.15), roll=(True, 0, 0.12)),
        petals((42, 74), 2, ("ring", 5.4, 5.8), even=-21, at=(0, 3.4, 0), orbit=(-0.13, -0.09, -0.06), life=(22, 28),
               size=(0.15, 0.11), roll=(True, 0, 0.12), spr="PETAL2", every=2),
        M("helix", t=40, r=(1.6, 5.0), len=3.2, turns=1.7, w=0.1, reveal=12, life=24, band="SOFT",
          col=("$c", "SAKURA_PALE", "NONE"), alpha=0.5, sec=True),
        M("helix", t=40, r=(1.6, 5.0), len=3.2, turns=1.7, roll=(180, 0), w=0.1, reveal=12, life=24, band="SOFT",
          col=("$c", "SAKURA_PALE", "NONE"), alpha=0.5, sec=True),
        ground_ring(38, (1.0, 8.0), w=0.5, life=16, lead="SAKURA_PALE", trail="SAKURA_DEEP"),
        P(t=(40, 70), every=2, n=1, spr="MOTE", fr=2, shape=("ring", 1.5, 6.0), h=(0.3, 3.6), life=(5, 8),
          size=(0.08, 0.02, "LINEAR"), col=("WHITE", "SAKURA_PALE"), a=(1, 0, 0.5), glow=True, sec=True),
      ]),

    # ============================================================================================ Hyorinmaru
    E("REL_HYORINMARU", 56, "LARGE", "ICE_CYAN",
      doc="Hyorinmaru: water coils up around the wielder, freezes in a beat, and a dragon of water and ice rears "
          "overhead",
      layers=[
        # wind-up 0-10: a coil of water climbs from the ground, mist pools
        snd(0, "item.trident.riptide_3", 0.7, 0.7), snd(0, T + "shikai", 0.9, 1.9),
        M("helix", t=0, r=(1.5, 0.7), len=2.6, turns=2.0, w=0.2, reveal=10, life=13, band="NOISE", scroll=0.8,
          col=("WATER_BLUE", "ICE_WHITE", "ICE_DEEP"), alpha=0.9),
        P(t=(0, 10), n=3, spr="MOTE", fr="rand", shape=("ring", 0.6, 1.5), h=(0, 0.3), orbit=(0.3, -0.02, 0.2),
          life=(8, 11), size=(0.08, 0.04, "LINEAR"), col=("WATER_BLUE", "WHITE"), a=(0.9, 0.2, 0.3), glow=True),
        P(t=(0, 10), every=2, n=2, spr="DUST", fr="age", shape=("disc", 0, 2.4), ground=True, vj=0.01, life=(16, 22),
          size=(0.4, 0.8, "OUT_CUBIC"), col="ICE_WHITE", a=(0.35, 0.2, 0.6), sec=True),
        fov(1, -0.05, 10),
        # still 10-13: the coil goes white. Frozen.
        snd(9, T + "ice_crack", 0.9, 1.3),
        M("helix", t=10, r=(1.5, 0.7), len=2.6, turns=2.0, w=0.22, reveal=1, life=5, band="EDGE",
          col=("ICE_WHITE", "WHITE", "ICE_CYAN"), alpha=1.0),
        glint(11, (0.5, 2.3, 0.6), 0.5, "ICE_WHITE"),
        # release 13: it shatters upward into the dragon
        snd(13, T + "ice_shatter", 1.0, 0.9), snd(13, "entity.ender_dragon.growl", 0.55, 1.5),
        scr(13, "frost", "$c", 0.9, 30), shake(13, 0.9, 14, 8), fov(13, 0.07, 10),
        M("helix", t=13, r=(1.0, 2.2), len=6.2, turns=1.25, w=0.5, reveal=6, life=24, band="NOISE", scroll=1.4,
          col=("$c", "ICE_WHITE", "ICE_DEEP"), alpha=0.95),
        M("helix", t=13, r=(1.0, 2.2), len=6.2, turns=1.25, w=0.2, reveal=6, life=22, band="SOFT",
          col=("WHITE", "WHITE", "NONE"), alpha=0.8, sec=True),
        P(t=(18, 19), spr="SEGMENT", fr=3, at=(-0.2, 6.5, 2.5), life=20, size=(0.5, 1.3, "OUT_BACK"),
          col=("ICE_WHITE", "$c"), a=(1, 0.05, 0.3), glow=True),
        P(t=(18, 19), spr="SEGMENT", fr=3, at=(-0.2, 6.5, 2.5), life=20, size=(0.55, 1.4, "OUT_BACK"),
          col="ICE_DEEP", a=(0.7, 0.05, 0.3)),
        P(t=(13, 15), n=14, spr="FLAKE", fr=2, shape=("ring", 0.8, 1.4), h=(0, 2.4), v=(0.2, 0.45),
          vu=(0.05, 0.2), grav=0.03, drag=0.9, life=(14, 20), size=(0.17, 0.09, "LINEAR"), col=("WHITE", "$c"),
          a=(1, 0, 0.4), glow=True, fc="vel"),
        P(t=(14, 30), n=2, spr="FLAKE", fr="rand", shape=("ring", 1.0, 2.2), h=(1, 6), vj=0.03, grav=0.01,
          drag=0.94, life=(14, 20), size=(0.1, 0.05, "LINEAR"), col=("WHITE", "$c"), a=(0.95, 0, 0.5), glow=True,
          roll=(True, 0, 0.2), sec=True),
        ground_ring(13, (0.5, 4.6), w=0.5, life=13, lead="ICE_WHITE", trail="ICE_DEEP"),
        decal(14, 3.0, "frost", col="$c", glow=True, life=110, alpha=0.85),
        # afterglow: cold mist creeping out along the ground
        P(t=(16, 44), rate=1.2, spr="DUST", fr="age", shape=("ring", 0.6, 2.4), ground=True, v=(0.02, 0.05),
          drag=0.95, life=(22, 30), size=(0.4, 1.0, "OUT_CUBIC"), col="ICE_WHITE", a=(0.4, 0.15, 0.6), sec=True),
        rising((20, 48), 1, ("WHITE", "$c"), spr="FLAKE", rate=0.8, r=(0.4, 1.4), size=(0.08, 0.04), vu=(-0.03, -0.01)),
      ]),
    E("REL_DAIGUREN", 80, "HUGE", "ICE_CYAN",
      doc="Daiguren Hyorinmaru: ice crawls out over the ground, a beat, then wings snap open, spires ring the wielder "
          "and three ice flowers open behind",
      layers=[
        # wind-up 0-13: frost walks outward in steps, the air is drawn in
        snd(0, T + "ice_freeze", 1.0, 1.4),       # its final clink lands on the release (tick 18)
        snd(4, T + "ice_crack", 0.8, 0.8), snd(9, T + "bankai", 1.0, 1.0),
        decal(0, 1.6, "frost", col="$c", glow=True, life=120, alpha=0.9, sec=False),
        decal(4, 3.0, "frost", col="$c", glow=True, life=118, alpha=0.85, sec=False),
        decal(8, 4.6, "frost", col="$c", glow=True, life=114, alpha=0.8, sec=False),
        M("ring", t=0, r=(0.4, 5.0), w=0.25, life=13, ease="LINEAR", col=("ICE_WHITE", "NONE", "ICE_DEEP"), alpha=0.8,
          ground=True),
        gather((0, 12), 4, ("ICE_WHITE", "$c"), r=(2.6, 3.6), spr="FLAKE", fr="rand", size=(0.12, 0.05), life=(6, 8)),
        fov(1, -0.08, 14),
        # still 13-18: breath hangs in the air
        P(t=(13, 14), n=10, spr="DUST", fr="age", shape=("sphere", 0.4, 1.4), at=(0, 1.2, 0), life=12,
          size=(0.3, 0.5, "LINEAR"), col="ICE_WHITE", a=(0.35, 0.3, 0.4)),
        glint(15, (0, 1.3, -0.3), 0.6, "ICE_WHITE", 4),
        # release 18
        snd(18, "entity.ender_dragon.growl", 0.8, 1.1), snd(18, T + "ice_shatter", 1.0, 0.7),
        snd(18, "entity.ender_dragon.flap", 1.0, 0.7),
        scr(18, "frost", "$c", 1.0, 44, r=16), scr(18, "iris", "ICE_WHITE", 0.6, 12, r=16),
        scr(18, "pulse", "ICE_WHITE", 0.8, 5), shake(18, 1.6, 20, 12), fov(18, 0.1, 12),
        M("dome", t=18, r=(1.0, 8.5), life=13, ease="OUT_QUART", col=("ICE_WHITE", "NONE", "NONE"), alpha=0.7,
          ground=True),
        # the wings: unfold from the back and hold (the looping ICE_WINGS takes over from the watcher afterwards)
        P(t=(18, 19), spr="ICEWING", fr=("open", 3), body=28, flip=True, at=(0.7, 1.5, -0.35), life=40,
          size=(1.5, 1.2, "OUT_BACK"), col=("ICE_WHITE", "$c"), a=(0.85, 0.04, 0.3), glow=True, follow=True,
          nofirst=True),
        P(t=(18, 19), spr="ICEWING", fr=("open", 3), body=-28, at=(-0.7, 1.5, -0.35), life=40,
          size=(1.5, 1.2, "OUT_BACK"), col=("ICE_WHITE", "$c"), a=(0.85, 0.04, 0.3), glow=True, follow=True,
          nofirst=True),
        # a ring of spires erupts from the ice
        P(t=(18, 19), n=9, spr="BLADE", fr=1, fc="y", shape=("ring", 3.6, 3.6), even=0, at=(0, -1.3, 0), vu=0.42,
          drag=0.8, life=34, size=(1.1, 1.1, "LINEAR"), col=("ICE_WHITE", "$c"), a=(0.95, 0.05, 0.3), bright=True),
        P(t=(20, 21), n=6, spr="BLADE", fr=1, fc="y", shape=("ring", 5.6, 5.6), even=30, at=(0, -1.6, 0), vu=0.5,
          drag=0.8, life=30, size=(1.5, 1.5, "LINEAR"), col=("ICE_WHITE", "ICE_DEEP"), a=(0.9, 0.05, 0.3),
          bright=True, sec=True),
        # three ice flowers behind and above, opening one after another (the Bankai's clock)
        P(t=(24, 25), spr="FLAKE", fr=3, at=(0, 3.3, -1.2), life=44, size=(0.1, 0.55, "OUT_BACK"),
          col=("ICE_LOTUS", "ICE_WHITE"), a=(0.95, 0.05, 0.25), glow=True, roll=(False, 0, 0.01), nofirst=True),
        P(t=(28, 29), spr="FLAKE", fr=3, at=(1.1, 2.8, -1.2), life=40, size=(0.1, 0.5, "OUT_BACK"),
          col=("ICE_LOTUS", "ICE_WHITE"), a=(0.95, 0.05, 0.25), glow=True, roll=(False, 30, 0.01), nofirst=True),
        P(t=(32, 33), spr="FLAKE", fr=3, at=(-1.1, 2.8, -1.2), life=36, size=(0.1, 0.5, "OUT_BACK"),
          col=("ICE_LOTUS", "ICE_WHITE"), a=(0.95, 0.05, 0.25), glow=True, roll=(False, 60, 0.01), nofirst=True),
        snd(24, "block.amethyst_block.chime", 0.8, 1.2), snd(28, "block.amethyst_block.chime", 0.8, 1.4),
        snd(32, "block.amethyst_block.chime", 0.8, 1.6),
        P(t=(18, 20), n=18, spr="FLAKE", fr=2, shape=("ring", 0.8, 1.6), h=(0, 2.2), v=(0.3, 0.6), vu=(0.05, 0.2),
          grav=0.03, drag=0.9, life=(16, 22), size=(0.18, 0.09, "LINEAR"), col=("WHITE", "$c"), a=(1, 0, 0.4),
          glow=True, fc="vel"),
        ground_ring(18, (0.8, 8.0), w=0.8, life=15, lead="ICE_WHITE", trail="ICE_DEEP"),
        dust_ring(18, 16, r=1.0, speed=(0.4, 0.6), col="ICE_WHITE", size=(0.5, 1.4), alpha=0.45),
        # afterglow: slow snow
        P(t=(24, 70), rate=1.3, spr="FLAKE", fr=1, shape=("disc", 0, 6.0), at=(0, 4.5, 0), vu=(-0.07, -0.04),
          vj=0.01, life=(30, 40), size=(0.1, 0.07, "LINEAR"), col="WHITE", a=(0.85, 0.2, 0.4), glow=True,
          roll=(True, 0, 0.05), sec=True),
      ]),

    # ============================================================================================ Sode no Shirayuki
    E("REL_SHIRAYUKI", 48, "MEDIUM", "ICE_WHITE",
      doc="Sode no Shirayuki: the ribbon draws one white circle in the air, a beat, and the circle settles to the "
          "ground as snow rises through it. The quiet release.",
      layers=[
        # wind-up 0-11: the hilt ribbon traces a full circle around the wielder at chest height
        snd(0, T + "shikai", 0.8, 1.9), snd(5, "block.snow.break", 0.6, 1.4),
        M("helix", t=0, r=(2.3, 2.3), len=0.25, turns=1.0, w=0.09, reveal=11, life=15, band="SOFT",
          col=("WHITE", "WHITE", "ICE_CYAN"), alpha=1.0, at=(0, 1.1, 0)),
        P(t=(0, 11), n=1, spr="MOTE", fr=2, shape=("ring", 2.2, 2.4), h=(1.0, 1.3), life=(8, 12),
          size=(0.07, 0.02, "LINEAR"), col="WHITE", a=(1, 0, 0.5), glow=True),
        # still 11-15: the circle hangs complete; the blade is pure white
        P(t=(11, 12), spr="BLADE", fr=0, fc="y", at=(0.45, 1.6, 0.55), life=7, size=(0.8, 0.8, "LINEAR"),
          col="WHITE", a=(1, 0.2, 0.3), glow=True, nofirst=True),
        # release 15: the circle drops and lands
        snd(15, "block.snow.break", 1.0, 0.7), snd(14, T + "ice_crack", 0.7, 1.4),
        scr(15, "iris", "ICE_WHITE", 0.6, 12), fov(15, 0.04, 8),
        M("ring", t=15, r=(2.3, 2.6), w=0.3, life=16, ease="OUT_CUBIC", col=("WHITE", "NONE", "ICE_CYAN"), alpha=0.95,
          ground=True),
        decal(15, 2.6, "sigil", col="ICE_WHITE", glow=True, life=70, alpha=0.9, sec=False),
        M("beam", t=16, len=5, w=0.3, life=18, grow=4, vertical=True, col=("ICE_WHITE", "WHITE", "NONE"), band="SOFT",
          scroll=-0.6, alpha=0.45, nofirst=True),
        P(t=(16, 34), n=2, spr="FLAKE", fr="rand", shape=("disc", 0, 2.4), ground=True, vu=(0.06, 0.14), drag=0.97,
          life=(18, 26), size=(0.1, 0.05, "LINEAR"), col="WHITE", a=(0.95, 0.1, 0.5), glow=True, roll=(True, 0, 0.1)),
        P(t=(16, 20), n=2, spr="DUST", fr="age", shape=("ring", 2.0, 2.5), ground=True, v=(0.02, 0.05), life=(18, 24),
          size=(0.3, 0.7, "OUT_CUBIC"), col="ICE_WHITE", a=(0.35, 0.1, 0.6), sec=True),
        # afterglow: a few flakes come back down
        P(t=(30, 44), rate=0.6, spr="FLAKE", fr=1, shape=("disc", 0, 2.4), at=(0, 3.2, 0), vu=(-0.06, -0.04),
          life=(26, 34), size=(0.09, 0.06, "LINEAR"), col="WHITE", a=(0.85, 0.2, 0.4), glow=True, sec=True),
      ]),
    E("REL_HAKKA", 76, "LARGE", "ICE_WHITE",
      doc="Hakka no Togame: the long stillness is the release. Cold creeps out, everything stops, a white shell "
          "closes over the wielder, holds, and cracks",
      layers=[
        # wind-up 0-12: mist walks out along the ground; flakes appear and do not fall
        snd(0, T + "ice_freeze", 0.9, 1.2),       # its final clink lands on the release (tick 22)
        P(t=(0, 12), n=3, spr="DUST", fr="age", shape=("ring", 0.5, 1.2), ground=True, v=(0.12, 0.22), drag=0.94,
          life=(26, 34), size=(0.5, 1.2, "OUT_CUBIC"), col="ICE_WHITE", a=(0.45, 0.15, 0.5)),
        P(t=(2, 12), n=3, spr="FLAKE", fr=1, shape=("sphere", 1.0, 5.5), at=(0, 2, 0), life=(34, 44),
          size=(0.09, 0.09, "LINEAR"), col="WHITE", a=(0.9, 0.3, 0.2), glow=True),
        M("ring", t=0, r=(0.4, 6.5), w=0.2, life=20, ease="LINEAR", col=("WHITE", "NONE", "NONE"), alpha=0.6,
          ground=True),
        fov(2, -0.09, 20),
        # still 12-22: ten ticks of nothing but the hanging flakes and a held note
        snd(13, T + "bankai", 0.8, 1.0),
        # release 22: the shell closes and holds
        snd(22, "block.conduit.activate", 0.7, 0.6),
        scr(22, "frost", "ICE_CYAN", 1.0, 46, r=14), scr(22, "iris", "WHITE", 0.8, 14, r=14),
        scr(22, "pulse", "WHITE", 1.0, 6), shake(22, 0.8, 16, 6), fov(22, 0.06, 8),
        M("dome", t=22, r=(0.5, 6.8), life=7, ease="OUT_QUART", col=("WHITE", "NONE", "NONE"), alpha=0.75,
          ground=True),
        M("dome", t=26, r=(6.8, 6.8), life=36, ease="LINEAR", col=("ICE_WHITE", "NONE", "ICE_DEEP"), alpha=0.5,
          ground=True),
        M("beam", t=22, len=12, w=0.4, life=30, grow=3, vertical=True, col=("WHITE", "WHITE", "ICE_CYAN"),
          band="SOFT", scroll=-0.3, alpha=0.5, nofirst=True),
        ground_ring(22, (0.5, 7.0), w=1.0, life=14, lead="WHITE", trail="ICE_DEEP"),
        decal(23, 4.0, "frost", col="ICE_CYAN", glow=True, life=120, sec=False),
        decal(24, 3.0, "frost", col="ICE_CYAN", glow=True, life=110, at=(3.6, 0, 2)),
        decal(24, 3.0, "frost", col="ICE_CYAN", glow=True, life=110, at=(-3.6, 0, -2)),
        # 48: the shell cracks and falls as shards
        snd(47, T + "ice_crack", 1.0, 0.7),
        P(t=(48, 50), n=16, spr="SHARD", fr="rand", shape=("sphere", 5.5, 6.8), at=(0, 0.5, 0), vj=0.05, grav=0.03,
          drag=0.97, life=(18, 26), size=(0.2, 0.12, "LINEAR"), col=("WHITE", "ICE_CYAN"), a=(1, 0, 0.4), glow=True,
          roll=(True, 0, 0.3)),
        M("ring", t=48, r=(6.8, 7.6), w=0.3, life=10, col=("WHITE", "NONE", "NONE"), alpha=0.7, ground=True),
        P(t=(50, 70), rate=0.9, spr="FLAKE", fr=1, shape=("disc", 0, 6.0), at=(0, 4, 0), vu=(-0.06, -0.03),
          life=(26, 34), size=(0.1, 0.07, "LINEAR"), col="WHITE", a=(0.85, 0.2, 0.4), glow=True, sec=True),
      ]),

    # ============================================================================================ Zabimaru
    E("REL_ZABIMARU", 42, "LARGE", "ZABIMARU_RED",
      doc="Zabimaru: a hand runs down the blade, a short beat, the segments snap out one after another and the whip "
          "goes round once. Fast and rough.",
      layers=[
        # wind-up 0-5: sparks run along the blade as it is drawn through the hand
        snd(0, T + "shikai", 0.8, 2.0), snd(2, "block.chain.hit", 0.9, 0.8),
        P(t=(0, 5), n=2, spr="SPARK", fr="rand", shape=("line", 0, 0.05), l=(0.5, 1.6), at=(0.4, 1.2, 0),
          v=(0.05, 0.15), vu=(0.02, 0.1), grav=0.02, drag=0.86, life=(4, 7), size=(0.12, 0.04, "LINEAR"),
          col=("WHITE", "$c"), a=(1, 0, 0.5), glow=True, fc="vel"),
        fov(0, -0.03, 6),
        # still 5-7
        glint(5, (0.4, 1.3, 1.6), 0.4, "WHITE", 3),
        # release 7-12: seven segments lock out along the reach, one per tick
        snd(8, "block.chain.hit", 1.0, 1.0), snd(9, "block.chain.hit", 1.0, 1.15),
        snd(10, "block.chain.hit", 1.0, 1.3), snd(11, "block.chain.hit", 1.0, 1.45),
        snd(8, T + "chain_lash", 1.0, 1.0),       # its crack lands on the sweep (tick 13)
        scr(8, "fangs", "$c", 0.9, 18), shake(7, 0.7, 12, 5), shake(13, 1.0, 12, 6), fov(12, 0.06, 8),
        M("lash", t=7, r=(0.5, 0.5), len=6.5, w=0.3, life=8, reveal=5, at=(0.4, 1.2, 0),
          col=("$c", "BONE_WHITE", "BANKAI_BLACK"), band="EDGE", alpha=1.0),
        P(t=(7, 12), n=2, spr="SEGMENT", fr=0, shape=("line", 0, 0), l=(0.8, 6.5), at=(0.4, 1.2, 0),
          life=(7, 9), size=(0.4, 0.34, "LINEAR"), col=("BONE_WHITE", "$c"), a=(1, 0, 0.3), bright=True),
        sparks(8, 6, col=("WHITE", "$c"), speed=(0.15, 0.3), at=(0.4, 1.2, 3), sec=False),
        sparks(11, 6, col=("WHITE", "$c"), speed=(0.15, 0.3), at=(0.4, 1.2, 6), sec=False),
        # 13: the whip goes round
        M("blade", t=13, pivot=True, r=(2.0, 4.6), grow=4, ease="OUT_QUART", w=0.6, span=330, sweep=5,
          roll=(-10, 0), life=12, at=(0, 1.0, 0), col=("$c", "BONE_WHITE", "BANKAI_BLACK"), alpha=1.0),
        P(t=(13, 18), n=3, spr="SEGMENT", fr=0, shape=("ring", 4.2, 4.6), h=(0.8, 1.2), even=-66, vt=(-0.2, -0.2),
          life=(5, 7), size=(0.36, 0.3, "LINEAR"), col=("BONE_WHITE", "$c"), a=(1, 0, 0.4), bright=True),
        flash(13, 0.9, col="$cl", at=(0, 1.1, 4.4)),
        dust_ring(14, 12, r=2.5, speed=(0.25, 0.4)),
        ground_ring(14, (2.0, 5.5), w=0.3, life=10, lead="$c", trail="NONE", alpha=0.6),
        # afterglow: grit and a red hackle
        wisps((16, 38), 0.8, r=0.5, h=(0, 1.8), size=0.22, life=(14, 20), col=("$c", "$cd"), alpha=0.6, sec=True),
      ]),
    E("REL_HIHIO_ZABIMARU", 80, "HUGE", "ZABIMARU_RED",
      doc="Hihio Zabimaru: vertebrae coil up out of the ground around the wielder, the skull forms overhead in "
          "silence, and it roars",
      layers=[
        # wind-up 0-14: bone climbs in a coil, the red mane comes with it
        snd(0, "block.bone_block.break", 1.0, 0.5), snd(3, "block.bone_block.break", 1.0, 0.6),
        snd(6, "block.bone_block.break", 1.0, 0.7), snd(9, "block.bone_block.break", 1.0, 0.8),
        snd(12, "block.bone_block.break", 1.0, 0.9),
        P(t=(0, 14), n=1, spr="SEGMENT", fr=1, shape=("ring", 2.2, 2.2), even=52, orbit=(0.12, -0.02, 0.2),
          at=(0, -0.3, 0), life=34, size=(0.45, 0.45, "LINEAR"), col=("BONE_WHITE", "HOLLOW_BONE"),
          a=(1, 0.1, 0.15), bright=True),
        P(t=(1, 14), n=1, spr="WISP", fr="age", shape=("ring", 2.2, 2.2), even=52, orbit=(0.12, -0.02, 0.2),
          at=(0, 0.0, 0), life=(14, 18), size=(0.45, 0.15, "IN_CUBIC"), col=("MANE_RED", "$c"), a=(0.8, 0.1, 0.5),
          bright=True),
        M("ring", t=0, r=(0.5, 3.0), w=0.3, life=14, ease="LINEAR", col=("$c", "NONE", "BANKAI_BLACK"), alpha=0.7,
          ground=True),
        decal(1, 2.6, "crack", col="SCORCH", life=120, alpha=0.9),
        dust_ring(1, 10, r=1.6, speed=(0.1, 0.2)),
        fov(2, -0.08, 16), shake(2, 0.35, 12, 12),
        # still 14-20: the skull is simply there, small, overhead. No sound.
        P(t=(14, 15), spr="SEGMENT", fr=2, at=(0, 5.6, 1.2), life=7, size=(0.25, 0.7, "OUT_CUBIC"),
          col=("BONE_WHITE", "HOLLOW_BONE"), a=(1, 0.3, 0.05), bright=True),
        glint(18, (0.25, 5.75, 1.2), 0.35, "HOLLOW_EYE", 3),
        # release 20: the roar
        snd(11, T + "bankai", 1.0, 1.0), snd(20, "entity.ravager.roar", 1.0, 0.7),
        snd(12, T + "chain_lash", 0.8, 0.6),      # the coil's crack lands with the roar (tick 20)
        scr(20, "fangs", "BONE_WHITE", 1.0, 30, r=16), scr(20, "pulse", "$c", 0.7, 5, r=16),
        shake(20, 2.2, 22, 18), fov(20, 0.1, 12),
        P(t=(20, 21), spr="SEGMENT", fr=2, at=(0, 5.6, 1.2), life=44, size=(0.7, 2.3, "OUT_BACK"),
          col=("BONE_WHITE", "HOLLOW_BONE"), a=(1, 0, 0.25), bright=True),
        M("helix", t=20, r=(2.2, 1.3), len=5.0, turns=2.0, w=0.55, reveal=4, life=40, band="EDGE",
          col=("BONE_WHITE", "HOLLOW_BONE", "BANKAI_BLACK"), alpha=1.0),
        M("helix", t=20, r=(2.4, 1.5), len=5.0, turns=2.0, w=0.3, reveal=4, life=40, band="FLAME", scroll=0.6,
          col=("MANE_RED", "$c", "NONE"), alpha=0.8, at=(0, 0.3, 0), sec=True),
        # the roar itself: rings leaving the jaws
        M("ring", t=20, r=(0.4, 5.0), w=0.6, life=10, normal=True, at=(0, 5.4, 2.6), col=("$cl", "NONE", "$cd"),
          alpha=0.9),
        M("ring", t=23, r=(0.4, 6.5), w=0.4, life=12, normal=True, at=(0, 5.4, 3.4), col=("$c", "NONE", "NONE"),
          alpha=0.7),
        M("ring", t=26, r=(0.4, 8.0), w=0.25, life=14, normal=True, at=(0, 5.4, 4.2), col=("$c", "NONE", "NONE"),
          alpha=0.5, sec=True),
        M("dome", t=20, r=(1.0, 8.0), life=12, ease="OUT_QUART", col=("$c", "NONE", "NONE"), alpha=0.5, ground=True),
        ground_ring(20, (1.0, 8.5), w=0.9, life=16, lead="$c", trail="BANKAI_BLACK"),
        dust_ring(20, 18, r=1.2, speed=(0.4, 0.6)),
        P(t=(20, 22), n=10, spr="SHARD", fr="rand", shape=("ring", 1.5, 2.4), h=(0, 4), v=(0.2, 0.45), vu=(0.05, 0.2),
          grav=0.03, drag=0.94, life=(16, 22), size=(0.14, 0.08, "LINEAR"), col="BONE_WHITE", a=(1, 0, 0.4),
          roll=(True, 0, 0.4)),
        # afterglow: the mane burns along the coil, bone dust sifts down
        P(t=(24, 64), rate=1.6, spr="WISP", fr="age", shape=("ring", 1.3, 2.3), h=(0.3, 5.2), vu=(0.03, 0.06),
          curl=0.8, life=(14, 20), size=(0.4, 0.1, "IN_CUBIC"), col=("MANE_RED", "$c"), a=(0.75, 0.1, 0.5),
          bright=True),
        P(t=(24, 60), rate=0.8, spr="DUST", fr="age", shape=("ring", 1.0, 2.6), h=(1, 5), vu=(-0.04, -0.02),
          life=(18, 26), size=(0.15, 0.4, "OUT_CUBIC"), col="BONE_WHITE", a=(0.4, 0.1, 0.6), sec=True),
      ]),

    # ============================================================================================ Ryujin Jakka
    E("REL_RYUJIN_JAKKA", 52, "LARGE", "FIRE_ORANGE",
      doc="Ryujin Jakka: embers lift off the ground in a wide ring, a breath, then the blade is fire and a wall of "
          "flame rolls outward",
      layers=[
        # wind-up 0-8
        snd(0, T + "shikai", 0.8, 2.0), snd(3, T + "flame_whoosh", 0.8, 0.8),
        P(t=(0, 8), n=5, spr="EMBER", fr="age", shape=("ring", 2.0, 4.5), ground=True, vu=(0.06, 0.14), drag=0.97,
          curl=0.5, life=(14, 20), size=(0.08, 0.03, "LINEAR"), col=("FIRE_WHITE", "FIRE_RED"), a=(1, 0.1, 0.5),
          glow=True),
        M("ring", t=0, r=(4.5, 1.0), w=0.4, life=8, ease="IN_CUBIC", col=("$c", "NONE", "FIRE_DARK"), alpha=0.7,
          ground=True),
        fov(1, -0.05, 9),
        # still 8-10: one breath
        glint(8, (0.45, 1.5, 0.55), 0.5, "FIRE_WHITE", 3),
        # release 10
        snd(6, T + "flame_roar", 1.0, 1.0), snd(10, T + "getsuga_impact", 0.6, 1.2),
        scr(10, "heat", "$c", 1.0, 30, r=14), scr(10, "pulse", "FIRE_WHITE", 0.9, 5), shake(10, 1.3, 16, 10),
        fov(10, 0.09, 10),
        flash(10, 1.8, col="FIRE_WHITE", at=(0, 1, 0)),
        # the pillar is wide and short: a bonfire, not a beam
        M("beam", t=10, len=4.5, w=1.7, life=22, grow=3, vertical=True, col=("$c", "FIRE_WHITE", "FIRE_DARK"),
          band="FLAME", scroll=-1.5, alpha=0.9, nofirst=True),
        M("helix", t=10, r=(0.9, 1.6), len=3.6, turns=1.8, w=0.35, reveal=5, life=18, band="FLAME", scroll=1.2,
          col=("FIRE_RED", "FIRE_WHITE", "NONE"), alpha=0.9),
        # the wall of flame: tongues standing in a ring that runs outward
        P(t=(10, 12), n=14, spr="FLAME", fr="age", shape=("ring", 1.0, 1.2), even=13, ground=True, at=(0, 0.5, 0),
          v=(0.55, 0.65), drag=0.88, life=(14, 18), size=(0.6, 0.35, "LINEAR"), col=("FIRE_WHITE", "$c"),
          a=(1, 0.05, 0.4), glow=True, fc="y"),
        P(t=(12, 16), n=8, spr="FLAME", fr="age", shape=("ring", 1.5, 4.5), ground=True, at=(0, 0.4, 0),
          vu=(0.04, 0.1), life=(12, 18), size=(0.45, 0.2, "LINEAR"), col=("FIRE_WHITE", "FIRE_RED"),
          a=(1, 0.1, 0.4), glow=True, fc="y", sec=True),
        ground_ring(10, (0.8, 6.5), w=1.0, life=15, lead="FIRE_WHITE", trail="FIRE_RED"),
        P(t=(10, 12), n=12, spr="EMBER", fr="age", shape=("sphere", 0.2, 0.8), at=(0, 1, 0), v=(0.3, 0.6),
          vu=(0.1, 0.3), grav=0.012, drag=0.92, life=(22, 32), size=(0.09, 0.03, "LINEAR"),
          col=("FIRE_WHITE", "FIRE_RED"), a=(1, 0, 0.5), glow=True),
        decal(11, 3.6, "scorch", life=140),
        # afterglow: smoke and sparks climbing
        P(t=(16, 40), rate=1, spr="DUST", fr="age", shape=("ring", 0.5, 3.0), h=(0, 1), vu=(0.05, 0.09), drag=0.96,
          life=(26, 34), size=(0.5, 1.3, "OUT_CUBIC"), col="SMOKE", a=(0.4, 0.1, 0.6), sec=True),
        rising((14, 46), 1, ("FIRE_WHITE", "FIRE_RED"), rate=1.5, r=(0.4, 3.0), h=(0, 1.5), vu=(0.05, 0.1)),
      ]),
    E("REL_ZANKA", 78, "LARGE", "FIRE_ORANGE",
      doc="Zanka no Tachi: every flame is drawn into the blade and goes out. A long silence over a charred sword. "
          "Then heat with no fire: the ground scorches outward, the air stands in streaks, ash falls",
      layers=[
        # wind-up 0-14: the fire is swallowed
        snd(0, T + "flame_whoosh", 1.0, 0.9), snd(11, T + "bankai", 0.6, 0.7),
        P(t=(0, 12), n=5, spr="FLAME", fr="age", shape=("sphere", 2.6, 4.0), at=(0.45, 1.5, 0.55), attract=0.1,
          drag=0.78, life=(6, 8), size=(0.45, 0.08, "IN_CUBIC"), col=("FIRE_WHITE", "$c"), a=(1, 0.1, 0.2),
          glow=True),
        gather((0, 13), 3, ("FIRE_WHITE", "FIRE_RED"), r=(2.6, 4.2), at=(0.45, 1.5, 0.55), spr="EMBER", fr="age",
               size=(0.09, 0.03), life=(6, 8)),
        M("ring", t=0, r=(6.0, 0.5), w=0.7, life=14, ease="IN_CUBIC", col=("$c", "NONE", "FIRE_DARK"), alpha=0.85,
          ground=True),
        fov(0, -0.1, 22),
        # still 14-24: the flame is out. A burnt blade and a hair of light along its edge.
        snd(14, "block.fire.extinguish", 1.0, 0.6), snd(15, "block.lava.extinguish", 0.6, 0.5),
        P(t=(14, 15), spr="BLADE", fr=0, fc="y", at=(0.45, 1.6, 0.55), life=12, size=(0.8, 0.8, "LINEAR"),
          col="ZANKA_CHAR", a=(1, 0.1, 0.1), nofirst=True),
        P(t=(16, 24), every=2, n=1, spr="STREAK", fr=1, fc="y", at=(0.52, 1.7, 0.55), life=3,
          size=(0.5, 0.5, "LINEAR"), col="ZANKA_GLOW", a=(0.5, 0.2, 0.4), glow=True, nofirst=True),
        P(t=(15, 20), n=1, spr="DUST", fr="age", shape=("sphere", 0, 0.2), at=(0.45, 2.0, 0.55), vu=0.03, life=14,
          size=(0.1, 0.3, "OUT_CUBIC"), col="SMOKE", a=(0.35, 0.1, 0.6)),
        # release 24: heat, and no flame anywhere
        snd(24, "block.basalt.break", 1.0, 0.5),
        snd(26, "block.lava.extinguish", 0.8, 0.7), snd(30, "block.basalt.break", 0.8, 0.7),
        scr(24, "shimmer", "ZANKA_GLOW", 1.0, 46, r=16), shake(24, 0.9, 18, 20), fov(24, 0.05, 14),
        M("dome", t=24, r=(0.8, 9.0), life=18, ease="OUT_CUBIC", col=("ZANKA_GLOW", "NONE", "NONE"), alpha=0.28,
          ground=True),
        M("ring", t=24, r=(0.5, 9.0), w=0.35, life=18, col=("ZANKA_GLOW", "NONE", "ZANKA_CHAR"), alpha=0.7,
          ground=True),
        decal(24, 2.2, "scorch", col="ZANKA_CHAR", life=160, alpha=0.95, sec=False),
        decal(28, 4.0, "scorch", col="ZANKA_CHAR", life=156, alpha=0.9, sec=False),
        decal(33, 6.0, "scorch", col="ZANKA_CHAR", life=150, alpha=0.85, sec=False),
        decal(30, 3.2, "crack", col="ZANKA_GLOW", glow=True, life=90, alpha=0.7),
        # the air stands in pale vertical streaks: the only light is the heat itself
        P(t=(24, 60), n=2, spr="STREAK", fr=1, fc="y", shape=("disc", 0.8, 6.0), ground=True, vu=(0.1, 0.18),
          life=(10, 14), size=(0.55, 0.3, "LINEAR"), col=("ZANKA_GLOW", "FIRE_WHITE"), a=(0.22, 0.3, 0.5),
          glow=True),
        # ash comes down
        P(t=(28, 72), rate=1.5, spr="MOTE", fr=1, shape=("disc", 0, 6.0), at=(0, 4, 0), vu=(-0.06, -0.03), vj=0.01,
          curl=0.2, life=(34, 46), size=(0.06, 0.05, "LINEAR"), col="DEBRIS", a=(0.9, 0.1, 0.3), sec=True),
        P(t=(26, 40), every=2, n=2, spr="EMBER", fr="age", shape=("disc", 1, 6.0), ground=True, life=(20, 30),
          size=(0.07, 0.03, "LINEAR"), col=("ZANKA_GLOW", "FIRE_RED"), a=(0.9, 0.2, 0.6), glow=True, sec=True),
      ]),

    # ============================================================================================ Shinso
    E("REL_SHINSO", 30, "MEDIUM", "SHINSO_WHITE",
      doc="Shinso: almost nothing, then the blade is simply somewhere else. A glint, a beat, one white line out and "
          "back in four ticks",
      layers=[
        snd(0, T + "shikai", 0.5, 2.0), snd(1, T + "lance_extend", 1.0, 1.1),      # rings on the thrust (tick 5)
        glint(0, (0.4, 1.25, 0.5), 0.3, "WHITE", 3),
        # still 3-5
        # release 5: out
        scr(5, "speed", "SHINSO_WHITE", 0.8, 8), fov(5, 0.06, 5), shake(5, 0.4, 8, 3),
        M("beam", t=5, len=13, w=0.09, life=5, grow=1, col=("$c", "WHITE", "NONE"), band="SOFT", scroll=0,
          at=(0.4, 1.25, 0.5)),
        P(t=(5, 6), spr="BLADE", fr=5, fc="y", at=(0.4, 1.25, 13.4), life=4, size=(0.7, 0.7, "LINEAR"), col="WHITE",
          a=(1, 0, 0.5), glow=True, roll=(False, 90, 0)),
        flash(5, 0.7, col="WHITE", at=(0.4, 1.25, 13.5)),
        M("ring", t=5, r=(0.1, 0.9), w=0.08, life=6, normal=True, at=(0.4, 1.25, 0.8), col=("WHITE", "NONE", "NONE"),
          alpha=0.9),
        M("ring", t=6, r=(0.1, 0.7), w=0.06, life=6, normal=True, at=(0.4, 1.25, 6), col=("$c", "NONE", "NONE"),
          alpha=0.7),
        # 9: and back
        snd(9, "item.trident.return", 0.8, 1.8),
        P(t=(9, 10), n=12, spr="STREAK", fr=1, shape=("line", 0, 0.03), l=(1, 13), even=0, fc="dir",
          at=(0.4, 1.25, 0), vf=-0.5, drag=0.8, life=(3, 5), size=(0.5, 0.2, "LINEAR"), col="WHITE",
          a=(0.8, 0, 0.6), glow=True),
        # afterglow: violet motes where the line was
        P(t=(10, 12), n=6, spr="MOTE", fr=2, shape=("line", 0, 0.1), l=(1, 12), at=(0.4, 1.25, 0), vj=0.01,
          life=(12, 18), size=(0.06, 0.02, "LINEAR"), col=("SHINSO_VIOLET", "WHITE"), a=(0.9, 0.1, 0.5), glow=True,
          sec=True),
      ]),
    E("REL_KAMISHINI", 62, "LARGE", "SHINSO_WHITE",
      doc="Kamishini no Yari: the same quiet pose, a longer, falser calm, then the blade crosses the horizon and is "
          "swept flat across everything in front; what it leaves is dust that eats light",
      layers=[
        snd(5, T + "bankai", 0.9, 1.0), snd(7, T + "lance_extend", 1.0, 0.6),      # both land on tick 14
        glint(0, (0.4, 1.25, 0.5), 0.3, "WHITE", 3),
        M("ring", t=2, r=(1.6, 0.3), w=0.06, life=8, ease="IN_CUBIC", col=("$c", "NONE", "NONE"), alpha=0.6,
          ground=True),
        fov(2, -0.07, 12),
        # still 8-14
        glint(11, (0.4, 1.25, 0.5), 0.25, "SHINSO_VIOLET", 3),
        # release 14: thirteen kilometres in one tick
        snd(14, "entity.warden.sonic_boom", 0.6, 1.5),
        scr(14, "speed", "SHINSO_WHITE", 1.0, 14, r=16), scr(14, "pulse", "WHITE", 1.0, 6, r=16),
        shake(14, 1.4, 20, 8), fov(14, 0.12, 8),
        M("beam", t=14, len=44, w=0.16, life=8, grow=1, col=("$c", "WHITE", "SHINSO_VIOLET"), band="SOFT", scroll=0,
          at=(0.4, 1.25, 0.5)),
        M("ring", t=14, r=(0.2, 2.2), w=0.2, life=8, normal=True, at=(0.4, 1.25, 3), col=("WHITE", "NONE", "NONE"),
          alpha=0.9),
        M("ring", t=15, r=(0.2, 2.8), w=0.16, life=9, normal=True, at=(0.4, 1.25, 10), col=("WHITE", "NONE", "NONE"),
          alpha=0.8),
        M("ring", t=16, r=(0.2, 3.4), w=0.12, life=10, normal=True, at=(0.4, 1.25, 19), col=("$c", "NONE", "NONE"),
          alpha=0.7),
        # 17: the sweep: one flat cut through the whole forward arc
        snd(15, T + "slash", 1.0, 0.5),
        M("blade", t=17, pivot=True, r=(14, 14), w=0.5, span=130, sweep=4, roll=(0, 0), life=12, at=(0, 1.25, 0),
          col=("$c", "WHITE", "SHINSO_VIOLET"), alpha=0.9),
        M("blade", t=17, pivot=True, r=(7, 7), w=0.3, span=130, sweep=4, roll=(0, 0), life=10, at=(0, 1.25, 0),
          col=("WHITE", "WHITE", "NONE"), alpha=0.6, sec=True),
        P(t=(17, 21), n=5, spr="DUST", fr="age", shape=("cone", 3, 14), cone=60, at=(0, 0.2, 0), vu=(0.02, 0.05),
          life=(16, 22), size=(0.4, 1.0, "OUT_CUBIC"), col="DUST", a=(0.4, 0.1, 0.6), sec=True),
        # afterglow: the blade's dust, turning to poison
        snd(24, "block.brewing_stand.brew", 0.6, 0.6),
        P(t=(20, 50), n=2, spr="MOTE", fr=2, shape=("cone", 2, 14), cone=62, at=(0, 1.0, 0), vj=0.008,
          vu=(-0.02, 0.0), life=(18, 26), size=(0.07, 0.02, "LINEAR"), col=("WHITE", "SHINSO_VIOLET"),
          a=(0.9, 0.1, 0.5), glow=True),
      ]),

    # ============================================================================================ Benihime
    E("REL_BENIHIME", 46, "LARGE", "BENI_CRIMSON",
      doc="Benihime: drops of red lift off the blade, a beat, and it sings: a crimson bloom of mist with one crescent "
          "standing in it",
      layers=[
        # wind-up 0-9: droplets rise off the blade and hang
        snd(0, "block.brewing_stand.brew", 0.8, 0.7), snd(0, T + "shikai", 0.8, 2.0),
        P(t=(0, 9), n=2, spr="MOTE", fr=0, shape=("line", 0, 0.08), l=(0.4, 1.6), at=(0.4, 1.2, 0), vu=(0.03, 0.07),
          drag=0.94, life=(10, 14), size=(0.08, 0.05, "LINEAR"), col=("$c", "BENI_MIST"), a=(0.95, 0.1, 0.3),
          glow=True),
        M("ring", t=0, r=(2.6, 0.5), w=0.2, life=9, ease="IN_CUBIC", col=("$c", "NONE", "BENI_MIST"), alpha=0.7,
          ground=True),
        fov(1, -0.05, 10),
        # still 9-12
        glint(10, (0.4, 1.3, 1.5), 0.4, "$cl", 3),
        # release 12: "Sing"
        snd(10, T + "slash", 1.0, 0.8),
        snd(13, "entity.vex.charge", 0.8, 0.9),
        scr(12, "mist", "BENI_MIST", 1.0, 30), shake(12, 0.9, 14, 7), fov(12, 0.07, 9),
        flash(12, 1.3, col="$cl", at=(0, 1.1, 0.8)),
        M("blade", t=12, r=(1.6, 2.4), grow=4, ease="OUT_QUART", w=0.8, span=150, sweep=3, roll=(82, 0), life=14,
          at=(0, 1.2, 2.6), col=("$c", "$cl", "BENI_MIST"), alpha=1.0),
        M("dome", t=12, r=(0.6, 4.2), life=14, ease="OUT_CUBIC", col=("BENI_MIST", "NONE", "NONE"), alpha=0.55,
          at=(0, 1, 0)),
        P(t=(12, 15), n=9, spr="DUST", fr="age", shape=("sphere", 0.3, 0.9), at=(0, 1.1, 0), v=(0.12, 0.3),
          drag=0.9, life=(22, 30), size=(0.5, 1.2, "OUT_CUBIC"), col=("$c", "BENI_MIST"), a=(0.5, 0.1, 0.6),
          roll=(True, 0, 0.02)),
        P(t=(12, 14), n=10, spr="MOTE", fr=0, shape=("sphere", 0.2, 0.6), at=(0, 1.1, 0), v=(0.2, 0.45),
          vu=(0.0, 0.1), grav=0.02, drag=0.92, life=(12, 18), size=(0.09, 0.04, "LINEAR"), col=("$cl", "$c"),
          a=(1, 0, 0.5), glow=True, fc="vel"),
        ground_ring(12, (0.5, 4.5), w=0.5, life=13, lead="$c", trail="BENI_MIST"),
        # afterglow: the mist sinks and creeps along the ground
        P(t=(18, 40), rate=1.2, spr="DUST", fr="age", shape=("ring", 0.8, 3.0), ground=True, v=(0.02, 0.05),
          life=(20, 28), size=(0.4, 0.9, "OUT_CUBIC"), col="BENI_MIST", a=(0.45, 0.15, 0.6), sec=True),
      ]),
    E("REL_BENIHIME_ARATAME", 84, "HUGE", "BENI_CRIMSON",
      doc="Kannonbiraki Benihime Aratame: seams of red stitching run out over the ground, a giant figure rises "
          "behind the wielder in silence, and the seams open",
      layers=[
        # wind-up 0-16: stitches run outward along six seams
        snd(0, "block.wool.break", 1.0, 0.5), snd(4, "block.wool.break", 1.0, 0.6), snd(8, "block.wool.break", 1.0, 0.7),
        snd(12, "block.wool.break", 1.0, 0.8), snd(2, "entity.evoker.prepare_summon", 0.6, 0.6),
        P(t=(0, 1), n=6, spr="STITCH", fr=1, shape=("ring", 0.5, 0.5), even=0, ground=True, at=(0, 0.08, 0), v=0.42,
          drag=1.0, life=16, size=(0.26, 0.26, "LINEAR"), col="$cl", a=(1, 0, 0.2), glow=True, fc="flat"),
        [P(t=(1 + 5 * k, 6 + 5 * k), n=6, spr="STITCH", fr=0, shape=("ring", 0.5 + 2.2 * k, 2.7 + 2.2 * k), even=0,
           ground=True, at=(0, 0.06, 0), life=62 - 5 * k, size=(0.2, 0.2, "LINEAR"), col=("$c", "BENI_MIST"),
           a=(0.9, 0.05, 0.3), glow=True, fc="flat") for k in range(3)],
        M("ring", t=0, r=(0.5, 7.2), w=0.2, life=17, ease="LINEAR", col=("$c", "NONE", "NONE"), alpha=0.6, ground=True),
        fov(2, -0.08, 20),
        # still 16-26: she rises behind, dark, and nothing else happens
        snd(17, T + "bankai", 1.0, 1.0),      # detonates as the seams open (tick 26)
        P(t=(16, 17), spr="SILHOUETTE", fc="y", at=(0, 1.0, -3.2), vu=0.28, drag=0.9, life=58,
          size=(2.6, 3.4, "OUT_CUBIC"), col=("BENI_MIST", "BANKAI_BLACK"), a=(0.9, 0.2, 0.25), nofirst=False),
        P(t=(18, 19), spr="SILHOUETTE", fc="y", at=(0, 1.0, -3.25), vu=0.28, drag=0.9, life=56,
          size=(2.75, 3.6, "OUT_CUBIC"), col="$c", a=(0.35, 0.2, 0.25), glow=True),
        # release 26: the seams open
        snd(26, "entity.evoker.cast_spell", 1.0, 0.6), snd(26, "block.wool.break", 1.0, 0.4),
        snd(28, "block.bell.use", 0.5, 0.5),
        scr(26, "crack", "$c", 1.0, 40, r=16), scr(26, "mist", "BENI_MIST", 0.7, 44, r=16),
        scr(26, "pulse", "$cl", 0.8, 5, r=16), shake(26, 1.6, 20, 12), fov(26, 0.1, 12),
        P(t=(26, 30), n=6, spr="GLOW", fr=0, shape=("ring", 0.8, 7.0), even=0, ground=True, at=(0, 0.1, 0),
          life=(26, 32), size=(0.25, 0.5, "OUT_CUBIC"), col=("$cl", "$c"), a=(0.8, 0.05, 0.5), glow=True, fc="flat"),
        decal(26, 4.0, "crack", col="$c", glow=True, life=110, alpha=0.95, sec=False),
        decal(27, 6.5, "crack", col="BENI_MIST", glow=True, life=100, alpha=0.7),
        P(t=(26, 30), n=9, spr="STITCH", fr="rand", shape=("disc", 0.5, 7.0), ground=True, vu=(0.12, 0.3), drag=0.94,
          life=(16, 24), size=(0.2, 0.12, "LINEAR"), col=("$cl", "$c"), a=(1, 0, 0.4), glow=True,
          roll=(True, 0, 0.2)),
        M("helix", t=26, r=(1.0, 3.2), len=6.0, turns=1.5, w=0.07, reveal=8, life=30, band="SOFT",
          col=("$c", "$cl", "NONE"), alpha=0.9),
        M("helix", t=26, r=(1.0, 3.2), len=6.0, turns=1.5, roll=(120, 0), w=0.07, reveal=8, life=30, band="SOFT",
          col=("$c", "$cl", "NONE"), alpha=0.9),
        M("helix", t=26, r=(1.0, 3.2), len=6.0, turns=1.5, roll=(240, 0), w=0.07, reveal=8, life=30, band="SOFT",
          col=("$c", "$cl", "NONE"), alpha=0.9, sec=True),
        ground_ring(26, (0.8, 8.0), w=0.7, life=16, lead="$c", trail="BENI_MIST"),
        P(t=(26, 30), n=6, spr="DUST", fr="age", shape=("ring", 1.0, 6.5), ground=True, vu=(0.03, 0.08),
          life=(24, 32), size=(0.6, 1.5, "OUT_CUBIC"), col=("$c", "BENI_MIST"), a=(0.45, 0.1, 0.6), sec=True),
        # afterglow: threads of red hang in the air
        rising((32, 76), 1, ("$cl", "$c"), spr="STITCH", rate=1.2, r=(0.6, 5.0), h=(0, 3), size=(0.12, 0.06),
               life=(20, 30)),
      ]),

    # ============================================================================================ Suzumebachi
    E("REL_SUZUMEBACHI", 30, "MEDIUM", "SUZU_GOLD",
      doc="Suzumebachi: an assassin's release. Gold winds once round the arm, a beat, the stinger is there, and the "
          "hornet crest flashes once",
      layers=[
        snd(0, T + "shikai", 0.5, 2.0),
        M("helix", t=0, r=(0.3, 0.2), len=0.9, turns=2.0, w=0.05, reveal=4, life=8, band="SOFT", normal=True,
          col=("$c", "WHITE", "NONE"), alpha=0.95, at=(0.4, 1.2, 0.1)),
        # still 4-6
        # release 6
        snd(6, T + "sting_hit", 1.0, 1.0),
        scr(6, "rays", "$c", 0.7, 12), fov(6, 0.04, 5),
        P(t=(6, 7), spr="BLADE", fr=2, fc="y", at=(0.4, 1.2, 1.1), life=16, size=(0.2, 0.5, "OUT_BACK"),
          col=("WHITE", "$c"), a=(1, 0, 0.35), glow=True, roll=(False, 90, 0), nofirst=True),
        glint(6, (0.4, 1.2, 1.6), 0.5, "WHITE", 4),
        P(t=(7, 8), spr="CREST", at=(0, 1.5, 1.2), life=12, size=(0.3, 0.75, "OUT_BACK"), col="SUZU_DARK",
          a=(0.8, 0.05, 0.4), nofirst=True),
        P(t=(7, 8), spr="CREST", at=(0, 1.5, 1.2), life=12, size=(0.28, 0.7, "OUT_BACK"), col="$c", a=(0.95, 0.05, 0.4),
          glow=True, nofirst=True),
        M("ring", t=6, r=(0.15, 1.1), w=0.07, life=7, normal=True, at=(0.4, 1.2, 1.0), col=("$c", "NONE", "NONE"),
          alpha=0.9),
        sparks(6, 6, col=("WHITE", "$c"), speed=(0.1, 0.25), at=(0.4, 1.2, 1.2), size=0.08, sec=False),
        # afterglow: two wing-beats of gold dust
        P(t=(9, 22), every=4, n=4, spr="MOTE", fr=2, shape=("ring", 0.4, 0.7), h=(1.0, 1.6), vj=0.02, life=(8, 12),
          size=(0.06, 0.02, "LINEAR"), col=("WHITE", "$c"), a=(0.9, 0.1, 0.5), glow=True, sec=True),
      ]),
    E("REL_JAKUHO_RAIKOBEN", 74, "LARGE", "SUZU_GOLD",
      doc="Jakuho Raikoben: plates fly in and lock into a missile as long as the wielder, steam vents under its "
          "weight, and it arms with a gold back-blast",
      layers=[
        # wind-up 0-13: armour plates converge on the right arm and lock, one clank each
        snd(0, "item.armor.equip_netherite", 1.0, 0.6), snd(3, "block.anvil.place", 0.5, 0.9),
        snd(6, "block.anvil.place", 0.5, 1.0), snd(9, "block.anvil.place", 0.5, 1.1),
        snd(10, T + "bankai", 1.0, 1.0),      # detonates with the back-blast (tick 19)
        gather((0, 11), 2, ("$c", "WHITE"), r=(2.2, 3.0), at=(0.8, 1.5, 0.3), spr="SEGMENT", fr=5, size=(0.3, 0.16),
               pull=0.1, life=(5, 6), glow=False),
        P(t=(3, 4), spr="BLADE", fr=3, fc="y", at=(0.8, 1.5, 0.3), life=70, size=(0.3, 1.25, "OUT_CUBIC"),
          col=("$c", "FIRE_WHITE"), a=(1, 0.15, 0.1), bright=True, roll=(False, 90, 0), nofirst=True),
        fov(1, -0.07, 14), shake(3, 0.3, 10, 10),
        # still 13-19: its weight settles; steam
        snd(13, "block.anvil.land", 0.5, 0.5),
        decal(13, 2.0, "crack", col="SCORCH", life=110, alpha=0.9),
        P(t=(13, 18), n=2, spr="DUST", fr="age", shape=("sphere", 0, 0.2), at=(0.8, 1.5, -0.8), vf=(-0.12, -0.05),
          vu=0.02, life=(12, 16), size=(0.2, 0.6, "OUT_CUBIC"), col="STEAM", a=(0.5, 0.1, 0.6)),
        # release 19: armed
        snd(19, T + "missile_launch", 0.7, 0.8),
        scr(19, "rays", "$c", 1.0, 26, r=14), scr(19, "pulse", "FIRE_WHITE", 0.9, 5, r=14),
        shake(19, 1.5, 18, 10), fov(19, 0.08, 10),
        # back-blast behind, three reticle rings closing in front
        P(t=(19, 23), n=8, spr="FLAME", fr="age", shape=("cone", 0, 0.3), cone=22, at=(0.8, 1.5, -0.9),
          vf=(-0.9, -0.5), drag=0.88, life=(8, 12), size=(0.35, 0.12, "LINEAR"), col=("FIRE_WHITE", "$c"),
          a=(1, 0, 0.4), glow=True),
        P(t=(20, 30), n=2, spr="DUST", fr="age", shape=("cone", 0.5, 2.5), cone=30, at=(0.8, 1.3, -1.2),
          vf=(-0.3, -0.1), vu=0.03, drag=0.93, life=(24, 32), size=(0.5, 1.4, "OUT_CUBIC"), col="SMOKE",
          a=(0.5, 0.1, 0.6), sec=True),
        M("ring", t=19, r=(2.4, 0.5), w=0.1, life=8, ease="IN_CUBIC", normal=True, at=(0.8, 1.5, 3),
          col=("$c", "NONE", "NONE"), alpha=0.9),
        M("ring", t=22, r=(2.0, 0.4), w=0.1, life=8, ease="IN_CUBIC", normal=True, at=(0.8, 1.5, 5),
          col=("$c", "NONE", "NONE"), alpha=0.9),
        M("ring", t=25, r=(1.6, 0.3), w=0.1, life=8, ease="IN_CUBIC", normal=True, at=(0.8, 1.5, 7),
          col=("WHITE", "NONE", "NONE"), alpha=0.9),
        snd(19, "block.note_block.pling", 0.5, 1.2), snd(22, "block.note_block.pling", 0.5, 1.5),
        snd(25, "block.note_block.pling", 0.6, 2.0),
        P(t=(19, 34), every=3, n=2, spr="BOLT", fr="rand", shape=("sphere", 0.4, 1.3), at=(0.8, 1.5, 0.3),
          life=(3, 4), size=(0.45, 0.35, "LINEAR"), col=("WHITE", "$c"), a=(1, 0, 0.5), glow=True, roll=(True, 0, 0)),
        ground_ring(19, (0.6, 5.5), w=0.6, life=13, lead="$c", trail="SUZU_DARK"),
        dust_ring(19, 14, speed=(0.3, 0.5)),
        # afterglow: heat off the casing
        rising((26, 66), 1, ("FIRE_WHITE", "$c"), rate=0.9, r=(0.2, 0.9), h=(1.0, 1.9)),
      ]),

    # ============================================================================================ Quincy
    E("REL_QUINCY", 42, "LARGE", "QUINCY_BLUE",
      doc="Quincy spirit weapon: Reishi is stripped out of the surroundings in straight lines, a beat, and the bow "
          "stands drawn out of light with the cross at its grip",
      layers=[
        # wind-up 0-10: motes pulled in from far out, in straight lines (Reishi gathered, not grown)
        snd(0, T + "shikai", 0.8, 2.0),
        gather((0, 10), 6, ("$c", "WHITE"), r=(3.5, 5.5), at=(0.3, 1.3, 0.8), spr="STREAK", fr=1, size=(0.35, 0.06),
               pull=0.11, life=(5, 7)),
        fov(1, -0.04, 10),
        # still 10-13
        P(t=(10, 11), spr="SEGMENT", fr=4, at=(0.3, 1.3, 0.8), life=30, size=(0.1, 0.3, "OUT_BACK"),
          col=("WHITE", "$c"), a=(1, 0, 0.3), glow=True, nofirst=True),
        # release 13: the bow
        snd(13, "item.crossbow.loading_end", 1.0, 1.4), snd(13, "block.amethyst_block.chime", 1.0, 1.4),
        scr(13, "lightfall", "$c", 0.8, 20), fov(13, 0.05, 8), shake(13, 0.4, 10, 4),
        M("blade", t=13, pivot=True, r=(1.3, 1.3), w=0.22, span=140, sweep=3, roll=(90, 0), life=26,
          at=(0.3, 1.3, -0.4), col=("$c", "WHITE", "NONE"), alpha=1.0),
        M("beam", t=15, len=2.4, w=0.03, life=24, grow=2, vertical=True, col=("WHITE", "WHITE", "NONE"), band="SOFT",
          scroll=0, at=(0.3, 0.1, 0.05), alpha=0.9),
        flash(13, 0.9, col="$cl", at=(0.3, 1.3, 0.8)),
        M("ring", t=13, r=(0.2, 2.0), w=0.1, life=9, normal=True, at=(0.3, 1.3, 0.8), col=("$cl", "NONE", "NONE"),
          alpha=0.8),
        P(t=(13, 15), n=8, spr="MOTE", fr=2, shape=("sphere", 0.2, 0.5), at=(0.3, 1.3, 0.8), v=(0.1, 0.25),
          drag=0.9, life=(10, 16), size=(0.07, 0.02, "LINEAR"), col=("WHITE", "$c"), a=(1, 0, 0.5), glow=True),
        ground_ring(13, (0.4, 3.0), w=0.2, life=11, lead="$cl", trail="NONE", alpha=0.6),
        # afterglow: light keeps falling into the bow
        P(t=(16, 38), rate=1, spr="STREAK", fr=1, fc="y", shape=("ring", 0.3, 1.4), at=(0.3, 3.2, 0.4),
          vu=(-0.16, -0.1), life=(8, 12), size=(0.25, 0.1, "LINEAR"), col=("WHITE", "$c"), a=(0.6, 0.2, 0.5),
          glow=True, sec=True),
      ]),
    E("REL_VOLLSTANDIG", 76, "HUGE", "QUINCY_WHITE",
      doc="Vollstandig: the light comes from above. A shaft falls on the wielder, holds them in silence, then a halo "
          "closes overhead and the wings open",
      layers=[
        # wind-up 0-12: Reishi torn loose from a wide ring of ground and drawn straight up
        snd(0, "block.beacon.activate", 1.0, 0.8), snd(17, T + "bankai", 1.0, 1.0),    # detonates on tick 26
        P(t=(0, 12), n=5, spr="STREAK", fr=1, fc="y", shape=("ring", 2.5, 6.0), ground=True, vu=(0.3, 0.5),
          life=(8, 12), size=(0.35, 0.1, "LINEAR"), col=("WHITE", "QUINCY_BLUE"), a=(0.7, 0.2, 0.5), glow=True),
        M("ring", t=0, r=(6.0, 1.0), w=0.3, life=12, ease="IN_CUBIC", col=("QUINCY_BLUE", "NONE", "NONE"), alpha=0.7,
          ground=True),
        fov(1, -0.08, 14),
        # 12: the shaft falls (top to bottom), and holds
        snd(12, "block.beacon.power_select", 1.0, 0.6), snd(12, "block.bell.resonate", 0.6, 1.2),
        scr(12, "lightfall", "$c", 1.0, 50, r=16),
        big(12, "pillar", 1.6, 18, 40, "QUINCY_WHITE", "QUINCY_BLUE", ("white",)),
        M("beam", t=12, len=16, w=1.3, life=38, grow=4, vertical=True, col=("QUINCY_BLUE", "WHITE", "NONE"),
          band="SOFT", scroll=1.6, alpha=0.55, nofirst=True),
        P(t=(12, 44), n=3, spr="STREAK", fr=0, fc="y", shape=("disc", 0, 1.3), at=(0, 9, 0), vu=(-0.7, -0.45),
          life=(12, 16), size=(0.5, 0.2, "LINEAR"), col=("WHITE", "QUINCY_BLUE"), a=(0.6, 0.1, 0.4), glow=True),
        ground_ring(13, (0.6, 4.0), w=0.4, life=12, lead="WHITE", trail="QUINCY_BLUE"),
        # still 16-26: only the falling light
        # release 26: halo, cross, wings
        snd(26, "block.amethyst_block.chime", 1.0, 1.0), snd(27, "entity.ender_dragon.flap", 0.9, 1.5),
        scr(26, "pulse", "WHITE", 1.0, 6, r=16), scr(26, "iris", "QUINCY_BLUE", 0.5, 14, r=16),
        shake(26, 1.0, 18, 8), fov(26, 0.1, 12),
        M("ring", t=26, r=(2.2, 0.55), w=0.12, life=10, ease="IN_CUBIC", at=(0, 2.45, 0), col=("WHITE", "NONE", "NONE"),
          alpha=1.0),
        M("helix", t=34, r=(0.55, 0.55), len=0.02, turns=1.0, w=0.07, reveal=2, life=36, band="SOFT",
          col=("WHITE", "WHITE", "QUINCY_BLUE"), alpha=1.0, at=(0, 2.45, 0)),
        P(t=(26, 27), spr="SEGMENT", fr=4, at=(0, 2.2, -0.9), life=44, size=(0.5, 1.5, "OUT_BACK"),
          col=("WHITE", "QUINCY_BLUE"), a=(0.85, 0.05, 0.3), glow=True, nofirst=True),
        P(t=(27, 28), spr="WING", fr=("open", 3), body=22, flip=True, at=(0.75, 1.55, -0.3), life=44,
          size=(0.4, 1.6, "OUT_BACK"), col=("WHITE", "QUINCY_BLUE"), a=(0.9, 0.04, 0.3), glow=True, follow=True,
          nofirst=True),
        P(t=(27, 28), spr="WING", fr=("open", 3), body=-22, at=(-0.75, 1.55, -0.3), life=44,
          size=(0.4, 1.6, "OUT_BACK"), col=("WHITE", "QUINCY_BLUE"), a=(0.9, 0.04, 0.3), glow=True, follow=True,
          nofirst=True),
        M("dome", t=26, r=(0.8, 7.0), life=12, ease="OUT_QUART", col=("QUINCY_WHITE", "NONE", "NONE"), alpha=0.55,
          at=(0, 1, 0)),
        ground_ring(26, (0.8, 8.0), w=0.7, life=15, lead="WHITE", trail="QUINCY_BLUE"),
        P(t=(27, 30), n=10, spr="MOTE", fr=2, shape=("sphere", 0.5, 1.5), at=(0, 1.6, -0.3), v=(0.15, 0.4),
          drag=0.92, life=(16, 24), size=(0.08, 0.02, "LINEAR"), col=("WHITE", "QUINCY_BLUE"), a=(1, 0, 0.5),
          glow=True),
        # afterglow: feathers of light come down
        P(t=(32, 70), rate=1.1, spr="STREAK", fr=1, shape=("ring", 0.6, 2.6), h=(2.0, 3.6), vu=(-0.05, -0.02),
          vj=0.01, curl=0.3, life=(22, 30), size=(0.16, 0.06, "LINEAR"), col=("WHITE", "QUINCY_BLUE"),
          a=(0.8, 0.1, 0.5), glow=True, roll=(True, 0, 0.05), sec=True),
      ]),

    # ============================================================================================ Fullbring
    E("REL_FULLBRING", 40, "MEDIUM", "FULLBRING_GREEN",
      doc="Fullbring: the soul of the thing in the hand is pulled out of it. Square green light snaps in at right "
          "angles, a beat, and a black-edged shape locks around the hand",
      layers=[
        # wind-up 0-8: the ground itself answers: three square steps of light underfoot
        snd(0, T + "shikai", 0.8, 2.0), snd(3, "block.sculk_catalyst.bloom", 0.5, 1.6),
        M("ring", t=0, r=(0.7, 0.7), w=0.1, life=6, col=("$c", "NONE", "FULLBRING_DARK"), alpha=0.9, ground=True),
        M("ring", t=3, r=(1.3, 1.3), w=0.1, life=6, col=("$c", "NONE", "FULLBRING_DARK"), alpha=0.8, ground=True),
        M("ring", t=6, r=(1.9, 1.9), w=0.1, life=6, col=("$c", "NONE", "FULLBRING_DARK"), alpha=0.7, ground=True),
        P(t=(0, 9), n=3, spr="MOTE", fr=1, shape=("box", 0.8, 1.6), h=(0.6, 1.9), l=(0.0, 1.2), attract=0.12,
          drag=0.7, life=(4, 6), size=(0.09, 0.07, "LINEAR"), col=("$c", "WHITE"), a=(1, 0.1, 0.2), glow=True,
          at=(0.4, 0, 0.5)),
        fov(1, -0.04, 9),
        # still 9-12
        glint(10, (0.4, 1.2, 0.6), 0.35, "$cl", 3),
        # release 12
        snd(12, "entity.allay.item_given", 0.9, 0.7),
        scr(12, "pixels", "$c", 0.9, 22), fov(12, 0.05, 8), shake(12, 0.5, 10, 5),
        P(t=(12, 13), spr="SEGMENT", fr=5, at=(0.4, 1.2, 0.6), life=22, size=(0.75, 0.35, "OUT_CUBIC"),
          col="FULLBRING_DARK", a=(0.9, 0, 0.4), nofirst=True),
        P(t=(12, 13), spr="SEGMENT", fr=5, at=(0.4, 1.2, 0.6), life=22, size=(0.7, 0.3, "OUT_CUBIC"),
          col=("WHITE", "$c"), a=(0.95, 0, 0.4), glow=True, nofirst=True),
        M("blade", t=12, r=(0.8, 1.5), grow=3, ease="OUT_QUART", w=0.4, span=160, sweep=2, roll=(35, 20), life=9,
          at=(0.2, 1.2, 1.6), col=("$c", "WHITE", "FULLBRING_DARK"), alpha=0.95),
        ground_ring(12, (0.5, 3.6), w=0.4, life=11, lead="$c", trail="FULLBRING_DARK"),
        P(t=(12, 14), n=8, spr="MOTE", fr=1, shape=("sphere", 0.1, 0.4), at=(0.4, 1.2, 0.6), v=(0.15, 0.35),
          drag=0.86, life=(8, 12), size=(0.09, 0.05, "LINEAR"), col=("WHITE", "$c"), a=(1, 0, 0.5), glow=True),
        # afterglow
        rising((16, 36), 1, ("$c", "FULLBRING_DARK"), spr="MOTE", rate=0.9, r=(0.3, 0.9), h=(0, 1.8),
               size=(0.07, 0.05), life=(12, 18)),
      ]),
    E("REL_FULLBRING_COMPLETE", 66, "LARGE", "FULLBRING_GREEN",
      doc="Completed Fullbring: plates of bone-white light fly in from all round and lock onto the body one by one; "
          "a beat with every plate in place; then the green core lights",
      layers=[
        # wind-up 0-16: plates converge, in four waves, each with its clank
        snd(0, "item.armor.equip_netherite", 0.9, 0.8), snd(4, "item.armor.equip_netherite", 0.9, 0.9),
        snd(8, "item.armor.equip_netherite", 0.9, 1.0), snd(12, "item.armor.equip_netherite", 0.9, 1.1),
        snd(12, T + "bankai", 1.0, 1.0),      # detonates as the core lights (tick 21)
        gather((0, 14), 3, ("HOLLOW_BONE", "WHITE"), r=(2.6, 3.6), at=(0, 1.1, 0), spr="SEGMENT", fr=5,
               size=(0.3, 0.14), pull=0.1, life=(5, 7), glow=False),
        M("ring", t=0, r=(1.0, 1.0), w=0.12, life=6, col=("$c", "NONE", "FULLBRING_DARK"), alpha=0.9, ground=True),
        M("ring", t=4, r=(1.7, 1.7), w=0.12, life=6, col=("$c", "NONE", "FULLBRING_DARK"), alpha=0.8, ground=True),
        M("ring", t=8, r=(2.4, 2.4), w=0.12, life=6, col=("$c", "NONE", "FULLBRING_DARK"), alpha=0.7, ground=True),
        M("ring", t=12, r=(3.1, 3.1), w=0.12, life=6, col=("$c", "NONE", "FULLBRING_DARK"), alpha=0.6, ground=True),
        fov(1, -0.07, 16),
        # still 16-21: the armour is whole and dark
        P(t=(16, 17), n=6, spr="SEGMENT", fr=5, shape=("ring", 0.4, 0.45), even=0, h=(0.5, 1.7), life=44,
          size=(0.26, 0.26, "LINEAR"), col=("HOLLOW_BONE", "WHITE"), a=(0.9, 0.05, 0.3), bright=True, follow=True,
          nofirst=True),
        # release 21: the core lights
        snd(21, "block.respawn_anchor.set_spawn", 1.0, 0.8),
        scr(21, "pixels", "$c", 1.0, 34, r=14), scr(21, "pulse", "$cl", 0.8, 5, r=14), shake(21, 1.2, 16, 9),
        fov(21, 0.09, 10),
        hot(21, 0.9, 14, at=(0, 1.2, 0), col="$c", nofirst=True),
        M("dome", t=21, r=(0.6, 5.5), life=11, ease="OUT_QUART", col=("$c", "NONE", "FULLBRING_DARK"), alpha=0.6,
          at=(0, 1, 0)),
        M("helix", t=21, r=(0.7, 0.9), len=2.2, turns=2.0, w=0.12, reveal=5, life=22, band="NOISE", scroll=0.8,
          col=("$c", "WHITE", "FULLBRING_DARK"), alpha=0.9),
        M("helix", t=21, r=(0.7, 0.9), len=2.2, turns=2.0, roll=(180, 0), w=0.12, reveal=5, life=22, band="NOISE",
          scroll=0.8, col=("FULLBRING_DARK", "$c", "NONE"), alpha=0.9, blend=True),
        ground_ring(21, (0.6, 6.0), w=0.7, life=14, lead="$c", trail="FULLBRING_DARK"),
        ground_ring(24, (0.8, 8.0), w=0.3, life=16, lead="$cl", trail="NONE", alpha=0.5, sec=True),
        P(t=(21, 23), n=12, spr="MOTE", fr=1, shape=("sphere", 0.3, 0.8), at=(0, 1.1, 0), v=(0.25, 0.5), drag=0.86,
          life=(10, 14), size=(0.1, 0.06, "LINEAR"), col=("WHITE", "$c"), a=(1, 0, 0.5), glow=True),
        dust_ring(21, 12, speed=(0.3, 0.45)),
        # afterglow
        rising((26, 60), 1, ("$c", "FULLBRING_DARK"), spr="MOTE", rate=1.1, r=(0.3, 1.0), h=(0, 1.9),
               size=(0.07, 0.05), life=(14, 20)),
      ]),
]
