"""Pass 7: the weather a Bankai brings. Ambient fields played in addition to the body aura while that Bankai is out
(client only, VfxAmbient picks one by the held sword's spirit; no VfxKind of their own, so they are VARIANTS).

Every layer spawns on the field emitter ("field", spread, radius): five cluster centres wandering slowly around an anchor
that chases the wielder with a lag, each cluster swelling and fading on its own beat, leaning downwind, every sample
pulled downwind by l = (min, max) blocks. h is the height above the feet (with ground=True above the ground under the
particle's own spot). Radial speed v is outward from the wielder; vf is along the wielder's facing. wind = how hard the
shared gusting wind pushes each tick, so a whole field drifts and turns together. Nothing here is spawned on a ring.

Budget AMBIENT = spawns per 20-tick cycle (= per second) per source at full density; every layer uses rate, so the
fade, distance, crowd, first-person and reduced-motion factors (VfxAmbient) scale all of it.
"""
from vfx_defs import P, E


def field(spread, radius):
    return ("field", spread, radius)


AMBIENT = [
    # ================================================================================ Senbonzakura Kageyoshi
    E("AMBIENT_KAGEYOSHI", 20, "AMBIENT", "SAKURA_PINK", loop=True,
      doc="(variant) Senbonzakura Kageyoshi's weather: swarms and ribbons of blade-petals adrift in a wide, uneven field",
      layers=[
          # the drifting swarms: tumbling petals, slow, settling a little, pushed along by the gusts
          P(t=(0, 20), rate=2.6, spr="PETAL", fr=("loop", 3), phase=True, shape=field(1.4, 4.6), h=(0.2, 3.4),
            l=(0, 2.2), v=(0.0, 0.03), vt=(-0.02, 0.02), vu=(-0.01, 0.02), wind=0.0035, drag=0.93, curl=0.4, grav=0.003,
            life=(40, 62), size=(0.14, 0.12, "LINEAR"), col=("WHITE", "SAKURA_PALE"), a=(0.95, 0.12, 0.35),
            bright=True),
          # ribbons: blade-petals streaming fast through the outer field in tight lines downwind
          P(t=(0, 20), rate=1.3, spr="PETAL2", fr=("loop", 2), phase=True, shape=field(0.5, 5.6), h=(0.7, 3.6),
            l=(0.5, 4.5), v=(0.02, 0.06), vu=(-0.01, 0.015), wind=0.012, drag=0.94, curl=0.2, life=(22, 34),
            size=(0.11, 0.09, "LINEAR"), col=("WHITE", "WHITE"), a=(1, 0.15, 0.4), bright=True, reduced=True),
          # depth: darker magenta petals scattered through the swarms
          P(t=(0, 20), rate=0.8, spr="PETAL", fr=("loop", 4), phase=True, shape=field(1.8, 5.0), h=(0.1, 3.0),
            l=(0, 2.0), v=(0.0, 0.02), vu=(-0.01, 0.015), wind=0.003, drag=0.93, curl=0.4, grav=0.003, life=(40, 60),
            size=(0.09, 0.08, "LINEAR"), col=("SAKURA_DEEP", "SAKURA_DEEP"), a=(0.9, 0.12, 0.35), sec=True),
          # close and slow: a few petals loitering near the wielder
          P(t=(0, 20), rate=0.4, spr="PETAL", fr=("loop", 4), phase=True, shape=field(0.9, 1.4), h=(0.3, 2.4),
            v=(0.0, 0.015), vu=(-0.005, 0.01), wind=0.002, drag=0.9, curl=0.5, grav=0.003, life=(36, 56),
            size=(0.1, 0.09, "LINEAR"), col=("WHITE", "SAKURA_PALE"), a=(0.9, 0.12, 0.35), bright=True, noFirst=True),
          # the light caught on an edge: a white glint flashing in the swarm
          P(t=(0, 20), rate=0.3, spr="MOTE", fr=1, shape=field(1.2, 4.6), h=(0.6, 3.2), wind=0.0035, drag=0.93,
            life=(5, 8), size=(0.13, 0.03, "OUT_CUBIC"), col=("WHITE", "SAKURA_PALE"), a=(1, 0, 0.6), glow=True,
            sec=True),
      ]),
    # ================================================================================ Daiguren Hyorinmaru
    E("AMBIENT_DAIGUREN", 20, "AMBIENT", "ICE_CYAN", loop=True,
      doc="(variant) Daiguren Hyorinmaru's weather: snow and small ice crystals falling and swirling, a low creeping mist",
      layers=[
          # snow: small, slow, falling through a wide area and swirling in the gusts
          P(t=(0, 20), rate=1.5, spr="MOTE", fr=0, shape=field(1.7, 4.4), h=(2.4, 4.6), l=(0, 1.5), vu=(-0.035, -0.02),
            vt=(-0.01, 0.01), wind=0.004, drag=0.96, curl=0.5, grav=0.003, life=(56, 76),
            size=(0.075, 0.06, "LINEAR"), col=("WHITE", "ICE_WHITE"), a=(0.95, 0.1, 0.25), bright=True),
          # small ice crystals tumbling down with it
          P(t=(0, 20), rate=0.6, spr="FLAKE", fr=0, shape=field(1.5, 4.4), h=(2.2, 4.4), l=(0, 1.5), vu=(-0.04, -0.025),
            wind=0.004, drag=0.96, curl=0.4, grav=0.003, life=(48, 66), size=(0.08, 0.07, "LINEAR"),
            col=("WHITE", "ICE_CYAN"), a=(0.95, 0.1, 0.3), roll=(True, 0, 0.06), bright=True),
          # the mist creeping over the ground, unevenly, in the clusters' patches
          P(t=(0, 20), rate=0.45, spr="DUST", fr="age", shape=field(1.4, 4.0), ground=True, h=(0.0, 0.3), l=(0, 2.0),
            v=(0.01, 0.025), vu=(0.0, 0.004), wind=0.002, drag=0.95, life=(50, 70), size=(0.55, 1.3, "OUT_CUBIC"),
            col=("ICE_WHITE", "ICE_CYAN"), a=(0.3, 0.2, 0.5), roll=(True, 0, 0.01), sec=True),
          # now and then a larger crystal turning slowly, catching the light
          P(t=(0, 20), rate=0.06, spr="FLAKE", fr=1, shape=field(1.2, 3.8), h=(1.0, 3.6), vu=(-0.02, -0.01),
            wind=0.003, drag=0.95, life=(36, 48), size=(0.2, 0.18, "LINEAR"), col=("WHITE", "ICE_CYAN"),
            a=(1, 0.15, 0.4), roll=(True, 0, 0.04), bright=True),
          P(t=(0, 20), rate=0.18, spr="MOTE", fr=1, shape=field(1.2, 4.0), h=(0.8, 3.6), wind=0.004, drag=0.95,
            life=(5, 8), size=(0.12, 0.03, "OUT_CUBIC"), col=("WHITE", "ICE_CYAN"), a=(1, 0, 0.6), glow=True, sec=True),
      ]),
    # ================================================================================ Hakka no Togame
    E("AMBIENT_HAKKA", 20, "AMBIENT", "ICE_WHITE", loop=True,
      doc="(variant) Hakka no Togame's weather: white frost haze rolling out along the ground in tongues, fine snowfall",
      layers=[
          # frost haze: low, rolling outward from the wielder, pulled out downwind into long uneven tongues
          P(t=(0, 20), rate=1.0, spr="DUST", fr="age", shape=field(0.9, 4.2), ground=True, h=(0.0, 0.22), l=(0, 3.2),
            v=(0.015, 0.04), vu=(0.0, 0.003), wind=0.002, drag=0.95, life=(50, 72), size=(0.5, 1.4, "OUT_CUBIC"),
            col=("WHITE", "ICE_WHITE"), a=(0.34, 0.2, 0.5), roll=(True, 0, 0.008)),
          # the haze lying flat on the ground where it has settled
          P(t=(0, 20), rate=0.3, spr="DUST", fr="age", fc="flat", shape=field(1.0, 4.0), ground=True, h=(0.02, 0.05),
            l=(0, 2.5), v=(0.005, 0.015), wind=0.001, drag=0.95, life=(60, 80), size=(0.9, 1.9, "OUT_CUBIC"),
            col=("WHITE", "WHITE"), a=(0.22, 0.25, 0.5), roll=(True, 0, 0.004), sec=True),
          # fine snow, very quiet: tiny, slow, no crystals
          P(t=(0, 20), rate=0.7, spr="MOTE", fr=2, shape=field(1.8, 4.0), h=(1.6, 3.8), vu=(-0.025, -0.015),
            wind=0.003, drag=0.96, curl=0.3, grav=0.002, life=(60, 80), size=(0.04, 0.035, "LINEAR"),
            col=("WHITE", "WHITE"), a=(0.85, 0.1, 0.25), bright=True),
      ]),
    # ================================================================================ Zanka no Tachi
    E("AMBIENT_ZANKA", 20, "AMBIENT", "FIRE_ORANGE", loop=True,
      doc="(variant) Zanka no Tachi's weather: no flame; embers and ash lifting off the ground, shimmering air, "
          "smouldering patches",
      layers=[
          # embers lifting off the ground over a wide area
          P(t=(0, 20), rate=1.8, spr="EMBER", fr="age", shape=field(1.5, 4.6), ground=True, h=(0.0, 0.4), l=(0, 1.5),
            vu=(0.025, 0.055), wind=0.004, drag=0.95, curl=0.6, life=(30, 50), size=(0.24, 0.1, "LINEAR"),
            col=("FIRE_WHITE", "FIRE_RED"), a=(0.95, 0.05, 0.45), glow=True),
          # ash: grey-black flecks rising and drifting further
          P(t=(0, 20), rate=1.0, spr="DUST", fr="rand", shape=field(1.6, 4.8), ground=True, h=(0.1, 1.0), l=(0, 2.0),
            vu=(0.015, 0.035), wind=0.006, drag=0.95, curl=0.4, life=(50, 70), size=(0.1, 0.08, "LINEAR"),
            col=("DEBRIS", "SMOKE"), a=(0.85, 0.1, 0.4), roll=(True, 0, 0.08)),
          # the air shimmering over the hot ground
          P(t=(0, 20), rate=0.35, spr="STREAK", fr=1, fc="y", shape=field(1.2, 3.8), ground=True, h=(0.3, 1.8),
            vu=(0.02, 0.04), wind=0.002, drag=0.95, curl=0.8, life=(14, 20), size=(0.45, 0.25, "LINEAR"),
            col=("FIRE_WHITE", "$c"), a=(0.16, 0.25, 0.5), glow=True, sec=True),
          # the ground smouldering in scattered patches: a red glow lying flat, a char mark, a thread of smoke
          P(t=(0, 20), rate=0.25, spr="GLOW", fr=0, fc="flat", shape=field(0.8, 2.8), ground=True, h=(0.02, 0.03),
            life=(50, 70), size=(0.5, 0.4, "LINEAR"), col=("FIRE_RED", "FIRE_DARK"), a=(0.75, 0.2, 0.5), glow=True,
            sec=True),
          P(t=(0, 20), rate=0.15, spr="DUST", fr="rand", fc="flat", shape=field(0.8, 2.8), ground=True, h=(0.01, 0.02),
            life=(70, 90), size=(0.5, 0.55, "LINEAR"), col=("ZANKA_CHAR", "ZANKA_CHAR"), a=(0.55, 0.1, 0.4),
            roll=(True, 0, 0), sec=True),
          P(t=(0, 20), rate=0.25, spr="DUST", fr="age", shape=field(0.8, 2.8), ground=True, h=(0.1, 0.3),
            vu=(0.02, 0.035), wind=0.004, drag=0.95, curl=0.3, life=(30, 44), size=(0.15, 0.55, "OUT_CUBIC"),
            col=("SMOKE", "SMOKE"), a=(0.3, 0.15, 0.6), roll=(True, 0, 0.02), sec=True),
      ]),
    # ================================================================================ Tensa Zangetsu
    E("AMBIENT_TENSA", 20, "AMBIENT", "BANKAI_BLACK", loop=True,
      doc="(variant) Tensa Zangetsu's weather: black Reiatsu with crimson edges tearing upward and streaming back off "
          "the wielder, dark flecks rising from the ground further out (tighter range)",
      layers=[
          # ragged black wisps torn upward and back (against the facing) off the wielder
          P(t=(0, 20), rate=1.6, spr="WISP", fr="age", shape=field(0.35, 0.6), h=(0.0, 1.8), vu=(0.06, 0.11),
            vf=(-0.09, -0.03), v=(0.0, 0.02), wind=0.006, drag=0.9, curl=1.0, life=(16, 26),
            size=(0.42, 0.12, "IN_CUBIC"), col=("BANKAI_BLACK", "BANKAI_BLACK"), a=(0.8, 0.1, 0.45), noFirst=True),
          # their crimson edges
          P(t=(0, 20), rate=1.0, spr="WISP", fr="age", shape=field(0.35, 0.6), h=(0.2, 1.9), vu=(0.06, 0.12),
            vf=(-0.1, -0.04), v=(0.0, 0.02), wind=0.006, drag=0.9, curl=1.0, life=(12, 20),
            size=(0.32, 0.08, "IN_CUBIC"), col=("TENSA_RED", "BANKAI_CRIMSON"), a=(0.65, 0.1, 0.45), glow=True,
            noFirst=True),
          # dark flecks rising off the ground further out
          P(t=(0, 20), rate=1.4, spr="DUST", fr="rand", shape=field(0.9, 2.8), ground=True, h=(0.0, 0.3), l=(0, 1.0),
            vu=(0.03, 0.07), wind=0.004, drag=0.94, curl=0.5, life=(24, 40), size=(0.13, 0.07, "LINEAR"),
            col=("BANKAI_BLACK", "BANKAI_BLACK"), a=(0.9, 0.1, 0.4), roll=(True, 0, 0.1)),
          P(t=(0, 20), rate=0.4, spr="EMBER", fr="age", shape=field(0.9, 2.8), ground=True, h=(0.0, 0.3),
            vu=(0.03, 0.06), wind=0.004, drag=0.94, curl=0.5, life=(20, 32), size=(0.16, 0.06, "LINEAR"),
            col=("TENSA_RED", "BANKAI_CRIMSON"), a=(0.9, 0.1, 0.4), glow=True, sec=True),
      ]),
]

AMBIENT_VARIANTS = {e["kind"] for e in AMBIENT}
