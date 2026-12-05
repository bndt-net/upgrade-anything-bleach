"""Pass 9: attacks that change the picture, like the Orbital Railgun's strike (hybrid: on top of every existing layer).

Nothing here removes or thins a layer of passes 1 to 8 for a bright tint. augment(EFFECTS) appends, in place:

  Tier A (LIGHTS_A): one `big` layer per move at its peak, the railgun look of big_moment.fsh: the scene dims and
      drains of colour away from the strike, a hard white-hot core and coloured bloom on the shape, a refraction shock
      ring that runs out and bends the picture, shock rings over the terrain, a flash at the hit, then an afterglow on
      the lit surfaces (VfxBigMoment, 4 slots; a fifth falls back to a tier-B light). Bankai, Resurreccion and
      Vollstandig-level releases, and each role's biggest moves.
  Tier B (LIGHTS_B): one or two `light` layers (VfxLight, one pass for up to 8 lights): the world near the attack lit
      in its colour (a tinted call in its tint), shaped: a point that rides a projectile and lights the ground under it,
      a cone along a beam's heading, a ring that runs out over the ground for area moves, a line along a reach; a quick
      ramp at a charge and a crisp fade.

A few tier-A strikes need the call's colour or scale and stay in VfxBigMoment.start: RELEASE_BANKAI, RESURRECCION,
Cero Oscuras and any Cero impact of scale >= 1.9 (VfxTune.BIG_CERO_SCALE), HAKKA_NO_TOGAME, KYOKUJITSUJIN.

The Bankai pass (BANKAI): each named Bankai's big layer has its own silhouette and motion (big_moment.fsh shapes 5-13)
and its own screen flags, so the nine read apart at a glance; Tensa Zangetsu's existing layer (vfx_releases.py) is
replaced, the other eight are appended. The generic RELEASE_BANKAI stays a pillar in VfxBigMoment.start.

The Cero pass (CERO): a Cero in flight is one wide beam from where it started to a rounded comet head (shape 14, riding
the trail), and a Cero charge a hot ball in a spinning vortex of arms grown by the charge level (shape 15, riding the
charge); "grand" for Gran Rey Cero (ribbons on the beam, 12 arms). Mob Ceros take their colours through $core / $c.
A riding shape without "grand" takes a slot only while two are free (VfxTune.BIG_MINOR_FREE).

Light parameters: light(t, shape, radius, life, power, grow=ramp ticks, halo=size, follow=ride the instance (and stay
full while a held trail runs), span=cone half-angle, length=line length (default: the reach)).
"""
from vfx_defs import P, M, E, decal, ground_ring
from vfx_releases import scr

CHEST = (0, 1.1, 0)    # a body's chest, from its feet


def light(t, fx, r, life, p=1.0, grow=1, col=None, halo=0.0, at=(0, 0, 0), end=False, follow=False, once=False, span=None,
          length=None, minscale=None):
    kw = dict(t=t, fx=fx, r=(0, r), life=life, alpha=p, grow=grow, at=at)
    if col:
        kw["col"] = (col, "NONE", "NONE")
    if halo:
        kw["halo"] = halo
    if end:
        kw["end"] = True
    if follow:
        kw["follow"] = True
    if once:
        kw["once"] = True
    if span is not None:
        kw["span"] = span
    if length is not None:
        kw["len"] = length
    if minscale is not None:
        kw["min"] = minscale
    return M("light", **kw)


def trail(r, p, halo=0.0):
    """A projectile's light: rides the shot, full while it flies, a short fade where it went."""
    return light(0, "point", r, 6, p, follow=True, once=True, halo=halo)


def charge(ticks, r, p, halo=0.25):
    """A charge's light: builds (squared ramp) over the wind-up at the hand, then a short fade after the release."""
    return light(0, "point", r, 6, p, grow=ticks, follow=True, halo=halo)


def tiny(t=0, r=2.6, p=0.4, life=4, at=(0, 1, 0)):
    """Light moves (a step, an empowered hit): small and quick so a fight does not flicker."""
    return light(t, "point", r, life, p, at=at)


# The railgun set (big_moment.fsh); body / rim colours take the call's colour through $c codes.
RAILGUN = ("dim", "desat", "rings", "shock", "core", "glow", "flash")
RELEASE = ("dim", "desat", "rings", "ripple", "shock", "core", "glow")


def big(t, fx, radius, height, life, body="$cdeep", rim="$cl", flags=RAILGUN, at=(0, 1, 0), end=False, minscale=None,
        once=False):
    kw = dict(t=t, fx=fx, r=(radius, height), life=life, col=(body, rim, "NONE"), flags=flags, at=at)
    if end:
        kw["end"] = True
    if once:
        kw["once"] = True
    if minscale is not None:
        kw["min"] = minscale
    return M("big", **kw)


