package com.bleachmod.world;

import java.util.function.BiPredicate;

import org.jspecify.annotations.Nullable;

import com.bleachmod.BleachMod;
import com.bleachmod.core.ModKeys;

import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * Oetsu Nimaiya's Reforging Pool on the Hooden. Using a Name Slip ({@code bleachmod:name_slip}) on it while the other
 * hand holds a Zanpakuto asks the Combat lane to reforge the sword through {@link #reforgeHandler}. The World lane never
 * imports combat classes: the handler decides, charges the cost and consumes the slip.
 */
public class ReforgingPoolBlock extends Block {
    /**
     * Set by the Combat lane. Called on the server with the player and the Name Slip stack they used (their Zanpakuto is
     * in the other hand). Return true if the reforging happened (it then charges the spirit XP and uses up the slip),
     * false if it was refused (it tells the player why). Null until the Combat lane sets it.
     */
    public static @Nullable BiPredicate<ServerPlayer, ItemStack> reforgeHandler;

    private static final VoxelShape SHAPE = Block.column(16.0, 0.0, 10.0);

    public ReforgingPoolBlock(BlockBehaviour.Properties properties) {
        super(properties);
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return SHAPE;
    }

    @Override
    protected InteractionResult useItemOn(ItemStack stack, BlockState state, Level level, BlockPos pos, Player player, InteractionHand hand,
            BlockHitResult hitResult) {
        if (!BleachMod.id("name_slip").equals(BuiltInRegistries.ITEM.getKey(stack.getItem()))) {
            return InteractionResult.TRY_WITH_EMPTY_HAND;
        }
        InteractionHand other = hand == InteractionHand.MAIN_HAND ? InteractionHand.OFF_HAND : InteractionHand.MAIN_HAND;
        if (!player.getItemInHand(other).is(ModKeys.ZANPAKUTO)) {
            if (player instanceof ServerPlayer serverPlayer) {
                serverPlayer.sendOverlayMessage(Component.translatable("message.bleachmod.reforge_need_zanpakuto"));
            }
            return InteractionResult.FAIL;
        }
        if (!(player instanceof ServerPlayer serverPlayer)) {
            return InteractionResult.SUCCESS;
        }
        BiPredicate<ServerPlayer, ItemStack> handler = reforgeHandler;
        if (handler == null) {
            serverPlayer.sendOverlayMessage(Component.translatable("message.bleachmod.reforge_still"));
            return InteractionResult.FAIL;
        }
        if (handler.test(serverPlayer, stack)) {
            level.playSound(null, pos, SoundEvents.ANVIL_USE, SoundSource.BLOCKS, 0.8f, 0.7f);
            level.playSound(null, pos, SoundEvents.AMETHYST_BLOCK_RESONATE, SoundSource.BLOCKS, 1f, 1.2f);
            return InteractionResult.SUCCESS_SERVER;
        }
        return InteractionResult.FAIL;
    }

    @Override
    public void animateTick(BlockState state, Level level, BlockPos pos, RandomSource random) {
        if (random.nextInt(6) == 0) {
            level.addParticle(ParticleTypes.GLOW, pos.getX() + 0.2 + random.nextDouble() * 0.6, pos.getY() + 0.65,
                    pos.getZ() + 0.2 + random.nextDouble() * 0.6, 0, 0.02, 0);
        }
    }
}
