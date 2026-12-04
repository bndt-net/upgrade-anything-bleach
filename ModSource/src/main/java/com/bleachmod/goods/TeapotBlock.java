package com.bleachmod.goods;

import java.util.Locale;

import org.jspecify.annotations.Nullable;

import com.bleachmod.quest.QuestEvent;
import com.bleachmod.quest.Quests;

import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.util.StringRepresentable;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.component.BlockItemStateProperties;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.EntityBlock;
import net.minecraft.world.level.block.Mirror;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * The teapot, kyusu (Design/Expansion.md 23.1). Use a hot {@link KettleBlock kettle} on it for hot water (as many
 * servings as the kettle held, up to 4); add one portion of tea leaves within 2 minutes or the water goes cold and is
 * poured away; the leaves steep for 30 s, then the tea is ready for 3 minutes before it stews into bitter tea. An empty
 * cup on a ready or stewed pot takes one serving. What steeps and when it next changes is in {@link TeapotBlockEntity};
 * the stage and the servings are the block state (so models and the comparator can read them). Server decides.
 */
public class TeapotBlock extends Block implements EntityBlock {
    /** The stage of the brew. */
    public enum Brew implements StringRepresentable {
        EMPTY, WATER, STEEPING, READY, STEWED;

        @Override
        public String getSerializedName() {
            return name().toLowerCase(Locale.ROOT);
        }

        boolean pourable() {
            return this == READY || this == STEWED;
        }
    }

    public static final EnumProperty<Direction> FACING = BlockStateProperties.HORIZONTAL_FACING;
    public static final EnumProperty<Brew> BREW = EnumProperty.create("brew", Brew.class);
    public static final IntegerProperty SERVINGS = IntegerProperty.create("servings", 0, GoodsStats.KETTLE_CAPACITY);
    private static final VoxelShape SHAPE = Shapes.or(Block.box(4.0, 0.0, 4.0, 12.0, 6.0, 12.0), Block.box(6.0, 6.0, 6.0, 10.0, 8.0, 10.0));

    public TeapotBlock(Properties properties) {
        super(properties);
        registerDefaultState(this.stateDefinition.any().setValue(FACING, Direction.NORTH).setValue(BREW, Brew.EMPTY).setValue(SERVINGS, 0));
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        return defaultBlockState().setValue(FACING, context.getHorizontalDirection().getClockWise());
    }

