"""benihime: Urahara's Shikai "Awaken" - a sleek straight sword: black blade, silver edge, a slanted razor point;
the gold U-shaped guard with crimson petal inlays and a flower boss rising beside the blade; a black-wrapped hilt
that bends forward at the end, a pommel of three overlapping rings, the red cord wrapped three times with a
three-loop bow and a paper streamer, and the crimson tassel. 1.0 m. Shape in benihime_parts.py. No glow."""
import heldkit as hk
import benihime_parts as bp

ID = "benihime"
CLOSE_VIEW = (30.0, -22.0, -46.0)


def build():
    m = hk.HeldModel(ID, 128)
    grip, span, _ = bp.build(m, bp.blade_mats())
    hk.sword_display(m, grip, span=span)
    return m
