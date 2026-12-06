package com.bleachmod.combat;

import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.ItemUseAnimation;
import net.minecraft.world.level.Level;

/**
 * Shared sword behaviour: only the owner may use it; sneak + hold use is the Ritual of Surrender on a Reforging Pool
 * ({@link Surrender}; the Shrine of Surrender's altar is used instead), else Jinzen where the form allows it.
 */
public abstract class BladeItem extends Item {
    protected BladeItem(Properties properties) {
        super(properties);
    }

    /** Whether this form can be meditated with. */
    protected boolean allowsJinzen() {
        return true;
    }

    @Override
    public InteractionResult use(Level level, Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        if (!Imprint.mayUse(stack, player)) {
            if (player instanceof ServerPlayer) {
                player.sendOverlayMessage(Component.translatable("message.bleachmod.not_your_blade"));
            }
            return InteractionResult.FAIL;
        }
        if (player.isShiftKeyDown() && Imprint.isOwner(stack, player)) {
            // Kneeling on a Reforging Pool: the Ritual of Surrender, in any form.
            if (Surrender.begin(player)) {
                player.startUsingItem(hand);
                return InteractionResult.CONSUME;
            }
            if (player instanceof ServerPlayer serverPlayer) {
                // A Surrender Altar near: say the sword goes on the altar, then meditate as usual.
                Surrender.hintNearAltar(serverPlayer);
            }
            if (allowsJinzen()) {
                Jinzen.begin(player);
                player.startUsingItem(hand);
                return InteractionResult.CONSUME;
            }
        }
        return InteractionResult.PASS;
    }

    @Override
    public int getUseDuration(ItemStack stack, LivingEntity user) {
        return Jinzen.USE_TICKS;
    }

    @Override
    public ItemUseAnimation getUseAnimation(ItemStack stack) {
        return ItemUseAnimation.NONE;
    }

    @Override
    public void onUseTick(Level level, LivingEntity entity, ItemStack stack, int ticksRemaining) {
        if (level.isClientSide() || !(entity instanceof ServerPlayer player)) {
            return;
        }
        int used = getUseDuration(stack, entity) - ticksRemaining;
        if (Surrender.active(player)) {
            Surrender.tick(player, stack, used);
        } else if (allowsJinzen()) {
            Jinzen.tick(player, stack, used);
        } else {
            player.stopUsingItem();
        }
    }

    @Override
    public boolean releaseUsing(ItemStack stack, Level level, LivingEntity entity, int remainingTime) {
        if (entity instanceof Player player) {
            Jinzen.forget(player);
            Surrender.forget(player);
        }
        return false;
    }
}
