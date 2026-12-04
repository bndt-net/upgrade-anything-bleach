package com.bleachmod.charm;

import com.bleachmod.core.ModAttachments;
import com.bleachmod.core.ModKeys;

import net.minecraft.world.Container;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.ItemStack;

/**
 * The charm screen: the three charm slots above the player inventory (laid out like the vanilla hopper, 176 x 133, the
 * charm slots in the hopper's middle three places). Only {@code #bleachmod:charms} items fit, one of each, one per slot.
 */
public class CharmMenu extends AbstractContainerMenu {
    /** Left edge of the first charm slot and the row's top, in screen pixels from the panel's corner. */
    public static final int SLOTS_X = 62;
    public static final int SLOTS_Y = 20;
    public static final int INVENTORY_X = 8;
    public static final int INVENTORY_Y = 51;

    private final Container charms;
    private final Player player;

    /** Client side: an empty container, filled by the menu sync. */
    public CharmMenu(int containerId, Inventory inventory) {
        this(containerId, inventory, new SimpleContainer(CharmData.SIZE));
    }

    CharmMenu(int containerId, Inventory inventory, Container charms) {
        super(Charms.MENU.get(), containerId);
        checkContainerSize(charms, CharmData.SIZE);
        this.charms = charms;
        this.player = inventory.player;
        for (int i = 0; i < CharmData.SIZE; i++) {
            addSlot(new CharmSlot(charms, i, SLOTS_X + i * 18, SLOTS_Y));
        }
        addStandardInventorySlots(inventory, INVENTORY_X, INVENTORY_Y);
    }

    @Override
    public boolean stillValid(Player player) {
        return player.isAlive() && player == this.player;
    }

    @Override
    public ItemStack quickMoveStack(Player player, int slotIndex) {
        ItemStack clicked = ItemStack.EMPTY;
        Slot slot = this.slots.get(slotIndex);
        if (slot != null && slot.hasItem()) {
            ItemStack stack = slot.getItem();
            clicked = stack.copy();
            if (slotIndex < CharmData.SIZE) {
                if (!moveItemStackTo(stack, CharmData.SIZE, this.slots.size(), true)) {
                    return ItemStack.EMPTY;
                }
            } else if (!moveItemStackTo(stack, 0, CharmData.SIZE, false)) {
                return ItemStack.EMPTY;
            }
            if (stack.isEmpty()) {
                slot.setByPlayer(ItemStack.EMPTY);
            } else {
                slot.setChanged();
            }
            if (stack.getCount() == clicked.getCount()) {
                return ItemStack.EMPTY;
            }
        }
        return clicked;
    }

    /** True if another charm slot than {@code except} already holds this item. */
    private boolean holdsElsewhere(ItemStack stack, int except) {
        for (int i = 0; i < CharmData.SIZE; i++) {
            if (i != except && charms.getItem(i).is(stack.getItem())) {
                return true;
            }
        }
        return false;
    }

    private final class CharmSlot extends Slot {
        CharmSlot(Container container, int index, int x, int y) {
            super(container, index, x, y);
        }

        @Override
        public boolean mayPlace(ItemStack stack) {
            return Charms.fits(stack) && !holdsElsewhere(stack, getContainerSlot());
        }

        @Override
        public int getMaxStackSize() {
            return 1;
        }
    }

    /** Server side: a container that writes every change straight back to the player's charm attachment. */
    static final class Backed extends SimpleContainer {
        private final Player owner;
        private boolean ready;

        Backed(Player owner) {
            super(CharmData.SIZE);
            this.owner = owner;
            CharmData data = owner.getData(ModAttachments.CHARMS);
            for (int i = 0; i < CharmData.SIZE; i++) {
                super.setItem(i, data.get(i).copy());
            }
            ready = true;
        }

        @Override
        public void setChanged() {
            super.setChanged();
            if (ready) {
                owner.setData(ModAttachments.CHARMS, CharmData.of(getItems()));
            }
        }

        @Override
        public boolean canPlaceItem(int slot, ItemStack stack) {
            return stack.is(ModKeys.CHARMS);
        }

        @Override
        public int getMaxStackSize() {
            return 1;
        }
    }
}
