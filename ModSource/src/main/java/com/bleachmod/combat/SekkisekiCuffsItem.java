package com.bleachmod.combat;

import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;

/**
 * Sekkiseki Cuffs (Design/Expansion.md section 9.1): use on a player or mob within 3 blocks; after a 1.5 s wind-up the
 * target is Bound ({@link Binding}). 8 uses, 45 s cooldown.
 */
public class SekkisekiCuffsItem extends ArtifactItem {
    public SekkisekiCuffsItem(Properties properties) {
        super(properties);
    }

    @Override
    public InteractionResult interactLivingEntity(ItemStack stack, Player player, LivingEntity target, InteractionHand hand) {
        if (player.getCooldowns().isOnCooldown(stack) || Binding.windingUp(player)) {
            return InteractionResult.PASS;
        }
        if (!(player instanceof ServerPlayer serverPlayer)) {
            return InteractionResult.SUCCESS;
        }
        if (!Binding.inReach(player, target)) {
            serverPlayer.sendOverlayMessage(Component.translatable("message.bleachmod.cuffs.reach"));
            return InteractionResult.FAIL;
        }
        Binding.begin(serverPlayer, target, hand);
        return InteractionResult.SUCCESS_SERVER;
    }
}
