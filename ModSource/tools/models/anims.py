"""Keyframe animation builder + per-rig animation sets (GeckoLib / Bedrock 1.8.0 animation format).

Rotation signs are explained in geo.py. Short version (file space, degrees):
  rx < 0 swings a hanging limb forward/up; rx > 0 leans torso/head forward, opens a jaw, bends a knee.
  ry > 0 turns toward the mob's right.   rz < 0 raises the LEFT arm/wing; rz > 0 raises the RIGHT.
  position is in model pixels; -z is forward.

Every rig set returns {name: Anim}. Bones that the model does not have are silently skipped, so one set
serves many mobs; generate.py validates the result against the model.
"""
import math
import re

ROT, POS, SCL = "rotation", "position", "scale"


def tkey(t):
    t = round(t, 4)
    if t == int(t):
        return str(int(t))
    return ("%.4f" % t).rstrip("0").rstrip(".")


def rv(v):
    out = []
    for x in v:
        x = round(float(x), 3)
        if x == 0:
            x = 0.0
        out.append(x)
    return out


class Anim:
    def __init__(self, model, name, length, loop=True):
        self.model, self.name, self.length, self.loop = model, name, float(length), loop
        self.data = {}

    def key(self, bone, ch, t, vec, ease=None):
        if not self.model.has(bone):
            return
        self.data.setdefault(bone, {}).setdefault(ch, {})[round(t, 4)] = (tuple(vec), ease)

    def pose(self, t, pose, ease=None, ch=ROT):
        for b, vec in pose.items():
            self.key(b, ch, t, vec, ease)

    def poses(self, frames, ch=ROT, bones=None):
        """frames: list of (t, {bone: vec}, ease). Bones missing in a frame are filled with the
        previous value so each animated bone has a key at every frame time."""
        allb = set(bones or [])
        for _, p, _ in frames:
            allb |= set(p.keys())
        last = {b: (0, 0, 0) for b in allb}
        for t, p, ease in frames:
            for b in allb:
                if b in p:
                    last[b] = p[b]
                self.key(b, ch, t, last[b], ease)

    def sample(self, fn, steps):
        """fn(t) -> {bone: {channel: vec}}; sampled evenly, last sample == first for loops."""
        for i in range(steps + 1):
            t = self.length * i / steps
            tt = 0.0 if i == steps and self.loop is True else t
            for b, chs in fn(tt).items():
                for ch, vec in chs.items():
                    self.key(b, ch, t, vec)

    def bones(self):
        return set(self.data.keys())

    def json(self):
        bones = {}
        for b in sorted(self.data, key=lambda n: self.model.order.index(n)):
            jb = {}
            for ch in (ROT, POS, SCL):
                if ch not in self.data[b]:
                    continue
                keys = {}
                for t in sorted(self.data[b][ch]):
                    vec, ease = self.data[b][ch][t]
                    if ease:
                        keys[tkey(t)] = {"vector": rv(vec), "easing": ease}
                    else:
                        keys[tkey(t)] = rv(vec)
                jb[ch] = keys
            bones[b] = jb
        out = {}
        if self.loop is True:
            out["loop"] = True
        elif self.loop == "hold":
            out["loop"] = "hold_on_last_frame"
        out["animation_length"] = round(self.length, 4)
        out["bones"] = bones
        return out


def anim_file(anims):
    return {"format_version": "1.8.0", "animations": {a.name: a.json() for a in anims}}


# ----------------------------------------------------------------------------- helpers
def S(t, period, phase=0.0):
    return math.sin(2 * math.pi * (t / period + phase))


def add(d, bone, ch, vec):
    cur = d.setdefault(bone, {}).get(ch)
    if cur is None:
        d[bone][ch] = list(vec)
    else:
        d[bone][ch] = [cur[i] + vec[i] for i in range(3)]


def chains(model):
    """Find bone chains named <prefix>_<n>; returns {prefix: [bone names in order]}."""
    out = {}
    for n in model.order:
        m = re.match(r"^(.*)_(\d+)$", n)
        if m:
            out.setdefault(m.group(1), []).append((int(m.group(2)), n))
    return {k: [n for _, n in sorted(v)] for k, v in out.items()}


def secondary(model, t, d, period, amp=1.0, moving=False):
    """Follow-through motion for tails, hair, cloaks, fur, tendrils, chains and fins."""
    p = model.params
    for prefix, bones in chains(model).items():
        n = len(bones)
        kind = prefix.split("_")[0]
        if prefix.startswith("seg") or kind in ("leg", "arm"):
            continue
        for i, b in enumerate(bones):
            ph = -0.12 * (i + 1)
            g = (i + 1) / n
            if kind == "tail":
                a = p.get("tail_amp", 10) * amp * (0.5 + g)
                add(d, b, ROT, (2.5 * amp * S(t, period, ph + 0.25), a * S(t, period, ph), 0))
            elif kind in ("hair", "cloak", "fur", "robe", "lure", "chain", "tuft", "tendril", "coat", "drape"):
                a = p.get(kind + "_amp", 5 if kind != "tendril" else 10) * amp * (0.6 + g)
                side = 1 if "left" in prefix or prefix.endswith("_l") else (-1 if "right" in prefix or prefix.endswith("_r") else 0)
                lean = (6 if moving else 0) * (1 if kind in ("hair", "cloak", "coat", "drape", "robe") else 0)
                add(d, b, ROT, (lean * g + a * S(t, period, ph), 0, (side * 2 + 1.5) * amp * S(t, period, ph + 0.3)))
            elif kind == "fin":
                add(d, b, ROT, (0, 0, 4 * amp * S(t, period, ph)))


def wings_idle(model, t, d, period, amp=1.0):
    for side, sgn in (("left", -1), ("right", 1)):
        w, wo = "wing_" + side, "wing_" + side + "_outer"
        if model.has(w):
            add(d, w, ROT, (0, -sgn * 4 * amp * S(t, period), sgn * 6 * amp * S(t, period, 0.1)))
        if model.has(wo):
            add(d, wo, ROT, (0, -sgn * 5 * amp * S(t, period, -0.1), sgn * 5 * amp * S(t, period, 0.0)))


def wings_flap(model, t, d, period, amp=1.0):
    for side, sgn in (("left", -1), ("right", 1)):
        w, wo = "wing_" + side, "wing_" + side + "_outer"
        s = S(t, period)
        if model.has(w):
            add(d, w, ROT, (0, -sgn * 10 * amp * S(t, period, 0.25), sgn * 38 * amp * s))
        if model.has(wo):
            add(d, wo, ROT, (0, -sgn * 8 * amp * S(t, period, 0.1), sgn * 26 * amp * S(t, period, -0.12)))


