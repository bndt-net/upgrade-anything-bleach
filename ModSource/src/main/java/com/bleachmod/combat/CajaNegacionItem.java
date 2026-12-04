package com.bleachmod.combat;

import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;

/**
 * Caja Negacion (Design/Expansion.md 23.2): use on a mob within 4 blocks to box it for 30 s ({@link Negacion}). One
 * use; 10 s cooldown. Refused on players and bosses.
 */
public class CajaNegacionItem extends ArtifactItem {
    public CajaNegacionItem(Properties properties) {
        super(properties);
    }

    @Override
    public InteractionResult interactLivingEntity(ItemStack stack, Player player, LivingEntity target, InteractionHand hand) {
        if (player.getCooldowns().isOnCooldown(stack)) {
            return InteractionResult.PASS;
        }
        if (!(player.level() instanceof ServerLevel level)) {
            return InteractionResult.SUCCESS;
        }
        if (!Negacion.boxable(target)) {
            player.sendOverlayMessage(Component.translatable(target instanceof Player ? "message.bleachmod.negacion.player"
                    : "message.bleachmod.negacion.boss").withStyle(ChatFormatting.GRAY));
            return InteractionResult.FAIL;
        }
        if (player.distanceTo(target) > CombatStats.NEGACION_RANGE || CombatHooks.negacion(target)) {
            return InteractionResult.FAIL;
        }
        Negacion.trap(level, target, player);
        player.getCooldowns().addCooldown(stack, CombatStats.NEGACION_COOLDOWN_TICKS);
        stack.consume(1, player);
        player.sendOverlayMessage(Component.translatable("message.bleachmod.negacion.trapped", target.getDisplayName())
                .withStyle(ChatFormatting.GOLD));
        return InteractionResult.SUCCESS_SERVER;
    }
}
