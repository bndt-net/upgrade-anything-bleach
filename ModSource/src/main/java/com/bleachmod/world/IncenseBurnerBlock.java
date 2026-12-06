package com.bleachmod.world;

import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.shapes.Shapes;

/** A bronze koro. A thin thread of smoke drifts up from the knob of its lid (client only). */
public class IncenseBurnerBlock extends DecorBlock {
    public IncenseBurnerBlock(BlockBehaviour.Properties properties) {
        // feet and bowl, rim, lid, knob (matches models/block/incense_burner.json)
        super(Shapes.or(Block.column(10.0, 0.0, 5.0), Block.column(9.0, 5.0, 6.0), Block.column(6.0, 6.0, 8.0),
                Block.column(2.0, 8.0, 9.0)), properties);
    }

    @Override
    public void animateTick(BlockState state, Level level, BlockPos pos, RandomSource random) {
        double x = pos.getX() + 0.5 + (random.nextDouble() - 0.5) * 0.06;
        double z = pos.getZ() + 0.5 + (random.nextDouble() - 0.5) * 0.06;
        level.addParticle(ParticleTypes.SMOKE, x, pos.getY() + 9.5 / 16.0, z, 0.0, 0.015, 0.0);
        if (random.nextInt(3) == 0) {
            level.addParticle(ParticleTypes.SMOKE, x, pos.getY() + 11.0 / 16.0, z, (random.nextDouble() - 0.5) * 0.004, 0.02,
                    (random.nextDouble() - 0.5) * 0.004);
        }
    }
}