# ----------------------------------------------------------------------------- biped family
def biped_set(m):
    """Bipeds, giants (Gillians), winged bipeds and the snake-tailed Acidwire."""
    p = m.params
    heavy = p.get("heavy", 1.0)          # >1 slows everything down
    boss = p.get("boss", False)
    idle_len = 3.0 * heavy if not boss else 4.0
    walk_len = p.get("walk_len", 1.2 * heavy)
    stride = p.get("stride", 28)
    arm_swing = p.get("arm_swing", 22)
    hunch = p.get("hunch", 0)
    serpent_tail = m.has("tail_1") and p.get("serpent_tail", False)
    anims = []

    # ---- idle
    a = Anim(m, "misc.idle", idle_len, True)

    def idle(t):
        d = {}
        L = idle_len
        add(d, "body", ROT, (1.6 * S(t, L), 0, 0.8 * S(t, L, 0.25)))
        add(d, "body", POS, (0, 0.35 * S(t, L, 0.1) * max(1, heavy), 0))
        add(d, "head", ROT, (-1.2 * S(t, L, 0.05), 3 * S(t, L * 2, 0.1) * (1.5 if boss else 1), -1.0 * S(t, L, 0.3)))
        add(d, "jaw", ROT, (2.5 + 2.5 * S(t, L, 0.2), 0, 0))
        add(d, "arm_left", ROT, (2 * S(t, L, 0.15), 0, -3 - 2.5 * S(t, L, 0.1)))
        add(d, "arm_right", ROT, (-2 * S(t, L, 0.15), 0, 3 + 2.5 * S(t, L, 0.1)))
        add(d, "arm_left_lower", ROT, (-6 - 3 * S(t, L, 0.2), 0, 0))
        add(d, "arm_right_lower", ROT, (-6 - 3 * S(t, L, 0.25), 0, 0))
        if boss:
            add(d, "root", POS, (0, 0, 0))
            add(d, "body", ROT, (0, 2.5 * S(t, L * 2, 0.4), 0))
            add(d, "head", ROT, (0, -2.5 * S(t, L * 2, 0.4), 0))
            add(d, "blade", ROT, (2 * S(t, L, 0.3), 0, 0))
        if serpent_tail:
            serpent_chain(m, t, d, L, 6, travel=False)
        secondary(m, t, d, L, 1.0)
        wings_idle(m, t, d, L, 1.0)
        return d
    a.sample(idle, 16)
    anims.append(a)

    # ---- walk
    a = Anim(m, "move.walk", walk_len, True)

    def walk(t):
        d = {}
        L = walk_len
        s = S(t, L)
        c = S(t, L, 0.25)
        if not serpent_tail:
            add(d, "leg_left", ROT, (-stride * s, 0, 0))
            add(d, "leg_right", ROT, (stride * s, 0, 0))
            add(d, "leg_left_lower", ROT, (max(0, stride * 1.3 * S(t, L, -0.2)), 0, 0))
            add(d, "leg_right_lower", ROT, (max(0, stride * 1.3 * S(t, L, 0.3)), 0, 0))
            add(d, "root", POS, (0, -abs(s) * p.get("bob", 0.6 * heavy) + 0.3, 0))
        else:
            serpent_chain(m, t, d, L, 14, travel=True)
        add(d, "arm_left", ROT, (arm_swing * s, 0, -4))
        add(d, "arm_right", ROT, (-arm_swing * s, 0, 4))
        add(d, "arm_left_lower", ROT, (-10 - 8 * max(0, s), 0, 0))
        add(d, "arm_right_lower", ROT, (-10 - 8 * max(0, -s), 0, 0))
        add(d, "body", ROT, (hunch * 0.15 + 2 + 1.5 * abs(c), 5 * s * p.get("twist", 1.0), 2.5 * c * heavy))
        add(d, "head", ROT, (-2 - 1.5 * abs(c), -4 * s * p.get("twist", 1.0), -1.5 * c))
        add(d, "jaw", ROT, (3, 0, 0))
        secondary(m, t, d, L, 1.4, moving=True)
        wings_idle(m, t, d, L, 0.6)
        return d
    a.sample(walk, 16)
    anims.append(a)

    # ---- fly (winged)
    if p.get("flier"):
        flen = p.get("fly_len", 0.8)
        a = Anim(m, "move.fly", flen, True)

        def fly(t):
            d = {}
            L = flen
            add(d, "root", POS, (0, 1.5 * S(t, L, 0.3), 0))
            add(d, "body", ROT, (14 + 3 * S(t, L, 0.25), 0, 0))
            add(d, "head", ROT, (-12, 0, 0))
            add(d, "leg_left", ROT, (18 + 5 * S(t, L, 0.1), 0, -3))
            add(d, "leg_right", ROT, (22 + 5 * S(t, L, 0.15), 0, 3))
            add(d, "leg_left_lower", ROT, (25, 0, 0))
            add(d, "leg_right_lower", ROT, (30, 0, 0))
            add(d, "arm_left", ROT, (14, 0, -12 + 4 * S(t, L)))
            add(d, "arm_right", ROT, (14, 0, 12 - 4 * S(t, L)))
            add(d, "arm_left_lower", ROT, (-20, 0, 0))
            add(d, "arm_right_lower", ROT, (-20, 0, 0))
            wings_flap(m, t, d, L, p.get("flap", 1.0))
            secondary(m, t, d, L, 1.2, moving=True)
            return d
        a.sample(fly, 16)
        anims.append(a)

    anims.append(biped_strike(m))
    anims.append(biped_cast(m))
    anims.append(biped_die(m))
    return anims


def serpent_chain(m, t, d, L, amp, travel=True, prefix="tail"):
    bones = chains(m).get(prefix, [])
    for i, b in enumerate(bones):
        ph = -0.18 * i if travel else -0.1 * i
        add(d, b, ROT, (0, amp * (0.4 + 0.3 * i) * S(t, L, ph), 0))


