package com.bleachmod.combat;

import java.util.function.Consumer;

import org.jspecify.annotations.Nullable;

import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.TooltipDisplay;
import net.minecraft.world.level.Level;

/**
 * The Arrancar's Sealed Blade ({@code arrancar_zanpakuto}, Design/Paths.md): drawn into the main hand with the release
 * key from stage 3 and gone as soon as it is anywhere else, like Kojaku ({@link ReishiBowItem}). Never craftable, never
 * loot, not in {@code #bleachmod:zanpakuto}: a Soul Reaper's sword rules never see it. In Creative it may sit anywhere
 * (it comes from the creative tab) and, held, lends the Hollow keys ({@link Unbound#lends}).
 */
public class SealedBladeItem extends Item {
    public SealedBladeItem(Properties properties) {
        super(properties);
    }

    @Override
    public void inventoryTick(ItemStack stack, ServerLevel level, Entity owner, @Nullable EquipmentSlot slot) {
        if (!(owner instanceof ServerPlayer player)) {
            stack.setCount(0);
            return;
        }
        if (Unbound.active(player)) {
            return; // Creative: taken from the tab, kept anywhere
        }
        if (slot != EquipmentSlot.MAINHAND) {
            stack.setCount(0);
            return;
        }
        if (!Hollow.mayHoldBlade(player)) {
            stack.setCount(0);
            player.sendOverlayMessage(Component.translatable("message.bleachmod.hollow.blade_fades"));
        }
    }

    /** Right click: Cero Doble (the blade held up swallows a shot); sneaking: Descorrer (Hollow.useBlade). */
    @Override
    public InteractionResult use(Level level, Player player, InteractionHand hand) {
        if (hand != InteractionHand.MAIN_HAND) {
            return InteractionResult.PASS;
        }
        if (player instanceof ServerPlayer serverPlayer) {
            Hollow.useBlade(serverPlayer);
        }
        return InteractionResult.SUCCESS;
    }

    @Override
    public boolean canFitInsideContainerItems() {
        return false;
    }

    @Override
    @SuppressWarnings("deprecation")
    public void appendHoverText(ItemStack stack, TooltipContext context, TooltipDisplay display, Consumer<Component> builder, TooltipFlag flag) {
        builder.accept(Component.translatable("tooltip.bleachmod.arrancar_zanpakuto").withStyle(ChatFormatting.GRAY));
    }
}
