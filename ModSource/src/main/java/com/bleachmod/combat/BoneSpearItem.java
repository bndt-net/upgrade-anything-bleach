package com.bleachmod.combat;

import java.util.function.Consumer;

import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.ItemUseAnimation;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.TooltipDisplay;
import net.minecraft.world.level.Level;

/**
 * Bone Spear (Design/Expansion.md section 17): drawn like a trident and thrown. It flies as the real stack and drops
 * where it stops (no loyalty, nothing returns it). Each throw wears it by 1.
 */
public class BoneSpearItem extends Item {
    private static final int USE_TICKS = 72000;

    public BoneSpearItem(Properties properties) {
        super(properties);
    }

    @Override
    public ItemUseAnimation getUseAnimation(ItemStack stack) {
        return ItemUseAnimation.TRIDENT;
    }

    @Override
    public int getUseDuration(ItemStack stack, LivingEntity user) {
        return USE_TICKS;
    }

    @Override
    public InteractionResult use(Level level, Player player, InteractionHand hand) {
        if (player.getItemInHand(hand).nextDamageWillBreak()) {
            return InteractionResult.FAIL;
        }
        player.startUsingItem(hand);
        return InteractionResult.CONSUME;
    }

    @Override
    public boolean releaseUsing(ItemStack stack, Level level, LivingEntity entity, int remainingTime) {
        if (!(entity instanceof Player player) || getUseDuration(stack, entity) - remainingTime < CombatStats.BONE_SPEAR_DRAW_TICKS
                || stack.nextDamageWillBreak()) {
            return false;
        }
        if (level instanceof ServerLevel) {
            stack.hurtWithoutBreaking(1, player);
            ItemStack thrown = player.hasInfiniteMaterials() ? stack.copyWithCount(1) : stack.consumeAndReturn(1, player);
            Projectiles.shootStack(player, thrown, CombatStats.BONE_SPEAR_THROWN_DAMAGE, CombatStats.BONE_SPEAR_THROW_SPEED, null,
                    player.getLookAngle());
            level.playSound(null, player.getX(), player.getY(), player.getZ(), SoundEvents.TRIDENT_THROW.value(), SoundSource.PLAYERS, 1f, 0.8f);
        }
        return true;
    }

    @Override
    @SuppressWarnings("deprecation")
    public void appendHoverText(ItemStack stack, TooltipContext context, TooltipDisplay display, Consumer<Component> builder, TooltipFlag flag) {
        builder.accept(Component.translatable("tooltip.bleachmod.bone_spear").withStyle(ChatFormatting.GRAY));
    }
}