def biped_strike(m):
    p = m.params
    kind = p.get("strike", "claw")
    boss = p.get("boss", False)
    heavy = p.get("heavy", 1.0)
    L = p.get("strike_len", 0.8 * (1.0 if heavy <= 1 else min(1.25, heavy)))
    a = Anim(m, "attack.strike", L, False)
    E1, E2, E3, E4 = "easeOutCubic", "easeInCubic", "easeOutQuad", "easeInOutSine"
    if kind == "claw":
        f = [
            (0.0, {}, None),
            (0.32 * L, {"arm_right": (-150, 0, 22), "arm_right_lower": (-25, 0, 0), "arm_left": (20, 0, -8),
                        "body": (-8, 22, 0), "head": (-8, -12, 0), "jaw": (18, 0, 0), "leg_left": (-8, 0, 0),
                        "leg_right": (8, 0, 0), "root": (0, 0, 0)}, E1),
            (0.50 * L, {"arm_right": (-15, 0, -28), "arm_right_lower": (-8, 0, 0), "arm_left": (-15, 0, -6),
                        "body": (16, -26, 0), "head": (6, 10, 0), "jaw": (30, 0, 0), "leg_left": (-22, 0, 0),
                        "leg_right": (14, 0, 0)}, E2),
            (0.68 * L, {"arm_right": (8, 0, -18), "body": (14, -20, 0), "jaw": (12, 0, 0)}, E3),
            (L, {b: (0, 0, 0) for b in ("arm_right", "arm_right_lower", "arm_left", "body", "head", "jaw",
                                        "leg_left", "leg_right")}, E4),
        ]
    elif kind == "double":     # both arms overhead, smash down (giants, Grand Fisher, Runuganga)
        f = [
            (0.0, {}, None),
            (0.38 * L, {"arm_right": (-160, 0, 12), "arm_left": (-160, 0, -12), "arm_right_lower": (-20, 0, 0),
                        "arm_left_lower": (-20, 0, 0), "body": (-12, 0, 0), "head": (-10, 0, 0), "jaw": (25, 0, 0)}, E1),
            (0.55 * L, {"arm_right": (-35, 0, 6), "arm_left": (-35, 0, -6), "arm_right_lower": (-5, 0, 0),
                        "arm_left_lower": (-5, 0, 0), "body": (24, 0, 0), "head": (8, 0, 0), "jaw": (35, 0, 0)}, E2),
            (0.72 * L, {"body": (22, 0, 0)}, E3),
            (L, {b: (0, 0, 0) for b in ("arm_right", "arm_left", "arm_right_lower", "arm_left_lower", "body",
                                        "head", "jaw")}, E4),
        ]
    elif kind == "blade":      # broad horizontal slash with the right (blade) arm, boss combo
        f = [
            (0.0, {}, None),
            (0.22 * L, {"arm_right": (-80, -30, 70), "arm_right_lower": (-30, 0, 0), "body": (-4, 35, 0),
                        "head": (0, -25, 0), "arm_left": (-30, 0, -20), "leg_left": (-12, 0, 0), "leg_right": (10, 0, 0),
                        "root": (0, 0, 0)}, E1),
            (0.38 * L, {"arm_right": (-85, 40, -20), "arm_right_lower": (-5, 0, 0), "body": (10, -40, 0),
                        "head": (4, 25, 0), "arm_left": (10, 0, -10), "leg_left": (-28, 0, 0), "leg_right": (18, 0, 0)}, E2),
            (0.55 * L, {"arm_right": (-140, 10, 10), "arm_right_lower": (-20, 0, 0), "body": (-6, -10, 0),
                        "head": (-6, 5, 0), "arm_left": (-20, 0, -15)}, E1),
            (0.70 * L, {"arm_right": (-10, 0, -10), "arm_right_lower": (0, 0, 0), "body": (20, -5, 0), "head": (8, 0, 0),
                        "leg_left": (-30, 0, 0), "leg_right": (20, 0, 0)}, E2),
            (L, {b: (0, 0, 0) for b in ("arm_right", "arm_right_lower", "body", "head", "arm_left", "leg_left",
                                        "leg_right")}, E4),
        ]
        a.poses([(t, {k: v for k, v in fr.items() if k != "root"}, e) for t, fr, e in f])
        a.poses([(0, {"root": (0, 0, 0)}, None), (0.38 * L, {"root": (0, 0, -6)}, E2),
                 (0.70 * L, {"root": (0, 0, -10)}, E2), (L, {"root": (0, 0, 0)}, E4)], ch=POS)
        return a
    elif kind == "bite":       # lunge forward with the head (Acidwire, Shrieker)
        f = [
            (0.0, {}, None),
            (0.35 * L, {"body": (-18, 0, 0), "head": (-15, 0, 0), "jaw": (35, 0, 0), "arm_left": (-40, 0, -25),
                        "arm_right": (-40, 0, 25)}, E1),
            (0.52 * L, {"body": (28, 0, 0), "head": (10, 0, 0), "jaw": (5, 0, 0), "arm_left": (-70, 0, 5),
                        "arm_right": (-70, 0, -5)}, E2),
            (0.72 * L, {"body": (20, 0, 0), "jaw": (15, 0, 0)}, E3),
            (L, {b: (0, 0, 0) for b in ("body", "head", "jaw", "arm_left", "arm_right")}, E4),
        ]
    else:
        raise ValueError(kind)
    if boss and kind == "claw":
        # second hit with the other hand for bosses
        f = f[:-1] + [
            (0.80 * L, {"arm_left": (-140, 0, -20), "arm_left_lower": (-25, 0, 0), "body": (-4, -18, 0),
                        "arm_right": (-10, 0, 10)}, E1),
            (0.95 * L, {"arm_left": (-15, 0, 25), "body": (14, 22, 0), "arm_left_lower": (-5, 0, 0)}, E2),
            (1.25 * L, {b: (0, 0, 0) for b in ("arm_right", "arm_right_lower", "arm_left", "arm_left_lower", "body",
                                               "head", "jaw", "leg_left", "leg_right")}, E4),
        ]
        a.length = 1.25 * L
    a.poses([(t, {k: v for k, v in fr.items() if k != "root"}, e) for t, fr, e in f])
    return a


