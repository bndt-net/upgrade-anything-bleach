"""Attack animations of the 20 Hollows (Design/MobAttacks.md sections 1, 3 and the Vasto Lorde table of 4).

One builder per mob makes `attack.strike`, `attack.special`, `attack.cast` (mobs with a ranged shot or Cero) and,
for the Vasto Lordes, `attack.special2`. The builders only name bones, so the same code serves:
  * generate.py, which calls apply(model, anims) on the in-memory model of a generated mob, and
  * anim_patch.py, which reads the .geo.json on disk (hand-made models included) and replaces only these
    animations in the .animation.json, leaving every other animation untouched.

Timing is a contract with the server code (MobAttacks.md section 1):
  quick   : hit pose at 0.4 s, 0.8 s long          heavy  : hit at 0.8 s, 1.4 s long
  channel : hit at 1.2 s, 2.0 s long (the charge pose is held up to the hit, then the release kick)
  motion  : the travelling pose is reached by 0.25 s and held to 1.0 s; the clip holds its last frame.
Every clip: anticipation, a fast strike into the hit time ("in" easing), follow-through, settle.

Sign conventions (file space, degrees; see geo.py):
  rx < 0 swings a hanging limb forward/up (-90 = straight forward, -170 = overhead); rx > 0 leans a torso or head
  forward, opens a jaw, bends a knee back, swings a hind leg back.
  ry > 0 turns toward the mob's right (-X).   rz < 0 raises the LEFT (+X) arm/wing out; rz > 0 the RIGHT one.
  position in model pixels, -z forward, +y up.
"""
import math

from anims import ROT, POS, SCL
from anims2 import track, put, clip, follow

ROSTER = [
    "fishbone_d", "hexapodus", "acidwire", "shrieker", "grand_fisher",
    "gillian", "forest_gillian", "evolving_gillian", "hooleer", "runuganga",
    "adjuchas_grimmjow", "adjuchas_shawlong", "adjuchas_yylfordt", "adjuchas_apacci", "adjuchas_sung_sun",
    "vasto_harribel", "vasto_baraggan", "vasto_ulquiorra", "vasto_white", "vasto_horned",
]
ATTACK_NAMES = ("attack.strike", "attack.cast", "attack.special", "attack.special2")

# class -> (hit time, length). A motion clip has no single hit; the sheet shows it mid-hold.
# Sung-Sun's Constrict holds past the Channel clip: coil held to 3.2 s, relaxed by 3.5 s; squeeze beats centred on the
# server's crushes (1.65, 2.15, 2.65, 3.15 s).
CONSTRICT_HOLD_END, CONSTRICT_CLIP = 3.2, 3.5
CONSTRICT_CRUSH_BEATS = (1.58, 2.08, 2.58, 3.08)
TIMES = {"quick": (0.4, 0.8), "heavy": (0.8, 1.4), "channel": (1.2, 2.0), "motion": (0.6, 1.0)}
MOTION_REACH = 0.25

HITS = {}        # mid -> {anim name: (class, time shown on the pose sheet)}
TITLES = {}      # mid -> {anim name: attack name from MobAttacks.md}
BUILDERS = {}    # mid -> fn(rig) -> [anims.Anim]
WARNINGS = []

Z = (0, 0, 0)
ONE = (1, 1, 1)


def attacks(mid):
    def deco(fn):
        BUILDERS[mid] = fn
        return fn
    return deco


# ----------------------------------------------------------------------------- clip builder
class Maker:
    """Collects the attack clips of one mob. keys: {"bone": [...], "bone@p": [...], "bone@s": [...]} where each list
    holds (t, vec) or (t, vec, ease); the ease belongs to the span ending at that key. A key at t=0 (rest) is added
    when missing; non-motion clips also get a rest key at the end (eased "io") unless the list already ends there."""

    def __init__(self, rig, mid):
        self.rig, self.mid, self.out = rig, mid, []
        HITS.setdefault(mid, {})
        TITLES.setdefault(mid, {})

    def __call__(self, name, cls, title, keys, fx=None, drag=(), shot=False, length=None):
        """shot=True (a Cero or other shot): the keys are written with the release peaking at 1.2 s; they are moved
        so the aimed charge pose holds right up to the hit at 1.2 s (when the shot leaves) and the kick peaks at
        1.3 s. length: a longer clip than the class gives (a move whose hold outlasts it, e.g. Sung-Sun's coil)."""
        hit, L = TIMES[cls]
        if length is not None:
            L = max(L, length)
        tracks = {}
        if shot:
            remap = {1.02: 1.2, 1.05: 1.2, 1.2: 1.3, 1.4: 1.5, 1.45: 1.55, 1.5: 1.6, 1.55: 1.65}
            keys = {k: [(remap.get(round(f[0], 2), f[0]),) + tuple(f[1:]) for f in kl] for k, kl in keys.items()}
        for k, kl in keys.items():
            bone, _, c = k.partition("@")
            ch = {"": ROT, "p": POS, "s": SCL}[c]
            rest = ONE if ch == SCL else Z
            if not self.rig.has(bone):
                WARNINGS.append("%s %s: no bone %s" % (self.mid, name, bone))
                continue
            kl = [tuple(x) for x in kl]
            if kl[0][0] > 0:
                kl.insert(0, (0.0, rest))
            if cls != "motion" and kl[-1][0] < L - 1e-6:
                kl.append((L, rest, "io"))
            tracks[(bone, ch)] = track(kl, default="io")
        drags = []
        for bones, src, gain, lag in drag:
            bones = [b for b in bones if self.rig.has(b)]
            if bones and (src, ROT) in tracks:
                drags.append((bones, tracks[(src, ROT)], gain, lag))

        def fn(t):
            d = {}
            for (b, ch), tr in tracks.items():
                v = tr(t)
                if ch == SCL:
                    put(d, b, scl=v)
                elif ch == POS:
                    put(d, b, pos=v)
                else:
                    put(d, b, rot=v)
            for bones, tr, gain, lag in drags:
                follow(d, bones, lambda tt, tr=tr: tuple(-x for x in tr(tt)), t, lag=lag, gain=gain, grow=0.15, t0=0)
            if fx:
                fx(d, t)
            return d
        a = clip(self.rig, name, L, "hold" if cls == "motion" else False, fn)
        self.out.append(a)
        HITS[self.mid][name] = (cls, hit)
        TITLES[self.mid][name] = title
        return a


def chain(rig, prefix):
    out, i = [], 1
    while rig.has("%s_%d" % (prefix, i)):
        out.append("%s_%d" % (prefix, i))
        i += 1
    return out


def mirror(v):
    """The left-side twin of a right-side rotation (ry and rz flip)."""
    return (v[0], -v[1], -v[2])


def both(keys, base, frames):
    """frames for the RIGHT bone `<base>_right...`; adds the mirrored left one."""
    keys[base % "right"] = frames
    keys[base % "left"] = [(f[0], mirror(f[1])) + tuple(f[2:]) for f in frames]


def tremble(amp, t0, t1, freq=22.0):
    """A small shake between t0 and t1 (the held charge of a Cero)."""
    def f(t):
        if t0 < t < t1:
            k = min(1.0, (t - t0) / 0.15) * min(1.0, (t1 - t) / 0.1)
            return amp * k * math.sin(t * freq)
        return 0.0
    return f


# ============================================================================= regular hostile mobs
@attacks("fishbone_d")
def _fishbone_d(r):
    A = Maker(r, "fishbone_d")
    # strike: right-arm haymaker claw raked across the body
    A("attack.strike", "quick", "Claw Swipe", {
        "arm_right": [(0.22, (-70, 0, 75), "out"), (0.4, (-80, 0, -30), "in"), (0.52, (-60, 0, -40), "out")],
        "arm_right_lower": [(0.22, (-35, 0, 0), "out"), (0.4, (-5, 0, 0), "in")],
        "arm_left": [(0.22, (20, 0, -15), "out"), (0.4, (-15, 0, -5), "in")],
        "body": [(0.22, (-6, 28, 0), "out"), (0.4, (14, -30, 0), "in"), (0.55, (12, -24, 0))],
        "head": [(0.22, (-8, -12, 0), "out"), (0.4, (8, 14, 0), "in")],
        "jaw": [(0.22, (25, 0, 0), "out"), (0.45, (32, 0, 0))],
        "leg_left": [(0.4, (-14, 0, 0), "in")],
        "leg_right": [(0.4, (10, 0, 0), "in")],
    })
    # special: Skull Cleaver - rears up, both long arms overhead, slams them into the ground ahead
    A("attack.special", "heavy", "Skull Cleaver", {
        "root@p": [(0.6, (0, 3, 2), "out"), (0.8, (0, -2.5, -4), "in"), (0.98, (0, -2.5, -4))],
        "body": [(0.6, (-32, 0, 0), "out"), (0.8, (26, 0, 0), "in"), (0.98, (24, 0, 0))],
        "arm_right": [(0.6, (-178, 0, -12), "out"), (0.8, (-48, 0, 6), "in"), (0.98, (-44, 0, 6))],
        "arm_left": [(0.6, (-178, 0, 12), "out"), (0.8, (-48, 0, -6), "in"), (0.98, (-44, 0, -6))],
        "arm_right_lower": [(0.6, (-35, 0, 0), "out"), (0.8, (0, 0, 0), "in")],
        "arm_left_lower": [(0.6, (-35, 0, 0), "out"), (0.8, (0, 0, 0), "in")],
        "head": [(0.6, (-28, 0, 0), "out"), (0.8, (-6, 0, 0), "in"), (0.98, (-8, 0, 0))],
        "jaw": [(0.6, (40, 0, 0), "out"), (0.8, (12, 0, 0), "in"), (0.98, (25, 0, 0))],
        "leg_left": [(0.6, (12, 0, 0)), (0.8, (-32, 0, 0), "in"), (0.98, (-30, 0, 0))],
        "leg_right": [(0.6, (12, 0, 0)), (0.8, (-32, 0, 0), "in"), (0.98, (-30, 0, 0))],
        "leg_left_lower": [(0.8, (38, 0, 0), "in"), (0.98, (36, 0, 0))],
        "leg_right_lower": [(0.8, (38, 0, 0), "in"), (0.98, (36, 0, 0))],
    })
    return A.out


def _hex_leg(keys, side, i, frames):
    """Hexapodus leg: frames of (t, lift, swing[, ease]); lift > 0 raises the leg, swing > 0 moves it forward."""
    sg = 1 if side == "left" else -1
    keys["leg_%s_%d" % (side, i)] = [(f[0], (0, f[2] * sg, -sg * f[1])) + tuple(f[3:]) for f in frames]
    keys["leg_%s_%d_lower" % (side, i)] = [(f[0], (0, 0, sg * f[1] * 0.5)) + tuple(f[3:]) for f in frames]


