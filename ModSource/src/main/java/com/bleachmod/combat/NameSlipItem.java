package com.bleachmod.combat;

import java.util.function.Consumer;

import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.TooltipDisplay;
import net.minecraft.world.level.Level;

/**
 * A paper talisman bearing one spirit's name ({@link CombatComponents#SPIRIT}). Used with the owner's Asauchi in the
 * other hand, it fixes what the Asauchi becomes and makes that spirit the player's rolled one ({@link SpiritRoll#set}). Consumed. A blank slip (no name stored, e.g. from a loot table that
 * sets none) shows a random name the first time it is used.
 */
public class NameSlipItem extends Item {
    public NameSlipItem(Properties properties) {
        super(properties);
    }

    @Override
    public Component getName(ItemStack stack) {
        ZanpakutoSpirit spirit = ZanpakutoSpirit.byId(stack.get(CombatComponents.SPIRIT.get()));
        return spirit == null ? super.getName(stack)
                : Component.translatable("item.bleachmod.name_slip.named", Component.translatable(spirit.nameKey()));
    }

    @Override
    public InteractionResult use(Level level, Player player, InteractionHand hand) {
        ItemStack slip = player.getItemInHand(hand);
        if (!(player instanceof ServerPlayer serverPlayer)) {
            return InteractionResult.SUCCESS;
        }
        ZanpakutoSpirit spirit = ZanpakutoSpirit.byId(slip.get(CombatComponents.SPIRIT.get()));
        if (spirit == null) {
            ZanpakutoSpirit[] all = ZanpakutoSpirit.values();
            spirit = all[serverPlayer.getRandom().nextInt(all.length)];
            slip.set(CombatComponents.SPIRIT.get(), spirit.id());
            player.sendOverlayMessage(Component.translatable("message.bleachmod.name_slip_revealed", Component.translatable(spirit.nameKey())));
            level.playSound(null, player.blockPosition(), SoundEvents.BOOK_PAGE_TURN, player.getSoundSource(), 1f, 1f);
            return InteractionResult.SUCCESS;
        }
        InteractionHand other = hand == InteractionHand.MAIN_HAND ? InteractionHand.OFF_HAND : InteractionHand.MAIN_HAND;
        ItemStack sword = player.getItemInHand(other);
        if (!sword.is(CombatItems.ASAUCHI.get()) || !Imprint.isOwner(sword, player)) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.need_asauchi"));
            return InteractionResult.FAIL;
        }
        sword.set(CombatComponents.SPIRIT.get(), spirit.id());
        SpiritRoll.set(serverPlayer, spirit); // the slip renames the soul's sword too (the rolled spirit)
        slip.consume(1, player);
        player.sendSystemMessage(Component.translatable("message.bleachmod.name_slip_used", Component.translatable(spirit.nameKey()))
                .withStyle(ChatFormatting.AQUA));
        level.playSound(null, player.blockPosition(), SoundEvents.AMETHYST_BLOCK_CHIME, player.getSoundSource(), 1f, 0.6f);
        return InteractionResult.SUCCESS;
    }

    @Override
    @SuppressWarnings("deprecation")
    public void appendHoverText(ItemStack stack, TooltipContext context, TooltipDisplay display, Consumer<Component> builder, TooltipFlag flag) {
        boolean named = stack.has(CombatComponents.SPIRIT.get());
        builder.accept(Component.translatable(named ? "tooltip.bleachmod.name_slip" : "tooltip.bleachmod.name_slip_blank")
                .withStyle(ChatFormatting.GRAY));
    }
}
