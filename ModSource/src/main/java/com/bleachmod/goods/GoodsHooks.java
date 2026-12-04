package com.bleachmod.goods;

import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;

/** Read-only hooks other lanes call. */
public final class GoodsHooks {
    /**
     * True while the player wears the Menos Cloak in the chest slot: their spiritual pressure counts as 0 for pressing
     * on others (they still feel others' pressure). For the Systems lane: {@code SpiritPressure.pressingRating} should
     * return 0 when this is true, as it already does for sneaking players.
     */
    public static boolean hidesPressure(Player player) {
        return player.getItemBySlot(EquipmentSlot.CHEST).is(GoodsItems.MENOS_CLOAK.get());
    }

    /**
     * True for the Antidote (Design/Expansion.md section 15). It clears every effect in the mob-effect tag
     * {@code bleachmod:cured_by_antidote} (Poison, Wither, Slowness, Nausea). For the Combat lane: Acidwire and
     * Baraggan's decay, if they are mob effects, go in that tag; if they are tracked some other way, clear them when the
     * player finishes drinking an item for which this returns true.
     */
    public static boolean isAntidote(ItemStack stack) {
        return stack.is(GoodsItems.ANTIDOTE.get());
    }

    /**
     * True for the Bandage. It stops Wither and every effect in the mob-effect tag {@code bleachmod:cured_by_bandage};
     * a "bleeding" effect added by another lane belongs in that tag.
     */
    public static boolean isBandage(ItemStack stack) {
        return stack.is(GoodsItems.BANDAGE.get());
    }

    /**
     * How strongly a Hollow's roar should slow this player: 0.5 for 60 s after eating Takuan, else 1. For the Creature
     * lane: multiply the roar's slowness (duration or strength) by this. Server side only (client always 1).
     */
    public static float roarSlowMultiplier(Player player) {
        Long until = GoodsEvents.TAKUAN_UNTIL.get(player.getUUID());
        return until != null && player.level().getGameTime() <= until ? GoodsStats.TAKUAN_ROAR_SLOW_MULTIPLIER : 1f;
    }

    private GoodsHooks() {
    }
}
