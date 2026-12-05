"""The spiritual-pressure aura (2026-12-05): what Reikaku and the Reiatsu Goggles show round a being, and what a raised
guard or an awakening shows round a player. The server sends a plain AURA with no direction for these; the client
(client/vfx/VfxPressure.java) draws one enveloping aura shell round the being (camera-facing quads with the flipbook
textures/particle/mesh/aura_shell.png, drawn by draw_particles.write_aura_sheet) and plays one of the five graphs below
under it, attached to the being and kept alive by the next call.

The shell is the aura; these graphs are only what it does to the world round it, so the lighter classes have little or
nothing here. Tiers follow the goggles' class words: 0 Faint, 1 Present, 2 Heavy, 3 Crushing, 4 Overwhelming.
  Faint         nothing (the thin outline alone)
  Present       a Reishi mote now and then off the top
  Heavy         sparks rising off the shell, motes
  Crushing      a ground ripple once a second, more sparks
  Overwhelming  a wide ground ripple, dust pushed out along the ground, sparks streaming up

Budget PRESSURE = spawns per 20-tick cycle (= per second) per being (Design/VFX.md, "Continuous"); the heaviest tier
spends about 10. The ring goes first so a crowded tick never loses it. The steady layers use n (a chance per tick), not
rate: rate layers share one carry-over per instance (VfxInstance.take), which can hand every spawn to the last layer.
"""
from vfx_defs import P, E

WORDS = ("Faint", "Present", "Heavy", "Crushing", "Overwhelming")


def _ring(size, alpha):
    # the ground ripple: one flat ring a second, pushed out from the feet and fading
    return P(t=(0, 1), n=1, spr="RING", fr="age", fc="flat", ground=True, life=20, size=(size[0], size[1], "OUT_CUBIC"),
             col=("$cl", "$c"), a=(alpha, 0.05, 0.7), glow=True)


def _sparks(per_second, t):
    # sparks streaming up off the shell, fast, thin, white-hot into the aura's colour
    return P(t=(0, 20), n=per_second / 20.0, spr="SPARK", fr="rand", fc="vel", shape=("ring", 0.25, 0.5), h=(0.1, 1.4),
             vu=(0.14 + 0.02 * t, 0.22 + 0.03 * t), v=(0.0, 0.01), drag=0.95, life=(10, 16),
             size=(0.07, 0.03, "LINEAR"), col=("WHITE", "$cl"), a=(0.95, 0.05, 0.5), glow=True, nofirst=True)


def _motes(per_second, t):
    # Reishi motes drifting off the top of the aura
    return P(t=(0, 20), n=per_second / 20.0, spr="MOTE", fr="rand", shape=("ring", 0.1, 0.4),
             h=(1.6 + 0.3 * t, 2.2 + 0.4 * t), vu=(0.015, 0.03), drag=0.97, curl=0.5, life=(22, 32),
             size=(0.06, 0.03, "LINEAR"), col=("$cl", "WHITE"), a=(0.8, 0.15, 0.5), glow=True, sec=True, nofirst=True)


def _dust(per_second):
    # dust pushed out along the ground by the pressure
    return P(t=(0, 20), n=per_second / 20.0, spr="DUST", fr="age", shape=("ring", 0.5, 0.8), ground=True, at=(0, 0.1, 0),
             v=(0.08, 0.14), vu=(0.0, 0.01), drag=0.9, life=(18, 26), size=(0.2, 0.45, "OUT_CUBIC"), col="DUST",
             a=(0.45, 0.1, 0.6), roll=(True, 0, 0.02), sec=True)


TIER_LAYERS = [
    [],
    [_motes(1, 1)],
    [_sparks(2, 2), _motes(1, 2)],
    [_ring((0.6, 1.6), 0.5), _sparks(4, 3), _motes(1, 3)],
    [_ring((0.8, 2.4), 0.7), _dust(3), _sparks(5, 4), _motes(1, 4)],
]

PRESSURE = [E("PRESSURE_AURA_%d" % t, 20, "PRESSURE", "SHIKAI_BLUE", loop=True,
              doc="(variant) spiritual-pressure aura, tier %d %s: what the aura shell does round it" % (t, WORDS[t]),
              layers=layers) for t, layers in enumerate(TIER_LAYERS)]
PRESSURE_VARIANTS = {e["kind"] for e in PRESSURE}
