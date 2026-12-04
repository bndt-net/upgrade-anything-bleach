package com.bleachmod.world;

import java.util.Map;

import org.jspecify.annotations.Nullable;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.DustColorTransitionOptions;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.util.StringRepresentable;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.InsideBlockEffectApplier;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Portal;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.level.portal.TeleportTransition;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * One third of a Garganta ({@code garganta_portal}): a tear in the air, three blocks tall, that nobody builds. The three
 * blocks of a rift each draw their {@code part} of one jagged shape that is wider than the column it stands in and comes
 * to a point at both ends.
 *
 * <p>A rift is torn, not lit. It appears as a crack ({@code stage} 0), its teeth part ({@code stage} 1) and it gapes open
 * onto blackness ({@code stage} {@link #OPEN}); only an open rift swallows anyone. When its time is up ({@link Rifts}) it
 * is marked {@code closing} and runs the same steps backwards until the jaws snap shut and the block is gone. Anyone may
 * enter. A rift block that {@link Rifts} no longer tracks removes itself on a random tick.
 */
public class GargantaPortalBlock extends Block implements Portal {
    /** Which third of the tear a block draws. */
    public enum Part implements StringRepresentable {
        BOTTOM("bottom"),
        MIDDLE("middle"),
        TOP("top");

        private final String name;

        Part(String name) {
            this.name = name;
        }

        /** The part at {@code index} blocks above the rift's bottom. */
        static Part at(int index) {
            return index <= 0 ? BOTTOM : index == 1 ? MIDDLE : TOP;
        }

        @Override
        public String getSerializedName() {
            return this.name;
        }
    }

    public static final EnumProperty<Direction.Axis> AXIS = BlockStateProperties.HORIZONTAL_AXIS;
    public static final EnumProperty<Part> PART = EnumProperty.create("part", Part.class);
    /** 0 = a crack, 1 = the teeth parting, {@link #OPEN} = gaping. */
    public static final IntegerProperty STAGE = IntegerProperty.create("stage", 0, 2);
    public static final BooleanProperty CLOSING = BooleanProperty.create("closing");
    public static final int OPEN = 2;

    /** Flecks torn loose at the rim: the teal of a Hollow's Reishi going to the purple of Hueco Mundo's dark. */
    private static final DustColorTransitionOptions FLECK = new DustColorTransitionOptions(0x2FD6C8, 0x7A3BD1, 0.6f);

    /** Targetable as a thin sheet in the tear's plane (the Z entry runs along Z). */
    private static final Map<Direction.Axis, VoxelShape> SHAPES = Shapes.rotateHorizontalAxis(Block.column(4.0, 16.0, 0.0, 16.0));

    public GargantaPortalBlock(BlockBehaviour.Properties properties) {
        super(properties);
        // Open and steady: what a rift block saved before rifts had stages loads as (such a rift is at most seconds old).
        this.registerDefaultState(this.stateDefinition.any().setValue(AXIS, Direction.Axis.X).setValue(PART, Part.MIDDLE)
                .setValue(STAGE, OPEN).setValue(CLOSING, false));
    }

    /** True while the rift gapes and is not on its way shut: the only time it swallows anyone. */
    public static boolean swallows(BlockState state) {
        return state.getValue(STAGE) >= OPEN && !state.getValue(CLOSING);
    }

    public static int light(BlockState state) {
        return WorldRules.RIFT_LIGHT[state.getValue(STAGE)];
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return SHAPES.get(state.getValue(AXIS));
    }

    /** One step of the tear opening, or of the jaws closing (scheduled by {@link Rifts}). */
    @Override
    protected void tick(BlockState state, ServerLevel level, BlockPos pos, RandomSource random) {
        int stage = state.getValue(STAGE);
        // One voice per rift: the middle block speaks for the whole tear.
        boolean voice = state.getValue(PART) == Part.MIDDLE;
        if (state.getValue(CLOSING)) {
            if (stage == 0) {
                level.removeBlock(pos, false);
                if (voice) {
                    level.playSound(null, pos, SoundEvents.EVOKER_FANGS_ATTACK, SoundSource.BLOCKS, 0.8f, 0.7f);
                }
                return;
            }
            level.setBlock(pos, state.setValue(STAGE, stage - 1), Block.UPDATE_CLIENTS);
            level.scheduleTick(pos, this, WorldRules.RIFT_PART_TICKS);
            return;
        }
        if (stage >= OPEN) {
            return;
        }
        level.setBlock(pos, state.setValue(STAGE, stage + 1), Block.UPDATE_CLIENTS);
        if (stage + 1 < OPEN) {
            level.scheduleTick(pos, this, WorldRules.RIFT_PART_TICKS);
            if (voice) {
                level.playSound(null, pos, SoundEvents.GLASS_BREAK, SoundSource.BLOCKS, 0.7f, 0.65f);
            }
        } else if (voice) {
            // The air gives way: a deep, hollow drop instead of a portal's whoosh.
            level.playSound(null, pos, SoundEvents.RESPAWN_ANCHOR_DEPLETE.value(), SoundSource.BLOCKS, 0.8f, 0.6f);
        }
    }

    @Override
    protected void randomTick(BlockState state, ServerLevel level, BlockPos pos, RandomSource random) {
        if (!state.getValue(CLOSING) && !Rifts.get(level).tracks(pos)) {
            level.removeBlock(pos, false);
        }
    }

    @Override
    protected void entityInside(BlockState state, Level level, BlockPos pos, Entity entity, InsideBlockEffectApplier effectApplier, boolean isPrecise) {
        if (swallows(state) && entity.canUsePortal(false)) {
            entity.setAsInsidePortal(this, pos);
        }
    }

    @Override
    public int getPortalTransitionTime(ServerLevel level, Entity entity) {
        return entity instanceof Player player && player.getAbilities().invulnerable ? 1 : WorldRules.GARGANTA_TRANSITION_TICKS;
    }

    @Override
    public @Nullable TeleportTransition getPortalDestination(ServerLevel currentLevel, Entity entity, BlockPos portalEntryPos) {
        TeleportTransition destination = Travel.garganta(currentLevel, entity);
        if (destination != null) {
            Travel.gargantaDeparture(currentLevel, entity);
        }
        return destination;
    }

    @Override
    public void animateTick(BlockState state, Level level, BlockPos pos, RandomSource random) {
        if (!swallows(state)) {
            return;
        }
        if (state.getValue(PART) == Part.MIDDLE && random.nextInt(70) == 0) {
            level.playLocalSound(pos.getX() + 0.5, pos.getY() + 0.5, pos.getZ() + 0.5, SoundEvents.RESPAWN_ANCHOR_AMBIENT, SoundSource.BLOCKS,
                    0.5f, random.nextFloat() * 0.2f + 0.5f, false);
        }
        if (random.nextInt(3) == 0) {
            // A fleck comes loose beside the tear, on either face, and is drawn in toward it.
            boolean alongX = state.getValue(AXIS) == Direction.Axis.X;
            double along = (random.nextDouble() - 0.5) * 1.8;
            double out = (random.nextBoolean() ? 1 : -1) * (0.2 + random.nextDouble() * 0.5);
            double x = pos.getX() + 0.5 + (alongX ? along : out);
            double z = pos.getZ() + 0.5 + (alongX ? out : along);
            level.addParticle(FLECK, x, pos.getY() + random.nextDouble(), z,
                    (pos.getX() + 0.5 - x) * 0.4, 0, (pos.getZ() + 0.5 - z) * 0.4);
        }
    }

    @Override
    protected ItemStack getCloneItemStack(LevelReader level, BlockPos pos, BlockState state, boolean includeData) {
        return ItemStack.EMPTY;
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(AXIS, PART, STAGE, CLOSING);
    }
}