def biped_cast(m):
    """Charge pose held for a Cero (~1.5 s): wind up, hold with a tremble, release."""
    p = m.params
    kind = p.get("cast", "mouth")
    L = p.get("cast_len", 1.5)
    a = Anim(m, "attack.cast", L, False)
    E1, E4 = "easeOutCubic", "easeInOutSine"
    if kind == "mouth":       # Gillians, Fishbone, Grand Fisher: lean forward, jaw wide open
        hold = {"body": (12, 0, 0), "head": (-14, 0, 0), "jaw": (40, 0, 0), "arm_left": (-20, 0, -22),
                "arm_right": (-20, 0, 22), "arm_left_lower": (-25, 0, 0), "arm_right_lower": (-25, 0, 0)}
    elif kind == "point":     # Ulquiorra: right index finger pointed straight at the target
        hold = {"arm_right": (-88, 8, 0), "arm_right_lower": (0, 0, 0), "body": (0, 12, 0), "head": (2, -10, 0),
                "arm_left": (6, 0, -6), "leg_right": (8, 0, 0), "leg_left": (-6, 0, 0)}
    elif kind == "horns":     # Horned Hollow: lower the head so the horns aim forward
        hold = {"head": (32, 0, 0), "body": (22, 0, 0), "arm_left": (-30, 0, -35), "arm_right": (-30, 0, 35),
                "arm_left_lower": (-30, 0, 0), "arm_right_lower": (-30, 0, 0), "leg_left": (-25, 0, 0),
                "leg_right": (18, 0, 0), "leg_left_lower": (30, 0, 0), "leg_right_lower": (25, 0, 0)}
    elif kind == "palm":      # open hand thrust forward (White, Harribel, Baraggan)
        hold = {"arm_right": (-85, 0, -8), "arm_right_lower": (-5, 0, 0), "arm_left": (10, 0, -10),
                "body": (4, 18, 0), "head": (0, -14, 0), "leg_left": (-14, 0, 0), "leg_right": (10, 0, 0)}
    elif kind == "raise":     # Harribel: blade arm raised high, gathering water, then a cutting release
        hold = {"arm_right": (-165, 0, 20), "arm_right_lower": (-15, 0, 0), "arm_left": (-40, 0, -25),
                "body": (-6, 25, 0), "head": (-4, -18, 0), "leg_left": (-15, 0, 0), "leg_right": (12, 0, 0)}
    elif kind == "spit":      # Acidwire / Shrieker: rear back, then lunge the mouth forward
        hold = {"body": (-16, 0, 0), "head": (-18, 0, 0), "jaw": (38, 0, 0), "arm_left": (-30, 0, -30),
                "arm_right": (-30, 0, 30)}
    else:
        raise ValueError(kind)
    tremble = {b: tuple(v + (1.2 if i == 0 else 0) for i, v in enumerate(vec)) for b, vec in hold.items()}
    f = [(0.0, {}, None), (0.35, hold, E1), (0.65, tremble, E4), (0.95, hold, E4), (1.15, tremble, E4)]
    if kind == "spit":
        f += [(1.3, {"body": (22, 0, 0), "head": (12, 0, 0), "jaw": (30, 0, 0)}, "easeInCubic")]
    elif kind == "horns":
        f += [(1.3, {"head": (24, 0, 0), "body": (14, 0, 0)}, "easeInCubic")]
    elif kind == "raise":
        f += [(1.3, {"arm_right": (-20, 0, -20), "body": (16, -30, 0), "head": (6, 10, 0)}, "easeInCubic")]
    else:
        f += [(1.3, {b: tuple(v * 1.08 for v in vec) for b, vec in hold.items()}, "easeInCubic")]
    f += [(L, {b: (0, 0, 0) for b in hold}, E4)]
    a.poses(f)
    secondary_burst(m, a, L)
    return a


def secondary_burst(m, a, L):
    """Wings flare / tail lashes during a cast."""
    if m.has("wing_left"):
        a.poses([(0, {"wing_left": (0, 0, 0), "wing_right": (0, 0, 0)}, None),
                 (0.4, {"wing_left": (0, -10, -35), "wing_right": (0, 10, 35)}, "easeOutBack"),
                 (1.2, {"wing_left": (0, -12, -40), "wing_right": (0, 12, 40)}, "easeInOutSine"),
                 (L, {"wing_left": (0, 0, 0), "wing_right": (0, 0, 0)}, "easeInOutSine")])
    tails = chains(m).get("tail", [])
    if tails and not m.params.get("serpent_tail"):
        fr = []
        for i, t in enumerate((0, 0.4, 0.8, 1.2, L)):
            amp = 0 if t in (0, L) else (18 if i % 2 else -18)
            fr.append((t, {b: (0, amp * (0.5 + 0.2 * j), 0) for j, b in enumerate(tails)}, "easeInOutSine" if t else None))
        a.poses(fr)


def biped_die(m):
    p = m.params
    L = p.get("die_len", 1.5)
    a = Anim(m, "misc.die", L, "hold")
    E1, E2 = "easeOutCubic", "easeInQuad"
    serp = p.get("serpent_tail", False)
    fall = p.get("fall", "forward")
    rx = 88 if fall == "forward" else -85
    f = [
        (0.0, {}, None),
        (0.30 * L, {"body": (-14, 0, 6), "head": (-25, 8, 0), "jaw": (35, 0, 0), "arm_left": (-40, 0, -30),
                    "arm_right": (-35, 0, 30), "leg_left": (-12, 0, 0), "leg_right": (5, 0, 0),
                    "leg_left_lower": (20, 0, 0), "leg_right_lower": (25, 0, 0), "root": (0, 0, 0)}, E1),
        (0.55 * L, {"body": (25, 0, -4), "head": (20, 0, 0), "arm_left": (-10, 0, -12), "arm_right": (-15, 0, 15),
                    "leg_left": (-55, 0, 0), "leg_right": (-45, 0, 0), "leg_left_lower": (80, 0, 0),
                    "leg_right_lower": (85, 0, 0), "root": (rx * 0.12, 0, 0)}, E2),
        (0.85 * L, {"body": (10, 0, 0), "head": (5, 0, 8), "arm_left": (-150, 0, -30), "arm_right": (-160, 0, 25),
                    "jaw": (25, 0, 0), "leg_left": (-20, 0, 0), "leg_right": (-15, 0, 0),
                    "leg_left_lower": (40, 0, 0), "leg_right_lower": (45, 0, 0), "root": (rx, 0, 0)}, "easeInCubic"),
        (L, {"root": (rx * 0.97, 0, 0), "head": (0, 0, 12), "arm_left": (-160, 0, -40)}, "easeOutBounce"),
    ]
    if fall != "forward":
        f[2][1]["leg_left"] = (-5, 0, 0)
        f[2][1]["leg_right"] = (0, 0, 0)
        f[3][1]["arm_left"] = (-60, 0, -50)
        f[3][1]["arm_right"] = (-60, 0, 50)
        f[4][1]["arm_left"] = (-70, 0, -60)
    if serp:
        for fr in f:
            for b in ("leg_left", "leg_right", "leg_left_lower", "leg_right_lower"):
                fr[1].pop(b, None)
    a.poses([(t, {k: v for k, v in fr.items()}, e) for t, fr, e in f])
    drop = p.get("die_drop", 0)
    a.poses([(0, {"root": (0, 0, 0)}, None), (0.55 * L, {"root": (0, -drop * 0.3, 0)}, E2),
             (0.85 * L, {"root": (0, -drop, 0)}, "easeInCubic"), (L, {"root": (0, -drop, 0)}, None)], ch=POS)
    limp_chains(m, a, L)
    return a