# ------------------------------------------------------------------------------------------------ tier A
LIGHTS_A = {
    # Soul Reaper: the Bankai releases are in BANKAI below (one shape each); here each Bankai's biggest technique
    "REL_KAMISHINI": [light(14, "line", 4.0, 20, 1.6, length=48, at=(0, 1.4, 0))],
    "GETSUGA_BLACK_IMPACT": [big(0, "sphere", 3.5, 3.5, 24, "BANKAI_BLACK", "$c",
                                 ("dim", "desat", "split", "rings", "shock", "invert", "glow", "flash"), at=(0, 0, 0))],
    "PETAL_STORM": [big(0, "none", 0.5, 0, 30, "SAKURA_PINK", "WHITE", ("dim", "desat", "rings", "shock", "glow"),
                        at=(0, 0.1, 0))],
    "SENNEN_HYORO_CLOSE": [big(3, "pillar", 1.0, 6, 26, "ICE_WHITE", "ICE_CYAN",
                               ("white", "desat", "rings", "shock", "core", "glow"), at=(0, 0, 0))],
    "HIKOTSU_IMPACT": [big(0, "sphere", 3.0, 3.0, 24, flags=RAILGUN + ("split",), at=(0, 0, 0))],
    "RESTRUCTURE": [big(12, "sphere", 2.2, 2.2, 28, "BENI_CRIMSON", "WHITE", RAILGUN, at=(0, 0.5, 0))],
    # Quincy: Vollstandig (existing pillar upgraded in augment), Sankt Zwinger, Licht Regen in Vollstandig (scale 2)
    "ZWINGER_PULSE": [big(0, "pillar", 1.0, 8, 26, "QUINCY_WHITE", "QUINCY_BLUE", RAILGUN, at=(0, -3.2, 0))],
    "LICHT_REGEN": [big(0, "none", 1.0, 0, 26, "QUINCY_WHITE", "QUINCY_BLUE", ("desat", "shock", "glow", "flash", "rings"),
                        at=(0, 0, 0), minscale=1.9)],
    # Fullbringer: Completed Fullbring and La Muerte
    "REL_FULLBRING_COMPLETE": [big(21, "pillar", 1.4, 12, 32, "FULLBRING_GREEN", "WHITE", RELEASE)],
    "LA_MUERTE": [big(0, "sphere", 2.2, 2.2, 28, flags=RAILGUN, at=(0, 0.5, 0))],
    # Hollow: Gran Rey Cero (the pass-6 inverted frame folded in); Resurreccion upgraded in augment; big Ceros in code
    "GRAN_REY_CERO_IMPACT": [big(2, "sphere", 4.5, 4.5, 32, flags=RAILGUN + ("split", "invert"), at=(0, 0, 0))],
    # Bosses (Design/MobAttacks.md)
    "BOSS_CASCADA": [big(24, "pillar", 3.0, 14, 30, flags=RAILGUN, at=(0, 0, 0))],
    "BOSS_LANZA": [big(3, "sphere", 3.0, 3.0, 28, flags=RAILGUN + ("split",), at=(0, 0, 0))],
    "BOSS_REIATSU_FLARE": [big(0, "pillar", 2.5, 30, 34, flags=RAILGUN + ("split",), at=(0, 0, 0))],
    "BOSS_FLAME_PILLAR": [big(24, "pillar", 1.2, 10, 26, flags=RAILGUN, at=(0, 0, 0))],
    "BOSS_DRAGON_FIST": [big(6, "sphere", 2.5, 2.5, 26, flags=RAILGUN, at=(0, 0, 0), end=True)],
    "BOSS_SENESCENCIA": [big(0, "sphere", 6.0, 6.0, 40, flags=("dim", "desat", "rings", "shock", "glow"), at=(0, 0, 0))],
}

