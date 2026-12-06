package com.bleachmod.combat;

import com.bleachmod.progression.Progression;
import com.bleachmod.progression.SoulData;
import com.bleachmod.vfx.Vfx;
import com.bleachmod.vfx.VfxKind;

import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.ItemStack;

/**
 * The Hooden's Reforging Pool (Design/Dimensions.md): a Soul Reaper uses a Name Slip on the pool while holding their
 * Zanpakuto, and the sword is reforged into the slip's spirit for 3 spirit levels and 1 Vasto Core (Balance.md
 * section 9). The World lane's pool block calls {@link #reforge}. It renames the one sword the player has, in place,
 * so the one-sword rule ({@link OneSword}) always holds. Kneeling on the pool without a slip and holding use is the
 * Ritual of Surrender instead ({@link Surrender}), which gives the sword up for a blank Asauchi.
 */
public final class Reforge {
    private static final double HAND_REACH = 0.6;

    /**
     * Reforges the Zanpakuto in the player's other hand (the one not holding the slip) into {@code nameSlip}'s spirit: same form, owner, enchantments
     * and Jinzen time, new spirit. Costs {@link PathStats#REFORGE_LEVEL_COST} spirit levels and
     * {@link PathStats#REFORGE_VASTO_CORES} Vasto Core, and consumes the slip.
     * Tells the player why if it cannot. Returns true if the sword was reforged. Server only.
     */
    public static boolean reforge(ServerPlayer player, ItemStack nameSlip) {
        SoulData data = Progression.get(player);
        // The sword is in the hand that does not hold the slip.
        boolean swordInOffhand = player.getMainHandItem() == nameSlip;
        ItemStack sword = swordInOffhand ? player.getOffhandItem() : player.getMainHandItem();
        ZanpakutoSpirit spirit = nameSlip.is(CombatItems.NAME_SLIP.get())
                ? ZanpakutoSpirit.byId(nameSlip.get(CombatComponents.SPIRIT.get())) : null;
        if (!data.isSoulReaper()) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.not_soul_reaper"));
            return false;
        }
        if (ZanpakutoItem.formOf(sword) < 0 || !Imprint.isOwner(sword, player)) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.hold_zanpakuto"));
            return false;
        }
        if (spirit == null) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.reforge.blank_slip"));
            return false;
        }
        if (spirit == ZanpakutoItem.spiritOf(sword)) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.reforge.same_spirit"));
            return false;
        }
        if (!player.isCreative() && data.level() < PathStats.REFORGE_LEVEL_COST) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.reforge.too_weak", PathStats.REFORGE_LEVEL_COST));
            return false;
        }
        if (!player.isCreative() && !Paths.take(player, CombatItems.VASTO_CORE.get(), PathStats.REFORGE_VASTO_CORES)) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.reforge.need_core", PathStats.REFORGE_VASTO_CORES));
            return false;
        }
        if (!player.isCreative()) {
            SoulData paid = data.withLevel(data.level() - PathStats.REFORGE_LEVEL_COST).withXp(0);
            Progression.set(player, paid);
            Progression.applyAttributes(player, paid);
        }
        Inventory inventory = player.getInventory();
        setSpirit(player, swordInOffhand ? Inventory.SLOT_OFFHAND : inventory.getSelectedSlot(), spirit);
        SpiritRoll.set(player, spirit); // the player's rolled spirit follows the reforged sword
        nameSlip.consume(1, player);
        player.sendSystemMessage(Component.translatable("message.bleachmod.reforge.done", Component.translatable(spirit.nameKey()))
                .withStyle(ChatFormatting.AQUA));
        player.level().playSound(null, player.blockPosition(), SoundEvents.ANVIL_USE, player.getSoundSource(), 1f, 0.8f);
        Vfx.play(player.level(), player.getEyePosition().add(player.getLookAngle().scale(HAND_REACH)), VfxKind.REFORGE,
                player.getLookAngle(), 1f, spirit.color());
        return true;
    }

    /** Turns the grown sword in {@code slot} into the same form of {@code spirit}, keeping every other component. */
    public static void setSpirit(ServerPlayer player, int slot, ZanpakutoSpirit spirit) {
        Inventory inventory = player.getInventory();
        ItemStack sword = inventory.getItem(slot);
        int form = ZanpakutoItem.formOf(sword);
        if (form < 0) {
            return;
        }
        ItemStack reforged = sword.transmuteCopy(CombatItems.sword(spirit, form));
        reforged.set(CombatComponents.SPIRIT.get(), spirit.id());
        inventory.setItem(slot, reforged);
    }

    private Reforge() {
    }
}
