package com.bleachmod.client.bossbar;

import net.minecraft.resources.Identifier;

/**
 * One boss's look, for {@link BossBarRenderer}: a frame family, the boss's picture atlas and the fill colours.
 * Generic: nothing here knows about any mod's bosses.
 *
 * @param skin       frame family (colours and motion)
 * @param atlas      the boss's atlas: {@link BossBarRenderer#ATLAS_ROWS} rows of {@link BossBarRenderer#FRAME_W} x
 *                   {@link BossBarRenderer#FRAME_H} (back, front, glow, the same released, fill pattern, damage stages,
 *                   motif animation frames; see {@link BossBarRenderer})
 * @param fillTop    0xRRGGBB, top row of the health fill (the bar is a vertical gradient)
 * @param fillBottom 0xRRGGBB, bottom row of the health fill
 * @param ghostArgb  damage ghost colour, or 0 for the skin's own (use it when the fill is as pale as the ghost)
 */
public record BarStyle(BarSkin skin, Identifier atlas, int fillTop, int fillBottom, int ghostArgb) {
    /** The colour of phase labels and lit pips: the brighter fill colour. */
    public int accent() {
        return this.fillTop;
    }
}
