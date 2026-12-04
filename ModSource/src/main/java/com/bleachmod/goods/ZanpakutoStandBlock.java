package com.bleachmod.goods;

import java.util.Map;

import org.jspecify.annotations.Nullable;

import com.bleachmod.core.ModKeys;

import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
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
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * A katana rack: on the floor (two uprights on a base) or on a wall (two pegs). Holds one Asauchi or Zanpakuto, drawn
 * with the sword's own item model ({@code goods.client.ZanpakutoStandRenderer}). A sword on a stand is not held, so it
 * does not count for the one-sword rule; taking one off obeys the rule (refused with the usual message if the player
 * already carries a sword). {@code facing} is the side the rack faces (towards the player who placed it).
 */
public class ZanpakutoStandBlock extends Block implements EntityBlock {
    public static final EnumProperty<Direction> FACING = BlockStateProperties.HORIZONTAL_FACING;
    public static final BooleanProperty WALL = BooleanProperty.create("wall");
    private static final Map<Direction, VoxelShape> FLOOR_SHAPES = Shapes.rotateHorizontal(
            Shapes.or(Block.box(1.0, 0.0, 5.0, 15.0, 1.0, 11.0), Block.box(2.0, 1.0, 6.0, 4.0, 11.0, 10.0),
                    Block.box(12.0, 1.0, 6.0, 14.0, 11.0, 10.0)));
    private static final Map<Direction, VoxelShape> WALL_SHAPES = Shapes.rotateHorizontal(
            Shapes.or(Block.box(1.0, 4.0, 15.0, 15.0, 10.0, 16.0), Block.box(2.0, 5.0, 11.0, 4.0, 8.0, 15.0),
                    Block.box(12.0, 5.0, 11.0, 14.0, 8.0, 15.0)));

    public ZanpakutoStandBlock(Properties properties) {
        super(properties);
        registerDefaultState(this.stateDefinition.any().setValue(FACING, Direction.NORTH).setValue(WALL, false));
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        Direction face = context.getClickedFace();
        if (face.getAxis().isHorizontal()) {
            return defaultBlockState().setValue(WALL, true).setValue(FACING, face);
        }
        return defaultBlockState().setValue(FACING, context.getHorizontalDirection().getOpposite());
    }

    @Override
    public @Nullable BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
        return new ZanpakutoStandBlockEntity(pos, state);
    }

    /** A sword in hand on an empty stand: put it on. Anything else falls through to {@link #useWithoutItem}. */
    @Override
    protected InteractionResult useItemOn(ItemStack stack, BlockState state, Level level, BlockPos pos, Player player, InteractionHand hand,
            BlockHitResult hit) {
        if (!stack.is(ModKeys.ZANPAKUTO) || !(level.getBlockEntity(pos) instanceof ZanpakutoStandBlockEntity stand) || !stand.sword().isEmpty()) {
            return InteractionResult.TRY_WITH_EMPTY_HAND;
        }
        if (!level.isClientSide()) {
            stand.setSword(stack.copyWithCount(1));
            stack.shrink(1);
            level.playSound(null, pos, SoundEvents.ARMOR_EQUIP_IRON.value(), SoundSource.BLOCKS, 0.8f, 1.2f);
        }
        return InteractionResult.SUCCESS;
    }

    /** Take the sword, unless the player already carries one. */
    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        if (!(level.getBlockEntity(pos) instanceof ZanpakutoStandBlockEntity stand) || stand.sword().isEmpty()) {
            return InteractionResult.PASS;
        }
        if (level.isClientSide()) {
            return InteractionResult.SUCCESS;
        }
        if (!player.isCreative() && !player.isSpectator() && carriesSword(player)) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.one_sword").withStyle(ChatFormatting.RED));
            return InteractionResult.FAIL;
        }
        ItemStack sword = stand.sword();
        stand.setSword(ItemStack.EMPTY);
        if (player.getMainHandItem().isEmpty()) {
            player.setItemInHand(InteractionHand.MAIN_HAND, sword);
        } else if (!player.getInventory().add(sword)) {
            player.spawnAtLocation((net.minecraft.server.level.ServerLevel) level, sword);
        }
        level.playSound(null, pos, SoundEvents.ARMOR_EQUIP_IRON.value(), SoundSource.BLOCKS, 0.8f, 0.9f);
        return InteractionResult.SUCCESS;
    }

    /** Same count as combat/OneSword: the whole inventory (off hand included) and the cursor. */
    private static boolean carriesSword(Player player) {
        Inventory inventory = player.getInventory();
        for (int slot = 0; slot < inventory.getContainerSize(); slot++) {
            if (inventory.getItem(slot).is(ModKeys.ZANPAKUTO)) {
                return true;
            }
        }
        return player.containerMenu.getCarried().is(ModKeys.ZANPAKUTO);
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return (state.getValue(WALL) ? WALL_SHAPES : FLOOR_SHAPES).get(state.getValue(FACING));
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
        builder.add(FACING, WALL);
    }
}
