package com.bleachmod.goods;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.ItemLike;
import net.minecraft.world.level.block.CropBlock;
import net.minecraft.world.level.block.FarmlandBlock;
import net.minecraft.world.level.block.state.BlockState;

/**
 * Rice: an eight-stage crop on farmland that only grows while the farmland is wet (water within 4 blocks, as in a
 * paddy). Its seed and its grain are the same item, {@code bleachmod:rice}.
 */
public class RiceCropBlock extends CropBlock {
    public RiceCropBlock(Properties properties) {
        super(properties);
    }

    @Override
    protected ItemLike getBaseSeedId() {
        return GoodsItems.RICE.get();
    }

    @Override
    protected void randomTick(BlockState state, ServerLevel level, BlockPos pos, RandomSource random) {
        BlockState soil = level.getBlockState(pos.below());
        if (soil.hasProperty(FarmlandBlock.MOISTURE) && soil.getValue(FarmlandBlock.MOISTURE) < GoodsStats.RICE_MIN_MOISTURE) {
            return;
        }
        super.randomTick(state, level, pos, random);
    }
}