@attacks("hexapodus")
def _hexapodus(r):
    A = Maker(r, "hexapodus")
    # strike: the front pair rears and stabs down together, the jaw snaps shut on the hit
    k = {
        "body": [(0.22, (-20, 0, 0), "out"), (0.4, (10, 0, 0), "in"), (0.52, (8, 0, 0))],
        "abdomen": [(0.22, (12, 0, 0), "out"), (0.4, (-6, 0, 0), "in")],
        "jaw": [(0.22, (42, 0, 0), "out"), (0.4, (0, 0, 0), "in"), (0.5, (8, 0, 0))],
        "root@p": [(0.22, (0, 0.5, 1), "out"), (0.4, (0, 0, -2.5), "in"), (0.52, (0, 0, -2))],
    }
    for side in ("left", "right"):
        _hex_leg(k, side, 1, [(0.22, 48, 28, "out"), (0.4, -14, 18, "in"), (0.52, -12, 16)])
        _hex_leg(k, side, 3, [(0.22, -8, 0, "out"), (0.4, 10, -8, "in")])
    A("attack.strike", "quick", "Fang Stab", k)
    # special: Skitter Leap - legs coil under the dropped body, then the high arc: body nose-up, every leg
    # thrown wide and raised so the six points come down together on landing
    k = {
        "root@p": [(0.12, (0, -3, 1), "out"), (0.25, (0, 5, -2), "out"), (1.0, (0, 5, -2))],
        "body": [(0.12, (8, 0, 0), "out"), (0.25, (-22, 0, 0), "out"), (0.7, (-18, 0, 0)), (1.0, (-10, 0, 0))],
        "abdomen": [(0.12, (-10, 0, 0)), (0.25, (18, 0, 0)), (1.0, (14, 0, 0))],
        "head": [(0.12, (10, 0, 0)), (0.25, (-12, 0, 0)), (1.0, (-6, 0, 0))],
        "jaw": [(0.12, (5, 0, 0)), (0.25, (45, 0, 0)), (1.0, (40, 0, 0))],
    }
    for side in ("left", "right"):
        _hex_leg(k, side, 1, [(0.12, 30, -10, "out"), (0.25, 55, 42, "out"), (1.0, 50, 38)])
        _hex_leg(k, side, 2, [(0.12, 30, 0, "out"), (0.25, 42, 8, "out"), (1.0, 40, 8)])
        _hex_leg(k, side, 3, [(0.12, 30, 10, "out"), (0.25, 30, -30, "out"), (1.0, 34, -26)])
    A("attack.special", "motion", "Skitter Leap", k)
    return A.out


@attacks("acidwire")
def _acidwire(r):
    A = Maker(r, "acidwire")
    tail = chain(r, "tail")
    # strike: both clawed arms raised and raked down crossing in front of the chest
    A("attack.strike", "quick", "Twin Rake", {
        "body": [(0.22, (-8, 0, 0), "out"), (0.4, (12, 0, 0), "in"), (0.52, (10, 0, 0))],
        "arm_right": [(0.22, (-150, 0, 25), "out"), (0.4, (-35, 0, -25), "in"), (0.52, (-25, 0, -28))],
        "arm_left": [(0.22, (-150, 0, -25), "out"), (0.4, (-35, 0, 25), "in"), (0.52, (-25, 0, 28))],
        "arm_right_lower": [(0.22, (-40, 0, 0), "out"), (0.4, (-10, 0, 0), "in")],
        "arm_left_lower": [(0.22, (-40, 0, 0), "out"), (0.4, (-10, 0, 0), "in")],
        "head": [(0.22, (-12, 0, 0), "out"), (0.4, (14, 0, 0), "in")],
        "jaw": [(0.22, (30, 0, 0), "out"), (0.4, (10, 0, 0), "in")],
    }, drag=[(tail, "body", 0.25, 0.05)])
    # special: Acid Spray - the whole neck rears far back, then whips up and over: the glob leaves in a high arc
    A("attack.special", "quick", "Acid Spray", {
        "body": [(0.22, (-18, 0, 0), "out"), (0.4, (8, 0, 0), "in"), (0.55, (10, 0, 0))],
        "head": [(0.22, (-48, 0, 0), "out"), (0.4, (-14, 0, 0), "in"), (0.55, (6, 0, 0))],
        "head@p": [(0.22, (0, 0.5, 2), "out"), (0.4, (0, 1.5, -2), "in")],
        "jaw": [(0.22, (18, 0, 0), "out"), (0.4, (60, 0, 0), "in"), (0.55, (50, 0, 0))],
        "arm_right": [(0.22, (-40, 0, 20), "out"), (0.4, (35, 0, 40), "in")],
        "arm_left": [(0.22, (-40, 0, -20), "out"), (0.4, (35, 0, -40), "in")],
        "arm_right_lower": [(0.22, (-50, 0, 0)), (0.4, (-20, 0, 0), "in")],
        "arm_left_lower": [(0.22, (-50, 0, 0)), (0.4, (-20, 0, 0), "in")],
    }, drag=[(tail, "body", 0.4, 0.05)])
    # cast: Acid Spit - drops into a low hunch, head thrust forward level, the jaw gapes and the throat works;
    # the spit leaves with a forward jerk of the head
    sh = tremble(4, 0.45, 1.2, 30)
    A("attack.cast", "channel", "Acid Spit", {
        "body": [(0.45, (22, 0, 0), "out"), (1.05, (24, 0, 0)), (1.2, (12, 0, 0), "in"), (1.4, (16, 0, 0))],
        "head": [(0.45, (-6, 0, 0), "out"), (1.05, (-8, 0, 0)), (1.2, (8, 0, 0), "in"), (1.4, (2, 0, 0))],
        "head@p": [(0.45, (0, 0, -1), "out"), (1.05, (0, 0, 0)), (1.2, (0, 0, -3), "in"), (1.4, (0, 0, -2))],
        "jaw": [(0.45, (28, 0, 0), "out"), (1.05, (32, 0, 0)), (1.2, (52, 0, 0), "in"), (1.45, (40, 0, 0))],
        "arm_right": [(0.45, (30, 0, 20)), (1.2, (40, 0, 26))],
        "arm_left": [(0.45, (30, 0, -20)), (1.2, (40, 0, -26))],
        "arm_right_lower": [(0.45, (-60, 0, 0)), (1.2, (-60, 0, 0))],
        "arm_left_lower": [(0.45, (-60, 0, 0)), (1.2, (-60, 0, 0))],
    }, fx=lambda d, t: put(d, "jaw", rot=(sh(t), 0, 0)), drag=[(tail, "body", 0.3, 0.06)], shot=True)
    return A.out


@attacks("shrieker")
def _shrieker(r):
    A = Maker(r, "shrieker")
    # strike: leans back on beating wings and rakes both taloned feet forward
    A("attack.strike", "quick", "Talon Rake", {
        "body": [(0.22, (-28, 0, 0), "out"), (0.4, (-10, 0, 0), "in")],
        "leg_right": [(0.22, (-80, 0, 0), "out"), (0.4, (-25, 0, 0), "in")],
        "leg_left": [(0.22, (-80, 0, 0), "out"), (0.4, (-25, 0, 0), "in")],
        "leg_right_lower": [(0.22, (-20, 0, 0)), (0.4, (30, 0, 0), "in")],
        "leg_left_lower": [(0.22, (-20, 0, 0)), (0.4, (30, 0, 0), "in")],
        "wing_right": [(0.22, (0, 0, 55), "out"), (0.4, (0, 0, -25), "in")],
        "wing_left": [(0.22, (0, 0, -55), "out"), (0.4, (0, 0, 25), "in")],
        "wing_right_outer": [(0.22, (0, 0, 20)), (0.4, (0, 0, -25), "in")],
        "wing_left_outer": [(0.22, (0, 0, -20)), (0.4, (0, 0, 25), "in")],
        "head": [(0.22, (-10, 0, 0)), (0.4, (12, 0, 0), "in")],
        "jaw": [(0.4, (30, 0, 0), "in")],
    })
    # special: Detonating Screech - three nods lob three leeches off the head tuft, then the screech: body arched,
    # wings flung wide, head thrust forward with the jaw at full gape
    A("attack.special", "heavy", "Detonating Screech", {
        "body": [(0.15, (10, 0, 0)), (0.25, (-4, 0, 0)), (0.35, (10, 0, 0)), (0.45, (-4, 0, 0)), (0.6, (-22, 0, 0), "out"),
                 (0.8, (-18, 0, 0), "in"), (1.0, (-16, 0, 0))],
        "head": [(0.15, (25, -15, 0)), (0.25, (-15, -15, 0)), (0.35, (25, 15, 0)), (0.45, (-15, 15, 0)),
                 (0.6, (-30, 0, 0), "out"), (0.8, (22, 0, 0), "in"), (1.0, (20, 0, 0))],
        "tuft": [(0.15, (-40, 0, 0)), (0.25, (35, 0, 0)), (0.35, (-40, 0, 0)), (0.45, (35, 0, 0)), (0.6, (-20, 0, 0)),
                 (0.8, (-50, 0, 0), "in")],
        "jaw": [(0.6, (15, 0, 0)), (0.8, (65, 0, 0), "in"), (1.0, (60, 0, 0))],
        "wing_right": [(0.6, (20, 0, -20), "out"), (0.8, (-25, 30, 70), "in"), (1.0, (-25, 30, 68))],
        "wing_left": [(0.6, (20, 0, 20), "out"), (0.8, (-25, -30, -70), "in"), (1.0, (-25, -30, -68))],
        "wing_right_outer": [(0.6, (0, 0, -25)), (0.8, (0, 0, 30), "in")],
        "wing_left_outer": [(0.6, (0, 0, 25)), (0.8, (0, 0, -30), "in")],
        "leg_right": [(0.8, (25, 0, 10), "in")],
        "leg_left": [(0.8, (25, 0, -10), "in")],
    })
    # cast: Leech Lob - bows low with the tuft swung forward, quivers, then a sharp upward flick of the head
    sh = tremble(5, 0.45, 1.2, 26)
    A("attack.cast", "channel", "Leech Lob", {
        "body": [(0.45, (26, 0, 0), "out"), (1.05, (28, 0, 0)), (1.2, (-12, 0, 0), "in"), (1.4, (-8, 0, 0))],
        "head": [(0.45, (32, 0, 0), "out"), (1.05, (34, 0, 0)), (1.2, (-30, 0, 0), "in"), (1.45, (-20, 0, 0))],
        "tuft": [(0.45, (55, 0, 0), "out"), (1.05, (60, 0, 0)), (1.2, (-45, 0, 0), "in"), (1.45, (-20, 0, 0))],
        "wing_right": [(0.45, (0, 0, 25)), (1.2, (0, 0, 45), "in")],
        "wing_left": [(0.45, (0, 0, -25)), (1.2, (0, 0, -45), "in")],
        "jaw": [(0.45, (12, 0, 0)), (1.2, (35, 0, 0), "in")],
    }, fx=lambda d, t: put(d, "tuft", rot=(0, 0, sh(t))), shot=True)
    return A.out


