package com.bleachmod.combat;

import org.jspecify.annotations.Nullable;

import com.bleachmod.progression.Progression;
import com.bleachmod.progression.SoulData;

import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.BowItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.ItemUseAnimation;
import net.minecraft.world.level.Level;

/**
 * Kojaku and Ginrei Kojaku: bows of Reishi that exist only in a Quincy's main hand. Drawn and released like a bow;
 * each shot costs Reiatsu instead of arrows. The stack vanishes as soon as it is anywhere else (another slot, the off
 * hand, a container, the cursor, the ground: see {@link PathEvents#guardItems}), or held by anyone but a Quincy, so
 * it can never be stored or duplicated.
 */
public class ReishiBowItem extends Item {
    private static final int USE_TICKS = 72000;

    public ReishiBowItem(Properties properties) {
        super(properties);
    }

    @Override
    public InteractionResult use(Level level, Player player, InteractionHand hand) {
        if (hand != InteractionHand.MAIN_HAND || !Progression.get(player).isQuincy()) {
            return InteractionResult.FAIL;
        }
        player.startUsingItem(hand);
        return InteractionResult.CONSUME;
    }

    @Override
    public int getUseDuration(ItemStack stack, LivingEntity user) {
        return USE_TICKS;
    }

    @Override
    public ItemUseAnimation getUseAnimation(ItemStack stack) {
        return ItemUseAnimation.BOW;
    }

    @Override
    public boolean releaseUsing(ItemStack stack, Level level, LivingEntity entity, int remainingTime) {
        if (!(entity instanceof ServerPlayer player) || !Progression.get(player).isQuincy()) {
            return false;
        }
        float power = BowItem.getPowerForTime(getUseDuration(stack, entity) - remainingTime);
        if (power < PathStats.MIN_DRAW_POWER) {
            return false;
        }
        Quincy.fire(player, power);
        return true;
    }

    @Override
    public void inventoryTick(ItemStack stack, ServerLevel level, Entity owner, @Nullable EquipmentSlot slot) {
        if (!(owner instanceof ServerPlayer player) || slot != EquipmentSlot.MAINHAND) {
            stack.setCount(0);
            return;
        }
        SoulData data = Progression.get(player);
        if (!data.isQuincy()) {
            stack.setCount(0);
            player.sendOverlayMessage(Component.translatable("message.bleachmod.quincy.bow_fades"));
            return;
        }
        Item wanted = Quincy.bowFor(data.stage());
        if (!stack.is(wanted)) {
            Inventory inventory = player.getInventory();
            inventory.setItem(inventory.getSelectedSlot(), new ItemStack(wanted));
        }
    }

    @Override
    public boolean canFitInsideContainerItems() {
        return false;
    }
}
