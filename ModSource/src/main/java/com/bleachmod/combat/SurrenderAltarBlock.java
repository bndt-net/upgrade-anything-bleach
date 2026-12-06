package com.bleachmod.combat;

import java.util.Map;

import org.jspecify.annotations.Nullable;

import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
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
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * The Altar of Surrender, the heart of the {@link SurrenderShrine}. Its front faces the player who places it; the mat
 * goes in front. Use a sealed sword (or an Asauchi) you own on it to lay it on the rest; kneel on the mat to give it
 * up ({@link SurrenderAltarBlockEntity}). An empty hand takes back what lies there, or, with nothing on it, shows the
 * shrine's missing blocks. {@code consecrated} while the whole shrine stands.
 */
public class SurrenderAltarBlock extends Block implements EntityBlock {
    public static final EnumProperty<Direction> FACING = BlockStateProperties.HORIZONTAL_FACING;
    public static final BooleanProperty CONSECRATED = BooleanProperty.create("consecrated");
    private static final Map<Direction, VoxelShape> SHAPES = Shapes.rotateHorizontal(Shapes.or(
            Block.box(0.5, 0.0, 1.5, 15.5, 1.5, 14.5), Block.box(2.0, 1.5, 3.0, 14.0, 5.5, 13.0), Block.box(1.0, 5.5, 2.0, 15.0, 7.5, 14.0),
            Block.box(2.5, 7.5, 6.5, 13.5, 12.5, 9.5)));

    public SurrenderAltarBlock(Properties properties) {
        super(properties);
        registerDefaultState(this.stateDefinition.any().setValue(FACING, Direction.NORTH).setValue(CONSECRATED, false));
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        return defaultBlockState().setValue(FACING, context.getHorizontalDirection().getOpposite());
    }

    @Override
    public @Nullable BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
        return new SurrenderAltarBlockEntity(pos, state);
    }

    @Override
    @SuppressWarnings("unchecked")
    public <T extends BlockEntity> @Nullable BlockEntityTicker<T> getTicker(Level level, BlockState state, BlockEntityType<T> type) {
        if (level.isClientSide() || type != CombatBlocks.SURRENDER_ALTAR_ENTITY.get()) {
            return null;
        }
        BlockEntityTicker<SurrenderAltarBlockEntity> ticker = SurrenderAltarBlockEntity::serverTick;
        return (BlockEntityTicker<T>) ticker;
    }

    /** A sword you own: laid on the rest (sealed only). */
    @Override
    protected InteractionResult useItemOn(ItemStack stack, BlockState state, Level level, BlockPos pos, Player player, InteractionHand hand,
            BlockHitResult hit) {
        if (!(stack.getItem() instanceof BladeItem) || !(level.getBlockEntity(pos) instanceof SurrenderAltarBlockEntity altar)) {
            return InteractionResult.TRY_WITH_EMPTY_HAND;
        }
        if (level.isClientSide()) {
            return InteractionResult.SUCCESS;
        }
        String refusal = null;
        if (!altar.sword().isEmpty()) {
            refusal = "message.bleachmod.surrender.altar_taken";
        } else if (!Imprint.isOwner(stack, player)) {
            refusal = "message.bleachmod.surrender.not_bound";
        } else if (ZanpakutoItem.formOf(stack) > ZanpakutoItem.SEALED) {
            refusal = "message.bleachmod.surrender.seal_first";
        }
        if (refusal != null) {
            player.sendOverlayMessage(Component.translatable(refusal).withStyle(ChatFormatting.GRAY));
            return InteractionResult.FAIL;
        }
        altar.lay(stack.copyWithCount(1));
        stack.shrink(1);
        level.playSound(null, pos, SoundEvents.ARMOR_EQUIP_IRON.value(), SoundSource.BLOCKS, 0.8f, 0.8f);
        if (state.getValue(CONSECRATED)) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.surrender.laid"));
        } else {
            altar.showFaults((ServerPlayer) player); // no ritual yet: show what the shrine still lacks
        }
        return InteractionResult.SUCCESS;
    }

    /** Empty hand: take back what lies on the altar, or see what the shrine still lacks. */
    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        if (!(level.getBlockEntity(pos) instanceof SurrenderAltarBlockEntity altar) || !player.getMainHandItem().isEmpty()) {
            return InteractionResult.PASS;
        }
        if (level.isClientSide()) {
            return InteractionResult.SUCCESS;
        }
        ServerPlayer serverPlayer = (ServerPlayer) player;
        if (!altar.sword().isEmpty()) {
            if (!Imprint.isOwner(altar.sword(), player) && !player.isCreative()) {
                player.sendOverlayMessage(Component.translatable("message.bleachmod.not_your_blade"));
                return InteractionResult.FAIL;
            }
            player.setItemInHand(InteractionHand.MAIN_HAND, altar.take()); // the main hand is empty here
            level.playSound(null, pos, SoundEvents.ARMOR_EQUIP_IRON.value(), SoundSource.BLOCKS, 0.8f, 1.2f);
            return InteractionResult.SUCCESS;
        }
        altar.showFaults(serverPlayer);
        return InteractionResult.SUCCESS;
    }

    @Override
    public void animateTick(BlockState state, Level level, BlockPos pos, RandomSource random) {
        if (!state.getValue(CONSECRATED) || random.nextInt(3) != 0) {
            return;
        }
        // motes of pale light drifting up off the cloth
        level.addParticle(ParticleTypes.END_ROD, pos.getX() + 0.3 + random.nextDouble() * 0.4, pos.getY() + 0.55,
                pos.getZ() + 0.3 + random.nextDouble() * 0.4, 0, 0.015, 0);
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
        builder.add(FACING, CONSECRATED);
    }
}
