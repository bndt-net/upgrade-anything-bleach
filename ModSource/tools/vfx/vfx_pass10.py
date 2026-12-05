"""Pass 10: the Shikai releases and the main Shikai attacks get what the Bankai pass gave the Bankai (hybrid: on top of
every existing layer, never replacing one). augment(EFFECTS) appends, in place:

  SHIKAI: one `big` layer per Shikai release on its release beat, its own silhouette and motion (big_moment.fsh shapes
      17-25, timed in the shader in seconds from the layer's tick), with a few particle layers that dress it; Hyorinmaru
      has particles only, its dragon is VfxIce's 3D ice blocks. Each is
      clearly smaller than its Bankai (radius about a quarter to a half, a shorter life) and asks for fewer screen flags:
      no scene dimming, no colour drain, no ripple; one character flag at most (Zangetsu's shock ring, Ryujin Jakka's
      heat, Suzumebachi's flash).
  ATTACKS: the main Shikai attacks, a `big` layer each (shapes 26-32, and 20 / 22 / 23 / 24 / 25 shared with the
      releases) plus mesh rings or arcs and particles for a stronger travel and hit:
        Getsuga Tensho      a crescent rides the shot; a wider one that thins out where it lands
        Senbonzakura        four petal streams wound round the aim
        Hyorinmaru          frost off VfxIce's block dragon; an ice bloom where it lands
        Sode no Shirayuki   Tsukishiro: the moon circle drawn on the ground, a wall of cold light up off it at 0.5 s
        Zabimaru            the segmented whip runs out along the aim and is drawn back
        Ryujin Jakka        a wall of flame rides the wave; a flame pillar where it lands
        Shinso              the blade shoots out to the reach and back
        Benihime            Nake: a crimson bolt shedding rings rides the shot; a crimson net bursts where it lands
        Suzumebachi         Flash Sting: the striped stinger and the crest flash open at the end of the dash

Riding (VfxBigMoment): "getsuga", "ice_dragon", "flame_wave" and "nake" ride their instance while it follows a shot (the
client-attached trails) or moves (a server-called trail segment); they take a slot only while two are free
(VfxTune.BIG_MINOR_FREE), like a plain Cero beam, so trails never crowd out a release. "extend" and "whip" with height 0
take the instance's reach (its direction's length). The aimed shapes (getsuga, petals, extend, whip, sting and the
riding ones) are pitched with the direction.

Imported at the bottom of vfx_defs.py, after pass 9.
"""
from vfx_defs import P, M, sparks, ground_ring
from vfx_releases import snd, petals, T


def big(t, fx, radius, height, life, body, rim, flags=("glow",), at=(0, 0, 0), end=False, once=False):
    kw = dict(t=t, fx=fx, r=(radius, height), life=life, col=(body, rim, "NONE"), flags=flags, at=at)
    if end:
        kw["end"] = True
    if once:
        kw["once"] = True
    return M("big", **kw)


def streaks_up(t, rate, r, col=("WHITE", "$c"), speed=(0.3, 0.45), life=(10, 14), size=(0.32, 0.1), sec=False):
    """Reiatsu streaks shooting up off a ring round the feet."""
    return P(t=t, rate=rate, spr="STREAK", fr=0, shape=("ring", r[0], r[1]), at=(0, 0.1, 0), vu=speed, drag=0.9,
             life=life, size=(size[0], size[1], "OUT_CUBIC"), col=col, a=(0.85, 0.1, 0.5), glow=True, fc="y", sec=sec)


# ------------------------------------------------------------------------------------------------ the releases

