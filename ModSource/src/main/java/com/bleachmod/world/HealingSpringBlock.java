package com.bleachmod.world;

import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * The White Bone Hell hot spring of the Kirinden: a shallow glowing pool a player stands in. Its effect (heal, clear
 * harmful effects) runs in {@link KakakuCannon#tickSpring}; other lanes ask {@link KakakuCannon#inHealingSpring}.
 */
public class HealingSpringBlock extends Block {
    /** The pool's water surface, 6 pixels deep, as the outline. */
    private static final VoxelShape OUTLINE = Block.column(16.0, 0.0, 6.0);
    /** A thin floor to stand on, so the player stands inside the water. */
    private static final VoxelShape COLLISION = Block.column(16.0, 0.0, 1.0);

    public HealingSpringBlock(BlockBehaviour.Properties properties) {
        super(properties);
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return OUTLINE;
    }

    @Override
    protected VoxelShape getCollisionShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return COLLISION;
    }

    @Override
    public void animateTick(BlockState state, Level level, BlockPos pos, RandomSource random) {
        if (random.nextInt(5) == 0) {
            level.addParticle(ParticleTypes.WHITE_SMOKE, pos.getX() + random.nextDouble(), pos.getY() + 0.4,
                    pos.getZ() + random.nextDouble(), 0, 0.03, 0);
        }
    }
}
