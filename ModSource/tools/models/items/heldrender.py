"""Software preview of the held item models. Reads ONLY the generated files (model JSON, texture,
sprite), never the builder's intentions.

Transform chains follow the 26.3 sources:
  first person : FirstPersonHandsAndItemsRenderer.applyItemArmTransform  T(0.56, -0.52, -0.72),
                 then ItemTransform.apply; camera at the eye, vertical FOV 70 (Camera.BASE_HUD_FOV)
  third person : LivingEntityRenderer (rotY(180 - body), scale(-1,-1,1), avatar scale 0.9375,
                 T(0, -1.501, 0)), HumanoidModel.translateToHand (right arm pivot (-5, 2, 0),
                 ITEM pose xRot = -pi/10), ItemInHandLayer (rotX -90, rotY 180, T(1, 2, -10)/16),
                 then ItemTransform.apply
  head         : CustomHeadLayer.translateToHead  T(0, -0.25, 0), rotY 180, scale(0.625, -0.625, -0.625)
  ItemTransform.apply = T(translation) * Rx*Ry*Rz(rotation) * S(scale) * T(-0.5, -0.5, -0.5)
Lighting imitates the entity item lighting (two fixed lights, 0.4 ambient + 0.6 diffuse).
"""
import json
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import heldkit as hk

L0 = hk.vnorm((0.2, 1.0, -0.7))
L1 = hk.vnorm((-0.2, 1.0, 0.7))


# ----------------------------------------------------------------------------- matrices
def M_T(x, y, z):
    m = np.eye(4)
    m[:3, 3] = (x, y, z)
    return m


def M_R(R3):
    m = np.eye(4)
    m[:3, :3] = R3
    return m


def M_S(x, y=None, z=None):
    y = x if y is None else y
    z = x if z is None else z
    return np.diag([x, y, z, 1.0])


def item_transform(d):
    if d is None:
        return M_T(-0.5, -0.5, -0.5)
    t = np.asarray(d.get("translation", [0, 0, 0]), float) / 16.0
    r = d.get("rotation", [0, 0, 0])
    s = d.get("scale", [1, 1, 1])
    m = M_T(*t) @ M_R(hk.transform_matrix(*r)) @ M_S(*s)
    rr = d.get("right_rotation")
    if rr:
        m = m @ M_R(hk.transform_matrix(*rr))
    return m @ M_T(-0.5, -0.5, -0.5)


def entity_matrix(body_yaw=0.0):
    return (M_R(hk.Ry(180 - body_yaw)) @ M_S(-1, -1, 1) @ M_S(0.9375) @ M_T(0, -1.501, 0))


ARM_X = -18.0      # HumanoidModel ITEM pose: xRot = xRot * 0.5 - pi/10


def third_person_matrix(display, body_yaw=0.0):
    return (entity_matrix(body_yaw) @ M_T(-5 / 16, 2 / 16, 0) @ M_R(hk.Rx(ARM_X))
            @ M_R(hk.Rx(-90)) @ M_R(hk.Ry(180)) @ M_T(1 / 16, 2 / 16, -10 / 16)
            @ item_transform(display.get("thirdperson_righthand")))


def first_person_matrix(display):
    return M_T(0.56, -0.52, -0.72) @ item_transform(display.get("firstperson_righthand"))


def head_matrix(display, body_yaw=0.0):
    return (entity_matrix(body_yaw) @ M_T(0, -0.25, 0) @ M_R(hk.Ry(180)) @ M_S(0.625, -0.625, -0.625)
            @ item_transform(display.get("head")))


