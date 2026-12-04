package com.bleachmod.combat;

import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.Level;

import com.bleachmod.progression.Progression;
import com.bleachmod.progression.SoulData;

/**
 * The Quincy Cross. Used first by a Human, it makes them a Quincy. A Quincy carrying it uses it (or presses the release key, Z) to
 * draw Kojaku. Never craftable (found in the Quincy Ruins).
 */
public class QuincyCrossItem extends Item {
    public QuincyCrossItem(Properties properties) {
        super(properties);
    }

    @Override
    public InteractionResult use(Level level, Player player, InteractionHand hand) {
        if (!(player instanceof ServerPlayer serverPlayer)) {
            return InteractionResult.SUCCESS;
        }
        SoulData data = Progression.get(serverPlayer);
        // A Quincy draws Kojaku; so does a Creative player on another path (Unbound lends the Quincy keys). A Human or an
        // undecided soul in Creative still binds the Cross, as in Survival.
        if (data.isQuincy() || Unbound.active(serverPlayer) && Paths.taken(data, SoulData.PATH_QUINCY)) {
            Quincy.toggleBow(serverPlayer);
            return InteractionResult.SUCCESS;
        }
        if (!Paths.mayChoose(serverPlayer, SoulData.PATH_QUINCY)) {
            return InteractionResult.FAIL;
        }
        if (!Paths.choosePath(serverPlayer, SoulData.PATH_QUINCY)) {
            return InteractionResult.FAIL; // refused (the pack's awakening gate has said why): no "You are a Quincy"
        }
        player.sendSystemMessage(Component.translatable("message.bleachmod.quincy.bound").withStyle(ChatFormatting.AQUA));
        level.playSound(null, player.blockPosition(), SoundEvents.AMETHYST_BLOCK_CHIME, player.getSoundSource(), 1f, 1.4f);
        return InteractionResult.SUCCESS;
    }
}