def limp_chains(m, a, L):
    for prefix, bones in chains(m).items():
        kind = prefix.split("_")[0]
        if kind in ("leg", "arm"):
            continue
        if kind == "wing":
            continue
        a.poses([(0, {b: (0, 0, 0) for b in bones}, None),
                 (0.5 * L, {b: (8, 10 * (1 if i % 2 else -1), 0) for i, b in enumerate(bones)}, "easeOutCubic"),
                 (L, {b: (14, 4, 0) for b in bones}, "easeOutBounce")])
    if m.has("wing_left"):
        a.poses([(0, {"wing_left": (0, 0, 0), "wing_right": (0, 0, 0)}, None),
                 (0.4 * L, {"wing_left": (0, -20, -40), "wing_right": (0, 20, 40)}, "easeOutCubic"),
                 (L, {"wing_left": (0, 30, 35), "wing_right": (0, -30, -35)}, "easeOutBounce")])
        if m.has("wing_left_outer"):
            a.poses([(0, {"wing_left_outer": (0, 0, 0), "wing_right_outer": (0, 0, 0)}, None),
                     (L, {"wing_left_outer": (0, 0, 40), "wing_right_outer": (0, 0, -40)}, "easeOutBounce")])


# ----------------------------------------------------------------------------- quadrupeds / hexapod
LEG_PHASE = {"front_left": 0.0, "back_right": 0.0, "front_right": 0.5, "back_left": 0.5,
             "mid_left": 0.5, "mid_right": 0.0}


def quad_set(m):
    p = m.params
    boss = p.get("boss", False)
    idle_len = 3.2
    walk_len = p.get("walk_len", 0.9)
    stride = p.get("stride", 26)
    legs = [k for k in LEG_PHASE if m.has("leg_" + k)]
    anims = []

    a = Anim(m, "misc.idle", idle_len, True)

    def idle(t):
        d = {}
        L = idle_len
        add(d, "body", POS, (0, 0.3 * S(t, L), 0))
        add(d, "body", ROT, (0.8 * S(t, L, 0.1), 0, 0))
        add(d, "neck", ROT, (-1.5 * S(t, L, 0.05), 0, 0))
        add(d, "head", ROT, (2 * S(t, L, 0.1), 6 * S(t, L * 2, 0.2), 2 * S(t, L * 2, 0.4)))
        add(d, "jaw", ROT, (2 + 2 * S(t, L, 0.3), 0, 0))
        for k in legs:
            add(d, "leg_" + k, ROT, (0.6 * S(t, L, 0.1), 0, 0))
        add(d, "ear_left", ROT, (0, 0, -6 * max(0, S(t, L * 1.5, 0.6)) ** 6 * 3))
        add(d, "ear_right", ROT, (0, 0, 6 * max(0, S(t, L * 1.5, 0.1)) ** 6 * 3))
        secondary(m, t, d, L, 1.0)
        return d
    a.sample(idle, 16)
    anims.append(a)

    a = Anim(m, "move.walk", walk_len, True)

    def walk(t):
        d = {}
        L = walk_len
        for k in legs:
            ph = LEG_PHASE[k]
            if m.rig == "hexapod":      # spider legs sweep horizontally and lift
                sgn = -1 if "left" in k else 1
                add(d, "leg_" + k, ROT, (0, stride * S(t, L, ph), sgn * 14 * max(0, S(t, L, ph + 0.25))))
                continue
            add(d, "leg_" + k, ROT, (stride * S(t, L, ph), 0, 0))
            knee = stride * 1.2 * max(0, S(t, L, ph + (0.25 if k.startswith("front") else -0.2)))
            add(d, "leg_" + k + "_lower", ROT, ((knee if not k.startswith("front") else -knee * 0.2 + knee * 0.9), 0, 0))
        add(d, "body", POS, (0, 0.6 * abs(S(t, L)), 0))
        add(d, "body", ROT, (1.5 * S(t, L / 2), 2 * S(t, L), 1.5 * S(t, L, 0.25)))
        add(d, "neck", ROT, (2 * S(t, L / 2, 0.2), 0, 0))
        add(d, "head", ROT, (-2 * S(t, L / 2, 0.3), -2 * S(t, L), 0))
        add(d, "jaw", ROT, (4, 0, 0))
        secondary(m, t, d, L, 1.5, moving=True)
        return d
    a.sample(walk, 16)
    anims.append(a)

    anims.append(quad_strike(m))
    anims.append(quad_cast(m))
    anims.append(quad_die(m))
    return anims