@attacks("grand_fisher")
def _grand_fisher(r):
    A = Maker(r, "grand_fisher")
    lure = chain(r, "lure")
    # strike: a lunging bite - arms thrown wide, the whole bulk pitched forward onto the gaping jaw
    A("attack.strike", "quick", "Lunging Bite", {
        "root@p": [(0.22, (0, 1, 2), "out"), (0.4, (0, -1, -5), "in"), (0.52, (0, -1, -4))],
        "body": [(0.22, (-12, 0, 0), "out"), (0.4, (22, 0, 0), "in"), (0.52, (20, 0, 0))],
        "head": [(0.22, (-22, 0, 0), "out"), (0.4, (14, 0, 0), "in")],
        "jaw": [(0.22, (48, 0, 0), "out"), (0.4, (4, 0, 0), "in"), (0.5, (10, 0, 0))],
        "arm_right": [(0.22, (-30, 0, 55), "out"), (0.4, (-75, 0, -12), "in")],
        "arm_left": [(0.22, (-30, 0, -55), "out"), (0.4, (-75, 0, 12), "in")],
        "arm_right_lower": [(0.22, (-20, 0, 0)), (0.4, (-40, 0, 0), "in")],
        "arm_left_lower": [(0.22, (-20, 0, 0)), (0.4, (-40, 0, 0), "in")],
    }, drag=[(lure, "body", 0.6, 0.05)])
    # special: Hair Lash - the four hair tendrils swing up over the back and lash forward over the head,
    # straight out at the target
    k = {
        "body": [(0.6, (-16, 0, 0), "out"), (0.8, (20, 0, 0), "in"), (1.0, (16, 0, 0))],
        "head": [(0.6, (-14, 0, 0), "out"), (0.8, (10, 0, 0), "in")],
        "jaw": [(0.6, (20, 0, 0)), (0.8, (40, 0, 0), "in"), (1.0, (30, 0, 0))],
        "arm_right": [(0.6, (-20, 0, 30), "out"), (0.8, (-50, 0, 10), "in")],
        "arm_left": [(0.6, (-20, 0, -30), "out"), (0.8, (-50, 0, -10), "in")],
    }
    spread = {"a": (0, 8), "b": (0, -8), "c": (12, 22), "d": (-12, -22)}
    for t_, (ry_, rz_) in spread.items():
        bones = chain(r, "tendril_" + t_)
        if not bones:
            continue
        # at rest a tendril leaves the crown backwards and curls down the back; turned ~170 degrees about X it
        # leaves the crown forwards over the head
        k[bones[0]] = [(0.6, (70, ry_ * 0.5, rz_), "out"), (0.8, (168, ry_, rz_ * 0.6), "in"), (1.0, (172, ry_, rz_ * 0.5)),
                       (1.4, (0, 0, 0), "io")]
        # the hair shoots out: the whole tendril grows as it lashes, and shrinks back as it drags the target in
        k[bones[0] + "@s"] = [(0.6, ONE), (0.8, (1.6, 1.6, 1.6), "in"), (1.0, (1.6, 1.6, 1.6)), (1.4, ONE, "io")]
        for b in bones[1:]:
            k[b] = [(0.6, (-15, 0, 0), "out"), (0.8, (26, 0, 0), "in"), (1.0, (22, 0, 0))]
    A("attack.special", "heavy", "Hair Lash", k, drag=[(lure, "head", 0.8, 0.05)])
    return A.out


# ----------------------------------------------------------------------------- the Menos
def _gillian_strike(A, side, title, wind, hit, body_turn):
    """One arm of a Gillian swung through: wind and hit are the RIGHT-arm rotations (mirrored for the left)."""
    arm, low = "arm_%s" % side, "arm_%s_lower" % side
    w, h = (wind, hit) if side == "right" else (mirror(wind), mirror(hit))
    bt = body_turn if side == "right" else -body_turn
    A("attack.strike", "quick", title, {
        arm: [(0.22, w, "out"), (0.4, h, "in"), (0.52, (h[0] + 8, h[1], h[2]))],
        low: [(0.22, (-40, 0, 0), "out"), (0.4, (-8, 0, 0), "in")],
        "body": [(0.22, (-4, bt, 0), "out"), (0.4, (7, -bt, 0), "in"), (0.55, (6, -bt * 0.8, 0))],
        "head": [(0.22, (-6, -bt * 0.5, 0)), (0.4, (6, bt * 0.6, 0), "in")],
        "jaw": [(0.4, (12, 0, 0), "in")],
    }, drag=[(["cloak_1", "cloak_2"], "body", 0.35, 0.1)])


def _gillian_cero(A, name, title, body, head, jaw, arm_r, low_r, recoil=-14):
    """A Menos Cero: the charge pose (body, head, jaw, right arm) is reached by 0.45 s and held to the shot at 1.2 s,
    then the head kicks back."""
    sh = tremble(1.5, 0.45, 1.2, 24)
    k = {
        "body": [(0.45, body, "out"), (1.05, body), (1.2, (body[0] - 6, body[1], body[2]), "in"),
                 (1.45, (body[0] - 3, body[1], body[2]))],
        "head": [(0.45, head, "out"), (1.05, head), (1.2, (head[0] + recoil, head[1], head[2]), "in"),
                 (1.45, (head[0] + recoil * 0.6, head[1], head[2]))],
        "jaw": [(0.45, jaw, "out"), (1.05, jaw), (1.2, (jaw[0] + 15, 0, 0), "in"), (1.5, jaw)],
    }
    both(k, "arm_%s", [(0.45, arm_r, "out"), (1.05, arm_r), (1.2, (arm_r[0] + 10, arm_r[1], arm_r[2] + 8), "in")])
    both(k, "arm_%s_lower", [(0.45, low_r, "out"), (1.2, low_r)])
    A(name, "channel", title, k, fx=lambda d, t: put(d, "head", rot=(0, 0, sh(t))),
      drag=[(["cloak_1", "cloak_2"], "body", 0.35, 0.12)], shot=True)


@attacks("gillian")
def _gillian(r):
    A = Maker(r, "gillian")
    # strike: the right arm raised high and swatted down across the front
    _gillian_strike(A, "right", "Arm Swat", (-150, 0, 30), (-45, 0, -22), 12)
    # special: the Cero itself - arms spread wide, head lifted, the mask gapes and the red Cero gathers
    _gillian_cero(A, "attack.special", "Cero", (-6, 0, 0), (-12, 0, 0), (48, 0, 0), (-40, 0, 55), (-25, 0, 0))
    # cast: the plain shot - arms low, leaning in, the long nose dipped toward the target
    _gillian_cero(A, "attack.cast", "Cero", (8, 0, 0), (12, 0, 0), (36, 0, 0), (10, 0, 8), (-10, 0, 0), recoil=-10)
    return A.out


@attacks("forest_gillian")
def _forest_gillian(r):
    A = Maker(r, "forest_gillian")
    # strike: a flat backhand with the left arm
    _gillian_strike(A, "left", "Backhand", (-80, 0, 70), (-88, 0, -18), 16)
    # special: Quake Stomp - one foot raised high under the cloak, driven down, the whole column dropping on it
    A("attack.special", "heavy", "Quake Stomp", {
        "root@p": [(0.6, (1, 6, 0), "out"), (0.8, (0, -3, 0), "in"), (0.95, (0, -2.5, 0))],
        "root": [(0.6, (-4, 0, -5), "out"), (0.8, (4, 0, 2), "in")],
        "leg_right": [(0.6, (-80, 0, 0), "out"), (0.8, (-4, 0, 0), "in")],
        "leg_right_lower": [(0.6, (75, 0, 0), "out"), (0.8, (0, 0, 0), "in")],
        "leg_left": [(0.6, (8, 0, 0)), (0.8, (-12, 0, 0), "in")],
        "leg_left_lower": [(0.8, (22, 0, 0), "in")],
        "body": [(0.6, (-10, 0, 0), "out"), (0.8, (12, 0, 0), "in"), (0.95, (10, 0, 0))],
        "head": [(0.6, (-18, 0, 0), "out"), (0.8, (18, 0, 0), "in")],
        "jaw": [(0.6, (25, 0, 0)), (0.8, (45, 0, 0), "in"), (1.0, (40, 0, 0))],
        "arm_right": [(0.6, (-30, 0, 45), "out"), (0.8, (10, 0, 15), "in")],
        "arm_left": [(0.6, (-30, 0, -45), "out"), (0.8, (10, 0, -15), "in")],
        "cloak_1": [(0.6, (-12, 0, 4), "out"), (0.8, (6, 0, 0), "in"), (1.0, (-4, 0, 0))],
        "cloak_2": [(0.6, (-14, 0, 0), "out"), (0.8, (10, 0, 0), "in"), (1.05, (-6, 0, 0))],
    })
    # cast: its Cero - both arms raised forward to frame the head, which drops low and forward
    _gillian_cero(A, "attack.cast", "Cero", (10, 0, 0), (24, 0, 0), (40, 0, 0), (-95, 0, -14), (-30, 0, 0), recoil=-12)
    return A.out


@attacks("evolving_gillian")
def _evolving_gillian(r):
    A = Maker(r, "evolving_gillian")
    # strike: both half-grown claws reach out wide and clap shut in front
    A("attack.strike", "quick", "Grasping Claws", {
        "arm_right": [(0.22, (-75, 0, 50), "out"), (0.4, (-88, 0, -14), "in"), (0.52, (-84, 0, -16))],
        "arm_left": [(0.22, (-75, 0, -50), "out"), (0.4, (-88, 0, 14), "in"), (0.52, (-84, 0, 16))],
        "arm_right_lower": [(0.22, (-10, 0, 0)), (0.4, (-30, 0, 0), "in")],
        "arm_left_lower": [(0.22, (-10, 0, 0)), (0.4, (-30, 0, 0), "in")],
        "body": [(0.22, (-6, 0, 0), "out"), (0.4, (10, 0, 0), "in")],
        "head": [(0.22, (-10, 0, 0)), (0.4, (10, 0, 0), "in")],
        "jaw": [(0.22, (30, 0, 0)), (0.4, (10, 0, 0), "in")],
    }, drag=[(["cloak_1", "cloak_2"], "body", 0.35, 0.1)])
    # special: Tongue Spear - the mask splits wide (head back, jaw dropped) and the tongue stabs straight out
    A("attack.special", "quick", "Tongue Spear", {
        "head": [(0.22, (-22, 0, 0), "out"), (0.4, (0, 0, 0), "in"), (0.55, (-2, 0, 0)), (0.68, (-8, 0, 0))],
        "jaw": [(0.22, (50, 0, 0), "out"), (0.4, (42, 0, 0), "in"), (0.55, (44, 0, 0)), (0.68, (30, 0, 0))],
        "tongue@s": [(0.22, (1.2, 1.2, 1.4), "out"), (0.4, (0.8, 0.8, 12), "in"), (0.52, (0.8, 0.8, 12)),
                     (0.66, (1, 1, 1), "in")],
        "tongue@p": [(0.22, (0, 1, 0), "out"), (0.4, (0, 2, -8), "in"), (0.52, (0, 2, -8)), (0.66, (0, 0, 0), "in")],
        "tongue": [(0.22, (-20, 0, 0)), (0.4, (-12, 0, 0), "in"), (0.52, (-12, 0, 0))],
        "body": [(0.22, (-6, 0, 0), "out"), (0.4, (6, 0, 0), "in")],
        "arm_right": [(0.22, (25, 0, 10)), (0.4, (35, 0, 18), "in")],
        "arm_left": [(0.22, (25, 0, -10)), (0.4, (35, 0, -18), "in")],
    }, drag=[(["cloak_1", "cloak_2"], "body", 0.35, 0.1)])
    # cast: its Cero - chest thrown open (arms swept back), head level, mask gaping
    _gillian_cero(A, "attack.cast", "Cero", (-10, 0, 0), (-4, 0, 0), (46, 0, 0), (35, 0, 30), (-10, 0, 0))
    return A.out


