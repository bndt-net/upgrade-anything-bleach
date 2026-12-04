package com.bleachmod.combat;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;

import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.ItemStack;
import net.minecraft.util.TriState;
import net.neoforged.neoforge.event.entity.player.ItemEntityPickupEvent;

/**
 * One sword per player (Design/Expansion.md section 8): a player's inventory (hotbar, main, off hand, cursor) never
 * holds more than one Asauchi-or-Zanpakuto, whoever it is bound to. Charm slots cannot hold swords (not in
 * {@code #bleachmod:charms}). A second sword is never picked up; one that arrives any other way (a container, a
 * command, a hopper-fed menu) is put back into the open container or dropped at the player's feet. Creative-mode
 * players are exempt, so the {@code /test} gallery kit still works.
 */
final class OneSword {
    /** Last time each player was told, so the message is not repeated every tick. */
    private static final Map<UUID, Long> TOLD = new HashMap<>();

    /** Any Asauchi or grown Zanpakuto, in any form. */
    static boolean isSword(ItemStack stack) {
        return stack.getItem() instanceof BladeItem;
    }

    private static boolean exempt(Player player) {
        return player.isCreative() || player.isSpectator();
    }

    /** How many swords the player holds (inventory and cursor). */
    static int count(Player player) {
        int n = 0;
        Inventory inventory = player.getInventory();
        for (int slot = 0; slot < inventory.getContainerSize(); slot++) {
            if (isSword(inventory.getItem(slot))) {
                n++;
            }
        }
        if (isSword(player.containerMenu.getCarried())) {
            n++;
        }
        return n;
    }

    /** A sword on the ground is not picked up by a player who already has one; it stays where it is. */
    static void onPickup(ItemEntityPickupEvent.Pre event) {
        Player player = event.getPlayer();
        if (player.level().isClientSide() || exempt(player) || !isSword(event.getItemEntity().getItem()) || count(player) == 0) {
            return;
        }
        event.setCanPickup(TriState.FALSE);
        if (player instanceof ServerPlayer serverPlayer) {
            tell(serverPlayer);
        }
    }

    /** Every tick: anything past the first sword goes back where it came from, or to the ground. */
    static void tick(ServerPlayer player) {
        if (exempt(player) || count(player) <= 1) {
            return;
        }
        Inventory inventory = player.getInventory();
        AbstractContainerMenu menu = player.containerMenu;
        // Keep, in order: the player's own sword over others, then main hand, off hand, hotbar, main inventory, cursor.
        List<Integer> order = new ArrayList<>();
        order.add(inventory.getSelectedSlot());
        order.add(Inventory.SLOT_OFFHAND);
        for (int slot = 0; slot < inventory.getContainerSize(); slot++) {
            if (!order.contains(slot)) {
                order.add(slot);
            }
        }
        int keep = -2;
        for (boolean ownOnly : new boolean[] {true, false}) {
            for (int slot : order) {
                ItemStack stack = inventory.getItem(slot);
                if (keep == -2 && isSword(stack) && (!ownOnly || Imprint.isOwner(stack, player))) {
                    keep = slot;
                }
            }
            if (keep == -2 && isSword(menu.getCarried()) && (!ownOnly || Imprint.isOwner(menu.getCarried(), player))) {
                keep = -1;
            }
        }
        boolean bounced = false;
        if (keep != -1 && isSword(menu.getCarried())) {
            ItemStack extra = menu.getCarried();
            menu.setCarried(ItemStack.EMPTY);
            bounced |= putBack(player, menu, extra);
        }
        for (int slot = 0; slot < inventory.getContainerSize(); slot++) {
            ItemStack stack = inventory.getItem(slot);
            if (slot != keep && isSword(stack)) {
                inventory.setItem(slot, ItemStack.EMPTY);
                bounced |= putBack(player, menu, stack);
            }
        }
        if (bounced) {
            menu.broadcastChanges();
        }
        tell(player);
    }

    /** Into an empty slot of the open container (not the player's own), else dropped at the feet. Returns true if put back. */
    private static boolean putBack(ServerPlayer player, AbstractContainerMenu menu, ItemStack extra) {
        if (menu != player.inventoryMenu) {
            for (Slot slot : menu.slots) {
                if (slot.container != player.getInventory() && !slot.hasItem() && slot.mayPlace(extra)) {
                    slot.set(extra);
                    return true;
                }
            }
        }
        ItemEntity dropped = player.spawnAtLocation(player.level(), extra);
        if (dropped != null) {
            dropped.setPickUpDelay(CombatStats.EXTRA_SWORD_PICKUP_DELAY);
        }
        return false;
    }

    private static void tell(ServerPlayer player) {
        long now = player.level().getGameTime();
        Long last = TOLD.get(player.getUUID());
        if (last == null || now - last >= CombatStats.ONE_SWORD_MESSAGE_INTERVAL || now < last) {
            TOLD.put(player.getUUID(), now);
            player.sendOverlayMessage(Component.translatable("message.bleachmod.one_sword").withStyle(ChatFormatting.RED));
        }
    }

    static void forget(Player player) {
        TOLD.remove(player.getUUID());
    }

    private OneSword() {
    }
}
