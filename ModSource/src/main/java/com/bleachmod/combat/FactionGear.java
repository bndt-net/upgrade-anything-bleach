package com.bleachmod.combat;

import com.bleachmod.forge.ForgeHooks;
import com.bleachmod.progression.Progression;

import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;

/**
 * Read-only hooks for the gear, charm and armour-set bonuses to Reiatsu and spirit XP (Design/Factions.md,
 * Dimensions.md, Expansion.md sections 1 and 6).
 *
 * <p>Progression (Systems lane) reads {@link #reiatsuBonusMultiplier}, {@link #reiatsuBonusFlat} and
 * {@link #regenMultiplier}. {@link #xpMultiplier} (Academy Uniform set) is for Progression's {@code xpMultiplier} to
 * multiply in; the Hell Butterfly charm is already counted there, not here.
 */
public final class FactionGear {
    /** Hogyoku carried or in a charm slot: x1.5. Kenpachi's Eyepatch in a charm slot: x0.75. Sekkiseki Pendant: x0.9. Otherwise 1. */
    public static float reiatsuBonusMultiplier(Player player) {
        float m = Paths.carries(player, CombatItems.HOGYOKU.get()) ? PathStats.HOGYOKU_REIATSU_MULTIPLIER : 1f;
        if (CharmEffects.eyepatch(player)) {
            m *= CombatStats.EYEPATCH_REIATSU_MULTIPLIER;
        }
        if (CharmEffects.pendant(player)) {
            m *= CombatStats.PENDANT_REIATSU_MULTIPLIER;
        }
        m *= com.bleachmod.entity.RelicEffects.reiatsuMultiplier(player); // Vasto pale mask relic
        return m;
    }

    /** Royal Feast effect: +50. Lieutenant's Badge (charm slot, off hand or chest): +20. Otherwise 0. */
    public static float reiatsuBonusFlat(Player player) {
        float flat = player.hasEffect(CombatEffects.ROYAL_FEAST) ? PathStats.ROYAL_FEAST_REIATSU : 0f;
        if (CharmEffects.lieutenantBadge(player)) {
            flat += CombatStats.LIEUTENANT_BADGE_REIATSU;
        }
        flat += ForgeHooks.maxReiatsuBonus(player);
        return flat;
    }

    /** Captain's Haori worn: x1.15 Reiatsu regeneration, x1.25 with the First Division mark. Kido Corps Robes set: x1.2. Chappy Keychain (unhurt 8 s): x1.2. Forged hilt wrap; crouching on a Meditation Mat x2. */
    public static float regenMultiplier(Player player) {
        float m = 1f;
        ItemStack chest = player.getItemBySlot(EquipmentSlot.CHEST);
        if (chest.is(CombatItems.CAPTAINS_HAORI.get())) {
            m *= hasFirstDivisionMark(chest) ? PathStats.HAORI_REGEN_FIRST_DIVISION : PathStats.HAORI_REGEN;
        }
        if (ArmorSets.wearsKido(player)) {
            m *= CombatStats.KIDO_REGEN_MULTIPLIER;
        }
        if (CharmEffects.chappyCalm(player)) {
            m *= CombatStats.CHAPPY_REGEN_MULTIPLIER;
        }
        m *= ForgeHooks.reiatsuRegenMultiplier(player);
        if (TrainingGear.sittingOnMat(player)) {
            m *= CombatStats.MAT_REGEN_MULTIPLIER;
        }
        m *= CombatPotions.regenMultiplier(player); // White Bone Hell (bottled spring water)
        return m;
    }

    /** Spirit XP multiplier from gear: Academy Uniform set below spirit level 10 x1.1; Limiter Seal charm x1.4; Reiatsu Weights x1.3. Otherwise 1. */
    public static float xpMultiplier(Player player) {
        float m = ArmorSets.wearsAcademy(player) && Progression.get(player).level() < CombatStats.ACADEMY_XP_MAX_LEVEL
                ? CombatStats.ACADEMY_XP_MULTIPLIER : 1f;
        if (CharmEffects.limiter(player)) {
            m *= CombatStats.LIMITER_XP_MULTIPLIER;
        }
        if (TrainingGear.weights(player)) {
            m *= CombatStats.WEIGHTS_XP_MULTIPLIER;
        }
        return m;
    }

    /** The Haori's First Division mark (Captain-Commander). */
    public static boolean hasFirstDivisionMark(ItemStack haori) {
        return haori.getOrDefault(CombatComponents.FIRST_DIVISION.get(), false);
    }

    /** Gives a Haori the First Division mark. For the Systems lane to call on promotion to Captain-Commander. */
    public static void markFirstDivision(ItemStack haori) {
        if (haori.is(CombatItems.CAPTAINS_HAORI.get())) {
            haori.set(CombatComponents.FIRST_DIVISION.get(), true);
        }
    }

    /** The player's Reiatsu maximum with the gear bonuses applied (same formula Progression should use). */
    public static float maxReiatsu(Player player) {
        return Progression.maxReiatsu(player);
    }

    private FactionGear() {
    }
}
