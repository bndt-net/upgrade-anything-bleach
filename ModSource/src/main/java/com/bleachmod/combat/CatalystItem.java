package com.bleachmod.combat;

import java.util.function.Consumer;

import com.bleachmod.progression.Progression;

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

/** Reishi Crystal and Tempering Stone: use while holding your Asauchi in the other hand to feed it Imprint. Consumed. */
public class CatalystItem extends Item {
    private final int imprint;
    /** Benihime tally added per use (Soul Affinity). */
    private final int affinity;

    public CatalystItem(Properties properties, int imprint, int affinity) {
        super(properties);
        this.imprint = imprint;
        this.affinity = affinity;
    }

    @Override
    public InteractionResult use(Level level, Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        InteractionHand other = hand == InteractionHand.MAIN_HAND ? InteractionHand.OFF_HAND : InteractionHand.MAIN_HAND;
        ItemStack sword = player.getItemInHand(other);
        if (stack.is(CombatItems.TEMPERING_STONE.get()) && ZanpakutoItem.formOf(sword) >= 0 && Imprint.isOwner(sword, player)) {
            // A grown sword has no Imprint to fill: the stone tempers its wielder instead (Balance.md finding 19).
            if (player instanceof ServerPlayer serverPlayer) {
                Progression.awardXp(serverPlayer, CombatStats.TEMPERING_STONE_XP);
                stack.consume(1, player);
                player.sendOverlayMessage(Component.translatable("message.bleachmod.tempering_xp", CombatStats.TEMPERING_STONE_XP));
                level.playSound(null, player.blockPosition(), SoundEvents.ANVIL_USE, player.getSoundSource(), 0.6f, 1.4f);
            }
            return InteractionResult.SUCCESS;
        }
        if (!sword.is(CombatItems.ASAUCHI.get()) || !Imprint.isOwner(sword, player)) {
            if (player instanceof ServerPlayer) {
                player.sendOverlayMessage(Component.translatable("message.bleachmod.need_asauchi"));
            }
            return InteractionResult.FAIL;
        }
        if (player instanceof ServerPlayer serverPlayer) {
            SoulAffinity.onCatalyst(sword, affinity);
            Imprint.addToStack(serverPlayer, sword, imprint);
            stack.consume(1, player);
            level.playSound(null, player.blockPosition(), SoundEvents.AMETHYST_BLOCK_CHIME, player.getSoundSource(), 1f, 1.4f);
        }
        return InteractionResult.SUCCESS;
    }

    @Override
    @SuppressWarnings("deprecation")
    public void appendHoverText(ItemStack stack, TooltipContext context, TooltipDisplay display, Consumer<Component> builder, TooltipFlag flag) {
        builder.accept(Component.translatable("tooltip.bleachmod.catalyst", imprint).withStyle(ChatFormatting.GRAY));
        if (stack.is(CombatItems.TEMPERING_STONE.get())) {
            builder.accept(Component.translatable("tooltip.bleachmod.tempering_xp", CombatStats.TEMPERING_STONE_XP).withStyle(ChatFormatting.GRAY));
        }
    }
}
