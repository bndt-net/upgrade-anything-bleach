package com.bleachmod.goods;

import com.bleachmod.BleachMod;

import net.minecraft.ChatFormatting;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.TagKey;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.ItemUseAnimation;
import net.minecraft.world.level.Level;

/**
 * Soul silver Sewing Kit (Design/Expansion.md 23.2), Uryu's craft. Hold a damaged cloth armour piece
 * ({@code #bleachmod:sewable}) in the other hand and use for 2 s: the piece is mended by 20% of its durability and the
 * kit loses one use. Server decides.
 */
public class SewingKitItem extends Item {
    /** Cloth armour a needle can mend. Tag file: data/bleachmod/tags/item/sewable.json. */
    public static final TagKey<Item> SEWABLE = TagKey.create(Registries.ITEM, BleachMod.id("sewable"));

    public SewingKitItem(Properties properties) {
        super(properties);
    }

    private static InteractionHand other(InteractionHand hand) {
        return hand == InteractionHand.MAIN_HAND ? InteractionHand.OFF_HAND : InteractionHand.MAIN_HAND;
    }

    private static boolean mendable(ItemStack stack) {
        return stack.is(SEWABLE) && stack.isDamaged();
    }

    @Override
    public InteractionResult use(Level level, Player player, InteractionHand hand) {
        if (!mendable(player.getItemInHand(other(hand)))) {
            if (!level.isClientSide()) {
                player.sendOverlayMessage(Component.translatable("message.bleachmod.sewing_kit.nothing").withStyle(ChatFormatting.GRAY));
            }
            return InteractionResult.FAIL;
        }
        player.startUsingItem(hand);
        return InteractionResult.CONSUME;
    }

    @Override
    public ItemUseAnimation getUseAnimation(ItemStack stack) {
        return ItemUseAnimation.BRUSH;
    }

    @Override
    public int getUseDuration(ItemStack stack, LivingEntity user) {
        return Math.round(GoodsStats.SEWING_KIT_SECONDS * 20);
    }

    @Override
    public ItemStack finishUsingItem(ItemStack stack, Level level, LivingEntity entity) {
        if (level.isClientSide() || !(entity instanceof Player player)) {
            return stack;
        }
        InteractionHand hand = player.getUsedItemHand();
        ItemStack cloth = player.getItemInHand(other(hand));
        if (mendable(cloth)) {
            int mend = Math.max(1, Math.round(cloth.getMaxDamage() * GoodsStats.SEWING_KIT_REPAIR));
            cloth.setDamageValue(Math.max(0, cloth.getDamageValue() - mend));
            level.playSound(null, player.blockPosition(), SoundEvents.WOOL_PLACE, SoundSource.PLAYERS, 0.8f, 1.4f);
            stack.hurtAndBreak(1, player, hand);
        }
        return stack;
    }
}
