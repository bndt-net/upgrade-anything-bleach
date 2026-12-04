package com.bleachmod.world;

import java.util.Map;

import org.jspecify.annotations.Nullable;

import com.bleachmod.progression.Progression;
import com.bleachmod.progression.SoulData;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.DustColorTransitionOptions;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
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
import net.minecraft.world.level.ScheduledTickAccess;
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
 * One cell of the inside of an opened Senkaimon ({@code senkaimon_portal}): a Shoji Door leaf on its way aside and the
 * light behind it.
 *
 * <p>When a gate is opened every cell starts as a door that still looks shut ({@code slide} 0). The doors then part from
 * the middle, half a block per step: a cell shows its leaf half way aside with light in the gap ({@code slide} 1), then
 * only light ({@code slide} 2). {@code leaf} is the side the leaf slides to; the cells beside the pillars ({@code edge})
 * keep the stacked leaf ends in view once open. Only a fully open cell carries anyone across.
 *
 * <p>Soul Reapers and Hollows pass (a Hollow always into the Dangai), and anyone passes a gate with a Reishi Converter on
 * its lintel; other players are pushed back
 * and mobs never pass. The cells turn back into Shoji Doors when the frame breaks.
 */
public class SenkaimonPortalBlock extends Block implements Portal {
    /** Which way a cell's door leaf slides, along the gate's axis. */
    public enum Leaf implements StringRepresentable {
        /** Toward the negative end of the axis (west or north). */
        NEG("neg"),
        /** Toward the positive end of the axis (east or south). */
        POS("pos"),
        /** The middle column of an odd-width gate: its two leaves part at once, so it opens in one step. */
        BOTH("both");

        private final String name;

        Leaf(String name) {
            this.name = name;
        }

        static Leaf toward(Direction direction) {
            return direction.getAxisDirection() == Direction.AxisDirection.NEGATIVE ? NEG : POS;
        }

        @Override
        public String getSerializedName() {
            return this.name;
        }
    }

    public static final EnumProperty<Direction.Axis> AXIS = BlockStateProperties.HORIZONTAL_AXIS;
    public static final EnumProperty<Leaf> LEAF = EnumProperty.create("leaf", Leaf.class);
    /** 0 = the door still shut, 1 = half way aside, {@link #OPEN} = only light. */
    public static final IntegerProperty SLIDE = IntegerProperty.create("slide", 0, 2);
    public static final BooleanProperty EDGE = BooleanProperty.create("edge");
    public static final int OPEN = 2;

    /** Motes that drift off the light: white fading to the gold of the door lattice. */
    private static final DustColorTransitionOptions MOTE = new DustColorTransitionOptions(0xFFFFFF, 0xFFD877, 0.7f);

    /** The light: targetable as a thin sheet (the Z entry runs along Z, as for the Shoji Door). */
    private static final Map<Direction.Axis, VoxelShape> LIGHT = Shapes.rotateHorizontalAxis(Block.column(4.0, 16.0, 0.0, 16.0));
    /** A shut leaf: the Shoji Door's own 2 pixel panel. */
    private static final Map<Direction.Axis, VoxelShape> DOOR = Shapes.rotateHorizontalAxis(Block.column(2.0, 16.0, 0.0, 16.0));
    private static final VoxelShape HALF_X_NEG = Block.box(0.0, 0.0, 7.0, 8.0, 16.0, 9.0);
    private static final VoxelShape HALF_X_POS = Block.box(8.0, 0.0, 7.0, 16.0, 16.0, 9.0);
    private static final VoxelShape HALF_Z_NEG = Block.box(7.0, 0.0, 0.0, 9.0, 16.0, 8.0);
    private static final VoxelShape HALF_Z_POS = Block.box(7.0, 0.0, 8.0, 9.0, 16.0, 16.0);

    public SenkaimonPortalBlock(BlockBehaviour.Properties properties) {
        super(properties);
        // Fully open and without leaf ends: what a cell saved before the doors learned to slide loads as.
        this.registerDefaultState(this.stateDefinition.any().setValue(AXIS, Direction.Axis.X).setValue(LEAF, Leaf.BOTH)
                .setValue(SLIDE, OPEN).setValue(EDGE, false));
    }

    public static boolean isOpen(BlockState state) {
        return state.getValue(SLIDE) >= OPEN;
    }

    /** Block light of a cell: none while the door is shut, some through the gap, full once open. */
    public static int light(BlockState state) {
        return switch (state.getValue(SLIDE)) {
            case 0 -> 0;
            case 1 -> WorldRules.SENKAIMON_HALF_LIGHT;
            default -> WorldRules.SENKAIMON_PORTAL_LIGHT;
        };
    }

