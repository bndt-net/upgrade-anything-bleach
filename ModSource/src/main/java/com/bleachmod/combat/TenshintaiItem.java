package com.bleachmod.combat;

import java.util.function.Consumer;

import com.bleachmod.progression.Progression;
import com.bleachmod.progression.SoulData;

import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.TooltipDisplay;
import net.minecraft.world.level.Level;

/**
 * Use at spirit level 30+ to earn the Bankai flag without a Vasto Lorde kill. Takes every point of Reiatsu and leaves
 * Weakness and Slowness for five minutes. Consumed.
 */
public class TenshintaiItem extends Item {
    public TenshintaiItem(Properties properties) {
        super(properties);
    }

    @Override
    public InteractionResult use(Level level, Player player, InteractionHand hand) {
        if (!(player instanceof ServerPlayer serverPlayer)) {
            return InteractionResult.SUCCESS;
        }
        SoulData data = Progression.get(serverPlayer);
        if (!data.isSoulReaper() || data.level() < CombatStats.TENSHINTAI_LEVEL) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.tenshintai_level", CombatStats.TENSHINTAI_LEVEL));
            return InteractionResult.FAIL;
        }
        if (data.hasFlag(SoulData.FLAG_VASTO_SLAIN)) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.tenshintai_done"));
            return InteractionResult.FAIL;
        }
        // Drop any active form first: with no Reiatsu left they would collapse anyway.
        Progression.set(serverPlayer, data.withReiatsu(0f).withRelease(0).withMasked(false));
        Progression.grantFlag(serverPlayer, SoulData.FLAG_VASTO_SLAIN);
        player.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, CombatStats.TENSHINTAI_DEBUFF_TICKS), player);
        player.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, CombatStats.TENSHINTAI_DEBUFF_TICKS), player);
        player.getItemInHand(hand).consume(1, player);
        player.sendSystemMessage(Component.translatable("message.bleachmod.tenshintai_used").withStyle(ChatFormatting.DARK_RED));
        level.playSound(null, player.blockPosition(), SoundEvents.WARDEN_SONIC_BOOM, player.getSoundSource(), 0.6f, 0.6f);
        return InteractionResult.SUCCESS;
    }

    @Override
    @SuppressWarnings("deprecation")
    public void appendHoverText(ItemStack stack, TooltipContext context, TooltipDisplay display, Consumer<Component> builder, TooltipFlag flag) {
        builder.accept(Component.translatable("tooltip.bleachmod.tenshintai", CombatStats.TENSHINTAI_LEVEL).withStyle(ChatFormatting.GRAY));
    }
}
