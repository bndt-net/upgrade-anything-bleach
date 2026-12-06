package com.bleachmod.world;

import java.util.Optional;

import com.bleachmod.BleachMod;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.Holder;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.stats.Stats;
import net.minecraft.util.RandomSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.ItemUtils;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.alchemy.Potion;
import net.minecraft.world.item.alchemy.PotionContents;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.gameevent.GameEvent;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * The White Bone Hell hot spring of the Kirinden: a milky, steaming pool a player wades in up to the waist. Its effect
 * (heal, clear harmful effects) runs in {@link KakakuCannon#tickSpring}; other lanes ask
 * {@link KakakuCannon#inHealingSpring}. A glass bottle used on it fills with spring water (the
 * {@code bleachmod:spring_water} potion, registered by the Combat lane); the spring never runs dry.
 */
public class HealingSpringBlock extends Block {
    /** Height of the water surface in pixels; the model's water element ends at the same height. */
    private static final double SURFACE_PX = 14.0;
    private static final double SURFACE = SURFACE_PX / 16.0;
    /** The pool's water, as the outline. */
    private static final VoxelShape OUTLINE = Block.column(16.0, 0.0, SURFACE_PX);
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

    /** One pool reads as one body of water: no see-through walls between two spring blocks side by side. */
    @Override
    protected boolean skipRendering(BlockState state, BlockState neighborState, Direction direction) {
        return direction.getAxis().isHorizontal() && neighborState.is(this) || super.skipRendering(state, neighborState, direction);
    }

    /** A glass bottle fills with spring water, like filling from water. Fails safe (does nothing) if the potion is missing. */
    @Override
    protected InteractionResult useItemOn(ItemStack stack, BlockState state, Level level, BlockPos pos, Player player, InteractionHand hand,
            BlockHitResult hit) {
        if (!stack.is(Items.GLASS_BOTTLE)) {
            return super.useItemOn(stack, state, level, pos, player, hand, hit);
        }
        Optional<Holder.Reference<Potion>> water = BuiltInRegistries.POTION.get(BleachMod.id(WorldRules.SPRING_WATER_POTION));
        if (water.isEmpty()) {
            return super.useItemOn(stack, state, level, pos, player, hand, hit);
        }
        if (level instanceof ServerLevel server) {
            ItemStack filled = PotionContents.createItemStack(Items.POTION, water.get());
            player.awardStat(Stats.ITEM_USED.get(Items.GLASS_BOTTLE));
            player.setItemInHand(hand, ItemUtils.createFilledResult(stack, player, filled));
            server.playSound(null, pos, SoundEvents.BOTTLE_FILL, SoundSource.BLOCKS, 1f, 1f);
            server.gameEvent(player, GameEvent.FLUID_PICKUP, pos);
            // a little steam puffs up where the bottle went in
            server.sendParticles(ParticleTypes.CLOUD, pos.getX() + 0.5, pos.getY() + SURFACE + 0.1, pos.getZ() + 0.5,
                    5, 0.2, 0.05, 0.2, 0.01);
        }
        return InteractionResult.SUCCESS;
    }

    /**
     * Milky steaming water: a slow steam column rising off the pool, a low mist on the surface, bubbles breaking now and
     * then and a soft simmer. Client only; rates in {@link WorldRules}.
     */
    @Override
    public void animateTick(BlockState state, Level level, BlockPos pos, RandomSource random) {
        double y = pos.getY() + SURFACE;
        boolean openAbove = !level.getBlockState(pos.above()).isFaceSturdy(level, pos.above(), Direction.DOWN);
        if (openAbove && random.nextInt(WorldRules.SPRING_STEAM_COLUMN_ONE_IN) == 0) {
            // campfire smoke drifting up slowly reads as a tall, lazy steam column
            level.addAlwaysVisibleParticle(ParticleTypes.CAMPFIRE_COSY_SMOKE, pos.getX() + 0.2 + random.nextDouble() * 0.6, y,
                    pos.getZ() + 0.2 + random.nextDouble() * 0.6, (random.nextDouble() - 0.5) * 0.006,
                    0.018 + random.nextDouble() * 0.015,(random.nextDouble() - 0.5) * 0.006);
        }
        for (int i = 0; i < WorldRules.SPRING_MIST_PUFFS; i++) {
            level.addParticle(ParticleTypes.WHITE_SMOKE, pos.getX() + random.nextDouble(), y + 0.05,
                    pos.getZ() + random.nextDouble(), (random.nextDouble() - 0.5) * 0.04, 0.01, (random.nextDouble() - 0.5) * 0.04);
        }
        if (random.nextInt(WorldRules.SPRING_BUBBLE_ONE_IN) == 0) {
            double bx = pos.getX() + 0.15 + random.nextDouble() * 0.7;
            double bz = pos.getZ() + 0.15 + random.nextDouble() * 0.7;
            int n = 1 + random.nextInt(3);
            for (int i = 0; i < n; i++) {
                level.addParticle(ParticleTypes.BUBBLE_POP, bx + (random.nextDouble() - 0.5) * 0.2, y + 0.02,
                        bz + (random.nextDouble() - 0.5) * 0.2, 0, 0.04, 0);
            }
        }
        if (random.nextInt(WorldRules.SPRING_SOUND_ONE_IN) == 0) {
            level.playLocalSound(pos, SoundEvents.BUBBLE_COLUMN_UPWARDS_AMBIENT, SoundSource.BLOCKS, WorldRules.SPRING_SOUND_VOLUME,
                    0.6f + random.nextFloat() * 0.25f, false);
        }
    }
}
