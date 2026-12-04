package com.bleachmod.goods;

import java.util.function.Consumer;

import com.bleachmod.core.ModKeys;

import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.TooltipDisplay;
import net.minecraft.world.level.Level;

/**
 * Use with a Zanpakuto in the other hand: the sword deals +2 attack damage for 5 minutes. The expiry is stored on the
 * sword ({@link GoodsItems#SHARPENED_UNTIL}); the bonus itself is added by {@link GoodsEvents#onItemAttributes}.
 */
public class FangWhetstoneItem extends Item {
    public FangWhetstoneItem(Properties properties) {
        super(properties);
    }

    @Override
    public InteractionResult use(Level level, Player player, InteractionHand hand) {
        ItemStack stone = player.getItemInHand(hand);
        ItemStack sword = player.getItemInHand(hand == InteractionHand.MAIN_HAND ? InteractionHand.OFF_HAND : InteractionHand.MAIN_HAND);
        if (!sword.is(ModKeys.ZANPAKUTO)) {
            if (!level.isClientSide()) {
                player.sendOverlayMessage(Component.translatable("message.bleachmod.whetstone_no_sword").withStyle(ChatFormatting.GRAY));
            }
            return InteractionResult.FAIL;
        }
        level.playSound(player, player.getX(), player.getY(), player.getZ(), SoundEvents.GRINDSTONE_USE, SoundSource.PLAYERS, 0.8f, 1.4f);
        if (!level.isClientSide()) {
            sword.set(GoodsItems.SHARPENED_UNTIL.get(), level.getGameTime() + GoodsStats.WHETSTONE_TICKS);
            stone.consume(1, player);
            player.sendOverlayMessage(Component.translatable("message.bleachmod.whetstone_sharpened").withStyle(ChatFormatting.AQUA));
        }
        return InteractionResult.SUCCESS;
    }

    @Override
    @SuppressWarnings("deprecation")
    public void appendHoverText(ItemStack stack, TooltipContext context, TooltipDisplay display, Consumer<Component> builder, TooltipFlag flag) {
        builder.accept(Component.translatable("tooltip.bleachmod.fang_whetstone", (int) GoodsStats.WHETSTONE_DAMAGE,
                GoodsStats.WHETSTONE_TICKS / 1200).withStyle(ChatFormatting.GRAY));
    }
}
