package com.bleachmod.goods;

import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.protocol.game.ClientboundBlockEntityDataPacket;
import net.minecraft.world.Containers;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;

/** Holds the one sword on a Zanpakuto Stand. Synced to clients so the renderer can draw it. */
public class ZanpakutoStandBlockEntity extends BlockEntity {
    private ItemStack sword = ItemStack.EMPTY;

    public ZanpakutoStandBlockEntity(BlockPos pos, BlockState state) {
        super(GoodsBlocks.ZANPAKUTO_STAND_ENTITY.get(), pos, state);
    }

    public ItemStack sword() {
        return this.sword;
    }

    public void setSword(ItemStack stack) {
        this.sword = stack;
        setChanged();
        if (this.level != null) {
            this.level.sendBlockUpdated(this.worldPosition, getBlockState(), getBlockState(), Block.UPDATE_ALL);
        }
    }

    @Override
    protected void saveAdditional(ValueOutput output) {
        super.saveAdditional(output);
        if (!this.sword.isEmpty()) {
            output.store("sword", ItemStack.CODEC, this.sword);
        }
    }

    @Override
    protected void loadAdditional(ValueInput input) {
        super.loadAdditional(input);
        this.sword = input.read("sword", ItemStack.CODEC).orElse(ItemStack.EMPTY);
    }

    @Override
    public ClientboundBlockEntityDataPacket getUpdatePacket() {
        return ClientboundBlockEntityDataPacket.create(this);
    }

    @Override
    public CompoundTag getUpdateTag(HolderLookup.Provider registries) {
        return saveCustomOnly(registries);
    }

    /** Broken stand: the sword drops. */
    @Override
    public void preRemoveSideEffects(BlockPos pos, BlockState state) {
        if (this.level != null && !this.sword.isEmpty()) {
            Containers.dropItemStack(this.level, pos.getX() + 0.5, pos.getY() + 0.5, pos.getZ() + 0.5, this.sword);
            this.sword = ItemStack.EMPTY;
        }
    }
}
