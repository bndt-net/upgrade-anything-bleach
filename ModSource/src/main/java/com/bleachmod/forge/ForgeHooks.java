package com.bleachmod.forge;

import org.jspecify.annotations.Nullable;

import com.bleachmod.core.ModKeys;
import com.bleachmod.forge.ForgeComponents.Forged;

import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;

/**
 * What other lanes call to read or carry a sword's forging. Static, null-safe, and side-agnostic. Note that
 * {@code ItemStack.transmuteCopy} already carries every component (so release and Bankai keep the forging); {@link #copy}
 * is for code that builds a fresh stack instead.
 */
public final class ForgeHooks {
    /** The forging on a stack, or an empty one. */
    public static Forged forged(@Nullable ItemStack stack) {
        if (stack == null || stack.isEmpty()) {
            return Forged.EMPTY;
        }
        Forged f = stack.get(ForgeComponents.FORGED.get());
        return f != null ? f : Forged.EMPTY;
    }

    /** Carries Temper and fittings from one sword form to the next. */
    public static void copy(@Nullable ItemStack from, @Nullable ItemStack to) {
        if (from == null || to == null || to.isEmpty()) {
            return;
        }
        Forged f = from.isEmpty() ? null : from.get(ForgeComponents.FORGED.get());
        if (f != null) {
            to.set(ForgeComponents.FORGED.get(), f);
        }
    }

    /** Ritual of Surrender: Temper and fittings are lost. */
    public static void clear(@Nullable ItemStack stack) {
        if (stack != null && !stack.isEmpty()) {
            stack.remove(ForgeComponents.FORGED.get());
        }
    }

    /** Technique damage multiplier of a sword: 1 + 0.04 x Temper, plus the Cross tsuba's bonus. */
    public static float techniqueMultiplier(@Nullable ItemStack stack) {
        Forged f = forged(stack);
        float m = 1f + ForgeStats.TEMPER_TECHNIQUE * f.temper();
        if (f.tsuba() == ForgeStats.TSUBA_CROSS) {
            m += ForgeStats.TSUBA_CROSS_TECHNIQUE * fittingMultiplier(f.tsubaQuality());
        }
        return m;
    }

    /** Flat max Reiatsu from a Flame tsuba on the player's sword. 0 if none. */
    public static float maxReiatsuBonus(@Nullable Player player) {
        Forged f = forged(carriedSword(player));
        return f.tsuba() == ForgeStats.TSUBA_FLAME ? ForgeStats.TSUBA_FLAME_REIATSU * fittingMultiplier(f.tsubaQuality()) : 0f;
    }

    /** Reiatsu regeneration multiplier from a hilt wrap on the player's sword. 1 if none. */
    public static float reiatsuRegenMultiplier(@Nullable Player player) {
        return forged(carriedSword(player)).wrap() >= 0 ? ForgeStats.WRAP_REGEN_MULTIPLIER : 1f;
    }

    /** Shunpo cooldown multiplier from a menuki on the player's sword. 1 if none. */
    public static float shunpoCooldownMultiplier(@Nullable Player player) {
        int menuki = forged(carriedSword(player)).menuki();
        return menuki >= 0 ? ForgeStats.MENUKI_COOLDOWN_MULTIPLIER[Math.clamp(menuki, 0, ForgeStats.MASTERWORK)] : 1f;
    }

    /**
     * The player's sword: main hand, then off hand, then anywhere in the inventory (the one-sword rule means there is at
     * most one). Empty if none.
     */
    public static ItemStack carriedSword(@Nullable Player player) {
        if (player == null) {
            return ItemStack.EMPTY;
        }
        if (player.getMainHandItem().is(ModKeys.ZANPAKUTO)) {
            return player.getMainHandItem();
        }
        if (player.getOffhandItem().is(ModKeys.ZANPAKUTO)) {
            return player.getOffhandItem();
        }
        Inventory inventory = player.getInventory();
        for (int slot = 0; slot < inventory.getContainerSize(); slot++) {
            ItemStack stack = inventory.getItem(slot);
            if (stack.is(ModKeys.ZANPAKUTO)) {
                return stack;
            }
        }
        return ItemStack.EMPTY;
    }

    static float fittingMultiplier(int quality) {
        return ForgeStats.FITTING_MULTIPLIER[Math.clamp(quality, 0, ForgeStats.MASTERWORK)];
    }

    private ForgeHooks() {
    }
}
