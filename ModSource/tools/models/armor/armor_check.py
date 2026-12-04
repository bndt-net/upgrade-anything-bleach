"""Checks the worn armour models for z-fighting and clipping.

    python tools/models/armor/armor_check.py                 every outfit
    python tools/models/armor/armor_check.py urahara -v      one outfit, every finding listed

It reads the written models back through geo_view.py (so it checks what ships), poses them as
SoulArmorRenderer does through a walk cycle, a sprint, sneaking, raised arms, a turned head, a slim-armed
wearer and a mob, and reports three things. Lengths are player-model pixels (1/16 block).

Z  z-fighting. Two drawn faces lie in the same plane (closer than Z_EPS), overlap where both are opaque,
   and that spot can be seen from outside (it is not buried between solid boxes). Any two faces count:
   inside one part, between parts, between items, against the painted shell, and against the wearer's
   skin and its overlay layer. Armour is drawn without back-face culling, so facing does not matter.

S  standing overlap. A box fixed to one body part reaches further into the skin of ANOTHER body part
   than a vanilla armour shell does (S_TOL). Such a box is cut by the limb whenever the limb moves.

M  moving overlap. Two boxes that move against each other (different body part, or a hanging segment)
   are pushed further into each other by a pose than they are when standing still, by more than M_TOL.
   This is cloth passing through a leg, a sleeve through a skirt, a cape through a coat. The overlap two
   bare vanilla armour shells would have in the same pose (arms into the chest while sneaking, thighs
   into the waist) is the wearer's shape, not a defect, and is taken off first. A segment against the
   segment it hangs from is a fold and is not counted.

Depth is the smallest shift that would separate two boxes (separating-axis test on oriented boxes).
Exit code 1 when anything is found.
"""
import math
import sys

import numpy as np

import geo_armor as gx
import geo_view as gv
import heldkit as hk

Z_EPS = 0.04        # planes closer than this fight
Z_AREA = 0.12       # px^2 of visible shared surface before it is reported
Z_PEEK = 0.07       # how far off the plane the "can it be seen" probe looks
S_TOL = 0.8         # a boot shell reaches 0.7 into the other leg, a sleeve 0.6 into the chest
M_TOL = 1.0         # armour on a limb against armour elsewhere (vanilla sleeves sit 2 px in the chest)
M_TOL_BODY = 0.5    # hanging cloth against the wearer's own body
VANILLA_GROW = 1.0  # the shell two bare armour pieces would have

BONES = ("HEAD", "BODY", "RIGHT_ARM", "LEFT_ARM", "RIGHT_LEG", "LEFT_LEG")
OVERLAY = {"HEAD": 0.5, "BODY": 0.25, "RIGHT_ARM": 0.25, "LEFT_ARM": 0.25, "RIGHT_LEG": 0.25, "LEFT_LEG": 0.25}


