package com.bleachmod.world;

import java.util.Map;

import org.jspecify.annotations.Nullable;

import com.bleachmod.progression.Progression;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.InsideBlockEffectApplier;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.ScheduledTickAccess;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Portal;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.level.portal.TeleportTransition;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * The inside of a lit Senkaimon. Soul Reapers pass, and anyone passes a gate with a Reishi Converter on its lintel;
 * other players are pushed back and mobs never pass. Turns back into Shoji Doors when its frame breaks.
 */
public class SenkaimonPortalBlock extends Block implements Portal {
    public static final EnumProperty<Direction.Axis> AXIS = BlockStateProperties.HORIZONTAL_AXIS;
    private static final Map<Direction.Axis, VoxelShape> SHAPES = Shapes.rotateHorizontalAxis(Block.column(4.0, 16.0, 0.0, 16.0));

    public SenkaimonPortalBlock(BlockBehaviour.Properties properties) {
        super(properties);
        this.registerDefaultState(this.stateDefinition.any().setValue(AXIS, Direction.Axis.X));
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return SHAPES.get(state.getValue(AXIS));
    }

    @Override
    protected BlockState updateShape(BlockState state, LevelReader level, ScheduledTickAccess ticks, BlockPos pos, Direction directionToNeighbour,
            BlockPos neighbourPos, BlockState neighbourState, RandomSource random) {
        Direction.Axis updateAxis = directionToNeighbour.getAxis();
        Direction.Axis axis = state.getValue(AXIS);
        boolean wrongAxis = axis != updateAxis && updateAxis.isHorizontal();
        // A broken frame closes the gate: the doors slide shut again.
        return !wrongAxis && !neighbourState.is(this) && !SenkaimonShape.find(level, pos, axis).found()
                ? SenkaimonShape.door(axis)
                : super.updateShape(state, level, ticks, pos, directionToNeighbour, neighbourPos, neighbourState, random);
    }

    @Override
    protected void entityInside(BlockState state, Level level, BlockPos pos, Entity entity, InsideBlockEffectApplier effectApplier, boolean isPrecise) {
        if (!(entity instanceof Player player) || !entity.canUsePortal(false)) {
            return;
        }
        if (Progression.get(player).isSoulReaper() || hasConverter(level, pos, state)) {
            entity.setAsInsidePortal(this, pos);
            return;
        }
        if (player instanceof ServerPlayer serverPlayer) {
            pushBack(serverPlayer, state, pos);
        }
    }

    /** True if this gate carries a Reishi Converter on its lintel, which lets anyone pass. */
    private static boolean hasConverter(Level level, BlockPos pos, BlockState state) {
        SenkaimonShape.Result result = SenkaimonShape.find(level, pos, state.getValue(AXIS));
        return result.found() && result.shape().hasConverter(level);
    }

    /** Throws a non-Soul Reaper back out of the gate, away from its plane. */
    private static void pushBack(ServerPlayer player, BlockState state, BlockPos pos) {
        boolean alongZ = state.getValue(AXIS) == Direction.Axis.X;
        double offset = alongZ ? player.getZ() - (pos.getZ() + 0.5) : player.getX() - (pos.getX() + 0.5);
        double sign = offset >= 0 ? 1 : -1;
        player.push(alongZ ? 0 : sign * 0.8, 0.25, alongZ ? sign * 0.8 : 0);
        player.syncVelocity = true;
        player.sendOverlayMessage(Component.translatable("message.bleachmod.senkaimon_denied"));
    }

    @Override
    public int getPortalTransitionTime(ServerLevel level, Entity entity) {
        return entity instanceof Player player && player.getAbilities().invulnerable ? 1 : WorldRules.SENKAIMON_TRANSITION_TICKS;
    }

    @Override
    public @Nullable TeleportTransition getPortalDestination(ServerLevel currentLevel, Entity entity, BlockPos portalEntryPos) {
        // A Hell Butterfly anywhere in the inventory guides the traveller; without one they fall into the Dangai.
        if (entity instanceof ServerPlayer player && !player.getInventory().contains(stack -> stack.is(WorldBlocks.HELL_BUTTERFLY.get()))) {
            return Dangai.enter(currentLevel, player, portalEntryPos);
        }
        return Travel.senkaimon(currentLevel, entity);
    }

    @Override
    public void animateTick(BlockState state, Level level, BlockPos pos, RandomSource random) {
        if (random.nextInt(120) == 0) {
            level.playLocalSound(pos.getX() + 0.5, pos.getY() + 0.5, pos.getZ() + 0.5, SoundEvents.AMETHYST_BLOCK_CHIME, SoundSource.BLOCKS,
                    0.6f, random.nextFloat() * 0.3f + 0.6f, false);
        }
        if (random.nextInt(3) == 0) {
            level.addParticle(ParticleTypes.END_ROD, pos.getX() + random.nextDouble(), pos.getY() + random.nextDouble(),
                    pos.getZ() + random.nextDouble(), 0, 0.02, 0);
        }
    }

    @Override
    protected ItemStack getCloneItemStack(LevelReader level, BlockPos pos, BlockState state, boolean includeData) {
        return ItemStack.EMPTY;
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(AXIS);
    }
}
