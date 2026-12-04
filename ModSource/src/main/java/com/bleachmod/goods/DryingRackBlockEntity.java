package com.bleachmod.goods;

import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.protocol.game.ClientboundBlockEntityDataPacket;
import net.minecraft.world.Containers;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.CampfireBlock;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;

/**
 * The four hooks of a drying rack. Each holds one item and how long it has dried. Every second (server) a hanging
 * persimmon, daikon, persimmon leaves or healing herb dries by one second's worth if the rack sees the sky and it is not raining there, or a lit
 * campfire is within 3 blocks; after {@link GoodsStats#RACK_DRY_TICKS} it turns into its dried form. Synced to clients
 * for the renderer.
 */
public class DryingRackBlockEntity extends BlockEntity {
    private final ItemStack[] items = new ItemStack[GoodsStats.RACK_SLOTS];
    private final int[] progress = new int[GoodsStats.RACK_SLOTS];

    public DryingRackBlockEntity(BlockPos pos, BlockState state) {
        super(GoodsBlocks.DRYING_RACK_ENTITY.get(), pos, state);
        java.util.Arrays.fill(this.items, ItemStack.EMPTY);
    }

    /** What this item dries into, or null if it does not dry. */
    public static Item driedForm(ItemStack stack) {
        if (stack.is(GoodsItems.PERSIMMON.get())) {
            return GoodsItems.DRIED_PERSIMMON.get();
        }
        if (stack.is(GoodsItems.DAIKON.get())) {
            return GoodsItems.DRIED_DAIKON.get();
        }
        if (stack.is(GoodsItems.PERSIMMON_LEAVES.get())) {
            return GoodsItems.DRIED_PERSIMMON_LEAVES.get();
        }
        if (stack.is(GoodsItems.HEALING_HERB.get())) {
            return GoodsItems.DRIED_HEALING_HERB.get();
        }
        return null;
    }

    public static boolean dries(ItemStack stack) {
        return driedForm(stack) != null;
    }

    /** The hanging items, slot by slot (empty stacks for free hooks). Read-only. */
    public ItemStack item(int slot) {
        return this.items[slot];
    }

    public boolean isFull() {
        for (ItemStack stack : this.items) {
            if (stack.isEmpty()) {
                return false;
            }
        }
        return true;
    }

    public boolean isEmpty() {
        for (ItemStack stack : this.items) {
            if (!stack.isEmpty()) {
                return false;
            }
        }
        return true;
    }

    /** Hangs one item on the first free hook. */
    public void hang(ItemStack stack) {
        for (int i = 0; i < this.items.length; i++) {
            if (this.items[i].isEmpty()) {
                this.items[i] = stack;
                this.progress[i] = 0;
                changed();
                return;
            }
        }
    }

    /** Takes down the item on the last used hook. */
    public ItemStack takeLast() {
        for (int i = this.items.length - 1; i >= 0; i--) {
            if (!this.items[i].isEmpty()) {
                ItemStack out = this.items[i];
                this.items[i] = ItemStack.EMPTY;
                this.progress[i] = 0;
                changed();
                return out;
            }
        }
        return ItemStack.EMPTY;
    }

    void serverTick() {
        Level level = this.level;
        if (level == null || level.getGameTime() % GoodsStats.RACK_CHECK_INTERVAL != 0 || isEmpty() || !drying(level)) {
            return;
        }
        boolean converted = false;
        for (int i = 0; i < this.items.length; i++) {
            Item dried = driedForm(this.items[i]);
            if (dried == null) {
                continue;
            }
            this.progress[i] += GoodsStats.RACK_CHECK_INTERVAL;
            if (this.progress[i] >= GoodsStats.RACK_DRY_TICKS) {
                this.items[i] = new ItemStack(dried);
                this.progress[i] = 0;
                converted = true;
            }
        }
        if (converted) {
            changed();
        } else {
            setChanged();
        }
    }

    /** Open sky without rain, or a lit campfire nearby. */
    private boolean drying(Level level) {
        BlockPos above = this.worldPosition.above();
        if (level.canSeeSky(above) && !level.isRainingAt(above)) {
            return true;
        }
        int r = GoodsStats.RACK_CAMPFIRE_RANGE;
        for (BlockPos p : BlockPos.betweenClosed(this.worldPosition.offset(-r, -r, -r), this.worldPosition.offset(r, r, r))) {
            if (CampfireBlock.isLitCampfire(level.getBlockState(p))) {
                return true;
            }
        }
        return false;
    }

    private void changed() {
        setChanged();
        if (this.level != null) {
            this.level.sendBlockUpdated(this.worldPosition, getBlockState(), getBlockState(), Block.UPDATE_ALL);
        }
    }

    @Override
    protected void saveAdditional(ValueOutput output) {
        super.saveAdditional(output);
        for (int i = 0; i < this.items.length; i++) {
            if (!this.items[i].isEmpty()) {
                output.store("item" + i, ItemStack.CODEC, this.items[i]);
                output.putInt("progress" + i, this.progress[i]);
            }
        }
    }

    @Override
    protected void loadAdditional(ValueInput input) {
        super.loadAdditional(input);
        for (int i = 0; i < this.items.length; i++) {
            this.items[i] = input.read("item" + i, ItemStack.CODEC).orElse(ItemStack.EMPTY);
            this.progress[i] = input.getIntOr("progress" + i, 0);
        }
    }

    @Override
    public ClientboundBlockEntityDataPacket getUpdatePacket() {
        return ClientboundBlockEntityDataPacket.create(this);
    }

    @Override
    public CompoundTag getUpdateTag(HolderLookup.Provider registries) {
        return saveCustomOnly(registries);
    }

    /** Broken rack: everything hanging on it drops. */
    @Override
    public void preRemoveSideEffects(BlockPos pos, BlockState state) {
        if (this.level != null) {
            for (int i = 0; i < this.items.length; i++) {
                if (!this.items[i].isEmpty()) {
                    Containers.dropItemStack(this.level, pos.getX() + 0.5, pos.getY() + 0.5, pos.getZ() + 0.5, this.items[i]);
                    this.items[i] = ItemStack.EMPTY;
                }
            }
        }
    }
}
