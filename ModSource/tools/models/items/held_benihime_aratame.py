"""benihime_aratame: Urahara's Bankai "Kannonbiraki Benihime Aratame" - the power to restructure whatever it
touches, which he uses to stitch wounds and paths together. The giant figure cannot be held, so the sword carries the
motif: Benihime's shape (benihime_parts.py) sewn up in glowing crimson thread - a seam with cross-stitches down
both flats of the black blade, three turns of thread bound round the blade above the guard, the U-guard's arms
stitched to the blade, cross-stitches over the guard bar, the guard's petals and flower turned crimson, and loose
thread ends trailing from the arms and a longer tassel. 1.0 m.

Glows (light_emission): the thread, stitches and seam 12, the crimson petals and flower 10."""
import heldkit as hk
import palettes as pl
import swordparts as sp
import setb_parts as sb
import benihime_parts as bp
from heldkit import F, Mat

ID = "benihime_aratame"
CLOSE_VIEW = (30.0, -22.0, -46.0)


def build():
    m = hk.HeldModel(ID, 128)
    thread = Mat("thread", sb.RED_THREAD, tone=1.4, noise=0.0, hl=0.8, rim=0.5, light=0.2, ao=0.0, emit=12)
    seam = Mat("seam", sb.RED_THREAD, tone=3.4, noise=0.0, hl=0.4, rim=0.3, light=0.2, ao=0.0, emit=12)
    flower = Mat("flower", pl.CRIMSON, tone=1.4, noise=0.0, hl=1.0, rim=0.6, light=0.25, emit=10)
    grip, span, lay = bp.build(m, bp.blade_mats(), tassel_len=1.45, flower_mat=flower,
                               cord_ramp=sb.RED_THREAD)
    base = lay["base"]
    W, T = bp.BLADE_W, bp.BLADE_T
    y0 = bp.BLADE0
    # the seam down the blade (both flats: the box runs through the blade) and its cross-stitches
    sx = -0.15
    m.box((sx - 0.07, y0 + 1.6, -T / 2 - 0.05), (sx + 0.07, y0 + 21.5, T / 2 + 0.05), seam, base, "seam")
    for i in range(8):
        y = y0 + 3.0 + i * 2.4
        for a in (38, -38):
            fr = base @ F((sx, y, 0), rz=a)
            m.box((-0.08, -0.6, -T / 2 - 0.09), (0.08, 0.6, T / 2 + 0.09), thread, fr, "stitch")
    # three turns of thread bound round the blade above the guard, each tilted like a wound binding
    for k, y in enumerate((y0 + 1.35, y0 + 2.0, y0 + 2.65)):
        fr = base @ F((0, y, 0), rz=10)
        hw, ht, t = W / 2 + 0.1, T / 2 + 0.1, 0.13
        m.box((-hw - t, -t, -ht - t), (hw + t, t, -ht), thread, fr, "binding")
        m.box((-hw - t, -t, ht), (hw + t, t, ht + t), thread, fr, "binding")
        m.box((-hw - t, -t, -ht), (-hw, t, ht), thread, fr, "binding")
        m.box((hw, -t, -ht), (hw + t, t, ht), thread, fr, "binding")
    # the guard arms stitched to the blade: a thread from each arm tip across to the blade's side
    for s, tip in zip((-1, 1), lay["guard_tips"]):
        p = tip.t
        q = base.p((s * (W / 2 - 0.1), bp.GUARD1 + 5.0, 0))
        d = q - p
        fr = hk.Frame(sp.basis_from(d), p)
        m.box((-0.08, 0, -0.08), (0.08, float((d @ d) ** 0.5), 0.08), thread, fr, "tie")
        # a loose end trailing from the arm, hanging toward +X (down when held)
        hang = hk.Frame(t=p) @ F(rz=100 + 18 * s)
        sp.ribbon(m, hang, [1.1, 1.0, 0.9, 0.8], 0.16, 0.12, 0.16, thread, bend=(14, 0, 0), wave=0, name="thread_end")
    # cross-stitches over the guard bar, both faces
    for x in (-1.2, 0.0, 1.2):
        if x == 0.0:
            continue
        for a in (40, -40):
            fr = base @ F((x, (bp.GUARD0 + bp.GUARD1) / 2, 0), rz=a)
            m.box((-0.08, -0.5, -0.64), (0.08, 0.5, 0.64), thread, fr, "bar_stitch")
    hk.sword_display(m, grip, span=span)
    return m
