package com.bleachmod.forge;

import org.jspecify.annotations.Nullable;

import com.bleachmod.BleachMod;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.context.BlockPlaceContext;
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
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;

/**
 * The hearth. Hollow Fragments feed it (4 heats each, shown as flame height through {@code fuel}); Menos Ember fills it
 * (8 heats) and makes it white hot for 30 s at once, and only an ember fire heats an Asauchi billet; a workpiece used on it
 * goes into the fire; tongs take a glowing piece out (bare hands burn and drop it).
 */
public class SoulForgeBlock extends Block implements EntityBlock {
    public static final EnumProperty<Direction> FACING = BlockStateProperties.HORIZONTAL_FACING;
    public static final IntegerProperty FUEL = IntegerProperty.create("fuel", 0, ForgeStats.MAX_FUEL);
    public static final BooleanProperty LIT = BlockStateProperties.LIT;
    private static final Identifier HOLLOW_FRAGMENT = BleachMod.id("hollow_fragment");
    /** World lane block item (Expansion.md 21.1): 8 heats and white heat at once; the only fire an Asauchi billet heats in. */
    private static final Identifier MENOS_EMBER = BleachMod.id("menos_ember");

    public SoulForgeBlock(Properties properties) {
        super(properties);
        registerDefaultState(this.stateDefinition.any().setValue(FACING, Direction.NORTH).setValue(FUEL, 0).setValue(LIT, false));
    }

    static BlockState withFuel(BlockState state, int fuel) {
        return state.setValue(FUEL, fuel).setValue(LIT, fuel > 0);
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        return defaultBlockState().setValue(FACING, context.getHorizontalDirection().getOpposite());
    }

    @Override
    public @Nullable BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
        return new SoulForgeBlockEntity(pos, state);
    }

    @Override
    @SuppressWarnings("unchecked")
    public <T extends BlockEntity> @Nullable BlockEntityTicker<T> getTicker(Level level, BlockState state, BlockEntityType<T> type) {
        if (type != ForgeBlocks.SOUL_FORGE_ENTITY.get()) {
            return null;
        }
        BlockEntityTicker<SoulForgeBlockEntity> ticker = level.isClientSide() ? SoulForgeBlockEntity::clientTick : SoulForgeBlockEntity::serverTick;
        return (BlockEntityTicker<T>) ticker;
    }

    @Override
    protected InteractionResult useItemOn(ItemStack stack, BlockState state, Level level, BlockPos pos, Player player, InteractionHand hand,
            BlockHitResult hit) {
        if (!(level.getBlockEntity(pos) instanceof SoulForgeBlockEntity forge)) {
            return InteractionResult.TRY_WITH_EMPTY_HAND;
        }
        // Fuel.
        if (HOLLOW_FRAGMENT.equals(BuiltInRegistries.ITEM.getKey(stack.getItem()))) {
            int fuel = state.getValue(FUEL);
            if (fuel > ForgeStats.MAX_FUEL - ForgeStats.FUEL_PER_FRAGMENT) {
                return InteractionResult.FAIL;
            }
            if (!level.isClientSide()) {
                level.setBlock(pos, withFuel(state, fuel + ForgeStats.FUEL_PER_FRAGMENT), Block.UPDATE_ALL);
                stack.consume(1, player);
                level.playSound(null, pos, SoundEvents.FIRECHARGE_USE, SoundSource.BLOCKS, 0.8f, 0.8f);
            }
            return InteractionResult.SUCCESS;
        }
        // Menos Ember: a full hearth and white heat at once.
        if (MENOS_EMBER.equals(BuiltInRegistries.ITEM.getKey(stack.getItem()))) {
            int fuel = state.getValue(FUEL);
            if (fuel >= ForgeStats.MAX_FUEL && forge.emberFed() && forge.whiteHot(level.getGameTime())) {
                return InteractionResult.FAIL;
            }
            if (!level.isClientSide()) {
                int full = Math.min(ForgeStats.MAX_FUEL, fuel + ForgeStats.FUEL_PER_EMBER);
                level.setBlock(pos, withFuel(state, full), Block.UPDATE_ALL);
                forge.feedEmber(full, level.getGameTime());
                stack.consume(1, player);
                level.playSound(null, pos, SoundEvents.BLAZE_SHOOT, SoundSource.BLOCKS, 0.8f, 1.2f);
                player.sendOverlayMessage(Component.translatable("message.bleachmod.forge.ember"));
            }
            return InteractionResult.SUCCESS;
        }
        // Tongs: take the piece out.
        if (Forging.isTongs(stack)) {
            if (forge.piece().isEmpty()) {
                return InteractionResult.PASS;
            }
            if (!level.isClientSide()) {
                Forging.give(player, forge.take(level.getGameTime()));
                level.playSound(null, pos, SoundEvents.CHAIN_HIT, SoundSource.BLOCKS, 0.6f, 1.2f);
            }
            return InteractionResult.SUCCESS;
        }
        // A workpiece goes into the fire.
        if (stack.getItem() instanceof WorkpieceItem item && item.kind().needsHeat() && forge.piece().isEmpty()) {
            if (state.getValue(FUEL) <= 0) {
                if (!level.isClientSide()) {
                    player.sendOverlayMessage(Component.translatable("message.bleachmod.forge.no_fuel"));
                }
                return InteractionResult.FAIL;
            }
            if (item.kind() == WorkpieceItem.Kind.ASAUCHI && !forge.emberFed()) {
                if (!level.isClientSide()) {
                    player.sendOverlayMessage(Component.translatable("message.bleachmod.forge.needs_ember"));
                }
                return InteractionResult.FAIL;
            }
            if (!level.isClientSide()) {
                ItemStack piece = stack.copyWithCount(1);
                piece.set(ForgeComponents.WORKPIECE.get(), WorkpieceItem.state(piece).cooled());
                forge.insert(piece, level.getGameTime());
                stack.shrink(1);
                level.playSound(null, pos, SoundEvents.FIRE_AMBIENT, SoundSource.BLOCKS, 1f, 1f);
            }
            return InteractionResult.SUCCESS;
        }
        return InteractionResult.TRY_WITH_EMPTY_HAND;
    }

    /** Bare hand: a cold or unheated piece comes back safely; a glowing one burns and falls. */
    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        if (!(level.getBlockEntity(pos) instanceof SoulForgeBlockEntity forge) || forge.piece().isEmpty()
                || !player.getMainHandItem().isEmpty()) {
            return InteractionResult.PASS;
        }
        if (level.isClientSide()) {
            return InteractionResult.SUCCESS;
        }
        boolean hot = forge.heated();
        ItemStack piece = forge.take(level.getGameTime());
        if (hot && !player.isCreative()) {
            Forging.burn((ServerPlayer) player, (ServerLevel) level, Vec3.atCenterOf(pos).add(0, 0.7, 0), piece);
        } else {
            Forging.give(player, piece);
        }
        return InteractionResult.SUCCESS;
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
        builder.add(FACING, FUEL, LIT);
    }
}