# The Bankai pass: one big layer per named Bankai, its own silhouette and motion (big_moment.fsh shapes 5-13, timed in
# the shader in seconds from the layer's tick) and its own screen flags. Radius and height are the shape's base sizes
# (kept near the old pillar / sphere sizes, so the radius-driven flags reach about as far as before).
BANKAI = {
    # black point snaps shut, then a flat black ring edged red races out at waist height; the inverted frame on the snap
    "REL_TENSA_ZANGETSU": big(20, "disc", 4.5, 0, 30, "BANKAI_BLACK", "TENSA_RED",
                              ("dim", "desat", "rings", "ripple", "shock", "glow", "invert")),
    # two rows of giant pink blades rise from the ground round the wielder (ticks 24-33), stand, come apart at 38
    "REL_KAGEYOSHI": big(24, "blades", 3.0, 8.0, 28, "SAKURA_PINK", "WHITE", ("dim", "desat", "ripple", "core", "glow"),
                         at=(0, 0, 0)),
    # a pair of faceted ice wings snaps open behind the back; a cyan flash, no white-out (that is Hakka's)
    "REL_DAIGUREN": big(18, "wings", 1.4, 2.6, 34, "ICE_DEEP", "ICE_WHITE",
                        ("dim", "rings", "ripple", "shock", "core", "glow", "flash"), at=(0, 1.3, 0)),
    # stillness: a cut-crystal frost dome creeps outward, holds, cracks at 48; white-out, no ripple, no shock rings
    "REL_HAKKA": big(22, "frost", 5.0, 0, 36, "ICE_WHITE", "ICE_CYAN", ("white", "desat", "glow"), at=(0, 0, 0)),
    # a bone serpent coils up round the wielder, skull at its head; bone body, red edge
    "REL_HIHIO_ZABIMARU": big(20, "serpent", 1.6, 9.0, 32, "HOLLOW_BONE", "ZABIMARU_RED",
                              ("dim", "desat", "rings", "ripple", "split", "glow"), at=(0, 0, 0)),
    # an implosion: a great shell collapses onto the blade over the still beat (13-23), then heat haze and a warm drain
    "REL_ZANKA": big(13, "implode", 1.0, 0, 46, "FIRE_ORANGE", "FIRE_WHITE", ("dim", "desat", "heat", "glow"),
                     at=(0, 1.1, 0)),
    # one line of light along the facing to the horizon, rings shed along it; no ripple (no wind-up at all)
    "REL_KAMISHINI": big(14, "spear", 1.0, 60, 26, "SHINSO_WHITE", "SHINSO_VIOLET", ("desat", "shock", "core", "glow"),
                         at=(0.4, 1.25, 0.5)),
    # no body: crimson seams open in cells over the ground round her, then are stitched shut
    "REL_BENIHIME_ARATAME": big(26, "seams", 4.0, 0, 36, "BENI_CRIMSON", "$cl", ("dim", "desat", "ripple", "split", "glow"),
                                at=(0, 0.1, 0)),
    # a heavy gold missile slams into being behind the wielder, plated in bands, and rises
    "REL_JAKUHO_RAIKOBEN": big(19, "missile", 1.4, 8.0, 34, "SUZU_GOLD", "FIRE_WHITE",
                               ("dim", "desat", "rings", "ripple", "shock", "core", "glow"), at=(0, 0, -2.4)),
}

# Bankai whose old mesh dome would hide their shape (seen in game: Daiguren's wings sat inside an 8.5-block ice dome
# that read as Hakka's frost dome); the dome layer is dropped, the shape is the burst
BANKAI_NO_DOME = {"REL_DAIGUREN"}

# The Cero pass: a Cero in flight is a beam with a comet head that rides the shot (its tail where the shot started), a
# Cero charge a vortex that rides the charge; white ($core) in the middle, the Cero's colour ($c) at the edge, so a dark
# Cero (Oscuras, the black Cero) is a black beam edged in its colour. The plain Cero is narrower, with no ribbons and 8
# arms; Gran Rey Cero is "grand" (ribbons, 12 arms) and dims the border while it flies.
CERO = {
    "CERO_TRAIL": [big(0, "beam", 0.55, 0, 20, "$core", "$c", (), at=(0, 0, 0), once=True)],
    "GRAN_REY_CERO_TRAIL": [big(0, "beam", 0.9, 0, 20, "$core", "$c", ("grand", "dim"), at=(0, 0, 0), once=True)],
    "CERO_CHARGE": [big(0, "vortex", 1.3, 0, 20, "$core", "$c", (), at=(0, 0, 0))],
    "GRAN_REY_CERO_CHARGE": [big(0, "vortex", 2.4, 0, 30, "$core", "$c", ("grand", "dim"), at=(0, 0, 0))],
}

# Existing big layers whose flags gain the railgun look (kind -> flags added), one layer each.
UPGRADE_A = {
    "REL_VOLLSTANDIG": ("ripple", "desat", "shock", "core", "glow", "rings"),
    "REL_RESURRECCION": ("ripple", "desat", "shock", "core", "glow", "rings"),
    "RAIKOBEN_EXPLOSION": ("white", "split", "desat", "shock", "core", "glow", "flash"),
    "KYOKUJITSUJIN": (),           # its big moment is in VfxBigMoment.start; listed so the doc table shows it
}

