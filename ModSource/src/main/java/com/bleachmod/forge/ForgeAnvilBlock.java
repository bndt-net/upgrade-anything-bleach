package com.bleachmod.forge;

import java.util.Map;

import org.jspecify.annotations.Nullable;

import com.bleachmod.forge.ForgeComponents.Workpiece;

import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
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
import net.minecraft.world.level.block.entity.BlockEntityTicker;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * The swordsmith's anvil. A glowing workpiece (held, or carried with tongs) is laid on it; left-click with a hammer
 * strikes ({@link ForgeEvents#onLeftClickBlock}). A fitting used on it with the sword in the off hand fits the sword.
 */
public class ForgeAnvilBlock extends Block implements EntityBlock {
    public static final EnumProperty<Direction> FACING = BlockStateProperties.HORIZONTAL_FACING;
    private static final Map<Direction, VoxelShape> SHAPES = Shapes.rotateHorizontal(Shapes.or(
            Block.box(2.0, 0.0, 3.0, 14.0, 4.0, 13.0), Block.box(4.0, 4.0, 5.0, 12.0, 8.0, 11.0), Block.box(1.0, 8.0, 3.0, 15.0, 11.0, 13.0)));

    public ForgeAnvilBlock(Properties properties) {
        super(properties);
        registerDefaultState(this.stateDefinition.any().setValue(FACING, Direction.NORTH));
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        return defaultBlockState().setValue(FACING, context.getHorizontalDirection().getOpposite());
    }

    @Override
    public @Nullable BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
        return new ForgeAnvilBlockEntity(pos, state);
    }

    @Override
    @SuppressWarnings("unchecked")
    public <T extends BlockEntity> @Nullable BlockEntityTicker<T> getTicker(Level level, BlockState state, BlockEntityType<T> type) {
        if (type != ForgeBlocks.FORGE_ANVIL_ENTITY.get()) {
            return null;
        }
        BlockEntityTicker<ForgeAnvilBlockEntity> ticker = level.isClientSide() ? ForgeAnvilBlockEntity::clientTick : ForgeAnvilBlockEntity::serverTick;
        return (BlockEntityTicker<T>) ticker;
    }

    @Override
    protected InteractionResult useItemOn(ItemStack stack, BlockState state, Level level, BlockPos pos, Player player, InteractionHand hand,
            BlockHitResult hit) {
        if (!(level.getBlockEntity(pos) instanceof ForgeAnvilBlockEntity anvil)) {
            return InteractionResult.TRY_WITH_EMPTY_HAND;
        }
        if (stack.getItem() instanceof FittingItem fitting && hand == InteractionHand.MAIN_HAND) {
            if (!level.isClientSide()) {
                Forging.fit((ServerPlayer) player, (ServerLevel) level, pos, stack, fitting);
            }
            return InteractionResult.SUCCESS;
        }
        if (Forging.isTongs(stack)) {
            if (level.isClientSide()) {
                return InteractionResult.SUCCESS;
            }
            if (!anvil.piece().isEmpty()) {
                Forging.give(player, anvil.take());
                level.playSound(null, pos, SoundEvents.CHAIN_HIT, SoundSource.BLOCKS, 0.6f, 1.2f);
                return InteractionResult.SUCCESS;
            }
            int slot = Forging.findGlowing(player, level.getGameTime(), false);
            if (slot < 0) {
                player.sendOverlayMessage(Component.translatable("message.bleachmod.forge.nothing_hot"));
                return InteractionResult.FAIL;
            }
            Inventory inventory = player.getInventory();
            return tryPlace(inventory.getItem(slot), anvil, level, pos, (ServerPlayer) player);
        }
        if (stack.getItem() instanceof WorkpieceItem && anvil.piece().isEmpty()) {
            if (level.isClientSide()) {
                return InteractionResult.SUCCESS;
            }
            return tryPlace(stack, anvil, level, pos, (ServerPlayer) player);
        }
        return InteractionResult.TRY_WITH_EMPTY_HAND;
    }

    /** Lays a glowing, unfinished piece on the anvil if every rule allows it (server). */
    private static InteractionResult tryPlace(ItemStack stack, ForgeAnvilBlockEntity anvil, Level level, BlockPos pos, ServerPlayer player) {
        WorkpieceItem item = (WorkpieceItem) stack.getItem();
        Workpiece w = WorkpieceItem.state(stack);
        long now = level.getGameTime();
        String refusal = null;
        if (!item.kind().needsHeat()) {
            refusal = "message.bleachmod.forge.wrap_no_anvil";
        } else if (w.strikes() >= item.kind().strikes()) {
            refusal = "message.bleachmod.forge.quench_now";
        } else if (w.stage() != Workpiece.HOT || !w.glowing(now)) {
            refusal = "message.bleachmod.forge.too_cold";
        } else if (item.kind().needsGreatForge() && !Forging.nearKindledForge(level, pos)) {
            refusal = "message.bleachmod.forge.needs_great_forge";
        } else if (item.needsWhiteHeat() && !w.white()) {
            refusal = "message.bleachmod.forge.needs_white";
        } else if (item.kind() == WorkpieceItem.Kind.ASAUCHI && !Forging.mayForgeAsauchi(player)) {
            refusal = "message.bleachmod.forge.steel_refuses";
        }
        if (refusal != null) {
            player.sendOverlayMessage(Component.translatable(refusal).withStyle(ChatFormatting.GRAY));
            return InteractionResult.FAIL;
        }
        anvil.place(stack.copyWithCount(1), now);
        stack.shrink(1);
        level.playSound(null, pos, SoundEvents.ANVIL_PLACE, SoundSource.BLOCKS, 0.4f, 1.4f);
        return InteractionResult.SUCCESS;
    }

    /** Bare hand: a cold piece comes back; a glowing one burns and falls. */
    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        if (!(level.getBlockEntity(pos) instanceof ForgeAnvilBlockEntity anvil) || anvil.piece().isEmpty()
                || !player.getMainHandItem().isEmpty()) {
            return InteractionResult.PASS;
        }
        if (level.isClientSide()) {
            return InteractionResult.SUCCESS;
        }
        boolean hot = anvil.glowing(level.getGameTime());
        ItemStack piece = anvil.take();
        if (hot && !player.isCreative()) {
            Forging.burn((ServerPlayer) player, (ServerLevel) level, Vec3.atCenterOf(pos).add(0, 0.8, 0), piece);
        } else {
            Forging.give(player, piece);
        }
        return InteractionResult.SUCCESS;
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return SHAPES.get(state.getValue(FACING));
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
        builder.add(FACING);
    }
}