    /** The part of the cell its door leaf still fills, or the sheet of light once it is open. */
    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        Direction.Axis axis = state.getValue(AXIS);
        int slide = state.getValue(SLIDE);
        if (slide >= OPEN) {
            return LIGHT.get(axis);
        }
        Leaf leaf = state.getValue(LEAF);
        if (slide == 0 || leaf == Leaf.BOTH) {
            return DOOR.get(axis);
        }
        if (axis == Direction.Axis.X) {
            return leaf == Leaf.NEG ? HALF_X_NEG : HALF_X_POS;
        }
        return leaf == Leaf.NEG ? HALF_Z_NEG : HALF_Z_POS;
    }

    /** A leaf is solid until it is out of the way; the light never is. (The block is registered without collision.) */
    @Override
    protected VoxelShape getCollisionShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return isOpen(state) ? Shapes.empty() : this.getShape(state, level, pos, context);
    }

    /** One step of the doors sliding apart (scheduled by {@link SenkaimonShape#open}). */
    @Override
    protected void tick(BlockState state, ServerLevel level, BlockPos pos, RandomSource random) {
        if (isOpen(state)) {
            return;
        }
        int next = state.getValue(LEAF) == Leaf.BOTH ? OPEN : state.getValue(SLIDE) + 1;
        level.setBlock(pos, state.setValue(SLIDE, next), Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE);
        if (next < OPEN) {
            level.scheduleTick(pos, this, WorldRules.SENKAIMON_SLIDE_TICKS);
        }
        // One voice per column: the bottom cell speaks for the leaf above it.
        if (!level.getBlockState(pos.below()).is(this)) {
            level.playSound(null, pos, SoundEvents.BAMBOO_WOOD_DOOR_OPEN, SoundSource.BLOCKS, 0.45f, 1.25f + random.nextFloat() * 0.2f);
            if (next == OPEN && state.getValue(EDGE)) {
                // The last leaves reach the pillars: the gate stands open.
                level.playSound(null, pos, SoundEvents.AMETHYST_BLOCK_RESONATE, SoundSource.BLOCKS, 0.9f, 0.8f);
            }
        }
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
        if (!isOpen(state) || !(entity instanceof Player player) || !entity.canUsePortal(false)) {
            return;
        }
        if (carries(state, level, pos, player)) {
            entity.setAsInsidePortal(this, pos);
            return;
        }
        if (player instanceof ServerPlayer serverPlayer) {
            pushBack(serverPlayer, state, pos);
        }
    }

    /**
     * Whether this cell would carry {@code player} across: it is fully open, and the player is a Soul Reaper, a Hollow
     * (who is never guided and always falls into the Dangai, {@link #getPortalDestination}) or the gate has a Reishi
     * Converter. The server decides the crossing; the client asks only to draw the light closing in.
     */
    public static boolean carries(BlockState state, BlockGetter level, BlockPos pos, Player player) {
        if (!isOpen(state)) {
            return false;
        }
        SoulData data = Progression.get(player);
        return data.isSoulReaper() || data.isHollow() || hasConverter(level, pos, state);
    }

    /** True if this gate carries a Reishi Converter on its lintel, which lets anyone pass. */
    private static boolean hasConverter(BlockGetter level, BlockPos pos, BlockState state) {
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
        BlockState entry = currentLevel.getBlockState(portalEntryPos);
        if (entry.is(this)) {
            // A gate from before the frame had footings, roof ends and leaf ends gets them the first time it is used.
            SenkaimonShape.Result gate = SenkaimonShape.find(currentLevel, portalEntryPos, entry.getValue(AXIS));
            if (gate.found()) {
                gate.shape().dress(currentLevel);
            }
        }
        // A Hell Butterfly anywhere in the inventory guides the traveller; without one they fall into the Dangai.
        // A butterfly never guides a Hollow (Design/Paths.md, "Path rules"): a Hollow always falls.
        TeleportTransition destination;
        if (entity instanceof ServerPlayer player && (Progression.get(player).isHollow()
                || !player.getInventory().contains(stack -> stack.is(WorldBlocks.HELL_BUTTERFLY.get())))) {
            destination = Dangai.enter(currentLevel, player, portalEntryPos);
        } else {
            destination = Travel.senkaimon(currentLevel, entity);
        }
        if (destination != null) {
            Travel.senkaimonDeparture(currentLevel, entity);
        }
        return destination;
    }

    @Override
    public void animateTick(BlockState state, Level level, BlockPos pos, RandomSource random) {
        if (!isOpen(state)) {
            return;
        }
        if (random.nextInt(160) == 0) {
            level.playLocalSound(pos.getX() + 0.5, pos.getY() + 0.5, pos.getZ() + 0.5, SoundEvents.AMETHYST_BLOCK_CHIME, SoundSource.BLOCKS,
                    0.5f, random.nextFloat() * 0.3f + 0.6f, false);
        }
        if (random.nextInt(4) == 0) {
            // A mote leaves the sheet of light on one side or the other and drifts up.
            boolean alongX = state.getValue(AXIS) == Direction.Axis.X;
            double out = (random.nextBoolean() ? 1 : -1) * (0.15 + random.nextDouble() * 0.35);
            double along = random.nextDouble();
            level.addParticle(MOTE, pos.getX() + (alongX ? along : 0.5 + out), pos.getY() + random.nextDouble(),
                    pos.getZ() + (alongX ? 0.5 + out : along), 0, 0.03, 0);
        }
    }

    @Override
    protected ItemStack getCloneItemStack(LevelReader level, BlockPos pos, BlockState state, boolean includeData) {
        return ItemStack.EMPTY;
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(AXIS, LEAF, SLIDE, EDGE);
    }
}
