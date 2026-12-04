package com.bleachmod.entity;

import java.util.function.ToDoubleBiFunction;

import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;

/**
 * Hook points the entity lane offers other lanes, so they never import each other's classes. The multipliers are
 * plain function fields: the owning lane sets them once at start-up (server side); the defaults change nothing.
 */
public final class EntityHooks {
    /**
     * Multiplier on the Kan a Hollow drops when this player kills it (e.g. the World lane's Hollow tide: x2). Applied
     * after the first-kill x3. Args: the killer, the Hollow.
     */
    public static volatile ToDoubleBiFunction<Player, LivingEntity> kanMultiplier = (player, hollow) -> 1.0;

    /**
     * Multiplier on the spirit XP of a Hollow kill (e.g. the World lane's Hueco Mundo hunting ground: x1.25). Applied to
     * the normal kill XP and to the first-kill bonus. Args: the player, the Hollow.
     */
    public static volatile ToDoubleBiFunction<Player, LivingEntity> xpMultiplier = (player, hollow) -> 1.0;

    private EntityHooks() {
    }

    /**
     * True while this player's mod soul stands in their body ("Unbound", Design/Expansion.md section 18): Systems should
     * multiply Reiatsu regeneration by {@link #unboundRegenMultiplier} and Combat the Shunpo cooldown by
     * {@link #unboundShunpoCooldownMultiplier}. Server side.
     */
    public static boolean unbound(Player player) {
        return ModSouls.unbound(player);
    }

    /** Reiatsu regeneration multiplier: 2 while Unbound, else 1. */
    public static float unboundRegenMultiplier(Player player) {
        return unbound(player) ? CompanionStats.UNBOUND_REGEN : 1f;
    }

    /** Shunpo cooldown multiplier: 0.7 while Unbound, else 1. */
    public static float unboundShunpoCooldownMultiplier(Player player) {
        return unbound(player) ? CompanionStats.UNBOUND_SHUNPO_COOLDOWN : 1f;
    }
}
