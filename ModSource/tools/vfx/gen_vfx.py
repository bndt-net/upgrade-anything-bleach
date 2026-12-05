"""Generates client/vfx/VfxGraphData.java from vfx_defs.py.

    python ModSource/tools/vfx/gen_vfx.py

The palette, budgets and easings are read from VfxTune.java (the one place numbers live); sprite frame counts from the
PARTICLES table in draw_particles.py; the kind list from VfxKind.java. Every VfxKind must have an effect, and every
key used in vfx_defs.py must be known here, or the generator stops with an error. preview_vfx.py imports load() so the
previewer reads exactly what the game reads.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
JAVA = os.path.join(ROOT, "src", "main", "java", "com", "bleachmod")
TUNE = os.path.join(JAVA, "client", "vfx", "VfxTune.java")
KIND = os.path.join(JAVA, "vfx", "VfxKind.java")
OUT = os.path.join(JAVA, "client", "vfx", "VfxGraphData.java")
DRAW = os.path.join(HERE, "draw_particles.py")

sys.path.insert(0, HERE)
import vfx_defs  # noqa: E402

SPRITES = ["wisp", "mote", "crescent", "ring", "shard", "ember", "spark", "dust", "streak", "butterfly", "rift", "glow",
           "shoji", "sword", "silhouette", "petal", "flake", "flame", "bolt", "burst", "wing", "crest", "paper", "vein",
           "stitch", "icewing", "petal2", "blade", "segment", "hitmark", "hollowmark", "mobmark", "acid"]
SHAPES = {"point": "POINT", "sphere": "SPHERE", "ring": "RING", "disc": "DISC", "line": "LINE", "cone": "CONE",
          "pring": "PRING", "box": "BOX", "field": "FIELD"}
FACING = {"camera": "FACE_CAMERA", "y": "FACE_AXIS_Y", "flat": "FACE_FLAT", "dir": "FACE_TOWARD_DIR",
          "plane": "FACE_PLANE", "vel": "FACE_VEL"}
MESHES = {"ring": "MRING", "beam": "MBEAM", "arc": "MARC", "decal": "MDECAL", "lash": "MLASH", "ribbon": "MRIBBON",
          "flash": "MFLASH", "press": "MPRESS", "blade": "MBLADE", "helix": "MHELIX", "dome": "MDOME",
          "screen": "MSCREEN", "sound": "MSOUND", "shake": "MSHAKE", "fov": "MFOV", "big": "MBIG",
          "light": "MLIGHT"}
# Screen treatments (VfxScreen ids), big-moment shapes and flags (VfxBigMoment).
SCREEN_FX = ["pulse", "iris", "frost", "ink", "petals", "heat", "shimmer", "speed", "mist", "crack", "rays", "lightfall",
             "fangs", "pixels"]
BIG_SHAPES = {"none": 0, "pillar": 1, "sphere": 2, "crescent": 3, "portal": 4,
              # the Bankai pass: one silhouette per named Bankai (vfx_pass9.BANKAI)
              "disc": 5, "blades": 6, "wings": 7, "serpent": 8, "implode": 9, "spear": 10, "seams": 11, "missile": 12,
              "frost": 13,
              # the Cero pass: shapes that ride their effect (a Cero in flight, a Cero charge)
              "beam": 14, "vortex": 15,
              # (16: the grand beam, picked inside the shader) the Shikai pass: one silhouette per Shikai release
              # (vfx_pass10.SHIKAI) and the Shikai attacks' shapes (vfx_pass10.ATTACKS)
              "zangetsu": 17, "sakura": 18, "dragon": 19, "moon": 20, "fangs": 21, "flame": 22, "extend": 23, "net": 24,
              "sting": 25, "getsuga": 26, "petals": 27, "ice_dragon": 28, "ice_bloom": 29, "whip": 30,
              "flame_wave": 31, "nake": 32}
BIG_FLAGS = {"dim": 1, "white": 2, "split": 4, "rings": 8, "ripple": 16, "invert": 32,
             # pass 9, the railgun look (big_moment.fsh)
             "desat": 64, "shock": 128, "core": 256, "glow": 512, "flash": 1024,
             # the Bankai pass: heat haze and a warm drain (Zanka); the Cero pass: the full Gran Rey look
             "heat": 2048, "grand": 4096}
# Pass 9: attack light shapes (VfxLight).
LIGHT_SHAPES = {"point": 0, "cone": 1, "ring": 2, "line": 3}
SOUNDS = os.path.normpath(os.path.join(ROOT, "..", "References", "ModdingDocs", "minecraft-sources-26.3", "net",
                                       "minecraft", "sounds", "SoundEvents.java"))
MOD_SOUNDS = os.path.join(ROOT, "src", "main", "resources", "assets", "bleachmod", "sounds.json")
BANDS = {"SOFT": "BAND_SOFT", "NOISE": "BAND_NOISE", "EDGE": "BAND_EDGE", "FLAME": "BAND_FLAME",
         "ELECTRIC": "BAND_ELECTRIC", "ARC": "BAND_ARC"}
DECALS = {"scorch": "DECAL_SCORCH", "frost": "DECAL_FROST", "crack": "DECAL_CRACK", "sigil": "DECAL_SIGIL"}
# pass 9: a layer only for a dark tint (dark energy) or only for a bright one
TONES = {"dark": "DARK_ONLY", "bright": "BRIGHT_ONLY"}
CODES = {"$c": "C", "$cd": "C_DARK", "$cl": "C_LIGHT", "$cdeep": "C_DEEP", "$core": "C_CORE", "NONE": "NONE"}

P_KEYS = {"t", "every", "n", "rate", "sec", "reduced", "nofirst", "noFirst", "onlyFirst", "ns", "spr", "fr", "shape", "h",
          "l", "cone", "even", "at", "ground", "face", "end", "v", "vu", "vf", "vt", "vj", "drag", "grav", "curl",
          "attract", "orbit", "follow", "body", "flip", "life", "size", "col", "a", "glow", "bright", "fc", "roll",
          "once", "later", "phase", "home", "swell", "wind", "turn", "tone"}
M_KEYS = {"t", "r", "w", "life", "ease", "len", "col", "alpha", "at", "ground", "normal", "span", "sweep", "roll",
          "vertical", "grow", "band", "scroll", "decal", "blend", "reveal", "points", "follow", "sec", "reduced",
          "pivot", "turns", "fx", "flags", "snd", "self", "once", "nofirst", "end", "turn", "halo", "min", "tone"}


def read_tune():
    src = open(TUNE, encoding="utf-8").read()
    ints = {m.group(1): int(m.group(2), 0) for m in
            re.finditer(r"public static final int (\w+) = (0x[0-9A-Fa-f]+|-?\d+);", src)}
    return ints


def read_kinds():
    src = open(KIND, encoding="utf-8").read()
    src = re.sub(r"/\*.*?\*/", "", src, flags=re.S)
    src = re.sub(r"//[^\n]*", "", src)
    body = src[src.index("{") + 1:]
    body = body.split(";")[0]
    return [k.strip() for k in body.split(",") if k.strip()]


def read_frames():
    src = open(DRAW, encoding="utf-8").read()
    block = src[src.index("PARTICLES = {"):]
    block = block[:block.index("\n}\n")]
    frames = {}
    for m in re.finditer(r'"(\w+)": \[(.*)\],?$', block, flags=re.M):
        name, inner = m.group(1), m.group(2)
        r = re.search(r"for i in range\((\d+)\)", inner)
        # a comprehension "f(i) for i in range(N)" has N frames; a literal list "a(), b()" one per top-level call
        frames[name] = int(r.group(1)) if r else len([x for x in re.split(r",\s*(?![^()]*\))", inner) if x.strip()])
    return frames


def pair(v):
    if isinstance(v, (tuple, list)):
        return float(v[0]), float(v[1] if len(v) > 1 else v[0])
    return float(v), float(v)


def load():
    """Returns (effects, palette, frames, kinds): effects with every key checked; used by the generator and previewer."""
    tune = read_tune()
    kinds = read_kinds()
    frames = read_frames()
    for s in SPRITES:
        if s not in frames:
            raise SystemExit("sprite %s missing from draw_particles.PARTICLES" % s)
    names = set()
    sounds = open(SOUNDS, encoding="utf-8").read() if os.path.exists(SOUNDS) else None
    if sounds is None:
        print("warning: SoundEvents.java not found, sound ids are not checked")
    mod_sounds = None
    if os.path.exists(MOD_SOUNDS):
        import json
        mod_sounds = set(json.load(open(MOD_SOUNDS, encoding="utf-8")))
    else:
        print("warning: assets/bleachmod/sounds.json not found, bleachmod: sound ids are not checked")
    for e in vfx_defs.EFFECTS:
        if e["kind"] in names:
            raise SystemExit("duplicate effect " + e["kind"])
        names.add(e["kind"])
        for layer in e["layers"]:
            keys = layer[1] if layer[0] == "P" else layer[2]
            allowed = P_KEYS if layer[0] == "P" else M_KEYS
            bad = set(keys) - allowed
            if bad:
                raise SystemExit("%s: unknown keys %s" % (e["kind"], sorted(bad)))
            if layer[0] == "M" and layer[1] not in MESHES:
                raise SystemExit("%s: unknown mesh %s" % (e["kind"], layer[1]))
            if layer[0] == "M" and layer[1] == "sound":
                sid = keys["snd"][0]
                if sid.startswith("bleachmod:"):
                    # the mod's own one-shots: must be defined in sounds.json (entity/TechniqueSoundEvents registers them)
                    if mod_sounds is not None and sid[len("bleachmod:"):] not in mod_sounds:
                        raise SystemExit("%s: %s is not in assets/bleachmod/sounds.json" % (e["kind"], sid))
                elif ":" in sid:
                    raise SystemExit("%s: sound %s: only bleachmod: or a bare vanilla id" % (e["kind"], sid))
                elif sounds is not None and '"%s"' % sid not in sounds:
                    raise SystemExit("%s: %s is not a vanilla sound event" % (e["kind"], sid))
            if layer[0] == "M" and layer[1] == "screen" and keys.get("fx") not in SCREEN_FX:
                raise SystemExit("%s: unknown screen treatment %r" % (e["kind"], keys.get("fx")))
            if layer[0] == "M" and layer[1] == "big" and keys.get("fx", "none") not in BIG_SHAPES:
                raise SystemExit("%s: unknown big-moment shape %r" % (e["kind"], keys.get("fx")))
            if layer[0] == "M" and layer[1] == "big":
                bad = [x for x in keys.get("flags", ()) if x not in BIG_FLAGS]
                if bad:
                    raise SystemExit("%s: unknown big-moment flags %s" % (e["kind"], bad))
            if layer[0] == "M" and layer[1] == "light" and keys.get("fx", "point") not in LIGHT_SHAPES:
                raise SystemExit("%s: unknown light shape %r" % (e["kind"], keys.get("fx")))
            if layer[0] == "P":
                spr = keys.get("spr", "GLOW").lower()
                if spr not in SPRITES:
                    raise SystemExit("%s: unknown sprite %s" % (e["kind"], spr))
    missing = [k for k in kinds if k not in names]
    if missing:
        raise SystemExit("VfxKinds without an effect: " + ", ".join(missing))
    extra = names - set(kinds) - vfx_defs.VARIANTS
    if extra:
        raise SystemExit("effects that are not VfxKinds (add to VARIANTS?): " + ", ".join(sorted(extra)))
    return vfx_defs.EFFECTS, tune, frames, kinds


# ------------------------------------------------------------------------------------------------ Java emission


def f(x):
    s = repr(float(x))
    if "e" in s:
        s = "%.6f" % float(x)
    return s + "f"


def col(c, tune):
    if c in CODES:
        return "VfxGraph." + CODES[c]
    if c not in tune:
        raise SystemExit("unknown colour " + c)
    return "VfxTune." + c


def ease(name, tune):
    if name not in tune:
        raise SystemExit("unknown easing " + name)
    return "VfxTune." + name


def frame_mode(fr, count):
    if fr is None:
        return "VfxGraph.FIX", 0, count, 4
    if isinstance(fr, int):
        return "VfxGraph.FIX", fr, count, 4
    if fr == "rand":
        return "VfxGraph.RANDF", 0, count, 4
    if fr == "age":
        return "VfxGraph.AGE", 0, count, 4
    if isinstance(fr, tuple) and fr[0] == "loop":
        return "VfxGraph.LOOP", 0, count, fr[1]
    if isinstance(fr, tuple) and fr[0] == "open":
        return "VfxGraph.OPEN", 0, count, fr[1]
    raise SystemExit("bad frame mode %r" % (fr,))


def emit_p(kw, tune, frames):
    c = ["p()"]
    t = kw.get("t", (0, 1))
    c.append(".t(%d, %d)" % (t[0], t[1]))
    if "every" in kw:
        c.append(".every(%d)" % kw["every"])
    if "rate" in kw:
        c.append(".rate(%s)" % f(kw["rate"]))
    elif "n" in kw:
        c.append(".n(%s)" % f(kw["n"]))
    spr = kw.get("spr", "GLOW").lower()
    mode, idx, count, ticks = frame_mode(kw.get("fr"), frames[spr])
    c.append(".spr(%d, %s, %d, %d, %d)" % (SPRITES.index(spr), mode, idx, count, ticks))
    if "shape" in kw:
        s = kw["shape"]
        c.append(".shape(VfxGraph.%s, %s, %s)" % (SHAPES[s[0]], f(s[1]), f(s[2])))
    for k in ("h", "l"):
        if k in kw:
            a, b = pair(kw[k])
            c.append(".%s(%s, %s)" % (k, f(a), f(b)))
    if "cone" in kw:
        c.append(".cone(%s)" % f(kw["cone"]))
    if "even" in kw:
        c.append(".even(%s)" % f(kw["even"]))
    if "at" in kw and any(kw["at"]):
        c.append(".at(%s, %s, %s)" % tuple(f(x) for x in kw["at"]))
    for k in ("v", "vu", "vf", "vt"):
        if k in kw:
            a, b = pair(kw[k])
            c.append(".%s(%s, %s)" % (k, f(a), f(b)))
    for k in ("vj", "drag", "grav", "curl", "attract", "wind", "turn"):
        if k in kw:
            c.append(".%s(%s)" % (k, f(kw[k])))
    if "orbit" in kw:
        c.append(".orbit(%s, %s, %s)" % tuple(f(x) for x in kw["orbit"]))
    a, b = pair(kw.get("life", 10))
    c.append(".life(%d, %d)" % (int(a), int(b)))
    if "size" in kw:
        s = kw["size"]
        c.append(".size(%s, %s, %s)" % (f(s[0]), f(s[1]), ease(s[2] if len(s) > 2 else "LINEAR", tune)))
    cl = kw.get("col", "WHITE")
    if isinstance(cl, (tuple, list)):
        c.append(".col(%s, %s)" % (col(cl[0], tune), col(cl[1], tune)))
    else:
        c.append(".col(%s, Integer.MIN_VALUE)" % col(cl, tune))
    if "a" in kw:
        c.append(".a(%s, %s, %s)" % tuple(f(x) for x in kw["a"]))
    if "fc" in kw:
        c.append(".facing(BleachParticle.%s)" % FACING[kw["fc"]])
    if "roll" in kw:
        r = kw["roll"]
        c.append(".roll(%s, %s, %s)" % ("true" if r[0] else "false", f(r[1]), f(r[2])))
    if "body" in kw:
        c.append(".body(%s)" % f(kw["body"]))
    flags = [("sec", "sec"), ("reduced", "reduced"), ("nofirst", "noFirst"), ("noFirst", "noFirst"),
             ("onlyFirst", "onlyFirst"), ("ns", "fixedSize"), ("ground", "ground"), ("face", "face"), ("end", "end"),
             ("follow", "follow"), ("flip", "flip"), ("glow", "glow"), ("bright", "bright"), ("once", "once"),
             ("later", "later"), ("phase", "phase"), ("home", "home"), ("swell", "swell")]
    for key, meth in flags:
        if kw.get(key):
            c.append(".%s()" % meth)
    if kw.get("tone"):
        c.append(".tone(VfxGraph.%s)" % TONES[kw["tone"]])
    return "".join(c)


def emit_m(kind, kw, tune):
    c = ["m(VfxGraph.%s)" % MESHES[kind], ".t(%d)" % kw.get("t", 0)]
    if "life" in kw:
        c.append(".life(%d)" % kw["life"])
    if "r" in kw:
        a, b = pair(kw["r"])
        c.append(".r(%s, %s)" % (f(a), f(b)))
    if "ease" in kw:
        c.append(".ease(%s)" % ease(kw["ease"], tune))
    for k in ("w", "len", "alpha", "span", "scroll"):
        if k in kw:
            c.append(".%s(%s)" % (k, f(kw[k])))
    for k in ("sweep", "grow", "reveal"):
        if k in kw:
            c.append(".%s(%d)" % (k, kw[k]))
    if kind == "blade" and "sweep" not in kw:
        c.append(".sweep(0)")           # a flying crescent is whole from its first frame
    if "turns" in kw:
        c.append(".turns(%s)" % f(kw["turns"]))
    if kw.get("turn"):
        c.append(".turn(%s)" % f(kw["turn"]))
    if kind == "screen":
        c.append(".fx(%d)" % SCREEN_FX.index(kw["fx"]))
    if kind == "big":
        c.append(".fx(%d)" % BIG_SHAPES[kw.get("fx", "none")])
        c.append(".flags(%d)" % sum(BIG_FLAGS[x] for x in kw.get("flags", ())))
    if kind == "light":
        c.append(".fx(%d)" % LIGHT_SHAPES[kw.get("fx", "point")])
        if "halo" in kw:
            c.append(".halo(%s)" % f(kw["halo"]))
    if "min" in kw:
        c.append(".min(%s)" % f(kw["min"]))
    if "snd" in kw:
        c.append('.snd("%s", %s, %s)' % (kw["snd"][0], f(kw["snd"][1]), f(kw["snd"][2])))
    if "points" in kw:
        c.append(".points(%s)" % f(kw["points"]))
    if "col" in kw:
        cl = kw["col"]
        c.append(".col(%s, %s, %s)" % (col(cl[0], tune), col(cl[1], tune), col(cl[2], tune)))
    if "at" in kw and any(kw["at"]):
        c.append(".at(%s, %s, %s)" % tuple(f(x) for x in kw["at"]))
    if "roll" in kw:
        c.append(".roll(%s, %s)" % (f(kw["roll"][0]), f(kw["roll"][1])))
    if "band" in kw:
        c.append(".band(VfxMesh.%s)" % BANDS[kw["band"]])
    if "decal" in kw:
        c.append(".decal(VfxMesh.%s)" % DECALS[kw["decal"]])
    flags = [("ground", "ground"), ("normal", "normalDir"), ("vertical", "vertical"), ("blend", "blend"),
             ("follow", "follow"), ("sec", "sec"), ("reduced", "reduced"), ("pivot", "pivot"), ("self", "self"),
             ("once", "once"), ("nofirst", "noFirst"), ("end", "end")]
    for key, meth in flags:
        if kw.get(key):
            c.append(".%s()" % meth)
    if kw.get("tone"):
        c.append(".tone(VfxGraph.%s)" % TONES[kw["tone"]])
    return "".join(c)


def method_name(kind):
    return "e" + "".join(w.capitalize() for w in kind.split("_"))


def generate():
    effects, tune, frames, kinds = load()
    out = []
    w = out.append
    w("package com.bleachmod.client.vfx;")
    w("")
    w("import static com.bleachmod.client.vfx.VfxGraph.fx;")
    w("import static com.bleachmod.client.vfx.VfxGraph.m;")
    w("import static com.bleachmod.client.vfx.VfxGraph.p;")
    w("")
    w("import com.bleachmod.vfx.VfxKind;")
    w("")
    w("/**")
    w(" * GENERATED by tools/vfx/gen_vfx.py from tools/vfx/vfx_defs.py. Do not edit; change the definitions and regenerate.")
    w(" * Every effect is built once at class load; {@link #forKind} is an array lookup.")
    w(" */")
    w("final class VfxGraphData {")
    w("    private static final VfxGraph.Effect[] BY_KIND = new VfxGraph.Effect[VfxKind.values().length];")
    for v in sorted(vfx_defs.VARIANTS):
        w("    /** Variant: %s */" % next(e["doc"] for e in effects if e["kind"] == v))
        w("    static final VfxGraph.Effect %s = %s();" % (v, method_name(v)))
    w("")
    w("    static {")
    for e in effects:
        if e["kind"] in vfx_defs.VARIANTS:
            continue
        w("        BY_KIND[VfxKind.%s.ordinal()] = %s();" % (e["kind"], method_name(e["kind"])))
    w("    }")
    w("")
    w("    static VfxGraph.Effect forKind(VfxKind kind) {")
    w("        return BY_KIND[kind.ordinal()];")
    w("    }")
    for e in effects:
        w("")
        w("    /** %s */" % (e["doc"] or e["kind"]))
        w("    private static VfxGraph.Effect %s() {" % method_name(e["kind"]))
        head = 'fx("%s", %d, VfxTune.BUDGET_%s, %s)' % (e["kind"], e["length"], e["budget"], col(e["color"], tune))
        if e["loop"]:
            head += ".loop()"
        if e["moving"]:
            head += ".moving()"
        if e.get("charge"):
            head += ".charge(%d)" % e["charge"]
        if e.get("flat"):
            head += ".flat()"
        if e.get("travel"):
            head += ".travel(%d, %d, %d)" % tuple(e["travel"])
        if e["shake"]:
            s = e["shake"]
            head += ".shake(%s, %s, %d, %s)" % (f(s[0]), f(s[1]), s[2], "true" if s[3] else "false")
        if e["fov"]:
            s = e["fov"]
            head += ".fov(%s, %d, %s)" % (f(s[0]), s[1], "true" if s[2] else "false")
        ps = [emit_p(l[1], tune, frames) for l in e["layers"] if l[0] == "P"]
        ms = [emit_m(l[1], l[2], tune) for l in e["layers"] if l[0] == "M"]
        w("        return %s" % head)
        w("                .layers(" + ",\n                        ".join(ps) + ")" if ps else "                .layers()")
        w("                .meshes(" + ",\n                        ".join(ms) + ");" if ms else "                .meshes();")
        w("    }")
    w("")
    w("    private VfxGraphData() {")
    w("    }")
    w("}")
    with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(out) + "\n")
    print("wrote %s: %d effects (%d kinds)" % (os.path.relpath(OUT, ROOT), len(effects), len(kinds)))


if __name__ == "__main__":
    generate()