# ----------------------------------------------------------------------------- poses
def poses():
    """[(name, body pose, render state, slim)]; the first is the standing reference."""
    out = [("standing", *gv.pose("stand"), False)]
    cycle = 2 * math.pi / 0.6662
    for a in (17.0, 52.0):
        out.append(("idle sway", *gv.pose("stand", age=a), False))
    for name, sp, lean, flap in (("walk", 0.86, 22.0, 3.0), ("sprint", 1.0, 28.0, 6.0), ("flying start", 1.0, 150.0, 20.0)):
        for k in range(8):
            out.append(("%s %d/8" % (name, k), *gv.pose("stand", walk_pos=k * cycle / 8, speed=sp, age=k * 9.0,
                                                           cape_lean=lean, cape_flap=flap), False))
    for k in (1, 5):
        out.append(("walk, turning %d/8" % k, *gv.pose("stand", walk_pos=k * cycle / 8, speed=0.86, cape_lean=22.0,
                                                       cape_lean2=20.0 if k == 1 else -20.0), False))
    out.append(("sneak", *gv.pose("crouch"), False))
    for k in range(4):
        out.append(("sneak walk %d/4" % k, *gv.pose("crouch", walk_pos=k * cycle / 4, speed=0.3, cape_lean=6.0), False))
    for name, arms in (("right arm raised", (-1.5, 0.0)), ("left arm raised", (0.0, -1.5)),
                       ("both arms forward", (-1.57, -1.57)), ("arms swung back", (0.9, 0.9))):
        out.append((name, *gv.pose("stand", arms=arms), False))
    for name, head in (("head turned left", (0.0, 0.9, 0.0)), ("head turned right", (0.0, -0.9, 0.0)),
                       ("looking down", (0.75, 0.0, 0.0)), ("looking up", (-0.75, 0.0, 0.0)),
                       ("looking down and left", (0.6, 0.7, 0.0))):
        p, st = gv.pose("stand")
        p["head"][1] = head
        out.append((name, p, st, False))
    out.append(("slim arms, standing", *gv.pose("stand"), True))
    for k in (0, 2):
        out.append(("slim arms, walk %d/8" % k, *gv.pose("stand", walk_pos=k * cycle / 8, speed=0.86, cape_lean=22.0), True))
    for k in range(4):
        p, st = gv.pose("stand", walk_pos=k * cycle / 4, speed=0.7)
        st["player"] = False
        out.append(("mob walk %d/4" % k, p, st, False))
    return out


# ----------------------------------------------------------------------------- the worn boxes
class Worn:
    """Every box of an outfit plus the wearer's own, with what the checks need of each."""

    def __init__(self, items):
        self.items = [gv.item(i) for i in items]
        self.boxes, self.owner = [], []
        for it in self.items:
            for b in it.boxes:
                self.boxes.append(b)
                self.owner.append(it)
        for bone in BONES:
            lo, hi = gv.BODY_BOXES[bone]
            for kind, grow in (("skin", 0.0), ("overlay", OVERLAY[bone])):
                b = gx.Box(bone, kind, 0, np.asarray(lo, float) - grow, np.asarray(hi, float) + grow, kind=kind)
                b.chain, b.item = [], "wearer"
                b.uv = {f: None for f in gx.FACES}
                self.boxes.append(b)
                self.owner.append(None)
        n = len(self.boxes)
        self.kind = np.array([b.kind for b in self.boxes])
        self.bone = np.array([BONES.index(b.bone) for b in self.boxes])
        groups = {}
        self.group = np.array([groups.setdefault((b.bone, tuple(b.chain)), len(groups)) for b in self.boxes])
        self.chains = [(b.bone, tuple(b.chain)) for b in self.boxes]
        self.half = np.array([(b.hi - b.lo) / 2 for b in self.boxes])
        self.local_c = np.array([b.world((b.lo + b.hi) / 2) for b in self.boxes])
        self.local_R = np.array([np.eye(3) if b.R is None else b.R for b in self.boxes])
        self.n = n
        # the bare vanilla armour: what any two worn pieces overlap by anyway
        self.ref_half = np.array([(np.asarray(gv.BODY_BOXES[b][1], float) - gv.BODY_BOXES[b][0]) / 2 + VANILLA_GROW
                                  for b in BONES])
        self.ref_c = np.array([(np.asarray(gv.BODY_BOXES[b][1], float) + gv.BODY_BOXES[b][0]) / 2 for b in BONES])

    def label(self, i):
        b = self.boxes[i]
        if b.kind in ("skin", "overlay"):
            return "wearer's %s%s" % (b.bone.lower().replace("_", " "), " (skin overlay)" if b.kind == "overlay" else "")
        if b.kind == "shell":
            return "%s shell (%s)" % (b.item, b.bone.lower().replace("_", " "))
        return "%s: %s" % (b.item, b.chain[-1])

    def placed(self, rows, K, p, st, slim):
        """Centre (n,3), axes (n,3,3; rows are the axes) and the 4x4 of every box in the wearer's space."""
        C = np.zeros((self.n, 3))
        A = np.zeros((self.n, 3, 3))
        Ms = []
        cache = {}
        for i, b in enumerate(self.boxes):
            key = (id(self.owner[i]), b.bone, tuple(b.chain))
            if key not in cache:
                cache[key] = gv.chain_matrix(self.owner[i], b, rows, p, st, K, slim)
            M = cache[key]
            Ms.append(M)
            C[i] = M[:3, :3] @ self.local_c[i] + M[:3, 3]
            A[i] = (M[:3, :3] @ self.local_R[i]).T
        return C, A, Ms

    def reference(self, p):
        C = np.zeros((6, 3))
        A = np.zeros((6, 3, 3))
        for k, bone in enumerate(BONES):
            M = gv.part_matrix(*p[gv.PART[bone]])
            C[k] = M[:3, :3] @ self.ref_c[k] + M[:3, 3]
            A[k] = M[:3, :3].T
        return C, A