# player silhouette boxes (model pixels, y down): (pivot, lo, hi, xrot)
PLAYER = {
    "head": ((0, 0, 0), (-4, -8, -4), (4, 0, 4), 0),
    "body": ((0, 0, 0), (-4, 0, -2), (4, 12, 2), 0),
    "right_arm": ((-5, 2, 0), (-3, -2, -2), (1, 10, 2), ARM_X),
    "left_arm": ((5, 2, 0), (-1, -2, -2), (3, 10, 2), 0),
    "right_leg": ((-1.9, 12, 0), (-2, 0, -2), (2, 12, 2), 0),
    "left_leg": ((1.9, 12, 0), (-2, 0, -2), (2, 12, 2), 0),
}
PLAYER_COL = {"head": (120, 110, 104), "body": (70, 74, 84), "right_arm": (96, 100, 110),
              "left_arm": (88, 92, 102), "right_leg": (56, 60, 70), "left_leg": (52, 56, 66)}


# ----------------------------------------------------------------------------- loading
def box_quads(lo, hi):
    out = []
    for d, (n, corner, ud, vd, (ua, va)) in hk.FACES.items():
        size = np.asarray(hi, float) - np.asarray(lo, float)
        c = np.array(corner(lo, hi), float)
        U = np.asarray(ud, float) * size[ua]
        V = np.asarray(vd, float) * size[va]
        out.append((d, np.array([c, c + U, c + U + V, c + V]), np.asarray(n, float)))
    return out


