package com.bleachmod.world;

import com.bleachmod.core.ModKeys;

import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;

/**
 * What the World lane tells other lanes about where a player stands (Design/Expansion.md 21.1 and 21.2). Plain static
 * calls with no side effects, safe on both sides; the numbers are in {@link WorldRules}.
 */
public final class WorldHooks {
    /** Reishi-dense air: Reiatsu regeneration multiplier (1.5 in Hueco Mundo, else 1). */
    public static float reiatsuRegenMultiplier(Player player) {
        return inHuecoMundo(player) ? WorldRules.HUECO_REIATSU_REGEN_MULTIPLIER : 1f;
    }

    /** Reishi-dense air: Quincy technique cost multiplier (0.8 in Hueco Mundo, else 1). */
    public static float quincyCostMultiplier(Player player) {
        return inHuecoMundo(player) ? WorldRules.HUECO_QUINCY_COST_MULTIPLIER : 1f;
    }

    /** The hunting ground: spirit XP multiplier for Hollow kills (1.25 in Hueco Mundo, else 1). */
    public static float hollowXpMultiplier(Player player) {
        return inHuecoMundo(player) ? WorldRules.HUECO_HOLLOW_XP_MULTIPLIER : 1f;
    }

    /** Whether a Hollow tide is running in this level (only ever in Hueco Mundo). Works on the client too. */
    public static boolean tideActive(Level level) {
        return HollowTide.active(level);
    }

    public static boolean inHuecoMundo(Player player) {
        return player != null && player.level().dimension() == ModKeys.HUECO_MUNDO;
    }

    private WorldHooks() {
    }
}