# ------------------------------------------------------------------------------------------------ tier B
LIGHTS_B = {
    # ---- Soul Reaper, sealed blade (Asauchi) and Shunpo
    "ZANJUTSU_CUT": [light(1, "point", 3.5, 5, 0.6)],
    "COUNTER_GUARD": [tiny(0, 2.6, 0.35, 8)],
    "COUNTER_FLASH": [light(0, "point", 4.0, 5, 0.9)],
    "SENKA_STRIKE": [light(2, "point", 3.5, 6, 0.7, end=True)],
    "SHUNPO": [tiny()],
    "EMPOWERED_HIT": [tiny(0, 2.5, 0.5, 4, at=(0, 0, 0))],
    # ---- Kido
    "KIDO_CHARGE": [charge(20, 4.0, 0.8)],
    "KIDO_BYAKURAI": [light(0, "line", 3.0, 6, 1.1), light(0, "point", 4.0, 6, 0.9, end=True)],
    "SHAKKAHO_TRAIL": [trail(5.0, 0.9)],
    "SHAKKAHO_IMPACT": [light(0, "point", 7.0, 10, 1.3)],
    "SOKATSUI_WAVE": [light(0, "cone", 12.0, 12, 1.2, span=50, at=(0, 1, 0))],
    "KIDO_ROPE": [light(0, "line", 2.5, 10, 0.6)],
    "KIDO_BIND": [light(0, "point", 3.5, 14, 0.7, grow=4)],
    # ---- releases (Shikai level: one light at the peak; Bankai level is tier A)
    "RELEASE_SHIKAI": [light(6, "point", 10.0, 30, 1.1, grow=3, at=(0, 1, 0))],
    "REL_ZANGETSU": [light(12, "point", 10.0, 30, 1.2, grow=3, at=(0, 1, 0))],
    "REL_SENBONZAKURA": [light(13, "point", 9.0, 30, 1.0, grow=3, at=(0, 1, 0))],
    "REL_HYORINMARU": [light(13, "point", 10.0, 30, 1.1, grow=3, at=(0, 1, 0))],
    "REL_SHIRAYUKI": [light(15, "ring", 8.0, 24, 1.0, grow=3)],
    "REL_ZABIMARU": [light(8, "point", 9.0, 26, 1.0, grow=3, at=(0, 1, 0))],
    "REL_RYUJIN_JAKKA": [light(10, "point", 11.0, 32, 1.3, grow=3, at=(0, 1, 0))],
    "REL_SHINSO": [light(5, "point", 8.0, 20, 1.0, grow=2, at=(0, 1, 0))],
    "REL_BENIHIME": [light(12, "point", 9.0, 28, 1.0, grow=3, at=(0, 1, 0))],
    "REL_SUZUMEBACHI": [light(6, "point", 7.0, 20, 1.0, grow=2, at=(0, 1, 0))],
    "MASK_ON": [light(10, "point", 8.0, 22, 1.2, grow=3, at=(0, 0, 0))],
    "MASK_BREAK": [light(0, "point", 5.0, 10, 0.8)],
    # ---- Zangetsu
    "GETSUGA_TRAIL": [trail(6.0, 1.0)],
    "GETSUGA_IMPACT": [light(0, "point", 8.0, 12, 1.4)],
    "GETSUGA_CHARGE": [charge(20, 5.0, 1.0)],
    "GETSUGA_BLACK_TRAIL": [trail(7.0, 1.1)],
    "RUSHING_CUT": [light(0, "line", 3.0, 6, 0.8)],
    "JUJISHO_CUT": [light(0, "point", 6.0, 8, 1.1)],
    # ---- Hyorinmaru / Sode no Shirayuki
    "ICE_DRAGON_TRAIL": [trail(7.0, 1.0)],
    "RYUSENKA_TRAIL": [trail(5.0, 0.9)],
    "ICE_IMPACT": [light(0, "point", 8.0, 14, 1.3)],
    "ICE_CHARGE": [charge(20, 5.0, 0.9)],
    "TSURARA_VOLLEY": [light(0, "cone", 9.0, 8, 0.9, span=40, at=(0, 1, 0))],
    "SENNEN_HYORO_MARK": [light(0, "ring", 2.5, 14, 0.6, grow=10)],
    "TSUKISHIRO": [light(10, "ring", 6.0, 16, 1.2, grow=2), light(10, "point", 6.0, 14, 1.0, at=(0, 1, 0))],
    # weak-points pass: the cone (1.2, no halo) was lost at night; brighter, longer, a halo at the blade, and a point
    # light on the ground where the cold lands (BEFORE_LIGHTS keeps the old values for the sheet's comparison)
    "HAKUREN": [light(0, "cone", 15.0, 22, 2.1, grow=2, span=45, halo=0.35, at=(0, 1, 0)),
                light(2, "point", 7.5, 28, 2.0, grow=3, at=(0, 0.8, 6))],
    "SHIRAFUNE_BLADE": [light(0, "line", 3.0, 8, 1.0)],
    # ---- Senbonzakura
    "PETAL_CONE": [light(0, "cone", 10.0, 14, 0.8, span=35)],
    "GOKEI_SPHERE": [light(0, "point", 2.0, 6, 0.9), light(6, "point", 2.0, 6, 0.9), light(12, "point", 2.2, 8, 1.1)],
    "SENKEI_CAST": [light(8, "ring", 6.0, 20, 1.0, grow=2)],
    # ---- Zabimaru
    "ZABIMARU_LASH": [light(3, "line", 3.0, 6, 0.8)],
    "WHIP_SWEEP": [light(0, "point", 5.0, 6, 0.7)],
    "HIKOTSU_TAIHO_CHARGE": [charge(20, 6.0, 1.2, halo=0.3)],
    "HIKOTSU_TRAIL": [trail(7.0, 1.2)],
    "HIGA_ZEKKO": [light(3, "point", 5.0, 8, 0.8)],
    # ---- Ryujin Jakka
    "FLAME_WAVE_TRAIL": [trail(6.0, 1.1)],
    "FLAME_IMPACT": [light(0, "point", 8.0, 16, 1.4)],
    "FIRE_CHARGE": [charge(20, 6.0, 1.1)],
    "JOKAKU_ENJO": [light(0, "ring", 3.0, 20, 1.0, grow=2)],
    "TENCHI_KAIJIN_CUT": [light(0, "line", 4.0, 12, 1.6), light(0, "point", 7.0, 14, 1.4, end=True)],
    # ---- Shinso
    "SHINSO_EXTEND": [light(0, "line", 2.5, 5, 0.8)],
    "KAMISHINI_EXTEND": [light(0, "line", 4.0, 8, 1.3)],
    "EXTENDING_SWEEP": [light(0, "line", 2.5, 6, 0.6)],
    # ---- Benihime
    "NAKE_TRAIL": [trail(5.0, 0.9)],
    "NAKE_IMPACT": [light(0, "point", 7.0, 12, 1.2)],
    "BLOOD_MIST_SHIELD": [light(0, "point", 4.0, 20, 0.5, grow=4, at=(0, 1, 0))],
    # ---- Suzumebachi
    "FLASH_STING": [light(0, "line", 2.5, 5, 0.8)],
    "NIGEKI_FIRST": [light(0, "point", 3.0, 6, 0.6)],
    "NIGEKI_SECOND": [light(2, "point", 5.0, 8, 1.1)],
    "HOMONKA_TRIGGER": [light(2, "point", 4.0, 8, 0.8)],
    "RAIKOBEN_CHARGE": [charge(20, 5.0, 0.9)],
    "RAIKOBEN_LAUNCH": [light(0, "point", 8.0, 8, 1.3)],
    "RAIKOBEN_TRAIL": [trail(6.0, 1.0)],
    "SHUNKO_STRIKE": [light(0, "ring", 7.0, 12, 1.2, grow=1)],
    "SHUNKO_BURST": [light(0, "point", 5.0, 10, 0.9, at=(0, 1, 0))],
    # ---- the mask's Cero and every Cero (player and mob, in its tint)
    "CERO_CHARGE": [charge(20, 6.0, 1.4, halo=0.3)],
    "CERO_TRAIL": [trail(8.0, 1.3)],
    "CERO_IMPACT": [light(0, "point", 9.0, 14, 1.5)],
    "CERO_DOBLE_OPEN": [light(0, "point", 5.0, 14, 1.0, grow=6, halo=0.25)],
    "GRAN_REY_CERO_CHARGE": [charge(30, 8.0, 1.6, halo=0.4)],
    "GRAN_REY_CERO_TRAIL": [trail(10.0, 1.5)],
    "BALA_TRAIL": [trail(3.0, 0.6)],
    "BALA_IMPACT": [light(0, "point", 3.0, 4, 0.7)],
    # ---- Quincy
    "REL_QUINCY": [light(13, "point", 9.0, 28, 1.1, grow=3, at=(0, 1, 0))],
    "QUINCY_ARROW_TRAIL": [trail(3.5, 0.6)],
    "REISHI_IMPACT": [light(0, "point", 3.0, 4, 0.6)],
    "REISHI_CHARGE": [charge(20, 5.0, 0.9)],
    "LICHT_REGEN": [light(0, "cone", 14.0, 20, 1.8, span=30, halo=0.25)],
    "HIRENKYAKU": [tiny()],
    "BLUT_VENE": [tiny(0, 3.0, 0.4, 8)],
    "SEELE_SLASH": [light(0, "point", 4.0, 5, 0.8)],
    "QUINCY_CAGE": [light(0, "point", 4.0, 16, 0.8, grow=4)],
    "ZWINGER_MARK": [light(0, "ring", 2.5, 20, 0.6, grow=10)],
    # Sklaverei: tier B (it is cast inside Vollstandig, whose release already took the tier-A beat): the ground lit
    # round the feet as the Reishi is torn up, and the chest brightening over the drain
    "SKLAVEREI": [light(0, "ring", 6.5, 30, 1.2, grow=2, halo=0.3), light(0, "point", 7.0, 12, 1.5, grow=40,
                                                                           halo=0.4, at=CHEST)],
    # ---- Fullbringer
    "REL_FULLBRING": [light(12, "point", 8.0, 26, 1.0, grow=3, at=(0, 1, 0))],
    "BRINGER_LIGHT": [tiny()],
    "BRINGER_BLAST": [light(0, "point", 5.0, 6, 0.9)],
    "BRINGER_CHARGE": [charge(20, 5.0, 1.0)],
    # weak-points pass: the ring (r 3, power 1) was a thin line; wider, brighter, plus the kick's flash at the feet
    "DIRTY_BOOTS": [light(0, "ring", 4.2, 16, 1.9, halo=0.3), light(0, "point", 4.5, 8, 1.4, at=(0, 0.5, 0))],
    "EL_DIRECTO": [light(0, "line", 3.5, 10, 1.3, length=12)],
    "FULLBRING_IMPACT": [light(0, "point", 5.0, 8, 1.0)],
    # ---- Hollow
    "HOLLOW_LUNGE": [tiny(0, 3.0, 0.5, 4, at=(0, 0.5, 0))],
    "REND": [light(2, "point", 4.0, 6, 0.7)],
    "SONIDO": [tiny()],
    "HIERRO_ON": [tiny(0, 3.0, 0.4, 8)],
    "HOLLOW_ROAR": [light(0, "cone", 8.0, 10, 1.1, span=35)],
    # ---- mobs (Design/MobAttacks.md): the Cero kinds above, Ola Azul, Byakurai, Desgarron, the wolves' bursts, Respira
    "BOSS_OLA_AZUL": [light(0, "point", 6.0, 10, 1.0, follow=True), light(9, "point", 7.0, 12, 1.1)],
    "BOSS_BYAKURAI": [light(0, "line", 3.0, 6, 1.1), light(0, "point", 4.0, 6, 0.9, end=True)],
    "BOSS_DESGARRON": [light(0, "cone", 16.0, 10, 1.0, span=25)],
    "BOSS_WOLF_BURST": [light(1, "point", 6.0, 12, 1.1)],
    "BOSS_RESPIRA": [light(0, "cone", 10.0, 30, 0.6, grow=6, span=30)],
    "BOSS_SENNEN_HYORO": [light(0, "ring", 3.0, 24, 0.6, grow=20), light(24, "point", 6.0, 14, 1.2, at=(0, 1, 0))],
    "BOSS_KENDO_CLEAVE": [light(0, "line", 3.5, 10, 1.0)],
}