@attacks("hooleer")
def _hooleer(r):
    A = Maker(r, "hooleer")
    # strike: the right arm lifted and its hand slammed down flat
    A("attack.strike", "quick", "Hand Slam", {
        "arm_right_1": [(0.22, (-55, 0, 30), "out"), (0.4, (12, 0, -4), "in"), (0.52, (10, 0, -4))],
        "arm_right_2": [(0.22, (-35, 0, 0), "out"), (0.4, (5, 0, 0), "in")],
        "arm_right_3": [(0.22, (-20, 0, 0)), (0.4, (10, 0, 0), "in")],
        "hand_right": [(0.22, (-20, 0, 0)), (0.4, (25, 0, 0), "in")],
        "body": [(0.22, (-4, 8, 0), "out"), (0.4, (6, -6, 0), "in")],
        "lid_upper": [(0.22, (-12, 0, 0)), (0.4, (10, 0, 0), "in")],
        "jaw": [(0.4, (14, 0, 0), "in")],
    })
    # special: Abyssal Breath - the great eye narrows to a slit, the bulk swells with the in-breath, then leans
    # in and the jaw gapes to pour out the black fog
    A("attack.special", "channel", "Abyssal Breath", {
        "lid_upper": [(0.45, (42, 0, 0), "out"), (1.2, (48, 0, 0)), (1.6, (46, 0, 0))],
        "lid_lower": [(0.45, (-26, 0, 0), "out"), (1.2, (-30, 0, 0)), (1.6, (-28, 0, 0))],
        "eyeball": [(0.45, (6, 0, 0)), (1.2, (8, 0, 0))],
        "body": [(0.45, (-6, 0, 0), "out"), (1.02, (-8, 0, 0)), (1.2, (9, 0, 0), "in"), (1.6, (8, 0, 0))],
        "body@s": [(0.45, ONE), (1.02, (1.04, 1.04, 1.04)), (1.2, (0.98, 0.98, 1.0), "in"), (1.6, ONE)],
        "jaw": [(0.45, (12, 0, 0), "out"), (1.02, (16, 0, 0)), (1.2, (46, 0, 0), "in"), (1.6, (44, 0, 0))],
        "arm_right_1": [(0.45, (18, 0, -8)), (1.2, (24, 0, -12))],
        "arm_left_1": [(0.45, (18, 0, 8)), (1.2, (24, 0, 12))],
        "lobe_right": [(0.45, (0, 0, -6)), (1.02, (0, 0, -10)), (1.2, (0, 0, 6), "in")],
        "lobe_left": [(0.45, (0, 0, 6)), (1.02, (0, 0, 10)), (1.2, (0, 0, -6), "in")],
    })
    return A.out


@attacks("runuganga")
def _runuganga(r):
    A = Maker(r, "runuganga")
    # strike: the left arm swept across flat, a sand-laden backhand
    A("attack.strike", "quick", "Sand Swat", {
        "arm_left": [(0.22, (-40, 0, -45), "out"), (0.4, (-65, 0, 22), "in"), (0.52, (-60, 0, 26))],
        "arm_left_lower": [(0.22, (-25, 0, 0)), (0.4, (-5, 0, 0), "in")],
        "body": [(0.22, (-3, -14, 0), "out"), (0.4, (6, 14, 0), "in")],
        "head": [(0.22, (0, 8, 0)), (0.4, (6, -8, 0), "in")],
        "jaw": [(0.4, (16, 0, 0), "in")],
    })
    # special: Sand Grab - the right hand is raised, plunged down into the sand ahead (the sand hand rises under
    # the target), the fingers clench on the hit and the arm hauls back
    k = {
        "arm_right": [(0.6, (-95, 0, 12), "out"), (0.8, (-30, 0, 4), "in"), (0.95, (-28, 0, 4)), (1.15, (-5, 0, 10))],
        "arm_right_lower": [(0.6, (-40, 0, 0), "out"), (0.8, (-15, 0, 0), "in"), (1.15, (-45, 0, 0))],
        "hand_right": [(0.6, (-25, 0, 0)), (0.8, (20, 0, 0), "in")],
        "thumb_right": [(0.6, (0, 25, 0)), (0.8, (0, -35, 0), "in"), (1.15, (0, -35, 0))],
        "body": [(0.6, (-6, 10, 0), "out"), (0.8, (16, -10, 0), "in"), (0.95, (14, -8, 0)), (1.15, (2, -4, 0))],
        "head": [(0.6, (-10, 0, 0)), (0.8, (12, -6, 0), "in")],
        "jaw": [(0.6, (30, 0, 0)), (0.8, (10, 0, 0), "in")],
        "arm_left": [(0.6, (10, 0, -10)), (0.8, (-10, 0, -15), "in")],
    }
    for i in range(1, 5):
        k["finger_right_%d" % i] = [(0.6, (-30, 0, 0), "out"), (0.8, (85, 0, 0), "in"), (1.15, (85, 0, 0))]
    A("attack.special", "heavy", "Sand Grab", k)
    return A.out


# ----------------------------------------------------------------------------- the Adjuchas
@attacks("adjuchas_grimmjow")
def _adjuchas_grimmjow(r):
    A = Maker(r, "adjuchas_grimmjow")
    tail = chain(r, "tail")
    # strike: rears a little and swipes the right forepaw across, claws out
    A("attack.strike", "quick", "Paw Swipe", {
        "body": [(0.22, (-14, 0, 4), "out"), (0.4, (6, 0, -2), "in")],
        "root@p": [(0.22, (0, 1, 0)), (0.4, (0, 0, -2), "in")],
        "leg_front_right": [(0.22, (-105, 0, 25), "out"), (0.4, (-30, 0, -25), "in"), (0.52, (-20, 0, -22))],
        "leg_front_right_lower": [(0.22, (60, 0, 0), "out"), (0.4, (0, 0, 0), "in")],
        "leg_front_left": [(0.22, (12, 0, 0)), (0.4, (-10, 0, 0), "in")],
        "leg_back_left": [(0.22, (14, 0, 0)), (0.4, (0, 0, 0), "in")],
        "leg_back_right": [(0.22, (14, 0, 0)), (0.4, (0, 0, 0), "in")],
        "head": [(0.22, (-6, 12, 0)), (0.4, (6, -14, 0), "in")],
        "jaw": [(0.22, (30, 0, 0)), (0.4, (18, 0, 0))],
        "ear_left": [(0.22, (35, 0, 0))],
        "ear_right": [(0.22, (35, 0, 0))],
    }, drag=[(tail, "body", 0.6, 0.04)])
    # special: Panther Pounce - crouch, then the flat spring: forelegs reaching, hind legs thrown back, body long and
    # low, tail streaming; three fast bites while the spring carries it on
    def bites(d, t):
        for t0 in (0.5, 0.67, 0.84):
            if t0 <= t <= t0 + 0.16:
                k = math.sin(math.pi * (t - t0) / 0.16)
                put(d, "jaw", rot=(-38 * k, 0, 0))
                put(d, "head", rot=(16 * k, 0, 0))
    A("attack.special", "motion", "Panther Pounce", {
        "root@p": [(0.12, (0, -3, 2), "out"), (0.25, (0, 1.5, -2), "out"), (1.0, (0, 1.5, -2))],
        "body": [(0.12, (8, 0, 0), "out"), (0.25, (-4, 0, 0), "out"), (1.0, (-2, 0, 0))],
        "neck": [(0.12, (10, 0, 0)), (0.25, (-6, 0, 0)), (1.0, (-6, 0, 0))],
        "head": [(0.12, (8, 0, 0)), (0.25, (6, 0, 0)), (1.0, (6, 0, 0))],
        "jaw": [(0.12, (10, 0, 0)), (0.25, (42, 0, 0)), (1.0, (42, 0, 0))],
        "ear_left": [(0.12, (40, 0, 0)), (1.0, (45, 0, 0))],
        "ear_right": [(0.12, (40, 0, 0)), (1.0, (45, 0, 0))],
        "leg_front_left": [(0.12, (30, 0, 0), "out"), (0.25, (-85, 0, 0), "out"), (1.0, (-80, 0, 0))],
        "leg_front_right": [(0.12, (30, 0, 0), "out"), (0.25, (-85, 0, 0), "out"), (1.0, (-80, 0, 0))],
        "leg_front_left_lower": [(0.12, (-50, 0, 0)), (0.25, (-10, 0, 0)), (1.0, (-15, 0, 0))],
        "leg_front_right_lower": [(0.12, (-50, 0, 0)), (0.25, (-10, 0, 0)), (1.0, (-15, 0, 0))],
        "leg_back_left": [(0.12, (-35, 0, 0), "out"), (0.25, (75, 0, 0), "out"), (1.0, (70, 0, 0))],
        "leg_back_right": [(0.12, (-35, 0, 0), "out"), (0.25, (75, 0, 0), "out"), (1.0, (70, 0, 0))],
        "leg_back_left_lower": [(0.12, (50, 0, 0)), (0.25, (5, 0, 0)), (1.0, (5, 0, 0))],
        "leg_back_right_lower": [(0.12, (50, 0, 0)), (0.25, (5, 0, 0)), (1.0, (5, 0, 0))],
        "tail_1": [(0.12, (-20, 0, 0)), (0.25, (12, 0, 0)), (1.0, (10, 0, 0))],
    }, fx=bites)
    return A.out


@attacks("adjuchas_shawlong")
def _adjuchas_shawlong(r):
    A = Maker(r, "adjuchas_shawlong")
    # strike: a straight jab with the left claw, the long fingers driven like a spear
    A("attack.strike", "quick", "Claw Jab", {
        "arm_left": [(0.22, (20, 0, -12), "out"), (0.4, (-92, 0, 4), "in"), (0.52, (-88, 0, 4))],
        "arm_left_lower": [(0.22, (-95, 0, 0), "out"), (0.4, (-2, 0, 0), "in")],
        "body": [(0.22, (-4, -20, 0), "out"), (0.4, (10, 18, 0), "in")],
        "head": [(0.22, (0, 10, 0)), (0.4, (6, -12, 0), "in")],
        "arm_right": [(0.22, (-20, 0, 10)), (0.4, (25, 0, 8), "in")],
        "leg_left": [(0.4, (-25, 0, 0), "in")],
        "leg_left_lower": [(0.4, (20, 0, 0), "in")],
        "leg_right": [(0.4, (12, 0, 0), "in")],
    })
    # special: Reaching Rake - the long right claw arm held out flat and swept through 120 degrees at full reach
    A("attack.special", "heavy", "Reaching Rake", {
        "arm_right": [(0.6, (-90, 70, 0), "out"), (0.8, (-90, -45, 0), "in"), (0.95, (-88, -60, 0))],
        "arm_right_lower": [(0.6, (-10, 0, 0)), (0.8, (0, 0, 0), "in")],
        "body": [(0.6, (4, 35, 0), "out"), (0.8, (12, -28, 0), "in"), (0.95, (12, -34, 0))],
        "head": [(0.6, (0, -25, 0)), (0.8, (4, 18, 0), "in")],
        "jaw": [(0.6, (20, 0, 0)), (0.8, (30, 0, 0))],
        "arm_left": [(0.6, (-30, 0, -40), "out"), (0.8, (20, 0, -20), "in")],
        "root@p": [(0.6, (0, -1.5, 0)), (0.8, (0, -2, -1), "in")],
        "leg_right": [(0.6, (-20, 0, 0)), (0.8, (10, 0, 0), "in")],
        "leg_left": [(0.6, (10, 0, 0)), (0.8, (-28, 0, 0), "in")],
        "leg_left_lower": [(0.8, (25, 0, 0), "in")],
    })
    return A.out