def sat_depth(CA, AA, HA, CB, AB, HB):
    """Smallest separating shift of oriented boxes, pairwise over the first axis; 0 when they do not overlap."""
    T = CB - CA
    depth = np.full(len(CA), np.inf)
    apart = np.zeros(len(CA), bool)

    def test(L, ok=None):
        nonlocal depth, apart
        ra = sum(HA[:, i] * np.abs(np.einsum("kj,kj->k", AA[:, i, :], L)) for i in range(3))
        rb = sum(HB[:, i] * np.abs(np.einsum("kj,kj->k", AB[:, i, :], L)) for i in range(3))
        ov = ra + rb - np.abs(np.einsum("kj,kj->k", T, L))
        if ok is not None:
            ov = np.where(ok, ov, np.inf)
        apart |= ov <= 0
        depth = np.minimum(depth, ov)

    for i in range(3):
        test(AA[:, i, :])
        test(AB[:, i, :])
    for i in range(3):
        for j in range(3):
            c = np.cross(AA[:, i, :], AB[:, j, :])
            nrm = np.linalg.norm(c, axis=1)
            test(c / np.maximum(nrm, 1e-9)[:, None], nrm > 1e-5)
    return np.where(apart, 0.0, depth)


def close_pairs(C, A, H):
    """Index pairs i < j whose bounding boxes overlap."""
    ext = np.einsum("ni,nij->nj", H, np.abs(A))
    lo, hi = C - ext, C + ext
    hit = np.all((lo[:, None, :] < hi[None, :, :]) & (lo[None, :, :] < hi[:, None, :]), axis=2)
    i, j = np.nonzero(np.triu(hit, 1))
    return i, j


# ----------------------------------------------------------------------------- Z: coplanar faces
def faces(w, C, A, Ms):
    """Every drawn face: box index, face, corner, U and V edge vectors, unit normal, plane offset (wearer space)."""
    out = []
    for i, b in enumerate(w.boxes):
        if b.kind == "skin":
            continue                      # the skin under its own overlay is the wearer's business
        M = Ms[i]
        for f in b.uv:
            Q = b.face_quad(f) @ M[:3, :3].T + M[:3, 3]
            U, V = Q[1] - Q[0], Q[3] - Q[0]
            if np.linalg.norm(U) < 1e-6 or np.linalg.norm(V) < 1e-6:
                continue
            n = np.cross(U, V)
            n /= np.linalg.norm(n)
            s = 1.0
            for a in range(3):            # one sign for a plane whichever way the face looks
                if abs(n[a]) > 1e-6:
                    s = 1.0 if n[a] > 0 else -1.0
                    break
            n = n * s
            out.append((i, f, Q[0], U, V, n, float(n @ Q[0])))
    return out