# The values before the weak-points pass, for the before/after rows of vfx_attack_shaders.png (not generated).
BEFORE_LIGHTS = {
    "HAKUREN": [light(0, "cone", 14.0, 16, 1.2, span=45, at=(0, 1, 0))],
    "DIRTY_BOOTS": [light(0, "ring", 3.0, 14, 1.0)],
}


# ------------------------------------------------------------------------------------------------ dark Ceros
# A dark tint (the Horned Hollow's black-red 0x14080F, Cero Oscuras' black-green 0x0E3A1E) is drawn as a black body with
# an edge in its colour, as the player's own black Cero and Getsuga are. In flight the ribbon already does that; the
# charge orb and the blast did not (their hot centre is the colour added on, and a white frame washes the middle). So,
# for a dark tint only (tone="dark", VfxGraph.DARK_ONLY): an alpha-blended black body with a coloured ring for an edge,
# and the layers that light the middle (the orb's colour, the spike, the white frames, the white inner shell) are drawn
# for a bright tint only (tone="bright"). A bright Cero is exactly as before.

CERO_CH = 20       # vfx_pass5.CH: the charge's release tick


def _sw(spr, fr, size, col, every=2, life=3, alpha=0.95, glow=True):
    """vfx_pass5.swell: re-emitted on the point at the size the wind-up has reached."""
    kw = dict(t=(0, CERO_CH - 1), every=every, spr=spr, fr=fr, life=life, size=(size[0], size[1], "OUT_CUBIC"),
              swell=True, col=col, a=(alpha, 0, 0.5), fc="camera", tone="dark")
    if glow:
        kw["glow"] = True
    return P(**kw)