@attacks("adjuchas_yylfordt")
def _adjuchas_yylfordt(r):
    A = Maker(r, "adjuchas_yylfordt")
    tail = chain(r, "tail")
    # strike: the head dropped, then hooked up and to the side on the horns
    A("attack.strike", "quick", "Horn Hook", {
        "neck": [(0.22, (22, 0, 0), "out"), (0.4, (-20, -14, 0), "in")],
        "head": [(0.22, (28, 0, 0), "out"), (0.4, (-22, -18, 16), "in"), (0.52, (-18, -16, 14))],
        "body": [(0.22, (6, 0, 0)), (0.4, (-6, -6, 0), "in")],
        "leg_front_left": [(0.22, (-10, 0, 0)), (0.4, (-20, 0, 0), "in")],
        "leg_front_right": [(0.22, (-10, 0, 0)), (0.4, (8, 0, 0), "in")],
        "jaw": [(0.4, (15, 0, 0), "in")],
    }, drag=[(tail, "body", 0.6, 0.05)])
    # special: Bull Charge - one forehoof paws the ground, the head goes down with the horns levelled, then the
    # gallop: the run holds while the body carries it through
    def gallop(d, t):
        if t > 0.25:
            s = math.sin(2 * math.pi * (t - 0.25) / 0.375)
            for b, sg in (("leg_front_left", 1), ("leg_front_right", -1), ("leg_back_left", -1), ("leg_back_right", 1)):
                put(d, b, rot=(14 * s * sg, 0, 0))
            put(d, "root", pos=(0, 0.6 * abs(s), 0))
    A("attack.special", "motion", "Bull Charge", {
        "leg_front_right": [(0.05, (-45, 0, 0), "out"), (0.12, (20, 0, 0), "in"), (0.25, (-40, 0, 0)), (1.0, (-40, 0, 0))],
        "leg_front_right_lower": [(0.05, (40, 0, 0)), (0.12, (0, 0, 0)), (0.25, (20, 0, 0)), (1.0, (20, 0, 0))],
        "leg_front_left": [(0.12, (5, 0, 0)), (0.25, (-35, 0, 0)), (1.0, (-35, 0, 0))],
        "leg_back_left": [(0.12, (10, 0, 0)), (0.25, (40, 0, 0)), (1.0, (40, 0, 0))],
        "leg_back_right": [(0.12, (10, 0, 0)), (0.25, (45, 0, 0)), (1.0, (45, 0, 0))],
        "neck": [(0.12, (25, 0, 0), "out"), (0.25, (22, 0, 0)), (1.0, (22, 0, 0))],
        "head": [(0.12, (30, 0, 0), "out"), (0.25, (35, 0, 0)), (1.0, (35, 0, 0))],
        "body": [(0.12, (4, 0, 0)), (0.25, (8, 0, 0)), (1.0, (8, 0, 0))],
        "root@p": [(0.12, (0, -0.5, 0)), (0.25, (0, -1.5, -1)), (1.0, (0, -1.5, -1))],
        "tail_1": [(0.12, (-30, 0, 0)), (0.25, (-60, 0, 0)), (1.0, (-60, 0, 0))],
        "ear_left": [(0.25, (30, 0, 0)), (1.0, (30, 0, 0))],
        "ear_right": [(0.25, (30, 0, 0)), (1.0, (30, 0, 0))],
    }, fx=gallop)
    return A.out


@attacks("adjuchas_apacci")
def _adjuchas_apacci(r):
    A = Maker(r, "adjuchas_apacci")
    # strike: rears onto the hind legs and strikes down with both forehooves
    A("attack.strike", "quick", "Rearing Hooves", {
        "root@p": [(0.22, (0, 3, 3), "out"), (0.4, (0, 0, -2), "in")],
        "body": [(0.22, (-38, 0, 0), "out"), (0.4, (6, 0, 0), "in")],
        "leg_back_left": [(0.22, (38, 0, 0), "out"), (0.4, (-6, 0, 0), "in")],
        "leg_back_right": [(0.22, (38, 0, 0), "out"), (0.4, (-6, 0, 0), "in")],
        "leg_front_left": [(0.22, (-60, 0, 0), "out"), (0.4, (-30, 0, 0), "in")],
        "leg_front_right": [(0.22, (-75, 0, 0), "out"), (0.4, (-25, 0, 0), "in")],
        "leg_front_left_lower": [(0.22, (80, 0, 0), "out"), (0.4, (0, 0, 0), "in")],
        "leg_front_right_lower": [(0.22, (85, 0, 0), "out"), (0.4, (0, 0, 0), "in")],
        "neck": [(0.22, (10, 0, 0)), (0.4, (6, 0, 0))],
        "head": [(0.22, (18, 0, 0)), (0.4, (10, 0, 0), "in")],
    })
    # special: Buck Kick - spins her rear to the target and kicks out with both hind legs; spins back round
    A("attack.special", "quick", "Buck Kick", {
        "root": [(0.25, (0, 180, 0), "out"), (0.55, (0, 180, 0)), (0.8, (0, 360, 0), "io")],
        "root@p": [(0.25, (0, -1, 0)), (0.4, (0, 0.5, 0), "in"), (0.55, (0, 0, 0)), (0.8, Z)],
        "body": [(0.25, (-6, 0, 0)), (0.4, (24, 0, 0), "in"), (0.55, (18, 0, 0)), (0.8, Z)],
        "leg_back_left": [(0.25, (-25, 0, 0), "out"), (0.4, (80, 0, 4), "in"), (0.55, (60, 0, 0)), (0.8, Z)],
        "leg_back_right": [(0.25, (-25, 0, 0), "out"), (0.4, (80, 0, -4), "in"), (0.55, (60, 0, 0)), (0.8, Z)],
        "leg_back_left_lower": [(0.25, (40, 0, 0)), (0.4, (-10, 0, 0), "in"), (0.8, Z)],
        "leg_back_right_lower": [(0.25, (40, 0, 0)), (0.4, (-10, 0, 0), "in"), (0.8, Z)],
        "leg_front_left": [(0.4, (-22, 0, 0), "in"), (0.8, Z)],
        "leg_front_right": [(0.4, (-22, 0, 0), "in"), (0.8, Z)],
        "neck": [(0.25, (-10, 0, 0)), (0.4, (28, 0, 0), "in"), (0.8, Z)],
        "head": [(0.25, (-10, 0, 0)), (0.4, (20, 0, 0), "in"), (0.8, Z)],
        "tail_1": [(0.25, (-20, 0, 0)), (0.4, (-50, 0, 0), "in"), (0.8, Z)],
    })
    # cast: the Cero from between the antlers - head dropped so the antlers point at the target, forelegs braced
    sh = tremble(2, 0.45, 1.2, 26)
    A("attack.cast", "channel", "Antler Cero", {
        "neck": [(0.45, (18, 0, 0), "out"), (1.05, (20, 0, 0)), (1.2, (-6, 0, 0), "in"), (1.45, (2, 0, 0))],
        "head": [(0.45, (40, 0, 0), "out"), (1.05, (42, 0, 0)), (1.2, (18, 0, 0), "in"), (1.45, (24, 0, 0))],
        "body": [(0.45, (6, 0, 0)), (1.05, (6, 0, 0)), (1.2, (-6, 0, 0), "in")],
        "root@p": [(0.45, (0, -1.5, 0)), (1.05, (0, -1.5, 0)), (1.2, (0, -1, 1.5), "in")],
        "leg_front_left": [(0.45, (-18, 0, -12)), (1.2, (-20, 0, -12))],
        "leg_front_right": [(0.45, (-18, 0, 12)), (1.2, (-20, 0, 12))],
        "leg_back_left": [(0.45, (-6, 0, 0)), (1.2, (-6, 0, 0))],
        "leg_back_right": [(0.45, (-6, 0, 0)), (1.2, (-6, 0, 0))],
        "ear_left": [(0.45, (40, 0, 0)), (1.2, (40, 0, 0))],
        "ear_right": [(0.45, (40, 0, 0)), (1.2, (40, 0, 0))],
    }, fx=lambda d, t: put(d, "head", rot=(0, 0, sh(t))), shot=True)
    return A.out


@attacks("adjuchas_sung_sun")
def _adjuchas_sung_sun(r):
    A = Maker(r, "adjuchas_sung_sun")
    coil = chain(r, "coil")
    # strike: the neck drawn back into an S, then the classic snake strike, fangs shut on the hit
    A("attack.strike", "quick", "Fang Strike", {
        "neck_1": [(0.22, (-18, 0, 0), "out"), (0.4, (28, 0, 0), "in"), (0.52, (24, 0, 0))],
        "neck_2": [(0.22, (-22, 0, 0), "out"), (0.4, (20, 0, 0), "in")],
        "neck_3": [(0.22, (30, 0, 0), "out"), (0.4, (6, 0, 0), "in")],
        "neck_4": [(0.22, (12, 0, 0), "out"), (0.4, (0, 0, 0), "in")],
        "head": [(0.22, (-26, 0, 0), "out"), (0.4, (12, 0, 0), "in")],
        "jaw": [(0.22, (55, 0, 0), "out"), (0.4, (4, 0, 0), "in"), (0.52, (10, 0, 0))],
    })
    # special: Constrict - lunges, the neck wraps round to one side and the body winds into a tight raised
    # spiral; squeezes on the beat, hardest on the hit. The coil closes at 1.2 s and holds the target until 3.2 s
    # (the server's hold: HollowKind.CONSTRICT_HOLD_TICKS after the Channel hit), squeezing on each crush, then lets go.
    hold = CONSTRICT_HOLD_END
    k = {
        "neck_1": [(0.3, (32, 0, 0), "out"), (0.45, (20, 25, 0)), (1.2, (18, 30, 0)), (hold, (18, 30, 0))],
        "neck_2": [(0.3, (20, 0, 0), "out"), (0.45, (10, 40, 10)), (1.2, (8, 45, 10)), (hold, (8, 45, 10))],
        "neck_3": [(0.3, (5, 0, 0)), (0.45, (0, 45, 10)), (1.2, (0, 50, 12)), (hold, (0, 50, 12))],
        "neck_4": [(0.45, (0, 40, 0)), (1.2, (0, 45, 0)), (hold, (0, 45, 0))],
        "head": [(0.3, (14, 0, 0)), (0.45, (20, 30, 0)), (1.2, (24, 35, 0)), (hold, (24, 35, 0))],
        "jaw": [(0.3, (40, 0, 0)), (0.45, (8, 0, 0)), (1.2, (4, 0, 0)), (hold, (4, 0, 0))],
        "root@p": [(0.3, (0, 0, -3), "out"), (0.45, (0, 0, -4)), (1.2, (0, 0, -4)), (hold, (0, 0, -4))],
    }
    for i, b in enumerate(coil):
        f = (i + 1) / len(coil)
        k[b] = [(0.45, (-4 - 4 * f, -6, 0), "out"), (1.02, (-5 - 5 * f, -9, 0)), (1.2, (-8 - 6 * f, -14, 0), "in"),
                (1.45, (-6 - 5 * f, -10, 0)), (hold, (-6 - 5 * f, -10, 0))]

    def squeeze(d, t):
        # the wind-up beats, then one on each crush of the hold (server ticks 33, 43, 53, 63)
        for t0 in (0.6, 0.85) + CONSTRICT_CRUSH_BEATS:
            if t0 <= t <= t0 + 0.14:
                s = math.sin(math.pi * (t - t0) / 0.14)
                for b in coil:
                    put(d, b, rot=(0, -4 * s, 0))
    A("attack.special", "channel", "Constrict", k, fx=squeeze, length=CONSTRICT_CLIP)
    return A.out


