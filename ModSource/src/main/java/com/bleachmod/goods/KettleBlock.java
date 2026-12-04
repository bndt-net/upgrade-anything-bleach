package com.bleachmod.goods;

import org.jspecify.annotations.Nullable;

import com.bleachmod.BleachMod;

import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.TagKey;
import net.minecraft.util.RandomSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.ItemUtils;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.alchemy.PotionContents;
import net.minecraft.world.item.alchemy.Potions;
import net.minecraft.world.item.component.BlockItemStateProperties;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Mirror;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.level.redstone.Orientation;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * The iron kettle, tetsubin (Design/Expansion.md 23.1). Its whole state is the block state: how much water it holds
 * (0 to 4 servings) and whether it boils. Water over a heat source ({@code #bleachmod:heats_kettle}, lit if it can be
 * lit) boils after 10 s; off the heat it cools after 30 s. Steam rises from the spout while it boils. Sneak-use with an
 * empty hand picks it up with its water; taken off the boil it stays hot in the hand for a minute ({@link
 * GoodsItems#HOT_UNTIL}), long enough to fill a {@link TeapotBlock}. Server decides; scheduled ticks survive a restart.
 */
public class KettleBlock extends Block {
    public static final EnumProperty<Direction> FACING = BlockStateProperties.HORIZONTAL_FACING;
    public static final IntegerProperty WATER = IntegerProperty.create("water", 0, GoodsStats.KETTLE_CAPACITY);
    public static final BooleanProperty BOILING = BooleanProperty.create("boiling");
    /** What may heat a kettle from directly below. Tag file: data/bleachmod/tags/block/heats_kettle.json. */
    public static final TagKey<Block> HEATS_KETTLE = TagKey.create(Registries.BLOCK, BleachMod.id("heats_kettle"));
    private static final VoxelShape SHAPE = Shapes.or(Block.box(4.0, 0.0, 4.0, 12.0, 8.0, 12.0), Block.box(6.0, 8.0, 6.0, 10.0, 10.0, 10.0));

    public KettleBlock(Properties properties) {
        super(properties);
        registerDefaultState(this.stateDefinition.any().setValue(FACING, Direction.NORTH).setValue(WATER, 0).setValue(BOILING, false));
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        return defaultBlockState().setValue(FACING, context.getHorizontalDirection().getOpposite());
    }

    /** A heat source directly below: in the tag, and lit if it has a lit state. */
    public static boolean heated(LevelReader level, BlockPos pos) {
        BlockState below = level.getBlockState(pos.below());
        if (!below.is(HEATS_KETTLE)) {
            return false;
        }
        return !below.hasProperty(BlockStateProperties.LIT) || below.getValue(BlockStateProperties.LIT);
    }

    @Override
    public void setPlacedBy(Level level, BlockPos pos, BlockState state, @Nullable LivingEntity by, ItemStack stack) {
        Long hot = stack.get(GoodsItems.HOT_UNTIL.get());
        if (!level.isClientSide() && hot != null && level.getGameTime() < hot && state.getValue(WATER) > 0) {
            level.setBlock(pos, state.setValue(BOILING, true), Block.UPDATE_ALL);
        }
    }

    @Override
    protected void onPlace(BlockState state, Level level, BlockPos pos, BlockState oldState, boolean movedByPiston) {
        if (!level.isClientSide()) {
            checkHeat(state, level, pos);
        }
    }

    @Override
    protected void neighborChanged(BlockState state, Level level, BlockPos pos, Block block, @Nullable Orientation orientation, boolean movedByPiston) {
        if (!level.isClientSide()) {
            checkHeat(state, level, pos);
        }
    }

    /** Schedules a boil (water over heat) or a cool-down (boiling off the heat); the tick decides on what it then finds. */
    private void checkHeat(BlockState state, Level level, BlockPos pos) {
        boolean heat = heated(level, pos);
        boolean boiling = state.getValue(BOILING);
        int water = state.getValue(WATER);
        if (level.getBlockTicks().hasScheduledTick(pos, this)) {
            return;
        }
        if (water > 0 && heat && !boiling) {
            level.scheduleTick(pos, this, GoodsStats.KETTLE_BOIL_TICKS);
        } else if (boiling && (!heat || water == 0)) {
            level.scheduleTick(pos, this, water == 0 ? 1 : GoodsStats.KETTLE_COOL_TICKS);
        }
    }

    @Override
    protected void tick(BlockState state, ServerLevel level, BlockPos pos, RandomSource random) {
        boolean heat = heated(level, pos);
        int water = state.getValue(WATER);
        boolean boil = water > 0 && heat;
        if (boil != state.getValue(BOILING)) {
            level.setBlock(pos, state.setValue(BOILING, boil), Block.UPDATE_ALL);
            if (boil) {
                level.playSound(null, pos, SoundEvents.BUBBLE_COLUMN_UPWARDS_AMBIENT, SoundSource.BLOCKS, 0.6f, 1.4f);
            }
        } else {
            checkHeat(state, level, pos);
        }
    }

    // ------------------------------------------------------------------ filling and picking up

    @Override
    protected InteractionResult useItemOn(ItemStack stack, BlockState state, Level level, BlockPos pos, Player player, InteractionHand hand,
            BlockHitResult hit) {
        int water = state.getValue(WATER);
        boolean bucket = stack.is(Items.WATER_BUCKET);
        PotionContents potion = stack.get(DataComponents.POTION_CONTENTS);
        boolean bottle = stack.is(Items.POTION) && potion != null && potion.is(Potions.WATER);
        if (!bucket && !bottle) {
            return InteractionResult.TRY_WITH_EMPTY_HAND;
        }
        if (water >= GoodsStats.KETTLE_CAPACITY) {
            return InteractionResult.PASS;
        }
        if (!level.isClientSide()) {
            int filled = bucket ? GoodsStats.KETTLE_CAPACITY : Math.min(GoodsStats.KETTLE_CAPACITY, water + 1);
            // Fresh cold water stops the boil until it heats again.
            level.setBlock(pos, state.setValue(WATER, filled).setValue(BOILING, false), Block.UPDATE_ALL);
            player.setItemInHand(hand, ItemUtils.createFilledResult(stack, player, new ItemStack(bucket ? Items.BUCKET : Items.GLASS_BOTTLE)));
            level.playSound(null, pos, bucket ? SoundEvents.BUCKET_EMPTY : SoundEvents.BOTTLE_EMPTY, SoundSource.BLOCKS, 1f, 1f);
        }
        return InteractionResult.SUCCESS;
    }

    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        if (!player.getMainHandItem().isEmpty()) {
            return InteractionResult.PASS;
        }
        if (!level.isClientSide()) {
            if (player.isSecondaryUseActive()) {
                player.setItemInHand(InteractionHand.MAIN_HAND, asItem(level, state));
                level.removeBlock(pos, false);
                level.playSound(null, pos, SoundEvents.LANTERN_BREAK, SoundSource.BLOCKS, 0.7f, 1.2f);
            } else {
                int water = state.getValue(WATER);
                String key = water == 0 ? "message.bleachmod.kettle.empty"
                        : state.getValue(BOILING) ? "message.bleachmod.kettle.boiling"
                        : heated(level, pos) ? "message.bleachmod.kettle.heating" : "message.bleachmod.kettle.cold";
                player.sendOverlayMessage(Component.translatable(key, water).withStyle(ChatFormatting.GRAY));
            }
        }
        return InteractionResult.SUCCESS;
    }

    /** The kettle as an item: its water in the block-state component, and hot for a minute if it was boiling. */
    static ItemStack asItem(Level level, BlockState state) {
        ItemStack out = new ItemStack(GoodsItems.IRON_KETTLE.get());
        int water = state.getValue(WATER);
        if (water > 0) {
            out.set(DataComponents.BLOCK_STATE, BlockItemStateProperties.EMPTY.with(WATER, water));
            if (state.getValue(BOILING)) {
                out.set(GoodsItems.HOT_UNTIL.get(), level.getGameTime() + GoodsStats.KETTLE_HOT_IN_HAND_TICKS);
            }
        }
        return out;
    }

    // ------------------------------------------------------------------ looks

    @Override
    public void animateTick(BlockState state, Level level, BlockPos pos, RandomSource random) {
        if (!state.getValue(BOILING)) {
            return;
        }
        Direction facing = state.getValue(FACING);
        double x = pos.getX() + 0.5 + facing.getStepX() * 0.44;
        double z = pos.getZ() + 0.5 + facing.getStepZ() * 0.44;
        level.addParticle(ParticleTypes.WHITE_SMOKE, x, pos.getY() + 0.5, z, facing.getStepX() * 0.01, 0.04, facing.getStepZ() * 0.01);
        if (random.nextInt(3) == 0) {
            level.addParticle(ParticleTypes.WHITE_SMOKE, pos.getX() + 0.5, pos.getY() + 0.66, pos.getZ() + 0.5, 0.0, 0.03, 0.0);
        }
        if (random.nextInt(12) == 0) {
            level.playLocalSound(pos, SoundEvents.BUBBLE_COLUMN_BUBBLE_POP, SoundSource.BLOCKS, 0.4f, 0.8f + random.nextFloat() * 0.4f, false);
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
        builder.add(FACING, WATER, BOILING);
    }
}