def _dark_frame(t, size, life=4):
    """The dark counterpart of impact_frame's white glow: a black flash ringed in the colour."""
    return [P(t=(t, t + 1), spr="GLOW", fr=0, size=(size * 1.1, size * 1.5, "OUT_CUBIC"), col="$cd", a=(1, 0, 0.6),
              life=life, tone="dark"),
            P(t=(t, t + 1), spr="RING", fr=0, size=(size * 0.8, size * 1.6, "OUT_CUBIC"), col="$c", a=(1, 0, 0.5),
              life=life, glow=True, tone="dark")]


ORB = 0.75         # CERO_CHARGE's orb(0.75)
DARK_CERO = {
    "CERO_CHARGE": [
        _sw("GLOW", 0, (ORB * 0.18, ORB * 0.85), "$cd", every=1, life=2, alpha=1.0, glow=False),     # the black body
        _sw("RING", 0, (ORB * 0.22, ORB * 1.0), "$c", alpha=0.95),                                    # its lit edge
        _sw("RING", 1, (ORB * 0.3, ORB * 1.25), "$cl", every=3, life=4, alpha=0.55),                  # crackle round it
        _sw("HITMARK", 6, (0.1, 0.45), ("$c", "$cd"), every=3, life=4, alpha=0.8),                    # the spike, unlit
    ] + _dark_frame(CERO_CH, 0.9),
    "CERO_IMPACT": _dark_frame(0, 1.8, life=5) + [
        # the black heart of the blast for the first ticks, under the coloured shell
        P(t=(0, 8), every=1, spr="GLOW", fr=0, life=3, size=(1.7, 1.1, "LINEAR"), col="$cd", a=(1.0, 0, 0.5),
          tone="dark"),
        M("dome", t=0, r=(0.3, 3.3), life=10, ease="OUT_QUART", col=("$cd", "NONE", "$c"), alpha=0.85, blend=True,
          tone="dark"),
        M("dome", t=1, r=(0.25, 2.0), life=8, ease="OUT_CUBIC", col=("$cd", "NONE", "NONE"), alpha=0.65, blend=True,
          tone="dark"),
        ("M", "screen", dict(scr(0, "ink", "$cd", 0.5, 12, r=7)[2], tone="dark")),       # ink at the edges
    ],
}