def quad_strike(m):
    p = m.params
    kind = p.get("strike", "pounce")
    L = p.get("strike_len", 0.8)
    a = Anim(m, "attack.strike", L, False)
    E1, E2, E3, E4 = "easeOutCubic", "easeInCubic", "easeOutQuad", "easeInOutSine"
    legs = ["leg_front_left", "leg_front_right", "leg_back_left", "leg_back_right", "leg_mid_left", "leg_mid_right"]
    zero = {b: (0, 0, 0) for b in ["body", "neck", "head", "jaw"] + legs + [l + "_lower" for l in legs]}
    if kind == "pounce":      # Grimmjow / Hexapodus: crouch, spring, double bite
        f = [(0, {}, None),
             (0.25 * L, {"body": (8, 0, 0), "head": (-10, 0, 0), "jaw": (10, 0, 0), "leg_front_left": (25, 0, 0),
                         "leg_front_right": (25, 0, 0), "leg_back_left": (-20, 0, 0), "leg_back_right": (-20, 0, 0),
                         "leg_front_left_lower": (-30, 0, 0), "leg_front_right_lower": (-30, 0, 0),
                         "leg_back_left_lower": (30, 0, 0), "leg_back_right_lower": (30, 0, 0)}, E1),
             (0.45 * L, {"body": (-14, 0, 0), "head": (6, 0, 0), "jaw": (45, 0, 0), "leg_front_left": (-60, 0, -5),
                         "leg_front_right": (-60, 0, 5), "leg_back_left": (40, 0, 0), "leg_back_right": (40, 0, 0),
                         "leg_front_left_lower": (-10, 0, 0), "leg_front_right_lower": (-10, 0, 0),
                         "leg_back_left_lower": (0, 0, 0), "leg_back_right_lower": (0, 0, 0)}, E2),
             (0.6 * L, {"head": (14, 8, 0), "jaw": (5, 0, 0), "body": (6, 0, 0)}, E2),
             (0.72 * L, {"head": (4, -6, 0), "jaw": (40, 0, 0)}, E3),
             (0.82 * L, {"head": (16, 0, 0), "jaw": (0, 0, 0)}, E2),
             (L, zero, E4)]
        a.poses(f)
        a.poses([(0, {"root": (0, 0, 0)}, None), (0.25 * L, {"root": (0, -1.5, 1)}, E1),
                 (0.45 * L, {"root": (0, 4, -10)}, E2), (0.65 * L, {"root": (0, 0, -12)}, E3),
                 (L, {"root": (0, 0, 0)}, E4)], ch=POS)
    elif kind == "horn":      # Yylfordt: head down, charge-gore upward
        f = [(0, {}, None),
             (0.35 * L, {"head": (35, 0, 0), "neck": (15, 0, 0), "body": (6, 0, 0), "leg_front_left": (20, 0, 0),
                         "leg_front_right": (10, 0, 0), "leg_back_left": (-25, 0, 0), "leg_back_right": (-15, 0, 0)}, E1),
             (0.55 * L, {"head": (-35, 0, 0), "neck": (-15, 0, 0), "body": (-10, 0, 0), "jaw": (20, 0, 0),
                         "leg_front_left": (-35, 0, 0), "leg_front_right": (-20, 0, 0), "leg_back_left": (25, 0, 0),
                         "leg_back_right": (30, 0, 0)}, E2),
             (0.72 * L, {"head": (-20, 10, 0)}, E3),
             (L, zero, E4)]
        a.poses(f)
        a.poses([(0, {"root": (0, 0, 0)}, None), (0.35 * L, {"root": (0, 0, 2)}, E1),
                 (0.55 * L, {"root": (0, 1, -9)}, E2), (L, {"root": (0, 0, 0)}, E4)], ch=POS)
    elif kind == "kick":      # Apacci: rear up, flail the front hooves down
        f = [(0, {}, None),
             (0.35 * L, {"body": (-38, 0, 0), "neck": (-10, 0, 0), "head": (10, 0, 0),
                         "leg_front_left": (-70, 0, 0), "leg_front_right": (-45, 0, 0),
                         "leg_front_left_lower": (60, 0, 0), "leg_front_right_lower": (70, 0, 0),
                         "leg_back_left": (30, 0, 0), "leg_back_right": (30, 0, 0)}, E1),
             (0.5 * L, {"body": (-30, 0, 0), "leg_front_left": (-30, 0, 0), "leg_front_right": (-60, 0, 0),
                        "leg_front_left_lower": (10, 0, 0), "leg_front_right_lower": (50, 0, 0)}, E4),
             (0.65 * L, {"body": (6, 0, 0), "neck": (10, 0, 0), "head": (15, 0, 0), "leg_front_left": (-35, 0, 0),
                         "leg_front_right": (-35, 0, 0), "leg_front_left_lower": (0, 0, 0),
                         "leg_front_right_lower": (0, 0, 0), "leg_back_left": (0, 0, 0), "leg_back_right": (0, 0, 0)}, E2),
             (L, zero, E4)]
        a.poses(f)
        hy = m.params.get("rear_lift", 3)
        a.poses([(0, {"root": (0, 0, 0)}, None), (0.35 * L, {"root": (0, hy, 3)}, E1),
                 (0.65 * L, {"root": (0, 0, -5)}, E2), (L, {"root": (0, 0, 0)}, E4)], ch=POS)
    return a


def quad_cast(m):
    p = m.params
    kind = p.get("cast", "roar")
    L = 1.5
    a = Anim(m, "attack.cast", L, False)
    legs = ["leg_front_left", "leg_front_right", "leg_back_left", "leg_back_right"]
    if kind == "roar":
        hold = {"body": (-6, 0, 0), "neck": (-12, 0, 0), "head": (-18, 0, 0), "jaw": (45, 0, 0),
                "leg_front_left": (-10, 0, 0), "leg_front_right": (-10, 0, 0), "leg_back_left": (10, 0, 0),
                "leg_back_right": (10, 0, 0)}
    elif kind == "antlers":   # lower the head so the antlers point at the target
        hold = {"body": (6, 0, 0), "neck": (25, 0, 0), "head": (20, 0, 0), "jaw": (8, 0, 0),
                "leg_front_left": (-15, 0, 0), "leg_front_right": (-12, 0, 0), "leg_back_left": (15, 0, 0),
                "leg_back_right": (12, 0, 0)}
    else:
        raise ValueError(kind)
    trem = {b: (v[0] + 1.5, v[1], v[2]) for b, v in hold.items()}
    a.poses([(0, {}, None), (0.35, hold, "easeOutCubic"), (0.65, trem, "easeInOutSine"), (0.95, hold, "easeInOutSine"),
             (1.15, trem, "easeInOutSine"), (1.3, {"head": (hold["head"][0] - 10, 0, 0)}, "easeInCubic"),
             (L, {b: (0, 0, 0) for b in hold}, "easeInOutSine")])
    tails = chains(m).get("tail", [])
    if tails:
        a.poses([(0, {b: (0, 0, 0) for b in tails}, None),
                 (0.4, {b: (-15, 0, 0) for b in tails}, "easeOutCubic"),
                 (1.2, {b: (-18, 0, 0) for b in tails}, "easeInOutSine"),
                 (L, {b: (0, 0, 0) for b in tails}, "easeInOutSine")])
    return a


def quad_die(m):
    L = 1.5
    a = Anim(m, "misc.die", L, "hold")
    legs = [b for b in m.order if b.startswith("leg_") and not b.endswith("_lower")]
    side = {b: (-1 if "left" in b else 1) for b in legs}
    f = [(0, {}, None),
         (0.3 * L, {"head": (-25, 0, 0), "neck": (-15, 0, 0), "jaw": (40, 0, 0), "body": (-6, 0, 0)}, "easeOutCubic"),
         (0.6 * L, {**{b: (25 if "front" in b else -25, 0, side[b] * 8) for b in legs},
                    "head": (10, 0, 0), "neck": (10, 0, 0), "body": (4, 0, 0), "root": (0, 0, 0)}, "easeInQuad"),
         (0.9 * L, {**{b: (10, 0, side[b] * 25) for b in legs}, "head": (15, 0, 25), "neck": (10, 0, 10),
                    "jaw": (20, 0, 0), "root": (0, 0, 84)}, "easeInCubic"),
         (L, {"root": (0, 0, 80), "head": (10, 0, 30)}, "easeOutBounce")]
    a.poses(f)
    a.poses([(0, {"root": (0, 0, 0)}, None), (0.6 * L, {"root": (0, -1, 0)}, "easeInQuad"),
             (L, {"root": (0, m.params.get("die_drop", 0), 0)}, "easeInCubic")], ch=POS)
    limp_chains(m, a, L)
    return a