def alpha(w, i, f, uu, vv):
    """Whether face f of box i is opaque at face coordinates uu, vv in 0..1 (arrays)."""
    b = w.boxes[i]
    rect = b.uv[f]
    if rect is None:
        return np.ones(uu.shape, bool)
    k = w.owner[i].K                             # the picture may be K times finer than the model's layout
    x, y, wd, ht = (v * k for v in rect)
    tex = w.owner[i].tex
    tx = np.clip(np.floor(x + uu * wd - (1e-6 if wd < 0 else 0)).astype(int), 0, tex.shape[1] - 1)
    ty = np.clip(np.floor(y + vv * ht - (1e-6 if ht < 0 else 0)).astype(int), 0, tex.shape[0] - 1)
    return tex[ty, tx, 3] > 24


def inside_any(w, C, A, pts, skip=()):
    """For each point: is it strictly inside some solid box (armour or skin)?"""
    out = np.zeros(len(pts), bool)
    for k in range(w.n):
        if k in skip or w.kind[k] == "overlay" or np.min(w.half[k]) < 0.02:
            continue
        loc = (pts - C[k]) @ A[k].T
        out |= np.all(np.abs(loc) < w.half[k] - 1e-4, axis=1)
    return out


def z_fights(w, C, A, Ms):
    fs = faces(w, C, A, Ms)
    buckets = {}
    for k, (i, f, o, U, V, n, d) in enumerate(fs):
        buckets.setdefault(tuple(np.round(n, 4) + 0.0), []).append(k)
    found = []
    for ks in buckets.values():
        ks.sort(key=lambda k: fs[k][6])
        for a in range(len(ks)):
            ia, fa, oa, Ua, Va, na, da = fs[ks[a]]
            for b in range(a + 1, len(ks)):
                ib, fb, ob, Ub, Vb, nb, db = fs[ks[b]]
                if db - da >= Z_EPS:
                    break
                if ia == ib or (w.kind[ia] == "overlay" and w.kind[ib] == "overlay"):
                    continue
                # sample face a at 4 points per pixel, see which land on face b
                la, lb = np.linalg.norm(Ua), np.linalg.norm(Va)
                nu, nv = max(1, int(round(la * 4))), max(1, int(round(lb * 4)))
                uu, vv = np.meshgrid((np.arange(nu) + 0.5) / nu, (np.arange(nv) + 0.5) / nv)
                uu, vv = uu.ravel(), vv.ravel()
                P = oa + uu[:, None] * Ua + vv[:, None] * Va
                rel = P - ob
                ub = rel @ Ub / (Ub @ Ub)
                vb = rel @ Vb / (Vb @ Vb)
                on = (ub > 0) & (ub < 1) & (vb > 0) & (vb < 1)
                if not on.any():
                    continue
                on[on] &= alpha(w, ia, fa, uu[on], vv[on]) & alpha(w, ib, fb, ub[on], vb[on])
                if not on.any():
                    continue
                Pv = P[on]
                seen = ~inside_any(w, C, A, Pv + Z_PEEK * na) | ~inside_any(w, C, A, Pv - Z_PEEK * na)
                area = seen.sum() * (la * lb) / (nu * nv)
                if area >= Z_AREA:
                    found.append((ia, ib, area, "%s|%s n=(%.2f %.2f %.2f) at %.2f near (%.1f %.1f %.1f)" % (
                        fa, fb, *na, da, *Pv[seen].mean(0)), fa, fb, la * lb, np.linalg.norm(Ub) * np.linalg.norm(Vb)))
    return found


# ----------------------------------------------------------------------------- the cure
NUDGE = 0.06        # how far a fighting face is sunk; more than Z_EPS