def _bright_only(kind, layer):
    """The layers of a Cero that light its middle: drawn for a bright tint only."""
    kw = layer[-1]
    if layer[0] == "P":
        spr, col, t = kw.get("spr"), kw.get("col"), kw.get("t")
        if kind == "CERO_CHARGE":
            return ((spr == "GLOW" and kw.get("fr") == 0 and kw.get("swell") and col == "$c")      # the orb's colour
                    or spr == "HITMARK"                                                            # the white spike
                    or (spr == "GLOW" and kw.get("fr") == 1 and col == "WHITE" and t == (CERO_CH, CERO_CH + 1)))
        return spr == "GLOW" and kw.get("fr") == 1 and col == "WHITE" and t == (0, 1)              # the white frame
    return kind == "CERO_IMPACT" and layer[1] == "dome" and kw.get("col", ("",))[0] == "WHITE"     # the white shell


# ------------------------------------------------------------------------------------------------ new kinds
NEW = [
    E("SKLAVEREI", 50, "LARGE", "QUINCY_BLUE",
      doc="Sklaverei (pass 9): the Quincy enslaves the Reishi round them; threads of blue-white light are torn up out "
          "of the ground and off everything near and drawn into the chest, a sigil under the feet, rings closing in, "
          "a core that swells with what it takes (Quincy.sklaverei, 10 s of drain; played once at the start)",
      layers=[
          # the sigil under the feet and the ground rings closing in on it
          decal(0, 3.2, "sigil", col="$c", glow=True, life=50, alpha=0.6, sec=False),
          [ground_ring(t, (6.0, 0.5), w=0.35, life=14, lead="$cl", trail="$cd", alpha=0.8, ease="IN_CUBIC", sec=t > 0)
           for t in (0, 12, 24, 36)],
          # threads of light torn along the ground from all round, each drawn in to the feet (a lash from 5.5 out,
          # revealed toward the centre), a new one every few ticks from another side
          [M("lash", t=t, r=(0.7, 0.7), len=5.5, w=0.1, life=11, reveal=7, at=(0, 0.08, -5.5), turn=(t * 67) % 360,
             col=("$c", "QUINCY_WHITE", "NONE"), band="SOFT", alpha=0.9, sec=i % 2 == 1)
           for i, t in enumerate(range(0, 40, 4))],
          # threads off the ground: long streaks pulled up and in to the chest
          P(t=(0, 44), rate=1.6, spr="STREAK", fr=1, shape=("ring", 3.0, 6.5), h=(-1.1, -0.95), at=CHEST,
            vu=(0.08, 0.14), attract=0.07, drag=0.84, life=(16, 22), size=(0.6, 0.15, "IN_CUBIC"),
            col=("QUINCY_WHITE", "$c"), a=(1, 0.15, 0.2), glow=True, fc="vel"),
          # and off everything near: a shell of motes and short threads all round, falling in
          P(t=(0, 44), rate=0.9, spr="MOTE", fr="rand", shape=("sphere", 2.2, 4.2), at=CHEST, attract=0.07,
            drag=0.82, life=(14, 18), size=(0.12, 0.04, "IN_CUBIC"), col=("QUINCY_WHITE", "$c"), a=(1, 0.2, 0.2),
            glow=True),
          P(t=(4, 44), rate=0.5, spr="STREAK", fr=1, shape=("sphere", 2.4, 3.8), at=CHEST, attract=0.12, drag=0.78,
            life=(10, 13), size=(0.24, 0.06, "IN_CUBIC"), col=("WHITE", "$cl"), a=(0.9, 0.15, 0.2), glow=True,
            fc="vel", sec=True),
          # Reishi rising off the ground ring like steam before it is pulled in
          P(t=(0, 40), rate=0.4, spr="WISP", fr="age", shape=("ring", 1.6, 3.2), h=(-1.1, -1.0), at=CHEST,
            vu=(0.05, 0.08), attract=0.05, drag=0.85, life=(16, 22), size=(0.2, 0.08, "LINEAR"), col=("$c", "$cl"),
            a=(0.55, 0.2, 0.4), glow=True, sec=True),
          # the core at the chest swelling with what it takes, ringed by a turning band
          [P(t=(t, t + 1), spr="GLOW", fr=0, at=CHEST, life=5, size=(0.25 + 0.012 * t, 0.3 + 0.012 * t, "LINEAR"),
             col="$c", a=(0.75, 0.2, 0.5), glow=True, nofirst=True) for t in range(0, 46, 3)],
          [P(t=(t, t + 1), spr="GLOW", fr=1, at=CHEST, life=4, size=(0.1 + 0.005 * t, 0.12 + 0.005 * t, "LINEAR"),
             col="WHITE", a=(0.9, 0.2, 0.5), glow=True, nofirst=True) for t in range(0, 46, 3)],
          [M("ring", t=t, r=(0.9, 0.9), w=0.04, life=6, ease="LINEAR", col=("$cl", "NONE", "$cd"), alpha=0.8,
             at=CHEST, roll=(t * 23, 0), sec=t % 12 != 0) for t in range(2, 44, 6)],
          # the last of it drawn in: a closing ring and a glint
          M("ring", t=42, r=(2.4, 0.2), w=0.1, life=7, ease="IN_CUBIC", normal=True, col=("QUINCY_WHITE", "NONE", "$c"),
            alpha=0.9, at=CHEST),
          P(t=(48, 49), spr="GLOW", fr=1, at=CHEST, life=3, size=(0.6, 0.2, "IN_CUBIC"), col="WHITE", a=(1, 0, 0.4),
            glow=True, reduced=True),
      ]),
]


