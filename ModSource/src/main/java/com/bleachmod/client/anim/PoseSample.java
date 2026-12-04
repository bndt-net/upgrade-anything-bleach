package com.bleachmod.client.anim;

/**
 * One player's pose for one frame: the {@link PoseTable#SIZE} numbers in the table's terms, and how strongly they
 * replace the walk (0 = not at all, 1 = fully). {@code ownsSwing}: the vanilla attack swing is left out (a melee cut
 * or a pose is drawing the arm instead).
 */
record PoseSample(float[] v, float weight, boolean ownsSwing) {
}