    @Override
    public @Nullable BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
        return new TeapotBlockEntity(pos, state);
    }

    // ------------------------------------------------------------------ use

    @Override
    protected InteractionResult useItemOn(ItemStack stack, BlockState state, Level level, BlockPos pos, Player player, InteractionHand hand,
            BlockHitResult hit) {
        if (!(level.getBlockEntity(pos) instanceof TeapotBlockEntity pot)) {
            return InteractionResult.TRY_WITH_EMPTY_HAND;
        }
        Brew brew = state.getValue(BREW);
        if (stack.is(GoodsItems.IRON_KETTLE.get())) {
            return brew == Brew.EMPTY ? pourWater(stack, state, level, pos, player, pot) : InteractionResult.PASS;
        }
        TeaBlend blend = TeaBlend.ofLeaves(stack);
        if (blend != null) {
            if (brew != Brew.WATER) {
                if (!level.isClientSide()) {
                    player.sendOverlayMessage(Component.translatable("message.bleachmod.teapot.needs_water").withStyle(ChatFormatting.GRAY));
                }
                return InteractionResult.FAIL;
            }
            if (!level.isClientSide()) {
                stack.consume(1, player);
                pot.set(blend, level.getGameTime() + GoodsStats.TEAPOT_STEEP_TICKS);
                level.setBlock(pos, state.setValue(BREW, Brew.STEEPING), Block.UPDATE_ALL);
                level.scheduleTick(pos, this, GoodsStats.TEAPOT_STEEP_TICKS);
                level.playSound(null, pos, SoundEvents.AZALEA_LEAVES_PLACE, SoundSource.BLOCKS, 0.7f, 1.2f);
            }
            return InteractionResult.SUCCESS;
        }
        if (stack.is(GoodsItems.TEA_CUP.get()) && brew.pourable()) {
            if (!level.isClientSide()) {
                pourCup(stack, state, level, pos, player, hand, pot);
            }
            return InteractionResult.SUCCESS;
        }
        return InteractionResult.TRY_WITH_EMPTY_HAND;
    }

    /** Hot water from a boiling kettle (or one picked up off the boil within the last minute). */
    private InteractionResult pourWater(ItemStack kettle, BlockState state, Level level, BlockPos pos, Player player, TeapotBlockEntity pot) {
        BlockItemStateProperties props = kettle.getOrDefault(DataComponents.BLOCK_STATE, BlockItemStateProperties.EMPTY);
        Integer water = props.get(KettleBlock.WATER);
        Long hot = kettle.get(GoodsItems.HOT_UNTIL.get());
        if (water == null || water <= 0) {
            if (!level.isClientSide()) {
                player.sendOverlayMessage(Component.translatable("message.bleachmod.teapot.kettle_empty").withStyle(ChatFormatting.GRAY));
            }
            return InteractionResult.FAIL;
        }
        if (hot == null || level.getGameTime() >= hot) {
            if (!level.isClientSide()) {
                player.sendOverlayMessage(Component.translatable("message.bleachmod.teapot.kettle_cold").withStyle(ChatFormatting.GRAY));
            }
            return InteractionResult.FAIL;
        }
        if (!level.isClientSide()) {
            int poured = Math.min(water, GoodsStats.KETTLE_CAPACITY);
            int left = water - poured;
            if (left > 0) {
                kettle.set(DataComponents.BLOCK_STATE, props.with(KettleBlock.WATER, left));
            } else {
                kettle.remove(DataComponents.BLOCK_STATE);
                kettle.remove(GoodsItems.HOT_UNTIL.get());
            }
            pot.set(null, level.getGameTime() + GoodsStats.TEAPOT_WATER_COLD_TICKS);
            level.setBlock(pos, state.setValue(BREW, Brew.WATER).setValue(SERVINGS, poured), Block.UPDATE_ALL);
            level.scheduleTick(pos, this, GoodsStats.TEAPOT_WATER_COLD_TICKS);
            level.playSound(null, pos, SoundEvents.BOTTLE_EMPTY, SoundSource.BLOCKS, 1f, 0.8f);
        }
        return InteractionResult.SUCCESS;
    }

    private void pourCup(ItemStack cup, BlockState state, Level level, BlockPos pos, Player player, InteractionHand hand, TeapotBlockEntity pot) {
        TeaBlend blend = pot.blend();
        if (blend == null) {
            return;
        }
        ItemStack tea;
        if (state.getValue(BREW) == Brew.STEWED) {
            tea = new ItemStack(GoodsItems.CUP_OF_BITTER_TEA.get());
            tea.set(GoodsItems.TEA_BLEND.get(), blend.id);
        } else {
            tea = new ItemStack(blend.cup());
        }
        cup.consume(1, player);
        if (cup.isEmpty()) {
            player.setItemInHand(hand, tea);
        } else if (!player.getInventory().add(tea)) {
            player.spawnAtLocation((ServerLevel) level, tea);
        }
        int servings = state.getValue(SERVINGS) - 1;
        if (servings <= 0) {
            pot.set(null, 0L);
            level.setBlock(pos, state.setValue(BREW, Brew.EMPTY).setValue(SERVINGS, 0), Block.UPDATE_ALL);
        } else {
            level.setBlock(pos, state.setValue(SERVINGS, servings), Block.UPDATE_ALL);
        }
        level.playSound(null, pos, SoundEvents.BOTTLE_FILL, SoundSource.BLOCKS, 0.8f, 1.3f);
        if (player instanceof ServerPlayer serverPlayer) {
            Quests.trigger(serverPlayer, QuestEvent.ABILITY, "tea_brewed", 1);
        }
    }

    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        if (!level.isClientSide() && level.getBlockEntity(pos) instanceof TeapotBlockEntity pot) {
            Brew brew = state.getValue(BREW);
            Component blend = pot.blend() == null ? Component.empty() : Component.translatable(pot.blend().nameKey());
            player.sendOverlayMessage(Component.translatable("message.bleachmod.teapot." + brew.getSerializedName(), blend,
                    state.getValue(SERVINGS)).withStyle(ChatFormatting.GRAY));
        }
        return InteractionResult.SUCCESS;
    }

    // ------------------------------------------------------------------ time

    @Override
    protected void tick(BlockState state, ServerLevel level, BlockPos pos, RandomSource random) {
        if (!(level.getBlockEntity(pos) instanceof TeapotBlockEntity pot)) {
            return;
        }
        long now = level.getGameTime();
        if (now < pot.due()) {
            // A tick left over from an earlier stage: make sure the real one is coming, then wait for it.
            if (!level.getBlockTicks().hasScheduledTick(pos, this)) {
                level.scheduleTick(pos, this, (int) Math.min(Integer.MAX_VALUE, pot.due() - now));
            }
            return;
        }
        switch (state.getValue(BREW)) {
            case WATER -> {
                pot.set(null, 0L);
                level.setBlock(pos, state.setValue(BREW, Brew.EMPTY).setValue(SERVINGS, 0), Block.UPDATE_ALL);
            }
            case STEEPING -> {
                pot.set(pot.blend(), now + GoodsStats.TEAPOT_STEW_TICKS);
                level.setBlock(pos, state.setValue(BREW, Brew.READY), Block.UPDATE_ALL);
                level.scheduleTick(pos, this, GoodsStats.TEAPOT_STEW_TICKS);
                level.playSound(null, pos, SoundEvents.BREWING_STAND_BREW, SoundSource.BLOCKS, 0.5f, 1.4f);
            }
            case READY -> level.setBlock(pos, state.setValue(BREW, Brew.STEWED), Block.UPDATE_ALL);
            default -> {
            }
        }
    }

    // ------------------------------------------------------------------ comparator, looks

    @Override
    protected boolean hasAnalogOutputSignal(BlockState state) {
        return true;
    }

    /** Hot water or steeping: the servings (1 to 4). Ready or stewed: 3 per serving + 3 (6 to 15). Empty: 0. */
    @Override
    protected int getAnalogOutputSignal(BlockState state, Level level, BlockPos pos, Direction direction) {
        int servings = state.getValue(SERVINGS);
        return switch (state.getValue(BREW)) {
            case EMPTY -> 0;
            case WATER, STEEPING -> servings;
            case READY, STEWED -> Math.min(15, servings * 3 + 3);
        };
    }

    @Override
    public void animateTick(BlockState state, Level level, BlockPos pos, RandomSource random) {
        Brew brew = state.getValue(BREW);
        if (brew == Brew.EMPTY || brew == Brew.STEWED && random.nextInt(3) != 0) {
            return;
        }
        if (random.nextInt(brew == Brew.READY ? 2 : 4) == 0) {
            level.addParticle(ParticleTypes.WHITE_SMOKE, pos.getX() + 0.5 + (random.nextDouble() - 0.5) * 0.15, pos.getY() + 0.55,
                    pos.getZ() + 0.5 + (random.nextDouble() - 0.5) * 0.15, 0.0, 0.03, 0.0);
        }
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return SHAPE;
    }

    @Override
    protected BlockState rotate(BlockState state, Rotation rotation) {
        return state.setValue(FACING, rotation.rotate(state.getValue(FACING)));
    }

    @Override
    protected BlockState mirror(BlockState state, Mirror mirror) {
        return state.rotate(mirror.getRotation(state.getValue(FACING)));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(FACING, BREW, SERVINGS);
    }
}
