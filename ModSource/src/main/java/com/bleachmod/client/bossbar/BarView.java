package com.bleachmod.client.bossbar;

import org.jspecify.annotations.Nullable;

import net.minecraft.resources.Identifier;

/**
 * Everything {@link BossBarRenderer} needs to draw one bar for one frame. Generic: plain values only.
 *
 * @param style        the look
 * @param name         name line (above the frame)
 * @param title        title line (under the frame): a rank, or the current phase's label
 * @param titleIsPhase true when {@code title} is a phase label (drawn in the accent colour)
 * @param progress     health share 0..1
 * @param ghost        damage ghost share 0..1 (at least {@code progress})
 * @param phase        current phase, 1-based
 * @param phases       number of phases (pips shown when more than one)
 * @param marks        health shares where later phases begin (notches), may be empty
 * @param flash        0..1 white flash over the bar (a phase has just begun)
 * @param released     draw the released frame (Bankai, Resurreccion, enraged): phase 2 and later
 * @param seconds      clock for the animated layers, in seconds (any steadily rising value)
 * @param badge        optional 16 x 16 context badge (Proving Pit gong, Hollow tide moon), or null
 */
public record BarView(BarStyle style, String name, String title, boolean titleIsPhase, float progress, float ghost, int phase,
        int phases, float[] marks, float flash, boolean released, float seconds, @Nullable Identifier badge) {
}