# ============================================================================= the Vasto Lordes
@attacks("vasto_harribel")
def _vasto_harribel(r):
    A = Maker(r, "vasto_harribel")
    braids = [b for b in ("braid_1", "braid_2", "braid_3") if r.has(b)]
    # strike: the broad blade arm cut down on the diagonal, high right to low left
    A("attack.strike", "quick", "Blade-arm Cut", {
        "arm_right": [(0.22, (-165, 0, 35), "out"), (0.4, (-45, 0, -35), "in"), (0.52, (-30, 0, -38))],
        "arm_right_lower": [(0.22, (-35, 0, 0), "out"), (0.4, (0, 0, 0), "in")],
        "arm_left": [(0.22, (-20, 0, -15)), (0.4, (20, 0, -15), "in")],
        "body": [(0.22, (-4, 25, 0), "out"), (0.4, (10, -25, 0), "in"), (0.52, (10, -28, 0))],
        "head": [(0.22, (0, -15, 0)), (0.4, (4, 15, 0), "in")],
        "leg_right": [(0.4, (-20, 0, 0), "in")],
        "leg_right_lower": [(0.4, (15, 0, 0), "in")],
        "leg_left": [(0.4, (12, 0, 0), "in")],
    }, drag=[(braids, "body", 0.5, 0.0)])
    # special: Ola Azul - a deep lunge and a low flat sweep of the blade along the ground
    A("attack.special", "heavy", "Ola Azul", {
        "root@p": [(0.6, (0, -3, 1), "out"), (0.8, (0, -3.5, -2), "in"), (0.98, (0, -3.5, -2))],
        "body": [(0.6, (18, 45, 0), "out"), (0.8, (24, -40, 0), "in"), (0.98, (22, -48, 0))],
        "arm_right": [(0.6, (25, 0, 55), "out"), (0.8, (-60, 0, -40), "in"), (0.98, (-55, 0, -50))],
        "arm_right_lower": [(0.6, (-20, 0, 0)), (0.8, (0, 0, 0), "in")],
        "arm_left": [(0.6, (-60, 0, -30), "out"), (0.8, (30, 0, -45), "in")],
        "head": [(0.6, (-14, -35, 0)), (0.8, (-14, 30, 0), "in")],
        "leg_left": [(0.6, (-45, 0, 0), "out"), (0.8, (-55, 0, 0), "in")],
        "leg_left_lower": [(0.6, (50, 0, 0), "out"), (0.8, (60, 0, 0), "in")],
        "leg_right": [(0.6, (25, 0, 0), "out"), (0.8, (35, 0, 0), "in")],
        "leg_right_lower": [(0.6, (30, 0, 0)), (0.8, (35, 0, 0), "in")],
    }, drag=[(braids, "body", 0.5, 0.0)])
    # special2: Cascada - the blade held straight up overhead, steadied by the other hand, while the torrent
    # gathers; then cut down to point at the spot where it falls
    sh = tremble(2.5, 0.45, 1.2, 28)
    A("attack.special2", "channel", "Cascada", {
        "arm_right": [(0.45, (-178, 0, 4), "out"), (1.05, (-180, 0, 4)), (1.2, (-72, 0, -6), "in"), (1.45, (-66, 0, -6))],
        "arm_right_lower": [(0.45, (-5, 0, 0)), (1.2, (0, 0, 0))],
        "arm_left": [(0.45, (-165, 0, 22), "out"), (1.05, (-166, 0, 22)), (1.2, (20, 0, -20), "in")],
        "arm_left_lower": [(0.45, (-25, 0, 0)), (1.2, (0, 0, 0), "in")],
        "body": [(0.45, (-8, 0, 0), "out"), (1.05, (-10, 0, 0)), (1.2, (16, 0, 0), "in"), (1.45, (14, 0, 0))],
        "head": [(0.45, (-18, 0, 0)), (1.05, (-18, 0, 0)), (1.2, (10, 0, 0), "in")],
        "root@p": [(0.45, (0, 0, 0)), (1.05, (0, 0, 0)), (1.2, (0, -1.5, -1.5), "in")],
        "leg_left": [(1.2, (-18, 0, 0), "in")],
        "leg_left_lower": [(1.2, (18, 0, 0), "in")],
    }, fx=lambda d, t: put(d, "arm_right", rot=(0, 0, sh(t))), drag=[(braids, "body", 0.5, 0.0)])
    # cast: her Cero - the blade arm levelled straight at the target like a gun, the other hand bracing it,
    # body side-on; the arm kicks up on the shot
    sh2 = tremble(1.5, 0.45, 1.2, 30)
    A("attack.cast", "channel", "Cero (yellow)", {
        "arm_right": [(0.45, (-92, 12, 0), "out"), (1.05, (-92, 12, 0)), (1.2, (-118, 12, 0), "in"), (1.45, (-100, 12, 0))],
        "arm_right_lower": [(0.45, Z), (1.2, Z)],
        "arm_left": [(0.45, (-80, 0, 35), "out"), (1.05, (-80, 0, 35)), (1.2, (-95, 0, 30), "in")],
        "arm_left_lower": [(0.45, (-35, 0, 0)), (1.2, (-35, 0, 0))],
        "body": [(0.45, (0, -28, 0), "out"), (1.05, (0, -28, 0)), (1.2, (-6, -24, 0), "in")],
        "head": [(0.45, (0, 26, 0)), (1.05, (0, 26, 0)), (1.2, (-5, 24, 0), "in")],
        "leg_left": [(0.45, (-15, 0, -6)), (1.2, (-15, 0, -6))],
        "leg_right": [(0.45, (12, 0, 6)), (1.2, (12, 0, 6))],
    }, fx=lambda d, t: put(d, "arm_right", rot=(sh2(t), 0, 0)), drag=[(braids, "body", 0.5, 0.0)], shot=True)
    return A.out


@attacks("vasto_baraggan")
def _vasto_baraggan(r):
    A = Maker(r, "vasto_baraggan")
    # The great axe Gran Caida is the bone `axe` in his right fist (added by geo_patch.py), built upright with the
    # blade forward. Turned about X by 180 it runs on along the arm, blade on the far side, so with the arm swung
    # forward the edge faces down. To stand it upright again the axe takes back what body and arm add about X.
    # strike: Axe Swing - Gran Caida raised overhead in both hands, the head hanging back, then brought straight down
    A("attack.strike", "heavy", "Axe Swing", {
        "arm_right": [(0.6, (-172, 0, -12), "out"), (0.8, (-48, 0, -14), "in"), (0.98, (-40, 0, -14))],
        "arm_left": [(0.6, (-172, 0, 12), "out"), (0.8, (-48, 0, 14), "in"), (0.98, (-40, 0, 14))],
        "arm_right_lower": [(0.6, (-30, 0, 0), "out"), (0.8, (-5, 0, 0), "in")],
        "arm_left_lower": [(0.6, (-30, 0, 0), "out"), (0.8, (-5, 0, 0), "in")],
        "axe": [(0.3, (90, 0, 0)), (0.6, (235, 0, 0), "out"), (0.8, (182, 0, 0), "in"), (0.98, (180, 0, 0)),
                (1.4, (0, 0, 0), "io")],
        "body": [(0.6, (-14, 0, 0), "out"), (0.8, (24, 0, 0), "in"), (0.98, (22, 0, 0))],
        "head": [(0.6, (-12, 0, 0)), (0.8, (8, 0, 0), "in")],
        "root@p": [(0.6, (0, 0.5, 0.5)), (0.8, (0, -1.5, -1.5), "in")],
        "leg_left": [(0.8, (-22, 0, 0), "in")],
        "leg_left_lower": [(0.8, (24, 0, 0), "in")],
        "leg_right": [(0.8, (10, 0, 0), "in")],
        "cloak_back": [(0.6, (8, 0, 0)), (0.8, (-25, 0, 0), "in"), (1.0, (-18, 0, 0))],
    })
    # special: Respira - Gran Caida planted upright before him, he leans over its haft and breathes out the
    # black-purple rot, the left arm spread low, the cloak spreading round him
    A("attack.special", "channel", "Respira", {
        "body": [(0.45, (-12, 0, 0), "out"), (1.02, (16, 0, 0)), (1.2, (22, 0, 0), "in"), (1.5, (20, 0, 0))],
        "head": [(0.45, (-22, 0, 0), "out"), (1.02, (8, 0, 0)), (1.2, (16, 0, 0), "in"), (1.5, (14, 0, 0))],
        "head@p": [(1.02, (0, 0, 0)), (1.2, (0, 0, -1), "in")],
        "jaw": [(0.45, (25, 0, 0), "out"), (1.02, (20, 0, 0)), (1.2, (48, 0, 0), "in"), (1.55, (45, 0, 0))],
        "arm_right": [(0.45, (-42, 0, 6), "out"), (1.02, (-46, 0, 6)), (1.2, (-48, 0, 6)), (1.55, (-46, 0, 6))],
        "arm_right_lower": [(0.45, (-10, 0, 0)), (1.2, (-10, 0, 0))],
        "axe": [(0.45, (64, 0, -6), "out"), (1.02, (40, 0, -6)), (1.2, (36, 0, -6)), (1.55, (36, 0, -6))],
        "arm_left": [(0.45, (-15, 0, -38), "out"), (1.2, (-25, 0, -45))],
        "arm_left_lower": [(0.45, (-30, 0, 0)), (1.2, (-40, 0, 0))],
        "cloak_right": [(0.45, (0, 0, 18)), (1.2, (0, 0, 30), "in")],
        "cloak_left": [(0.45, (0, 0, -18)), (1.2, (0, 0, -30), "in")],
        "cloak_back": [(0.45, (-10, 0, 0)), (1.2, (-30, 0, 0), "in")],
    })
    # special2: Senescencia - the king lifts Gran Caida high and upright like a sceptre, the left arm raised wide,
    # head tipped back; then drives its butt into the ground and spreads the left hand flat: time sinks around him
    sh = tremble(2, 0.45, 1.15, 14)
    A("attack.special2", "channel", "Senescencia", {
        "arm_right": [(0.45, (-20, 0, 135), "out"), (1.05, (-24, 0, 140)), (1.2, (-36, 0, 14), "in"), (1.5, (-34, 0, 14))],
        "arm_right_lower": [(0.45, (-10, 0, 0)), (1.2, (-8, 0, 0))],
        "axe": [(0.45, (14, 0, -135), "out"), (1.05, (18, 0, -140)), (1.2, (30, 0, -14), "in"), (1.5, (28, 0, -14))],
        "arm_left": [(0.45, (-20, 0, -140), "out"), (1.05, (-25, 0, -145)), (1.2, (-40, 0, -72), "in"),
                     (1.5, (-35, 0, -68))],
        "arm_left_lower": [(0.45, (-15, 0, 0)), (1.2, (-10, 0, 0))],
        "body": [(0.45, (-8, 0, 0), "out"), (1.05, (-10, 0, 0)), (1.2, (6, 0, 0), "in")],
        "head": [(0.45, (-24, 0, 0), "out"), (1.05, (-26, 0, 0)), (1.2, (6, 0, 0), "in")],
        "jaw": [(0.45, (15, 0, 0)), (1.2, (8, 0, 0))],
        "root@p": [(0.45, (0, 0.5, 0)), (1.05, (0, 0.5, 0)), (1.2, (0, -1, 0), "in")],
        "cloak_right": [(0.45, (0, 0, 35)), (1.05, (0, 0, 40)), (1.2, (0, 0, 22), "in")],
        "cloak_left": [(0.45, (0, 0, -35)), (1.05, (0, 0, -40)), (1.2, (0, 0, -22), "in")],
        "cloak_back": [(0.45, (-35, 0, 0)), (1.05, (-40, 0, 0)), (1.2, (-20, 0, 0), "in")],
    }, fx=lambda d, t: put(d, "head", rot=(0, sh(t), 0)))
    return A.out