def load_model(item_id, frame=0):
    """Quads of the written model. Every face is drawn with its own texture (#tex, an animated #fx strip, a
    cutout #fire sheet ...): the textures, at animation frame `frame`, sit side by side in one array and each
    face's UVs are shifted onto its own texture."""
    with open(os.path.join(hk.MODEL_DIR, item_id + "_held.json")) as f:
        m = json.load(f)
    tex = np.asarray(Image.open(os.path.join(hk.TEX_DIR, item_id + ".png")).convert("RGBA"))
    T = tex.shape[0]
    offset = {"tex": 0}
    extra = [tex]
    x = tex.shape[1]
    for key, ref in m["textures"].items():
        if key in offset or key == "particle":
            continue
        img = hk.texture_rgba(ref, frame)
        if img is None:
            continue
        if img.shape[0] != T:        # face UVs are 0..16 of each texture: bring it to the atlas's size
            img = np.asarray(Image.fromarray(img, "RGBA").resize((img.shape[1] * T // img.shape[0], T),
                                                                 Image.NEAREST))
        offset[key] = x
        extra.append(img)
        x += img.shape[1]
    if len(extra) > 1:
        tex = np.concatenate(extra, 1)
    quads = []
    for e in m["elements"]:
        lo, hi = np.asarray(e["from"], float), np.asarray(e["to"], float)
        R = np.eye(3)
        o = np.zeros(3)
        if "rotation" in e:
            r = e["rotation"]
            o = np.asarray(r["origin"], float)
            if "axis" in r:
                ax = {"x": hk.Rx, "y": hk.Ry, "z": hk.Rz}[r["axis"]]
                R = ax(r["angle"])
            else:
                R = hk.element_matrix(r.get("x", 0), r.get("y", 0), r.get("z", 0))
        for d, P, n in box_quads(lo, hi):
            if d not in e["faces"]:
                continue
            u0, v0, u1, v1 = e["faces"][d]["uv"]
            S = T / 16.0
            off = offset.get(e["faces"][d]["texture"][1:], 0)
            uv = np.array([[u0, v0], [u1, v0], [u1, v1], [u0, v1]]) * S + [off, 0]
            rect = (int(round(min(u0, u1) * S)) + off, int(round(min(v0, v1) * S)),
                    int(round(max(u0, u1) * S)) + off, int(round(max(v0, v1) * S)))
            Pm = (P - o) @ R.T + o
            quads.append({"P": Pm / 16.0, "uv": uv, "rect": rect, "n": R @ n})
    return m, tex, quads


# ----------------------------------------------------------------------------- raster
class Canvas:
    def __init__(self, W, H, bg):
        self.W, self.H = W, H
        self.col = np.zeros((H, W, 3), float)
        self.col[:] = bg if not callable(bg) else 0
        if callable(bg):
            bg(self.col)
        self.z = np.full((H, W), np.inf)
        self.item_mask = np.zeros((H, W), bool)
        self.clipped = 0

    def draw(self, quads, M, cam, tex=None, flat=None, lights=(L0, L1), is_item=True):
        """quads: list of dicts (P in block units). M: 4x4 model->world. cam: Camera."""
        Ml = M[:3, :3]
        Nm = np.linalg.inv(Ml).T
        for q in quads:
            Pw = q["P"] @ Ml.T + M[:3, 3]
            nw = hk.vnorm(Nm @ q["n"])
            Pc = Pw @ cam.R.T + cam.t
            nc = hk.vnorm(cam.R @ nw)
            # back-face cull
            if cam.persp:
                if np.dot(nc, Pc.mean(0)) >= 0:
                    continue
            elif nc[2] <= 0:
                continue
            shade = min(1.0, 0.4 + 0.6 * (max(0, float(np.dot(nw, lights[0]))) + max(0, float(np.dot(nw, lights[1])))))
            scr = cam.project(Pc)
            if scr is None:
                self.clipped += 1
                continue
            for tri in ((0, 1, 2), (0, 2, 3)):
                self._tri(scr[list(tri)], q["uv"][list(tri)] if tex is not None else None,
                          q.get("rect"), tex, flat if flat is not None else q.get("col"), shade, is_item)

    def _tri(self, S, uv, rect, tex, flat, shade, is_item):
        xs, ys, ws, ds = S[:, 0], S[:, 1], S[:, 2], S[:, 3]
        x0 = max(int(math.floor(xs.min())), 0)
        x1 = min(int(math.ceil(xs.max())), self.W - 1)
        y0 = max(int(math.floor(ys.min())), 0)
        y1 = min(int(math.ceil(ys.max())), self.H - 1)
        if x1 < x0 or y1 < y0:
            return
        area = (xs[1] - xs[0]) * (ys[2] - ys[0]) - (xs[2] - xs[0]) * (ys[1] - ys[0])
        if abs(area) < 1e-9:
            return
        px, py = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        b0 = ((xs[1] - px) * (ys[2] - py) - (xs[2] - px) * (ys[1] - py)) / area
        b1 = ((xs[2] - px) * (ys[0] - py) - (xs[0] - px) * (ys[2] - py)) / area
        b2 = 1 - b0 - b1
        inside = (b0 >= -1e-6) & (b1 >= -1e-6) & (b2 >= -1e-6)
        if not inside.any():
            return
        iw = b0 / ws[0] + b1 / ws[1] + b2 / ws[2]
        depth = (b0 * ds[0] / ws[0] + b1 * ds[1] / ws[1] + b2 * ds[2] / ws[2]) / iw
        sub = self.z[y0:y1 + 1, x0:x1 + 1]
        ok = inside & (depth < sub)
        if not ok.any():
            return
        if uv is not None:
            u = (b0 * uv[0, 0] / ws[0] + b1 * uv[1, 0] / ws[1] + b2 * uv[2, 0] / ws[2]) / iw
            v = (b0 * uv[0, 1] / ws[0] + b1 * uv[1, 1] / ws[1] + b2 * uv[2, 1] / ws[2]) / iw
            rx0, ry0, rx1, ry1 = rect
            ui = np.clip(np.floor(u).astype(int), rx0, max(rx0, rx1 - 1))
            vi = np.clip(np.floor(v).astype(int), ry0, max(ry0, ry1 - 1))
            c4 = tex[vi, ui]
            c = c4[..., :3].astype(float)
            ok &= c4[..., 3] >= 128          # cutout, like the item render types
            if not ok.any():
                return
        else:
            c = np.broadcast_to(np.asarray(flat, float), sub.shape + (3,))
        sub[ok] = depth[ok]
        self.col[y0:y1 + 1, x0:x1 + 1][ok] = c[ok] * shade
        if is_item:
            self.item_mask[y0:y1 + 1, x0:x1 + 1][ok] = True
        else:
            self.item_mask[y0:y1 + 1, x0:x1 + 1][ok] = False

    def image(self):
        return Image.fromarray(np.clip(self.col, 0, 255).astype(np.uint8), "RGB")


class Camera:
    """R, t: world -> camera (camera looks down -Z, +Y up)."""

    def __init__(self, W, H, R=None, t=(0, 0, 0), persp=False, fov=70.0, scale=200.0, center=None):
        self.W, self.H = W, H
        self.R = np.eye(3) if R is None else R
        self.t = np.asarray(t, float)
        self.persp = persp
        self.f = 1.0 / math.tan(math.radians(fov) / 2)
        self.scale = scale
        self.center = center or (W / 2, H / 2)

    def project(self, Pc):
        """-> (N, 4): screen x, screen y, perspective w, depth (smaller = nearer)."""
        if self.persp:
            zc = -Pc[:, 2]
            if (zc < 0.05).any():
                return None
            xn = self.f * (self.H / self.W) * Pc[:, 0] / zc
            yn = self.f * Pc[:, 1] / zc
            return np.stack([(xn + 1) / 2 * self.W, (1 - yn) / 2 * self.H, zc, zc], 1)
        n = len(Pc)
        return np.stack([self.center[0] + Pc[:, 0] * self.scale,
                         self.center[1] - Pc[:, 1] * self.scale, np.ones(n), 100.0 - Pc[:, 2]], 1)


# ----------------------------------------------------------------------------- panels
def sky(col):
    H = col.shape[0]
    for y in range(H):
        t = y / H
        if t < 0.55:
            c = np.array([120, 166, 255]) * (1 - t) + np.array([188, 214, 255]) * t
        else:
            c = np.array([98, 140, 70]) * (1.2 - t) + np.array([70, 104, 50]) * (t - 0.2)
        col[y] = c


VANILLA_SWORD = os.path.join(hk.MODSRC, "..", "References", "ModdingDocs", "minecraft-sources-26.3",
                             "assets", "minecraft", "textures", "item", "diamond_sword.png")
VANILLA_HANDHELD_DISPLAY = {
    "thirdperson_righthand": {"rotation": [0, -90, 55], "translation": [0, 4.0, 0.5], "scale": [0.85] * 3},
    "firstperson_righthand": {"rotation": [0, -90, 25], "translation": [1.13, 3.2, 1.13], "scale": [0.68] * 3},
}


def vanilla_sword():
    """The vanilla diamond sword as a flat card (front and back face; enough for a scale reference)."""
    tex = np.asarray(Image.open(VANILLA_SWORD).convert("RGBA"))
    k = tex.shape[0] / 16.0
    quads = []
    for z, n in ((8.5, (0, 0, 1)), (7.5, (0, 0, -1))):
        if n[2] > 0:
            P = np.array([[0, 16, z], [16, 16, z], [16, 0, z], [0, 0, z]], float) / 16
            uv = np.array([[0, 0], [16, 0], [16, 16], [0, 16]], float) * k
        else:
            P = np.array([[16, 16, z], [0, 16, z], [0, 0, z], [16, 0, z]], float) / 16
            uv = np.array([[16, 0], [0, 0], [0, 16], [16, 16]], float) * k
        quads.append({"P": P, "uv": uv, "rect": (0, 0, tex.shape[1], tex.shape[0]), "n": np.array(n, float)})
    return tex, quads


def player_quads():
    out = []
    for name, (pv, lo, hi, xr) in PLAYER.items():
        m = M_T(*(np.asarray(pv, float) / 16)) @ M_R(hk.Rx(xr)) @ M_S(1 / 16)
        for d, P, n in box_quads(lo, hi):
            Pm = P @ m[:3, :3].T + m[:3, 3]
            out.append({"P": Pm, "n": hk.vnorm(m[:3, :3] @ n), "col": PLAYER_COL[name]})
    return out


def panel_first_person(m, tex, quads, W=960, H=540):
    cv = Canvas(W, H, sky)
    cam = Camera(W, H, persp=True)
    cv.draw(quads, first_person_matrix(m["display"]), cam, tex)
    img = cv.image()
    d = ImageDraw.Draw(img)
    cx, cy = W // 2, H // 2
    d.line([cx - 9, cy, cx + 9, cy], fill=(255, 255, 255), width=2)
    d.line([cx, cy - 9, cx, cy + 9], fill=(255, 255, 255), width=2)
    # crosshair keep-clear zone: radius 15% of the screen height
    r = int(0.15 * H)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(255, 255, 0))
    # hotbar at GUI scale 3 for 1080p shown at half size (182x22 gui px)
    hw, hh = int(182 * 1.5), int(22 * 1.5)
    d.rectangle([cx - hw // 2, H - hh - 2, cx + hw // 2, H - 2], outline=(30, 30, 30), width=2)
    yy, xx = np.mgrid[0:H, 0:W]
    zone = (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r
    cover_zone = float((cv.item_mask & zone).sum()) / zone.sum()
    cover_all = float(cv.item_mask.mean())
    return img, {"zone": cover_zone, "screen": cover_all, "clipped": cv.clipped}


def panel_third_person(m, tex, quads, W=540, H=540, pp=170.0, cx=0.42, note=True):
    """Side view from the player's right, orthographic. pp = pixels per block."""
    cv = Canvas(W, H, (196, 204, 214))
    # camera on -X looking +X: camera basis rows = right(+Z), up(+Y), back(-X)
    R = np.array([[0, 0, 1], [0, 1, 0], [-1, 0, 0]], float)
    cam = Camera(W, H, R, t=(0, 0, 0), scale=pp, center=(W * cx, H * 0.86))
    cv.draw(player_quads(), entity_matrix(0), cam, None, is_item=False)
    cv.draw(quads, third_person_matrix(m["display"]), cam, tex)
    # reference: a second player 1.1 blocks behind holding a vanilla diamond sword
    off = M_T(0.6, 0, -1.1)
    ghost = [dict(q, col=tuple(int(c * 0.55 + 196 * 0.45) for c in q["col"])) for q in player_quads()]
    cv.draw(ghost, off @ entity_matrix(0), cam, None, is_item=False)
    vt, vq = vanilla_sword()
    cv.draw(vq, off @ third_person_matrix(VANILLA_HANDHELD_DISPLAY), cam, vt, is_item=False)
    img = cv.image()
    d = ImageDraw.Draw(img)
    if note:
        d.text((8, H - 24), "left, faded: vanilla diamond sword for scale", fill=(60, 60, 60), font=font(15))
    gy = int(H * 0.86)
    d.line([0, gy, W, gy], fill=(90, 96, 104), width=2)
    for k in range(4):         # one-block ticks
        y = gy - int(k * pp)
        d.line([4, y, 14, y], fill=(60, 60, 60), width=2)
    return img


def panel_close(m, tex, quads, W=960, H=540, yaw=35.0, pitch=-20.0, roll=-48.0):
    """Three-quarter close-up of the model alone, fitted to the frame."""
    R = hk.Rz(roll) @ hk.Rx(-pitch) @ hk.Ry(yaw)
    pts = np.concatenate([q["P"] for q in quads]) @ R.T
    lo, hi = pts.min(0), pts.max(0)
    span = max((hi[0] - lo[0]) / (W * 0.9), (hi[1] - lo[1]) / (H * 0.82))
    sc = 1.0 / span
    ctr = (lo + hi) / 2
    cam = Camera(W, H, R, t=(-ctr[0], -ctr[1], 0), scale=sc, center=(W / 2, H / 2 + 15))
    cv = Canvas(W, H, (52, 56, 64))
    world_lights = (hk.vnorm(R.T @ hk.vnorm((-0.3, 0.6, 0.75))), hk.vnorm(R.T @ hk.vnorm((0.4, 0.2, 0.6))))
    cv.draw(quads, np.eye(4), cam, tex, lights=world_lights)
    return cv.image()


def panel_head(m, tex, quads, W=540, H=540):
    """Player wearing the item on the head, front three-quarter, zoomed on the head."""
    cv = Canvas(W, H, (196, 204, 214))
    R = hk.Rx(10) @ hk.Ry(-32)     # camera in front of the player (who faces +Z), a bit to the side
    cam = Camera(W, H, R, t=(0, 0, 0), scale=620, center=(W / 2, H / 2))
    # centre on the head (world y ~ 1.62)
    cam.t = -(R @ np.array([0, 1.6, 0]))
    cv.draw(player_quads(), entity_matrix(0), cam, None, is_item=False)
    cv.draw(quads, head_matrix(m["display"]), cam, tex)
    return cv.image()


def panel_sprite(item_id, W=540, H=540):
    img = Image.new("RGB", (W, H), (139, 139, 139))
    sp = Image.open(os.path.join(hk.SPRITE_DIR, item_id + ".png")).convert("RGBA")
    k = 12
    big = sp.resize((sp.width * k, sp.height * k), Image.NEAREST)
    img.paste(big, ((W - big.width) // 2, (H - big.height) // 2 + 10), big)
    return img


def font(size):
    for name in ("arialbd.ttf", "arial.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def label(img, text, sz=20):
    d = ImageDraw.Draw(img)
    f = font(sz)
    d.rectangle([0, 0, img.width, sz + 10], fill=(20, 20, 24))
    d.text((8, 4), text, fill=(240, 240, 240), font=f)


def sheet(item_id, extra_head=False, close=(35.0, -20.0, -48.0), length=None):
    m, tex, quads = load_model(item_id)
    fp, stats = panel_first_person(m, tex, quads)
    tp = panel_third_person(m, tex, quads)
    cl = panel_close(m, tex, quads, yaw=close[0], pitch=close[1], roll=close[2])
    sp = panel_sprite(item_id)
    label(fp, "first person, right hand (16:9, FOV 70)   item covers %.1f%% of screen, %.1f%% of the "
              "yellow crosshair zone%s" % (100 * stats["screen"], 100 * stats["zone"],
                                           "  NEAR-CLIPPED!" if stats["clipped"] else ""))
    label(tp, "third person, side (ticks = 1 block)")
    label(cl, "three-quarter close-up")
    label(sp, "inventory sprite (32x32)")
    W = fp.width + tp.width
    H = fp.height + cl.height + 40
    out = Image.new("RGB", (W, H), (24, 24, 28))
    d = ImageDraw.Draw(out)
    n = len(m["elements"])
    texsz = tex.shape[0]
    d.text((10, 8), "%s   %d elements   texture %dx%d%s" % (item_id, n, texsz, texsz,
                                                        ("   third person length %.2f m (player 1.8 m)" % length)
                                                        if length else ""),
           fill=(255, 255, 255), font=font(22))
    out.paste(fp, (0, 40))
    out.paste(tp, (fp.width, 40))
    out.paste(cl, (0, 40 + fp.height))
    if extra_head:
        hd = panel_head(m, tex, quads)
        label(hd, "worn (head slot), front three-quarter")
        # sprite goes small into the corner of the head panel
        sps = sp.resize((180, 180), Image.NEAREST)
        hd.paste(sps, (hd.width - 186, hd.height - 186))
        out.paste(hd, (fp.width, 40 + fp.height))
    else:
        out.paste(sp, (fp.width, 40 + fp.height))
    os.makedirs(hk.PREVIEW_DIR, exist_ok=True)
    path = os.path.join(hk.PREVIEW_DIR, item_id + ".png")
    out.save(path)
    return path, stats, n


def contact(paths, out_path):
    ims = [Image.open(p) for p in paths]
    w = ims[0].width // 2
    h = ims[0].height // 2
    cols = 2
    rows = (len(ims) + 1) // 2
    sheet_ = Image.new("RGB", (w * cols, h * rows), (24, 24, 28))
    for i, im in enumerate(ims):
        sheet_.paste(im.resize((w, h), Image.LANCZOS), ((i % cols) * w, (i // cols) * h))
    sheet_.save(out_path)


# ----------------------------------------------------------------------------- overview sheets
SHEETS_DIR = os.path.join(hk.MODSRC, "..", "Design", "sheets")
PER_PAGE = 10


def overview_tile(item_id, W=1000, H=430):
    """One item: third person beside the player (true scale, vanilla sword ghost) and a close-up."""
    m, tex, quads = load_model(item_id)
    tp = panel_third_person(m, tex, quads, W=520, H=H - 30, pp=125.0, cx=0.36, note=False)
    try:
        import importlib
        yaw, pitch, roll = getattr(importlib.import_module("held_" + item_id), "CLOSE_VIEW", (35.0, -20.0, -48.0))
    except ImportError:
        yaw, pitch, roll = 35.0, -20.0, -48.0
    cl = panel_close(m, tex, quads, W=W - 520, H=H - 30, yaw=yaw, pitch=pitch, roll=roll)
    out = Image.new("RGB", (W, H), (24, 24, 28))
    out.paste(tp, (0, 30))
    out.paste(cl, (520, 30))
    d = ImageDraw.Draw(out)
    L = hk.LENGTHS.get(item_id)
    d.text((8, 5), "%s%s   %d elements" % (item_id, ("   %.2f m" % L) if L else "", len(m["elements"])),
           fill=(255, 255, 255), font=font(20))
    return out


def before_after(pairs, W=1000):
    """Rows of (title, before_png, after_png): the old and new per-item preview sheets side by side."""
    rows = []
    for title, a, b in pairs:
        if not (os.path.exists(a) and os.path.exists(b)):
            continue
        ia, ib = Image.open(a), Image.open(b)
        w = W
        h = int(ia.height * (w / ia.width))
        row = Image.new("RGB", (2 * w, h + 34), (24, 24, 28))
        row.paste(ia.resize((w, h), Image.LANCZOS), (0, 34))
        row.paste(ib.resize((w, int(ib.height * (w / ib.width))), Image.LANCZOS), (w, 34))
        d = ImageDraw.Draw(row)
        d.text((8, 6), title + "  BEFORE", fill=(255, 200, 120), font=font(22))
        d.text((w + 8, 6), title + "  AFTER", fill=(140, 255, 160), font=font(22))
        rows.append(row)
    return rows


def overview(ids, cols=2):
    """Design/sheets/held_swords.png (+ _2, _3 ...): page 1 opens with the before/after rows."""
    os.makedirs(SHEETS_DIR, exist_ok=True)
    before = os.path.join(hk.PREVIEW_DIR, "_before")
    head = before_after([(i, os.path.join(before, i + ".png"), os.path.join(hk.PREVIEW_DIR, i + ".png"))
                         for i in ("zangetsu", "hollow_mask")])
    tiles = [overview_tile(i) for i in ids]
    first = PER_PAGE - 4 if head else PER_PAGE          # tiles on page 1 (the before/after rows take room)
    pages = [tiles[:first]] + [tiles[k:k + PER_PAGE] for k in range(first, len(tiles), PER_PAGE)]
    pages = [p for p in pages if p]
    out = []
    for pi, tl in enumerate(pages):
        rows = (len(tl) + cols - 1) // cols
        tw, th = tl[0].size
        extra = head if pi == 0 else []
        sheet_ = Image.new("RGB", (tw * cols, th * rows + sum(r.height for r in extra)), (24, 24, 28))
        y = 0
        for r in extra:
            sheet_.paste(r, (0, y))
            y += r.height
        for i, t in enumerate(tl):
            sheet_.paste(t, ((i % cols) * tw, y + (i // cols) * th))
        name = "held_swords.png" if pi == 0 else "held_swords_%d.png" % (pi + 1)
        p = os.path.join(SHEETS_DIR, name)
        sheet_.save(p)
        out.append(p)
    k = len(pages) + 1
    while os.path.exists(os.path.join(SHEETS_DIR, "held_swords_%d.png" % k)):
        os.remove(os.path.join(SHEETS_DIR, "held_swords_%d.png" % k))
        k += 1
    print("overview:", ", ".join(os.path.basename(p) for p in out))
    return out