def sinks(w, pairs):
    """What to sink so that no two of the fighting faces stay in one plane: [(item, bone, cube number, axis, side,
    steps)] in the file's own terms. Faces that fight are grouped (a fights b, b fights c: one group); in each
    group one face stays where it is and every other goes one step deeper than the last. A painted shell gives
    way before a part (a part is meant to stand on the shell), then the larger face before the smaller (a small
    piece is a detail on a big one). The wearer's own boxes and hand-made models are never moved; a face that
    fights the wearer's second skin layer is moved outward instead (a negative step), so it stays on top."""
    made = gx.handmade()
    parent = {}

    def find(x):
        while parent.setdefault(x, x) != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    size = {}
    for a, fa, sa, b, fb, sb in pairs:
        size[(a, fa)], size[(b, fb)] = sa, sb
        parent[find((a, fa))] = find((b, fb))
    groups = {}
    for node in size:
        groups.setdefault(find(node), []).append(node)
    out = []
    for nodes in groups.values():
        fixed = [n for n in nodes if w.kind[n[0]] not in ("part", "shell") or w.boxes[n[0]].item in made]
        free = [n for n in nodes if n not in fixed]
        free.sort(key=lambda n: (w.kind[n[0]] == "shell", size[n], n[0]))     # the first of these stays, if it may
        out_ward = any(w.kind[n[0]] not in ("part", "shell") for n in fixed)
        for step, (i, f) in enumerate(free, 1 if fixed else 0):
            if not step:
                continue
            if out_ward:
                step = -step
            box = w.boxes[i]
            sel, ud, vd = gx.CANON[f]
            axis = [k for k in range(3) if not ud[k] and not vd[k]][0]
            side = 1 if sel[axis] else -1                      # bone space: the high or the low end of the box
            g = gx.G[axis][axis]                               # the file's y runs the other way
            out.append((box.item, box.src[0], box.src[1], axis, int(side * g), step))
    return out


def remember(fixes):
    """Adds what one run found to nudges.json."""
    import json
    table = gx.nudges()
    for item, bone, ci, axis, side, step in fixes:
        rows = table.setdefault(item, [])
        for r in rows:
            if r[:4] == [bone, ci, axis, side]:
                grow = step < 0 or r[4] < 0          # once a face has been moved outward it keeps going that way
                r[4] = round(max(min(r[4], 0.0) - NUDGE * abs(step), -0.36) if grow else min(r[4] + NUDGE * step, 0.36), 3)
                break
        else:
            rows.append([bone, ci, axis, side, round(max(min(NUDGE * step, 0.36), -0.36), 3)])
    with open(gx.NUDGES, "w", encoding="utf-8", newline=chr(10)) as f:
        f.write("{" + chr(10) + ("," + chr(10)).join('  "%s": [%s%s%s  ]' % (k, chr(10), ("," + chr(10)).join("    " + json.dumps(r) for r in sorted(v)), chr(10))
                                           for k, v in sorted(table.items())) + chr(10) + "}" + chr(10))
    return sum(len(v) for v in table.values())


# ----------------------------------------------------------------------------- one outfit
def is_fold(ca, cb):
    """Segments of one hanging part, one hanging from the other."""
    (ba, a), (bb, b) = ca, cb
    if ba != bb or not a or not b:
        return False
    m = min(len(a), len(b))
    return a[:m] == b[:m]


