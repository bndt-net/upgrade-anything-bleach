package com.bleachmod.progression;

import com.bleachmod.charm.Charms;
import com.bleachmod.combat.CombatComponents;
import com.bleachmod.combat.CombatItems;
import com.bleachmod.combat.ReishiBowItem;
import com.bleachmod.core.ModKeys;

import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.Prediction;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;

/**
 * THE PATH ITEM TABLE: what a path hands a player who is put on it without earning its first item, and what of a
 * path's items is taken when the player is moved off it. One place, used by every route that moves a player between
 * paths: the pack's role roll and Fate Die (compat.arsenal.RoleRoll), Upgrade Arsenal's wipe (PathBridge) and
 * {@link Progression#changePath} ({@code /bleach path}, {@code /bleach reset}, {@code /bleach stage 0}).
 *
 * <pre>
 *   path          given                                   taken (inventory and charm slots)
 *   Soul Reaper   an Asauchi bound to the player, Imprint 0   every Asauchi or Zanpakuto bound to the player
 *   Quincy        a Quincy Cross                          every Quincy Cross, every drawn Reishi bow
 *   Fullbringer   a Fullbring Focus                       every Fullbring Focus
 *   Hollow        nothing (its mask is part of it)        every drawn Sealed Blade, any retired Bound Mask
 * </pre>
 *
 * Swords bound to somebody else, unbound Asauchi and everything that is not in the table are never touched. Binding a
 * found first item in play (AsauchiItem, QuincyCrossItem, MementoItem, the Encroachment) hands out nothing here: the
 * found item is the starter. Server only.
 */
public final class PathKit {
    /** Hands over {@code path}'s starter: into the inventory, or at the player's feet when it is full. */
    public static void give(ServerPlayer player, int path) {
        ItemStack stack = switch (path) {
            case SoulData.PATH_SOUL_REAPER -> {
                // As AsauchiItem binds a found one.
                ItemStack sword = new ItemStack(CombatItems.ASAUCHI.get());
                sword.set(CombatComponents.OWNER.get(), player.getUUID());
                sword.set(CombatComponents.IMPRINT.get(), 0);
                yield sword;
            }
            // A found Cross carries no owner: using it is what makes a Quincy.
            case SoulData.PATH_QUINCY -> new ItemStack(CombatItems.QUINCY_CROSS.get());
            // The Focus a memento becomes (MementoItem), without the Hollow Fragments.
            case SoulData.PATH_FULLBRINGER -> new ItemStack(CombatItems.FULLBRING_FOCUS.get());
            // A Hollow is born with its mask and its claws: nothing to carry (owner ruling 2026-12-05).
            default -> ItemStack.EMPTY;
        };
        if (!stack.isEmpty() && !player.getInventory().add(stack) && !stack.isEmpty()) {
            player.drop(stack, false, Prediction.SERVER_ONLY);
        }
    }

    /** Takes {@code path}'s items from the inventory and the charm slots (the table above). Nothing for no path. */
    public static void clear(ServerPlayer player, int path) {
        Inventory inventory = player.getInventory();
        switch (path) {
            case SoulData.PATH_SOUL_REAPER -> {
                for (int slot = 0; slot < inventory.getContainerSize(); slot++) {
                    if (ownSword(player, inventory.getItem(slot))) {
                        inventory.setItem(slot, ItemStack.EMPTY);
                    }
                }
            }
            case SoulData.PATH_QUINCY -> {
                remove(player, CombatItems.QUINCY_CROSS.get());
                for (int slot = 0; slot < inventory.getContainerSize(); slot++) {
                    if (inventory.getItem(slot).getItem() instanceof ReishiBowItem) {
                        inventory.setItem(slot, ItemStack.EMPTY);
                    }
                }
            }
            case SoulData.PATH_FULLBRINGER -> remove(player, CombatItems.FULLBRING_FOCUS.get());
            case SoulData.PATH_HOLLOW -> {
                remove(player, CombatItems.BOUND_MASK.get());
                remove(player, CombatItems.ARRANCAR_ZANPAKUTO.get());
            }
            default -> {
            }
        }
    }

    /** True if the player carries what {@code path} needs to be used at all (the "given" column, inventory or charm slot). */
    public static boolean carries(ServerPlayer player, int path) {
        return switch (path) {
            case SoulData.PATH_SOUL_REAPER -> {
                Inventory inventory = player.getInventory();
                for (int slot = 0; slot < inventory.getContainerSize(); slot++) {
                    if (ownSword(player, inventory.getItem(slot))) {
                        yield true;
                    }
                }
                yield false;
            }
            case SoulData.PATH_QUINCY -> has(player, CombatItems.QUINCY_CROSS.get());
            case SoulData.PATH_FULLBRINGER -> has(player, CombatItems.FULLBRING_FOCUS.get());
            default -> true; // a Hollow, or no path: nothing is needed
        };
    }

    /** An Asauchi or Zanpakuto bound to this player. */
    private static boolean ownSword(ServerPlayer player, ItemStack stack) {
        return (stack.is(CombatItems.ASAUCHI.get()) || stack.is(ModKeys.ZANPAKUTO))
                && player.getUUID().equals(stack.get(CombatComponents.OWNER.get()));
    }

    private static boolean has(ServerPlayer player, Item item) {
        return Charms.has(player, item) || player.getInventory().contains(stack -> stack.is(item));
    }

    private static void remove(ServerPlayer player, Item item) {
        Inventory inventory = player.getInventory();
        for (int slot = 0; slot < inventory.getContainerSize(); slot++) {
            if (inventory.getItem(slot).is(item)) {
                inventory.setItem(slot, ItemStack.EMPTY);
            }
        }
        Charms.remove(player, item);
    }

    private PathKit() {
    }
}