def augment(effects):
    """Adds the pass-9 layers in place (appended after every existing layer); fails loudly if a kind is missing."""
    effects.extend(NEW)
    by = {e["kind"]: e for e in effects}
    for kind, extra in DARK_CERO.items():
        layers = by[kind]["layers"]
        hit = [l for l in layers if _bright_only(kind, l)]
        if len(hit) != (3 if kind == "CERO_CHARGE" else 2):
            raise SystemExit("pass 9: %s dark Cero matched %d layers" % (kind, len(hit)))
        for l in hit:
            l[-1]["tone"] = "bright"
        layers.extend(extra)
    for table in (LIGHTS_A, LIGHTS_B, CERO):
        for kind, extra in table.items():
            by[kind]["layers"].extend(extra)
    for kind, layer in BANKAI.items():
        layers = by[kind]["layers"]
        if kind in BANKAI_NO_DOME:
            kept = [l for l in layers if not (l[0] == "M" and l[1] == "dome")]
            if len(kept) == len(layers):
                raise SystemExit("pass 9: %s has no dome layer to drop" % kind)
            layers[:] = kept
        old = [i for i, l in enumerate(layers) if l[0] == "M" and l[1] == "big"]
        if kind == "REL_TENSA_ZANGETSU":
            if len(old) != 1:
                raise SystemExit("pass 9: %s should have one big layer, has %d" % (kind, len(old)))
            layers[old[0]] = layer
        elif old:
            raise SystemExit("pass 9: %s already has a big layer" % kind)
        else:
            layers.append(layer)
    for kind, flags in UPGRADE_A.items():
        e = by[kind]
        bigs = [l for l in e["layers"] if l[0] == "M" and l[1] == "big"]
        if kind != "KYOKUJITSUJIN" and len(bigs) != 1:
            raise SystemExit("pass 9: %s should have one big layer, has %d" % (kind, len(bigs)))
        for l in bigs:
            have = tuple(l[2].get("flags", ()))
            l[2]["flags"] = have + tuple(x for x in flags if x not in have)