@attacks("vasto_ulquiorra")
def _vasto_ulquiorra(r):
    A = Maker(r, "vasto_ulquiorra")
    tail, hair = chain(r, "tail"), chain(r, "hair")
    # strike: the hand drawn back at the hip and driven straight out, fingers together like a blade
    A("attack.strike", "quick", "Hand Thrust", {
        "arm_right": [(0.22, (30, 0, 12), "out"), (0.4, (-90, 0, -4), "in"), (0.52, (-88, 0, -4))],
        "arm_right_lower": [(0.22, (-85, 0, 0), "out"), (0.4, (0, 0, 0), "in")],
        "body": [(0.22, (0, 22, 0), "out"), (0.4, (8, -16, 0), "in")],
        "head": [(0.22, (0, -18, 0)), (0.4, (0, 14, 0), "in")],
        "root@p": [(0.4, (0, 0, -2), "in")],
        "leg_right": [(0.4, (-22, 0, 0), "in")],
        "leg_right_lower": [(0.4, (18, 0, 0), "in")],
        "leg_left": [(0.4, (12, 0, 0), "in")],
        "wing_right": [(0.22, (0, 15, 0)), (0.4, (0, -10, 0), "in")],
        "wing_left": [(0.22, (0, 15, 0)), (0.4, (0, -10, 0), "in")],
    }, drag=[(tail, "body", 0.4, 0.05), (hair, "body", 0.5, 0.05)])
    # cast: the Cero from the fingertip - calm, side-on, the right arm raised straight at the target, the left
    # hand kept back, wings half open; a small kick of the arm on the shot
    sh = tremble(0.8, 0.45, 1.2, 30)
    A("attack.cast", "channel", "Cero (fingertip)", {
        "arm_right": [(0.45, (-95, 18, 0), "out"), (1.05, (-95, 18, 0)), (1.2, (-112, 18, 0), "in"), (1.45, (-100, 18, 0))],
        "arm_right_lower": [(0.45, Z), (1.2, Z)],
        "arm_left": [(0.45, (14, 0, -4)), (1.2, (14, 0, -4))],
        "arm_left_lower": [(0.45, (-20, 0, 0)), (1.2, (-20, 0, 0))],
        "body": [(0.45, (0, -30, 0), "out"), (1.05, (0, -30, 0)), (1.2, (-4, -28, 0), "in")],
        "head": [(0.45, (0, 28, 0)), (1.2, (0, 28, 0))],
        "wing_right": [(0.45, (0, -12, 8), "out"), (1.2, (0, -14, 10))],
        "wing_left": [(0.45, (0, 12, -8), "out"), (1.2, (0, 14, -10))],
        "leg_left": [(0.45, (-12, 0, -4)), (1.2, (-12, 0, -4))],
        "leg_right": [(0.45, (10, 0, 4)), (1.2, (10, 0, 4))],
    }, fx=lambda d, t: put(d, "arm_right", rot=(sh(t), 0, 0)), drag=[(tail, "body", 0.3, 0.06)], shot=True)
    # special: Black Wing Dive - one beat up with the wings high, then folded back tight and the body pitched
    # head-first into the dive; held while it falls through the target
    A("attack.special", "motion", "Black Wing Dive", {
        # the legs hang from the root, so the whole figure pitches about the root, lifted clear of the ground
        "root@p": [(0.12, (0, 5, 0), "out"), (0.25, (0, 14, 0), "out"), (1.0, (0, 14, 0))],
        "root": [(0.12, (-6, 0, 0), "out"), (0.25, (62, 0, 0), "out"), (1.0, (66, 0, 0))],
        "body": [(0.12, (-8, 0, 0), "out"), (0.25, (4, 0, 0), "out"), (1.0, (4, 0, 0))],
        "head": [(0.12, (-10, 0, 0)), (0.25, (-28, 0, 0)), (1.0, (-30, 0, 0))],
        "wing_right": [(0.12, (-20, 10, 55), "out"), (0.25, (25, 55, -12), "out"), (1.0, (25, 58, -14))],
        "wing_left": [(0.12, (-20, -10, -55), "out"), (0.25, (25, -55, 12), "out"), (1.0, (25, -58, 14))],
        "wing_right_outer": [(0.12, (0, 0, 25)), (0.25, (0, 45, -10)), (1.0, (0, 48, -10))],
        "wing_left_outer": [(0.12, (0, 0, -25)), (0.25, (0, -45, 10)), (1.0, (0, -48, 10))],
        "arm_right": [(0.12, (-30, 0, 20)), (0.25, (35, 0, 8)), (1.0, (38, 0, 8))],
        "arm_left": [(0.12, (-30, 0, -20)), (0.25, (35, 0, -8)), (1.0, (38, 0, -8))],
        "leg_right": [(0.12, (10, 0, 0)), (0.25, (8, 0, 0)), (1.0, (8, 0, 0))],
        "leg_left": [(0.12, (10, 0, 0)), (0.25, (12, 0, 0)), (1.0, (12, 0, 0))],
        "leg_right_lower": [(0.12, (30, 0, 0)), (0.25, (5, 0, 0)), (1.0, (5, 0, 0))],
        "leg_left_lower": [(0.12, (30, 0, 0)), (0.25, (5, 0, 0)), (1.0, (5, 0, 0))],
    }, drag=[(tail, "body", 0.35, 0.04), (hair, "body", 0.3, 0.04)])
    # special2: Luz de la Luna - the javelin formed in the right hand, cocked behind the head, the left hand
    # aiming; thrown overhand with the whole body
    A("attack.special2", "heavy", "Luz de la Luna", {
        "arm_right": [(0.6, (-190, 0, 20), "out"), (0.8, (-62, 0, -10), "in"), (0.98, (-40, 0, -14))],
        "arm_right_lower": [(0.6, (-60, 0, 0), "out"), (0.8, (0, 0, 0), "in")],
        "arm_left": [(0.6, (-85, 0, -12), "out"), (0.8, (25, 0, -20), "in")],
        "body": [(0.6, (-10, 35, 0), "out"), (0.8, (16, -30, 0), "in"), (0.98, (18, -34, 0))],
        "head": [(0.6, (4, -32, 0)), (0.8, (-4, 28, 0), "in")],
        "root@p": [(0.6, (0, 0, 1.5)), (0.8, (0, -1, -2), "in")],
        "leg_left": [(0.6, (-20, 0, 0)), (0.8, (-28, 0, 0), "in")],
        "leg_left_lower": [(0.8, (25, 0, 0), "in")],
        "leg_right": [(0.6, (10, 0, 0)), (0.8, (22, 0, 0), "in")],
        "wing_right": [(0.6, (0, 10, 30)), (0.8, (0, -20, -10), "in")],
        "wing_left": [(0.6, (0, 10, -10)), (0.8, (0, -20, 30), "in")],
    }, drag=[(tail, "body", 0.4, 0.05), (hair, "body", 0.5, 0.05)])
    return A.out