# ----------------------------------------------------------------------------- serpent (Sung-Sun)
def serpent_set(m):
    segs = chains(m).get("seg", [])
    anims = []
    a = Anim(m, "misc.idle", 3.0, True)

    def idle(t):
        d = {}
        L = 3.0
        for i, b in enumerate(segs):
            add(d, b, ROT, (0, 5 * S(t, L, -0.1 * i), 0))
        add(d, "neck", ROT, (2 * S(t, L, 0.1), 0, 0))
        add(d, "head", ROT, (-2 * S(t, L, 0.1), 5 * S(t, L * 2, 0.3), 0))
        add(d, "jaw", ROT, (2, 0, 0))
        secondary(m, t, d, L, 1.0)
        return d
    a.sample(idle, 16)
    anims.append(a)
    a = Anim(m, "move.walk", 1.2, True)

    def walk(t):
        d = {}
        L = 1.2
        for i, b in enumerate(segs):
            add(d, b, ROT, (0, 16 * S(t, L, -0.16 * i), 0))
        add(d, "neck", ROT, (0, -8 * S(t, L, 0.15), 0))
        add(d, "head", ROT, (0, -6 * S(t, L, 0.2), 0))
        secondary(m, t, d, L, 1.4, moving=True)
        return d
    a.sample(walk, 16)
    anims.append(a)
    L = 0.8
    a = Anim(m, "attack.strike", L, False)
    a.poses([(0, {}, None),
             (0.35 * L, {"neck": (-25, 0, 0), "head": (-15, 0, 0), "jaw": (50, 0, 0), "seg_1": (-8, 0, 0)}, "easeOutCubic"),
             (0.5 * L, {"neck": (40, 0, 0), "head": (15, 0, 0), "jaw": (10, 0, 0), "seg_1": (8, 0, 0)}, "easeInCubic"),
             (0.62 * L, {"jaw": (0, 0, 0)}, "easeOutQuad"),
             (L, {"neck": (0, 0, 0), "head": (0, 0, 0), "jaw": (0, 0, 0), "seg_1": (0, 0, 0)}, "easeInOutSine")])
    a.poses([(0, {"root": (0, 0, 0)}, None), (0.35 * L, {"root": (0, 0, 2)}, "easeOutCubic"),
             (0.5 * L, {"root": (0, 0, -8)}, "easeInCubic"), (L, {"root": (0, 0, 0)}, "easeInOutSine")], ch=POS)
    anims.append(a)
    L = 1.5
    a = Anim(m, "attack.cast", L, False)
    hold = {"neck": (-20, 0, 0), "head": (-10, 0, 0), "jaw": (55, 0, 0), "seg_1": (-6, 0, 0)}
    a.poses([(0, {}, None), (0.35, hold, "easeOutCubic"),
             (0.7, {**hold, "head": (-12, 0, 0)}, "easeInOutSine"), (1.1, hold, "easeInOutSine"),
             (1.3, {"neck": (15, 0, 0), "head": (6, 0, 0), "jaw": (45, 0, 0)}, "easeInCubic"),
             (L, {b: (0, 0, 0) for b in hold}, "easeInOutSine")])
    anims.append(a)
    a = Anim(m, "misc.die", L, "hold")
    a.poses([(0, {}, None),
             (0.3, {"neck": (-30, 0, 0), "head": (-20, 0, 15), "jaw": (50, 0, 0)}, "easeOutCubic"),
             (1.0, {"neck": (60, 0, 0), "head": (20, 0, 30), "jaw": (30, 0, 0)}, "easeInCubic"),
             (L, {"neck": (55, 0, 0), "head": (15, 0, 40)}, "easeOutBounce")])
    a.poses([(0, {b: (0, 0, 0) for b in segs}, None),
             (0.6, {b: (0, 18 * (1 if i % 2 else -1), 0) for i, b in enumerate(segs)}, "easeOutCubic"),
             (L, {b: (0, 6 * (1 if i % 2 else -1), 0) for i, b in enumerate(segs)}, "easeOutBounce")])
    a.poses([(0, {"root": (0, 0, 0)}, None), (L, {"root": (0, 0, 70)}, "easeInCubic")])
    anims.append(a)
    return anims


# ----------------------------------------------------------------------------- blob (Hooleer)
def blob_set(m):
    anims = []
    lobes = [b for b in m.order if b.startswith("lobe_")]
    a = Anim(m, "misc.idle", 4.0, True)

    def idle(t):
        d = {}
        L = 4.0
        add(d, "body", SCL, (1 + 0.02 * S(t, L), 1 - 0.025 * S(t, L), 1 + 0.02 * S(t, L)))
        add(d, "body_top", ROT, (1.5 * S(t, L, 0.2), 0, 1.5 * S(t, L, 0.45)))
        add(d, "eye", SCL, (1, 1 - 0.9 * max(0, S(t, L, 0.6)) ** 30, 1))
        add(d, "mask", ROT, (0, 3 * S(t, L * 2), 0))
        add(d, "jaw", ROT, (3 + 3 * S(t, L, 0.3), 0, 0))
        for i, b in enumerate(lobes):
            add(d, b, ROT, (3 * S(t, L, 0.13 * i), 0, 3 * S(t, L, 0.13 * i + 0.25)))
        secondary(m, t, d, L, 1.0)
        return d
    a.sample(idle, 24)
    anims.append(a)
    a = Anim(m, "move.walk", 2.4, True)

    def walk(t):
        d = {}
        L = 2.4
        add(d, "body", SCL, (1 + 0.05 * S(t, L / 2), 1 - 0.06 * S(t, L / 2), 1 + 0.05 * S(t, L / 2)))
        add(d, "body", ROT, (3 * S(t, L / 2, 0.25), 0, 3 * S(t, L)))
        add(d, "body_top", ROT, (-3 * S(t, L / 2, 0.15), 0, -3 * S(t, L, 0.1)))
        for i, b in enumerate(lobes):
            add(d, b, ROT, (6 * S(t, L / 2, 0.15 * i), 0, 5 * S(t, L, 0.15 * i)))
        add(d, "jaw", ROT, (4, 0, 0))
        secondary(m, t, d, L, 1.5, moving=True)
        return d
    a.sample(walk, 24)
    anims.append(a)
    L = 1.0
    a = Anim(m, "attack.strike", L, False)
    a.poses([(0, {}, None),
             (0.4, {"body": (-10, 0, 0), "body_top": (-12, 0, 0), "jaw": (30, 0, 0)}, "easeOutCubic"),
             (0.58, {"body": (14, 0, 0), "body_top": (16, 0, 0), "jaw": (5, 0, 0)}, "easeInCubic"),
             (0.75, {"body": (10, 0, 0)}, "easeOutQuad"),
             (L, {"body": (0, 0, 0), "body_top": (0, 0, 0), "jaw": (0, 0, 0)}, "easeInOutSine")])
    a.poses([(0, {"body": (1, 1, 1)}, None), (0.4, {"body": (1.06, 0.92, 1.06)}, "easeOutCubic"),
             (0.58, {"body": (0.96, 1.06, 0.96)}, "easeInCubic"), (L, {"body": (1, 1, 1)}, "easeInOutSine")], ch=SCL)
    anims.append(a)
    L = 1.5
    a = Anim(m, "attack.cast", L, False)       # breath: inhale (swell) then exhale with the jaw wide
    a.poses([(0, {}, None), (0.5, {"body_top": (-10, 0, 0), "jaw": (15, 0, 0), "mask": (-8, 0, 0)}, "easeOutCubic"),
             (0.8, {"body_top": (8, 0, 0), "jaw": (50, 0, 0), "mask": (6, 0, 0)}, "easeInCubic"),
             (1.2, {"body_top": (10, 0, 0), "jaw": (52, 0, 0), "mask": (6, 0, 0)}, "easeInOutSine"),
             (L, {"body_top": (0, 0, 0), "jaw": (0, 0, 0), "mask": (0, 0, 0)}, "easeInOutSine")])
    a.poses([(0, {"body": (1, 1, 1)}, None), (0.5, {"body": (1.08, 1.05, 1.08)}, "easeOutCubic"),
             (1.2, {"body": (0.97, 0.98, 0.97)}, "easeInOutSine"), (L, {"body": (1, 1, 1)}, "easeInOutSine")], ch=SCL)
    anims.append(a)
    a = Anim(m, "misc.die", L, "hold")
    a.poses([(0, {}, None), (0.4, {"body_top": (-10, 0, 0), "jaw": (45, 0, 0)}, "easeOutCubic"),
             (L, {"body_top": (25, 0, 0), "jaw": (30, 0, 0), "mask": (20, 0, 10)}, "easeInCubic")])
    a.poses([(0, {"body": (1, 1, 1)}, None), (0.4, {"body": (1.05, 1.05, 1.05)}, "easeOutCubic"),
             (L, {"body": (1.25, 0.45, 1.25)}, "easeOutBounce")], ch=SCL)
    a.poses([(0, {"eye": (1, 1, 1)}, None), (0.8, {"eye": (1, 1, 1)}, None), (L, {"eye": (1, 0.1, 1)}, "easeInQuad")], ch=SCL)
    anims.append(a)
    return anims


