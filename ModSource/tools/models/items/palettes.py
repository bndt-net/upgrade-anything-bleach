"""Shared palettes and materials for the held models. Colours extend the sprite palettes in
tools/textures/weapons.py and tools/textures/items.py (same hues, more shading steps)."""
import math

import numpy as np

import heldkit as hk
from heldkit import Mat, ramp

# ---- steels (sprite: STEEL eef3f7 / bcc6cf / 8b97a3, sealed: f1f5f8 ccd4db aab4be 838e9a)
STEEL = ramp("ffffff", "eef3f7", "d6dde3", "bcc6cf", "a3adb8", "8b97a3", "6c7682", "4e5660")
EDGE = ramp("ffffff", "f7fafc", "e6ecf1", "cfd7de", "b2bcc6", "8e98a2")
BRONZE = ramp("ffe6a8", "f0c070", "d8a050", "c08838", "9c6a26", "7a5018", "52340e")
GOLD = ramp("fff2a0", "f4cc40", "d8a82c", "c8961c", "a07412", "86600e", "5a3f08")
DARK = ramp("5a5048", "3e3630", "2a2420", "1a1614", "0e0c0a")
BLACK_STEEL = ramp("8e8e9c", "5a5a66", "3e3e48", "2c2c34", "1e1e24", "141418", "0c0c0e")
BLACKS = ramp("6a6a78", "44444e", "30303a", "24242c", "1a1a20", "121216", "0a0a0c")
SILVER = ramp("ffffff", "f2f4f6", "e2e6ea", "cbd1d7", "b4bcc4", "9aa2ab", "8a929c", "6a727c")
CLOTH = ramp("ffffff", "f6f6f0", "e6e6dc", "dadad0", "c0c0b4", "a4a49a", "84847a")
CREAM = ramp("fff6e0", "efe2c4", "e2d2b0", "c8b48e", "a8946e", "86744f")
RED_CORD = ramp("e08a6a", "c4664a", "b4573c", "963c26", "84321f", "5e2216", "3a120a")
TZ_CORD = ramp("4a4a54", "34343c", "26262c", "1e1e23", "161619", "111114", "0a0a0c")
TZ_RED = ramp("f04a54", "d02a34", "a81e28", "7a141c", "520c12")
HYO_WRAP = ramp("c8f6ff", "8ae6f4", "5ccce4", "3cb4d0", "2a96b4", "1e7896", "145a72")
HYO_SAME = ramp("ffffff", "eaffff", "c8eef6", "a2d6e4")
ICE = ramp("ffffff", "eefbff", "d6f4fc", "b8e8f6", "9edcf0", "7cc4e2", "5eaed0", "3a7ea8")
RENJI_WRAP = ramp("ff7a64", "f04a3a", "d83026", "c0201e", "9a1614", "74100e", "4a0a08")
THREAD = ramp("a83030", "7a1e1e", "5a1414", "3a0c0c")
BONE = ramp("ffffff", "f8f6f0", "efece4", "e2ded4", "d2cdc2", "bdb7ab", "a9a397", "857f73", "5e5950")
MASK_RED = ramp("ff6a5a", "f04a3c", "e03430", "d22626", "bc1e1e", "a81818", "8c1414", "781010", "540a0a")
VOID = ramp("3a3030", "241c1c", "160f10", "0c0808", "050304")


def frac_across(P, el, axis=0):
    """0..1 position of points across the element's own (unrotated) box on `axis`."""
    q = el.to_local(P)
    span = max(1e-6, el.hi[axis] - el.lo[axis])
    return (q[:, axis] - el.lo[axis]) / span


def angle_about_y(P, cx=8.0, cz=8.0):
    return np.arctan2(P[:, 2] - cz, P[:, 0] - cx)


# ---- patterns
def hamon(amp=0.16, freq=1.25, base=0.42):
    """Misty white hardened zone along the edge side of an edge-bevel strip, wavy boundary."""
    def f(P, n, el, d):
        x = frac_across(P, el, 0)
        y = el.to_local(P)[:, 1]
        line = base + amp * np.sin(y * freq) + 0.07 * np.sin(y * 3.3 + 1.0)
        alt = (x > line).astype(int)
        dt = np.where(np.abs(x - line) < 0.1, -0.6, 0.0)
        return dt, alt
    return f


def wrap_core(pitch, ring0, y0, y1, window_w=0.75, cx=8.0, cz=8.0):
    """Hilt core under the cord: cord colour with diamond windows (alt ramp = same / ray skin)
    midway between the raised rings (ring centres at ring0 + i * pitch)."""
    def f(P, n, el, d):
        y = P[:, 1]
        k = (y - ring0) / pitch
        dy = np.abs((k % 1.0) - 0.0)
        dy = np.minimum(dy, 1 - dy)            # 0 at ring centres, 0.5 midway
        a = angle_about_y(P, cx, cz)
        fa = (a / (math.pi / 2)) % 1.0
        q = np.minimum(fa, 1 - fa) * 2          # 0 on the four axis-facing sides, 1 on diagonals
        diamond = (0.5 - dy) / 0.32 + q / window_w < 1.0
        inside = (y > y0 + 0.05) & (y < y1 - 0.05)
        alt = (diamond & inside).astype(int)
        dt = np.where(alt == 1, 0.0, 0.25 * np.sin(k * math.pi * 4 + a * 2) ** 2)
        return dt, alt
    return f


def cord_twist(cx=8.0, cz=8.0, k=2.4):
    """Raised wrap ring: diagonal twist lines."""
    def f(P, n, el, d):
        a = angle_about_y(P, cx, cz)
        v = (P[:, 1] * k + a * 0.9) % 1.0
        return np.where(v < 0.28, 1.1, np.where(v > 0.8, -0.5, 0.0)), None
    return f


def bands_along_y(period, duty, dark=0.9):
    def f(P, n, el, d):
        v = (P[:, 1] / period) % 1.0
        return np.where(v < duty, dark, 0.0), None
    return f