@attacks("vasto_white")
def _vasto_white(r):
    A = Maker(r, "vasto_white")
    # strike: a flat slash with the blade arm, from out wide on the right straight across the front
    A("attack.strike", "quick", "Blade-arm Cut", {
        "arm_right": [(0.22, (-75, 0, 85), "out"), (0.4, (-88, 0, -22), "in"), (0.52, (-82, 0, -30))],
        "arm_right_lower": [(0.22, (-20, 0, 0)), (0.4, (0, 0, 0), "in")],
        "arm_left": [(0.22, (-30, 0, -25)), (0.4, (25, 0, -30), "in")],
        "body": [(0.22, (0, 38, 0), "out"), (0.4, (6, -32, 0), "in"), (0.52, (6, -36, 0))],
        "head": [(0.22, (0, -30, 0)), (0.4, (0, 26, 0), "in")],
        "root@p": [(0.22, (0, -1, 0)), (0.4, (0, -1, -1), "in")],
        "leg_left": [(0.4, (-18, 0, 0), "in")],
        "leg_right": [(0.4, (14, 0, 0), "in")],
    })
    # special: Blade Rush - crouch, then the dash blade-first: body pitched low, blade arm levelled ahead, the
    # other arm flung back, legs in a long stride; held for the whole dash
    A("attack.special", "motion", "Blade Rush", {
        "root@p": [(0.12, (0, -2.5, 1), "out"), (0.25, (0, -2, -1), "out"), (1.0, (0, -2, -1))],
        "body": [(0.12, (22, 10, 0), "out"), (0.25, (38, 0, 0), "out"), (1.0, (40, 0, 0))],
        "head": [(0.12, (-10, 0, 0)), (0.25, (-28, 0, 0)), (1.0, (-30, 0, 0))],
        "arm_right": [(0.12, (40, 0, 10), "out"), (0.25, (-128, 0, 0), "out"), (1.0, (-130, 0, 0))],
        "arm_right_lower": [(0.12, (-40, 0, 0)), (0.25, Z), (1.0, Z)],
        "arm_left": [(0.12, (-10, 0, -20)), (0.25, (60, 0, -18)), (1.0, (62, 0, -18))],
        "leg_left": [(0.12, (-20, 0, 0)), (0.25, (-70, 0, 0)), (1.0, (-72, 0, 0))],
        "leg_left_lower": [(0.12, (40, 0, 0)), (0.25, (55, 0, 0)), (1.0, (55, 0, 0))],
        "leg_right": [(0.12, (10, 0, 0)), (0.25, (5, 0, 0)), (1.0, (5, 0, 0))],
        "leg_right_lower": [(0.12, (30, 0, 0)), (0.25, (35, 0, 0)), (1.0, (35, 0, 0))],
    })
    # special2: Kill Sweep - wound up to the right, then a full turn with the blade arm straight out
    A("attack.special2", "heavy", "Kill Sweep", {
        "root": [(0.6, (0, 55, 0), "out"), (0.8, (0, -200, 0), "in"), (1.0, (0, -360, 0), "out"), (1.4, (0, -360, 0))],
        "root@p": [(0.6, (0, -2.5, 0), "out"), (0.8, (0, -2, 0)), (1.0, (0, -1.5, 0)), (1.4, Z)],
        "arm_right": [(0.6, (-40, 0, 40), "out"), (0.8, (-15, 0, 92), "in"), (1.0, (-20, 0, 80)), (1.4, Z)],
        "arm_right_lower": [(0.6, (-30, 0, 0)), (0.8, Z, "in")],
        "arm_left": [(0.6, (-40, 0, 10)), (0.8, (10, 0, -50), "in"), (1.0, (0, 0, -40))],
        "body": [(0.6, (14, 10, 0), "out"), (0.8, (10, -10, -10), "in"), (1.0, (6, 0, -6))],
        "head": [(0.6, (0, -20, 0)), (0.8, (0, 10, 0), "in")],
        "leg_left": [(0.6, (-28, 0, 0)), (0.8, (-15, 0, -10))],
        "leg_left_lower": [(0.6, (35, 0, 0)), (0.8, (20, 0, 0))],
        "leg_right": [(0.6, (20, 0, 0)), (0.8, (10, 0, 12))],
        "leg_right_lower": [(0.6, (25, 0, 0)), (0.8, (15, 0, 0))],
    })
    # cast: the crimson Cero between the horns - head thrust low and forward, knees bent, both arms swept back
    sh = tremble(2, 0.45, 1.2, 26)
    A("attack.cast", "channel", "Horn Cero", {
        "body": [(0.45, (26, 0, 0), "out"), (1.05, (28, 0, 0)), (1.2, (10, 0, 0), "in"), (1.45, (14, 0, 0))],
        "head": [(0.45, (-2, 0, 0), "out"), (1.05, (0, 0, 0)), (1.2, (-24, 0, 0), "in"), (1.45, (-14, 0, 0))],
        "head@p": [(0.45, (0, 0, -1)), (1.05, (0, 0, -1)), (1.2, (0, 0, 0.5), "in")],
        "jaw": [(0.45, (22, 0, 0)), (1.05, (24, 0, 0)), (1.2, (40, 0, 0), "in")],
        "arm_right": [(0.45, (45, 0, 35), "out"), (1.2, (40, 0, 45))],
        "arm_left": [(0.45, (45, 0, -35), "out"), (1.2, (40, 0, -45))],
        "root@p": [(0.45, (0, -2, 0)), (1.2, (0, -1.5, 1), "in")],
        "leg_left": [(0.45, (-30, 0, -6)), (1.2, (-26, 0, -6))],
        "leg_left_lower": [(0.45, (40, 0, 0)), (1.2, (35, 0, 0))],
        "leg_right": [(0.45, (5, 0, 6)), (1.2, (5, 0, 6))],
        "leg_right_lower": [(0.45, (30, 0, 0)), (1.2, (25, 0, 0))],
    }, fx=lambda d, t: put(d, "head", rot=(0, 0, sh(t))), shot=True)
    return A.out


@attacks("vasto_horned")
def _vasto_horned(r):
    A = Maker(r, "vasto_horned")
    hair = chain(r, "hair")
    # The sword is the bone `sword` in the right fist (added by geo_patch.py), its blade running on down the forearm.
    # It exists only in the attack clips (every other clip holds it at scale 0, see anim_patch.py HIDDEN): drawn in
    # the first 0.08 s, put away in the last 0.1 s.

    def drawn(L, gone=()):
        k = [(0.0, Z), (0.08, ONE)]
        for t0, t1 in gone:                       # (t0, t1): out of the hand from t0, back in it by t1
            k += [(t0, ONE), (t0 + 0.05, Z), (t1 - 0.05, Z), (t1, ONE)]
        return k + [(L - 0.1, ONE), (L, Z)]
    # strike: a rising cut, drawn from the left hip up and out to the high right
    A("attack.strike", "quick", "Sword Cut", {
        "sword@s": drawn(0.8),
        "arm_right": [(0.22, (-20, 0, -40), "out"), (0.4, (-155, 0, 42), "in"), (0.52, (-165, 0, 46))],
        "arm_right_lower": [(0.22, (-50, 0, 0), "out"), (0.4, (0, 0, 0), "in")],
        "arm_left": [(0.22, (-40, 0, 10)), (0.4, (20, 0, -20), "in")],
        "body": [(0.22, (10, -32, 0), "out"), (0.4, (-6, 22, 0), "in")],
        "head": [(0.22, (0, 28, 0)), (0.4, (0, -18, 0), "in")],
        "root@p": [(0.22, (0, -1.5, 0)), (0.4, (0, 0, -1), "in")],
        "leg_left": [(0.22, (-25, 0, 0)), (0.4, (-15, 0, 0))],
        "leg_left_lower": [(0.22, (30, 0, 0)), (0.4, (10, 0, 0))],
    }, drag=[(hair, "body", 0.5, 0.05)])
    # special: Sonido Strike - gone in a thin flicker, back behind the target already deep in a low reverse cut
    A("attack.special", "quick", "Sonido Strike", {
        "sword@s": drawn(0.8),
        "root@s": [(0.1, ONE), (0.15, (0.04, 1.3, 0.04), "in"), (0.28, (0.04, 1.3, 0.04)), (0.33, ONE, "out")],
        "root@p": [(0.1, (0, -1.5, 0)), (0.33, (0, -3.5, 0)), (0.4, (0, -3.5, -1), "in"), (0.55, (0, -3, -1))],
        "body": [(0.1, (14, 0, 0)), (0.33, (24, 40, 0)), (0.4, (26, -40, 0), "in"), (0.55, (24, -46, 0))],
        "arm_right": [(0.1, (-20, 0, 0)), (0.33, (-70, 0, 70)), (0.4, (-92, 0, -40), "in"), (0.55, (-85, 0, -50))],
        "arm_right_lower": [(0.33, (-20, 0, 0)), (0.4, Z, "in")],
        "arm_left": [(0.33, (40, 0, -20)), (0.4, (55, 0, -25))],
        "head": [(0.33, (-16, -30, 0)), (0.4, (-18, 30, 0), "in")],
        "leg_left": [(0.33, (-55, 0, 0)), (0.4, (-60, 0, 0))],
        "leg_left_lower": [(0.33, (60, 0, 0)), (0.4, (65, 0, 0))],
        "leg_right": [(0.33, (30, 0, 0)), (0.4, (35, 0, 0))],
        "leg_right_lower": [(0.33, (40, 0, 0)), (0.4, (40, 0, 0))],
    }, drag=[(hair, "body", 0.6, 0.04)])
    # special2: Thrown Blade - wound across the chest, the sword flung out sidearm on its chain, then wrenched back
    A("attack.special2", "heavy", "Thrown Blade", {
        "sword@s": drawn(1.4, gone=[(0.8, 1.1)]),
        "arm_right": [(0.6, (-80, 0, -55), "out"), (0.8, (-92, 0, 38), "in"), (0.92, (-88, 0, 45)),
                      (1.1, (-55, 0, 20), "in")],
        "arm_right_lower": [(0.6, (-70, 0, 0), "out"), (0.8, Z, "in"), (0.92, Z), (1.1, (-105, 0, 0), "in")],
        "arm_left": [(0.6, (-20, 0, -20)), (0.8, (-50, 0, -40), "in"), (1.1, (-30, 0, -20))],
        "body": [(0.6, (6, -48, 0), "out"), (0.8, (8, 32, 0), "in"), (0.92, (8, 30, 0)), (1.1, (-10, -6, 0), "in")],
        "head": [(0.6, (0, 40, 0)), (0.8, (0, -26, 0), "in"), (1.1, (-4, 6, 0))],
        "root@p": [(0.6, (0, -1, 0)), (0.8, (0, -1, -1), "in"), (1.1, (0, 0, 1))],
        "leg_left": [(0.6, (-20, 0, 0)), (0.8, (-28, 0, 0)), (1.1, (-10, 0, 0))],
        "leg_left_lower": [(0.6, (20, 0, 0)), (0.8, (25, 0, 0))],
        "leg_right": [(0.6, (12, 0, 0)), (0.8, (16, 0, 0)), (1.1, (20, 0, 0))],
    }, drag=[(hair, "body", 0.6, 0.05)])
    # cast: the black-red Cero between the horns - head lowered to aim the horns, both hands raised either side of
    # the mask, the charge held between them
    sh = tremble(1.5, 0.45, 1.2, 30)
    A("attack.cast", "channel", "Horn Cero", {
        "sword@s": drawn(2.0),
        "head": [(0.45, (24, 0, 0), "out"), (1.05, (26, 0, 0)), (1.2, (-6, 0, 0), "in"), (1.45, (4, 0, 0))],
        "body": [(0.45, (14, 0, 0), "out"), (1.05, (14, 0, 0)), (1.2, (2, 0, 0), "in")],
        "arm_right": [(0.45, (-150, 0, 28), "out"), (1.05, (-150, 0, 28)), (1.2, (-110, 0, 60), "in")],
        "arm_left": [(0.45, (-150, 0, -28), "out"), (1.05, (-150, 0, -28)), (1.2, (-110, 0, -60), "in")],
        "arm_right_lower": [(0.45, (-60, 0, 0)), (1.05, (-60, 0, 0)), (1.2, (-20, 0, 0), "in")],
        "arm_left_lower": [(0.45, (-60, 0, 0)), (1.05, (-60, 0, 0)), (1.2, (-20, 0, 0), "in")],
        "jaw": [(0.45, (18, 0, 0)), (1.2, (34, 0, 0), "in")],
        "root@p": [(0.45, (0, -1, 0)), (1.2, (0, -0.5, 1), "in")],
        "leg_left": [(0.45, (-14, 0, -8)), (1.2, (-14, 0, -8))],
        "leg_right": [(0.45, (10, 0, 8)), (1.2, (10, 0, 8))],
        "leg_left_lower": [(0.45, (14, 0, 0)), (1.2, (14, 0, 0))],
    }, fx=lambda d, t: put(d, "head", rot=(0, 0, sh(t))), drag=[(hair, "body", 0.5, 0.05)], shot=True)
    return A.out


# ============================================================================= entry points
def build(rig, mid):
    """The attack clips of one mob: [anims.Anim]."""
    return BUILDERS[mid](rig)


def apply(m, anims):
    """generate.py hook: replace the attack clips of a roster mob in an anims list, keeping order; new names
    (attack.special2, a first attack.cast) go on the end."""
    if m.id not in BUILDERS:
        return anims
    new = {a.name: a for a in build(m, m.id)}
    out = [new.pop(a.name, a) for a in anims]
    return out + [new[n] for n in ATTACK_NAMES if n in new]