# ----------------------------------------------------------------------------- torso from the ground (Runuganga)
def ground_torso_set(m):
    anims = []
    a = Anim(m, "misc.idle", 4.0, True)

    def idle(t):
        d = {}
        L = 4.0
        add(d, "body", ROT, (2 * S(t, L), 3 * S(t, L * 2, 0.2), 1.5 * S(t, L, 0.25)))
        add(d, "body", POS, (0, 0.6 * S(t, L, 0.1), 0))
        add(d, "head", ROT, (-1.5 * S(t, L, 0.1), -3 * S(t, L * 2, 0.25), 0))
        add(d, "arm_left", ROT, (3 * S(t, L, 0.2), 0, -6 - 3 * S(t, L, 0.1)))
        add(d, "arm_right", ROT, (-3 * S(t, L, 0.2), 0, 6 + 3 * S(t, L, 0.1)))
        add(d, "arm_left_lower", ROT, (-15 - 4 * S(t, L, 0.3), 0, 0))
        add(d, "arm_right_lower", ROT, (-15 - 4 * S(t, L, 0.35), 0, 0))
        add(d, "base", SCL, (1 + 0.01 * S(t, L), 1, 1 + 0.01 * S(t, L)))
        secondary(m, t, d, L, 1.0)
        return d
    a.sample(idle, 16)
    anims.append(a)
    a = Anim(m, "move.walk", 2.0, True)      # drags itself with the arms; the sand mound rolls

    def walk(t):
        d = {}
        L = 2.0
        s = S(t, L)
        add(d, "arm_left", ROT, (-50 + 45 * s, 0, -10))
        add(d, "arm_right", ROT, (-50 - 45 * s, 0, 10))
        add(d, "arm_left_lower", ROT, (-20 - 15 * max(0, -s), 0, 0))
        add(d, "arm_right_lower", ROT, (-20 - 15 * max(0, s), 0, 0))
        add(d, "body", ROT, (10 + 3 * S(t, L / 2), 8 * s, 4 * S(t, L, 0.25)))
        add(d, "body", POS, (0, 1.0 * S(t, L / 2), 0))
        add(d, "head", ROT, (-8, -5 * s, 0))
        add(d, "base", ROT, (0, 2 * s, 0))
        secondary(m, t, d, L, 1.4, moving=True)
        return d
    a.sample(walk, 16)
    anims.append(a)
    m.params.setdefault("strike", "double")
    m.params.setdefault("heavy", 1.4)
    anims.append(biped_strike(m))
    m.params.setdefault("cast", "mouth")
    anims.append(biped_cast(m))
    L = 1.6
    a = Anim(m, "misc.die", L, "hold")      # crumbles back into the sand
    a.poses([(0, {}, None),
             (0.4, {"body": (-15, 0, 0), "head": (-25, 0, 0), "jaw": (35, 0, 0), "arm_left": (-150, 0, -20),
                    "arm_right": (-150, 0, 20)}, "easeOutCubic"),
             (1.2, {"body": (35, 0, 8), "head": (20, 0, 0), "arm_left": (-60, 0, -40), "arm_right": (-60, 0, 40)},
              "easeInCubic"),
             (L, {"body": (40, 0, 10), "head": (25, 0, 10)}, "easeOutBounce")])
    a.poses([(0, {"body": (0, 0, 0)}, None), (0.4, {"body": (0, 3, 0)}, "easeOutCubic"),
             (L, {"body": (0, -m.params.get("sink", 40), 0)}, "easeInCubic")], ch=POS)
    a.poses([(0, {"base": (1, 1, 1)}, None), (L, {"base": (1.15, 0.6, 1.15)}, "easeInQuad")], ch=SCL)
    anims.append(a)
    return anims


# ----------------------------------------------------------------------------- the Plus soul
def plus_set(m):
    m.params.setdefault("stride", 22)
    m.params.setdefault("arm_swing", 14)
    full = biped_set(m)
    return [a for a in full if a.name in ("misc.idle", "move.walk")]


RIG_SETS = {
    "biped": biped_set,
    "giant": biped_set,
    "winged": biped_set,
    "naga": biped_set,
    "quadruped": quad_set,
    "hexapod": quad_set,
    "serpent": serpent_set,
    "blob": blob_set,
    "ground_torso": ground_torso_set,
    "plus": plus_set,
}