SHIKAI = {
    # a blue-white column bursts up round him in licking tongues, the cleaver standing dark at his side; shock ring
    "REL_ZANGETSU": [
        big(12, "zangetsu", 1.1, 7.5, 26, "$c", "WHITE", ("rings", "shock", "core", "glow")),
        # the column's rush: streaks pouring up it, a second wave as it thins
        streaks_up((12, 24), 2.2, (0.35, 0.7), speed=(0.45, 0.6)),
        streaks_up((24, 36), 0.8, (0.3, 0.55), col=("$cl", "$c"), speed=(0.3, 0.4), sec=True),
        # flecks drawn up off the ground in the wind-up, before the column
        P(t=(3, 11), rate=0.9, spr="MOTE", fr="rand", shape=("ring", 1.2, 2.2), at=(0, 0.1, 0), vu=(0.06, 0.1),
          attract=0.04, drag=0.85, life=(8, 11), size=(0.08, 0.03, "LINEAR"), col=("WHITE", "$cl"), a=(0.9, 0.2, 0.3),
          glow=True, sec=True),
    ],
    # the blade comes apart from the tip into three petal streams that spiral up round him and scatter
    "REL_SENBONZAKURA": [
        big(13, "sakura", 1.4, 3.4, 30, "SAKURA_PINK", "WHITE", ("glow",)),
        petals((14, 30), 2, ("ring", 0.8, 1.6), h=(0.2, 2.8), orbit=(0.22, 0.03, 0.06), drag=0.95, life=(16, 22)),
        P(t=(13, 14), n=8, spr="PETAL", fr=("loop", 3), phase=True, shape=("sphere", 0.1, 0.3), at=(0, 1.6, 0.45),
          v=(0.12, 0.22), vu=(0.02, 0.06), drag=0.9, curl=0.4, life=(18, 24), size=(0.18, 0.12, "LINEAR"), col="WHITE",
          a=(1, 0.05, 0.35), bright=True),
    ],
    # no big layer: VfxIce coils a dragon of 3D ice blocks up round him (shape 19 "dragon" stays in the shader, unused)
    "REL_HYORINMARU": [
        # water flung off the coil, then frost off the frozen body
        P(t=(13, 21), rate=1.6, spr="MOTE", fr="rand", shape=("ring", 1.3, 1.8), h=(0.4, 5.0), v=(0.06, 0.12),
          vu=(0.02, 0.08), grav=0.02, drag=0.92, life=(10, 14), size=(0.08, 0.04, "LINEAR"), col=("WATER_BLUE", "WHITE"),
          a=(0.9, 0.1, 0.4), glow=True),
        P(t=(21, 40), rate=0.9, spr="FLAKE", fr="rand", shape=("ring", 1.2, 1.9), h=(0.4, 5.5), vu=(-0.01, 0.02),
          drag=0.95, curl=0.4, life=(20, 28), size=(0.11, 0.05, "LINEAR"), col=("WHITE", "ICE_CYAN"), a=(0.9, 0.1, 0.5),
          glow=True, sec=True),
        snd(21, T + "ice_freeze", 0.6, 1.5),
    ],
    # the moon circle drawn on the ground from the front; a pale wall of light rises off it on the release beat
    "REL_SHIRAYUKI": [
        big(5, "moon", 2.4, 3.0, 34, "ICE_CYAN", "WHITE", ("glow",), at=(0, 0.05, 0)),
        P(t=(15, 34), rate=1.4, spr="FLAKE", fr="rand", shape=("ring", 2.2, 2.4), at=(0, 0.1, 0), vu=(0.06, 0.12),
          drag=0.94, curl=0.3, life=(18, 26), size=(0.1, 0.04, "LINEAR"), col=("WHITE", "ICE_CYAN"), a=(0.9, 0.1, 0.5),
          glow=True),
    ],
    # the segments lash out and the tip sweeps round him at chest height
    "REL_ZABIMARU": [
        big(12, "fangs", 1.0, 2.0, 20, "BLADE_STEEL", "ZABIMARU_RED", ("rings", "shock", "glow")),
        sparks(14, 10, col=("WHITE", "ZABIMARU_RED"), speed=(0.2, 0.4), shape=("ring", 2.0, 2.3), at=(0, 1.1, 0),
               sec=False),
    ],
    # the blade stands, then bursts into a pillar of flame
    "REL_RYUJIN_JAKKA": [
        big(10, "flame", 1.0, 6.0, 28, "FIRE_ORANGE", "FIRE_WHITE", ("heat", "core", "glow", "rings")),
        P(t=(11, 26), rate=1.4, spr="FLAME", fr="age", shape=("ring", 0.3, 0.8), at=(0, 0.2, 0), vu=(0.22, 0.32),
          drag=0.9, curl=0.5, life=(10, 14), size=(0.45, 0.2, "LINEAR"), col=("FIRE_WHITE", "$c"), a=(0.9, 0.1, 0.5),
          glow=True),
    ],
    # one flat blade out and back along his facing
    "REL_SHINSO": [
        big(5, "extend", 1.0, 13.0, 10, "SHINSO_WHITE", "SHINSO_VIOLET", ("core", "glow"), at=(0.4, 1.25, 0.5)),
        sparks(6, 6, col=("WHITE", "SHINSO_VIOLET"), speed=(0.15, 0.3), at=(0.4, 1.25, 13.5)),
    ],
    # a crimson net thrown up round her from the ground
    "REL_BENIHIME": [
        big(12, "net", 2.6, 1.0, 28, "BENI_CRIMSON", "$cl", ("rings", "glow")),
        P(t=(12, 26), rate=1.0, spr="MOTE", fr="rand", shape=("ring", 2.4, 2.7), h=(0.1, 2.4), vu=(0.01, 0.03),
          drag=0.95, life=(16, 22), size=(0.07, 0.03, "LINEAR"), col=("$cl", "BENI_CRIMSON"), a=(0.9, 0.1, 0.5),
          glow=True, sec=True),
    ],
    # the striped stinger shoots out at the hand and the crest flashes open at its point
    "REL_SUZUMEBACHI": [
        big(6, "sting", 1.0, 1.1, 14, "SUZU_DARK", "SUZU_GOLD", ("flash", "core", "glow"), at=(0.4, 1.2, 0.1)),
        sparks(7, 8, col=("WHITE", "SUZU_GOLD"), speed=(0.12, 0.25), at=(0.4, 1.2, 1.2)),
    ],
}