def check(outfit, items, verbose=False):
    rows, K = gv.table()
    w = Worn(items)
    ps = poses()
    name0, p0, st0, _ = ps[0]
    C0, A0, M0 = w.placed(rows, K, p0, st0, False)
    R0c, R0a = w.reference(p0)
    armour = (w.kind == "part") | (w.kind == "shell")
    solid = w.kind != "overlay"
    Z, S, Mv = {}, {}, {}
    fixes = {}

    # S: fixed boxes in the skin of another body part, standing
    i, j = close_pairs(C0, A0, w.half)
    d = sat_depth(C0[i], A0[i], w.half[i], C0[j], A0[j], w.half[j])
    for a, b, dd in zip(i, j, d):
        for x, y in ((a, b), (b, a)):
            if armour[x] and w.kind[y] == "skin" and w.bone[x] != w.bone[y] and dd > S_TOL:
                key = (w.label(x), w.label(y))
                S[key] = max(S.get(key, 0.0), float(dd))

    for name, p, st, slim in ps:
        C, A, Ms = w.placed(rows, K, p, st, slim)
        for a, b, area, where, fa, fb, sa, sb in z_fights(w, C, A, Ms):
            key = tuple(sorted((w.label(a), w.label(b))))
            fixes[(a, fa, b, fb)] = (a, fa, sa, b, fb, sb)
            old = Z.get(key)
            if old is None or area > old[0]:
                Z[key] = (area, name + ("; " + where if verbose else ""))
        if name == name0:
            continue
        if slim:
            Cs, As, _ = w.placed(rows, K, p0, st0, True)      # a slim wearer's own standing pose
        else:
            Cs, As = C0, A0
        i, j = close_pairs(C, A, w.half)
        keep = solid[i] & solid[j] & (w.group[i] != w.group[j]) & (armour[i] | armour[j])
        i, j = i[keep], j[keep]
        if not len(i):
            continue
        now = sat_depth(C[i], A[i], w.half[i], C[j], A[j], w.half[j])
        rest = sat_depth(Cs[i], As[i], w.half[i], Cs[j], As[j], w.half[j])
        Rc, Ra = w.reference(p)
        bi, bj = w.bone[i], w.bone[j]
        inherent = np.maximum(0.0, sat_depth(Rc[bi], Ra[bi], w.ref_half[bi], Rc[bj], Ra[bj], w.ref_half[bj])
                              - sat_depth(R0c[bi], R0a[bi], w.ref_half[bi], R0c[bj], R0a[bj], w.ref_half[bj]))
        more = now - rest - inherent
        for a, b, m, dn in zip(i, j, more, now):
            cloth_on_body = (w.kind[a] == "skin" and len(w.chains[b][1]) > 0) or (w.kind[b] == "skin" and len(w.chains[a][1]) > 0)
            if m <= (M_TOL_BODY if cloth_on_body else M_TOL) or is_fold(w.chains[a], w.chains[b]):
                continue
            key = tuple(sorted((w.label(a), w.label(b))))
            old = Mv.get(key)
            if old is None or m > old[0]:
                Mv[key] = (float(m), name, float(dn))

    total = len(Z) + len(S) + len(Mv)
    out = ["%-22s %s" % (outfit, "clean" if not total else
                         "z-fighting %d   standing overlap %d   moving overlap %d" % (len(Z), len(S), len(Mv)))]
    if total:
        top = None if verbose else 6
        for (a, b), (area, pose) in sorted(Z.items(), key=lambda e: -e[1][0])[:top]:
            out.append("    Z  %-44s | %-44s %5.2f px2  (%s)" % (a, b, area, pose))
        for (a, b), dd in sorted(S.items(), key=lambda e: -e[1])[:top]:
            out.append("    S  %-44s | %-44s %5.2f px" % (a, b, dd))
        for (a, b), (m, pose, dn) in sorted(Mv.items(), key=lambda e: -e[1][0])[:top]:
            out.append("    M  %-44s | %-44s +%4.2f px  (%s)" % (a, b, m, pose))
        if not verbose and max(len(Z), len(S), len(Mv)) > 6:
            out.append("    ... -v lists everything")
    return (len(Z), len(S), len(Mv)), "\n".join(out), sinks(w, list(fixes.values()))


def _one(args):
    return check(*args)


def main(argv):
    from concurrent.futures import ProcessPoolExecutor
    verbose = "-v" in argv
    names = [a for a in argv if not a.startswith("-")] or list(gx.OUTFITS)
    tot = np.zeros(3, int)
    fixes = set()
    with ProcessPoolExecutor() as ex:
        for counts, text, fx in ex.map(_one, [(o, gx.OUTFITS[o], verbose) for o in names]):
            print(text, flush=True)
            tot += counts
            fixes |= set(fx)
    print("\n%d outfit(s): z-fighting %d, standing overlap %d, moving overlap %d" % (len(names), *tot))
    if "--fix" in argv and fixes:
        print("nudges.json: %d face(s) to sink on the next build, %d in all" % (len(fixes), remember(sorted(fixes))))
    return 1 if tot.sum() else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
