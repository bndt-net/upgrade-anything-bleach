package com.bleachmod.compat.arsenal;

import com.bleachmod.progression.Progression;

import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.monster.Enemy;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;

/**
 * Spirit XP for the pack's own enemies (pack audit 2026-12-04): Upgrade Arsenal pays its players renown for a Hollow,
 * so a Reiatsu player is paid spirit XP for a curse, a Chimera Ant or a Titan. Since 2026-12-05 every hostile mob of
 * any other namespace counts too (vanilla and the rest of the pack); Bleach's own enemies pay their own reward. The amount goes by the mob's BASE max health (before the pack's
 * scaling adds to it), on the Hollow ladder of {@code Progression.xpForTier}; the weakest band and the strongest pay
 * less than a Hollow of that class would, so the mod's own enemies stay the better source. Server only.
 */
final class PackKillXp {
    /** Bleach's own enemies (Hollows, captains, Espada) are paid by their own reward, never here. */
    private static final String OWN_NAMESPACE = "bleachmod";

    // The one table of this class. Base max health from (inclusive) -> spirit XP.
    /** Below this base health a kill pays {@link #XP_SMALL}. */
    static final double TIER1_HEALTH = 40;
    static final double TIER2_HEALTH = 120;
    static final double TIER3_HEALTH = 300;
    static final double BOSS_HEALTH = 800;
    /** A grunt of the pack: under half of a common Hollow (25). */
    static final int XP_SMALL = 10;
    /** Share of a Vasto Lorde's XP (1500) for a pack boss, which can be fought again and again. */
    static final float BOSS_SHARE = 0.5f;

    /** Normal-priority listener; Titans are paid by {@code ArsenalBridge.onTitanDeath} (their death is cancelled). */
    static void onDeath(LivingDeathEvent event) {
        if (!ArsenalBridge.titan.test(event.getEntity()) && event.getSource().getEntity() instanceof ServerPlayer player) {
            award(player, event.getEntity());
        }
    }

    /** Pays one kill of a pack enemy. Server only. */
    static void award(ServerPlayer player, LivingEntity dead) {
        if (dead.level().isClientSide() || !(dead instanceof Enemy)) {
            return;
        }
        Identifier id = BuiltInRegistries.ENTITY_TYPE.getKey(dead.getType());
        // Every hostile mob of every mod and vanilla pays (owner, 2026-12-05); Bleach's own enemies pay their own reward.
        if (id == null || OWN_NAMESPACE.equals(id.getNamespace())) {
            return;
        }
        Progression.awardXp(player, xpFor(dead.getAttributeBaseValue(Attributes.MAX_HEALTH)));
    }

    static int xpFor(double baseHealth) {
        if (baseHealth >= BOSS_HEALTH) {
            return Math.round(Progression.xpForTier(4) * BOSS_SHARE);
        }
        if (baseHealth >= TIER3_HEALTH) {
            return Progression.xpForTier(3);
        }
        if (baseHealth >= TIER2_HEALTH) {
            return Progression.xpForTier(2);
        }
        return baseHealth >= TIER1_HEALTH ? Progression.xpForTier(1) : XP_SMALL;
    }

    private PackKillXp() {
    }
}
