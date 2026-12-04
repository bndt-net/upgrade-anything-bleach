package com.bleachmod.combat;

import com.bleachmod.progression.Progression;
import com.bleachmod.progression.SoulData;

import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;

/**
 * A keepsake. Used by a Human with 8 Hollow Fragments in the inventory, it eats them, makes the player a Fullbringer
 * and becomes their Fullbring Focus. Never craftable (Xcution Hideout, Abandoned Clinic).
 */
public class MementoItem extends Item {
    public MementoItem(Properties properties) {
        super(properties);
    }

    @Override
    public InteractionResult use(Level level, Player player, InteractionHand hand) {
        if (!(player instanceof ServerPlayer serverPlayer)) {
            return InteractionResult.SUCCESS;
        }
        if (!Paths.mayChoose(serverPlayer, SoulData.PATH_FULLBRINGER) || Progression.get(serverPlayer).isFullbringer()) {
            return InteractionResult.FAIL;
        }
        if (Paths.count(serverPlayer, CombatItems.HOLLOW_FRAGMENT.get()) < PathStats.MEMENTO_FRAGMENTS) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.fullbring.need_fragments", PathStats.MEMENTO_FRAGMENTS));
            return InteractionResult.FAIL;
        }
        // The path first: if the pack's awakening gate refuses, the fragments and the memento stay as they were.
        if (!Paths.choosePath(serverPlayer, SoulData.PATH_FULLBRINGER)) {
            return InteractionResult.FAIL;
        }
        Paths.take(serverPlayer, CombatItems.HOLLOW_FRAGMENT.get(), PathStats.MEMENTO_FRAGMENTS);
        ItemStack memento = player.getItemInHand(hand);
        player.setItemInHand(hand, memento.transmuteCopy(CombatItems.FULLBRING_FOCUS.get(), 1));
        player.sendSystemMessage(Component.translatable("message.bleachmod.fullbring.bound").withStyle(ChatFormatting.GREEN));
        level.playSound(null, player.blockPosition(), SoundEvents.SCULK_CATALYST_BLOOM, player.getSoundSource(), 1f, 0.8f);
        return InteractionResult.SUCCESS;
    }
}
