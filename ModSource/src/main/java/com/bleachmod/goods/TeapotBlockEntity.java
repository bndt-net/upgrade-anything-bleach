package com.bleachmod.goods;

import org.jspecify.annotations.Nullable;

import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.protocol.game.ClientboundBlockEntityDataPacket;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;

/**
 * What a teapot holds besides its block state: the blend steeping in it and the game time of its next change (water
 * going cold, tea ready, tea stewed). Scheduled ticks may be stale; {@link TeapotBlock#tick} only acts once {@link
 * #due} has passed. Saved, and synced so the client can show the blend.
 */
public class TeapotBlockEntity extends BlockEntity {
    private @Nullable TeaBlend blend;
    private long due;

    public TeapotBlockEntity(BlockPos pos, BlockState state) {
        super(GoodsBlocks.TEAPOT_ENTITY.get(), pos, state);
    }

    public @Nullable TeaBlend blend() {
        return this.blend;
    }

    public long due() {
        return this.due;
    }

    void set(@Nullable TeaBlend blend, long due) {
        this.blend = blend;
        this.due = due;
        setChanged();
        if (this.level != null) {
            this.level.sendBlockUpdated(this.worldPosition, getBlockState(), getBlockState(), 3);
        }
    }

    @Override
    protected void saveAdditional(ValueOutput output) {
        super.saveAdditional(output);
        if (this.blend != null) {
            output.putString("blend", this.blend.id);
        }
        output.putLong("due", this.due);
    }

    @Override
    protected void loadAdditional(ValueInput input) {
        super.loadAdditional(input);
        this.blend = TeaBlend.byId(input.getStringOr("blend", ""));
        this.due = input.getLongOr("due", 0L);
    }

    @Override
    public ClientboundBlockEntityDataPacket getUpdatePacket() {
        return ClientboundBlockEntityDataPacket.create(this);
    }

    @Override
    public CompoundTag getUpdateTag(HolderLookup.Provider registries) {
        return saveCustomOnly(registries);
    }
}