# ------------------------------------------------------------------------------------------------ the attacks

ATTACKS = {
    # ---- Zangetsu: Getsuga Tensho
    "GETSUGA_TRAIL": [
        big(0, "getsuga", 1.3, 0, 20, "$c", "$cl", ("glow", "core"), once=True),
        # the cut leaving the blade: one ring thrown round the line of flight at the start
        M("ring", t=0, r=(0.4, 2.4), w=0.12, life=7, normal=True, col=("WHITE", "NONE", "$c"), alpha=0.8, once=True),
    ],
    "GETSUGA_IMPACT": [
        big(0, "getsuga", 1.6, 0, 16, "$c", "WHITE", ("glow", "rings", "core")),
        # a second, slanted arc thrown wide, as the crescent's
        M("arc", t=0, r=(4.2, 4.2), w=0.3, span=160, sweep=2, life=9, roll=(55, 0), at=(0, 0, -3.6),
          col=("WHITE", "$cl", "NONE"), alpha=0.7),
        ground_ring(1, (0.5, 4.2), w=0.35, life=10, alpha=0.7, sec=True),
    ],
    # ---- Senbonzakura: the scatter
    "PETAL_CONE": [
        big(0, "petals", 1.5, 8.5, 22, "SAKURA_PINK", "WHITE", ("glow",)),
        M("ring", t=0, r=(0.2, 1.4), w=0.08, life=6, normal=True, col=("SAKURA_PALE", "NONE", "$c"), alpha=0.8),
    ],
    # ---- Hyorinmaru: the ice dragon itself is VfxIce's 3D ice blocks following the shot (shape 28 "ice_dragon" stays
    # in the shader, unused); this pass adds only the frost it sheds and the bloom where it lands
    "ICE_DRAGON_TRAIL": [
        P(t=(0, 12), rate=0.8, spr="FLAKE", fr="rand", shape=("sphere", 0.3, 0.8), v=(0.02, 0.05), grav=0.01, drag=0.9,
          life=(14, 20), size=(0.1, 0.04, "LINEAR"), col=("WHITE", "$c"), a=(0.9, 0.1, 0.5), glow=True, sec=True),
    ],
    "ICE_IMPACT": [
        big(0, "ice_bloom", 1.2, 0, 26, "ICE_CYAN", "ICE_WHITE", ("glow", "rings")),
        # the bloom cracks at 0.35 s and sheds shards
        snd(7, T + "ice_crack", 0.7, 1.5),
        P(t=(8, 9), n=10, spr="SHARD", fr="rand", shape=("sphere", 0.3, 1.2), v=(0.08, 0.16), vu=(0.05, 0.12),
          grav=0.03, drag=0.95, life=(14, 20), size=(0.12, 0.08, "LINEAR"), col=("ICE_WHITE", "$c"), a=(1, 0, 0.4),
          glow=True, roll=(True, 0, 0.3)),
    ],
    # ---- Sode no Shirayuki: Some no mai, Tsukishiro
    "TSUKISHIRO": [
        big(0, "moon", 2.5, 9.0, 34, "ICE_CYAN", "WHITE", ("glow",), at=(0, 0.05, 0)),
        P(t=(10, 24), rate=2.0, spr="FLAKE", fr="rand", shape=("disc", 0, 2.4), at=(0, 0.1, 0), vu=(0.15, 0.3),
          drag=0.93, curl=0.3, life=(14, 20), size=(0.12, 0.05, "LINEAR"), col=("WHITE", "ICE_CYAN"), a=(0.95, 0.1, 0.5),
          glow=True),
    ],
    # ---- Zabimaru: the whip (Howl)
    "ZABIMARU_LASH": [
        big(0, "whip", 1.0, 0, 12, "BLADE_STEEL", "$c", ("glow",)),
        # the crack at the end of the lash
        sparks(3, 8, col=("WHITE", "$c"), speed=(0.2, 0.4), end=True),
        M("ring", t=3, r=(0.2, 1.3), w=0.08, life=6, normal=True, col=("WHITE", "NONE", "$c"), alpha=0.8, end=True),
    ],
    # ---- Ryujin Jakka: the flame wave
    "FLAME_WAVE_TRAIL": [
        big(0, "flame_wave", 1.2, 1.8, 20, "$c", "FIRE_WHITE", ("glow",), once=True),
        P(t=(0, 12), rate=1.0, spr="FLAME", fr="age", shape=("ring", 0.4, 1.1), h=(-0.4, 0.6), vu=(0.06, 0.12),
          drag=0.9, curl=0.4, life=(8, 12), size=(0.35, 0.15, "LINEAR"), col=("FIRE_WHITE", "$c"), a=(0.9, 0.1, 0.5),
          glow=True, sec=True),
    ],
    "FLAME_IMPACT": [
        big(0, "flame", 0.9, 3.2, 20, "$c", "FIRE_WHITE", ("glow", "heat", "rings"), at=(0, -0.4, 0)),
    ],
    # ---- Shinso: Shoot to Kill
    "SHINSO_EXTEND": [
        big(0, "extend", 1.0, 0, 10, "$c", "SHINSO_VIOLET", ("glow", "core")),
        sparks(1, 6, col=("WHITE", "SHINSO_VIOLET"), speed=(0.15, 0.3), end=True),
    ],
    # ---- Benihime: Nake
    "NAKE_TRAIL": [
        big(0, "nake", 0.8, 0, 20, "$c", "$cl", ("glow", "core"), once=True),
    ],
    "NAKE_IMPACT": [
        big(0, "net", 1.7, 0, 16, "$c", "$cl", ("glow", "rings")),
    ],
    # ---- Suzumebachi: Flash Sting (the stinger and the crest where the dash ends)
    "FLASH_STING": [
        big(0, "sting", 1.0, 1.2, 14, "SUZU_DARK", "$c", ("glow", "flash", "core"), end=True),
        sparks(1, 8, col=("WHITE", "$c"), speed=(0.15, 0.3), end=True),
    ],
}


def augment(effects):
    """Appends the pass-10 layers in place; fails loudly if a kind is missing or already has a big layer."""
    by = {e["kind"]: e for e in effects}
    for table in (SHIKAI, ATTACKS):
        for kind, extra in table.items():
            if kind not in by:
                raise SystemExit("pass 10: no effect %s" % kind)
            layers = by[kind]["layers"]
            if any(l[0] == "M" and l[1] == "big" for l in layers):
                raise SystemExit("pass 10: %s already has a big layer" % kind)
            layers.extend(extra)
