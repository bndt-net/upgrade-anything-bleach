package com.bleachmod.structure;

import com.bleachmod.BleachMod;

import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;

/**
 * The gong on the Proving Pit's dais. No screen: sneak-use with an empty hand cycles the tier shown in the overlay
 * (I-V, only tiers the player may start); use with Kan (coins, strings or ingots) in hand rings it and asks {@link StructureHooks#pitStarter}
 * to start that tier (the starter pays and enforces every rule).
 */
public class PitGongBlock extends Block {
    static final int TIERS = 5;
    private static final Identifier KAN_COIN = BleachMod.id("kan_coin");
    private static final String[] ROMAN = {"I", "II", "III", "IV", "V"};

    public PitGongBlock(BlockBehaviour.Properties properties) {
        super(properties);
    }

    /** Fallback when no starter is wired: Kan coins only. */
    static boolean isKanCoin(ItemStack stack) {
        return !stack.isEmpty() && KAN_COIN.equals(BuiltInRegistries.ITEM.getKey(stack.getItem()));
    }

    /** Any Kan (coin, string, ingot), as the Entity lane's starter defines it. */
    private static boolean isKan(ItemStack stack) {
        StructureHooks.PitStarter starter = StructureHooks.pitStarter;
        return !stack.isEmpty() && (starter == null ? isKanCoin(stack) : starter.isOffering(stack));
    }

    private static int highest(ServerPlayer player) {
        StructureHooks.PitStarter starter = StructureHooks.pitStarter;
        int max = starter == null ? 1 : starter.highestTier(player);
        return Math.max(1, Math.min(TIERS, max));
    }

    private static int selected(ServerPlayer player) {
        return Math.min(player.getData(StructureInit.PIT_GONG_TIER), highest(player));
    }

    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        if (!(player instanceof ServerPlayer sp)) return InteractionResult.SUCCESS;
        int tier = selected(sp);
        if (sp.isSecondaryUseActive()) {
            tier = tier % highest(sp) + 1;
            sp.setData(StructureInit.PIT_GONG_TIER, tier);
            level.playSound(null, pos, SoundEvents.BELL_RESONATE, SoundSource.BLOCKS, 0.4F, 0.6F + 0.15F * tier);
            sp.sendOverlayMessage(Component.translatable("message.bleachmod.pit_gong.tier", ROMAN[tier - 1]));
        } else {
            sp.sendOverlayMessage(Component.translatable("message.bleachmod.pit_gong.offer", ROMAN[tier - 1]));
        }
        return InteractionResult.SUCCESS;
    }

    @Override
    protected InteractionResult useItemOn(ItemStack stack, BlockState state, Level level, BlockPos pos, Player player, InteractionHand hand,
            BlockHitResult hit) {
        if (!isKan(stack)) return InteractionResult.TRY_WITH_EMPTY_HAND;
        if (!(player instanceof ServerPlayer sp)) return InteractionResult.SUCCESS;
        StructureHooks.PitStarter starter = StructureHooks.pitStarter;
        if (starter == null) {
            sp.sendOverlayMessage(Component.translatable("message.bleachmod.pit_gong.silent"));
            return InteractionResult.SUCCESS;
        }
        int tier = selected(sp);
        level.playSound(null, pos, SoundEvents.BELL_BLOCK, SoundSource.BLOCKS, 2.0F, 0.5F);
        Component answer = starter.start(sp, pos, tier);
        if (answer != null) sp.sendOverlayMessage(answer);
        return InteractionResult.SUCCESS;
    }
}
