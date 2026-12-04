package com.bleachmod.combat;

import java.util.List;
import java.util.function.Consumer;

import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.TooltipDisplay;
import net.minecraft.world.level.Level;

/**
 * The Substitute Shinigami Badge (Design/Expansion.md section 3). In the inventory or a charm slot it senses the
 * nearest Hollow ({@link HollowSense}: HUD marker and rattle). Use: every Hollow within 48 blocks glows for 10 s; the
 * 30 s cooldown is its use-cooldown component.
 */
public class SubstituteBadgeItem extends Item {
    public SubstituteBadgeItem(Properties properties) {
        super(properties);
    }

    @Override
    public InteractionResult use(Level level, Player player, InteractionHand hand) {
        if (player instanceof ServerPlayer serverPlayer) {
            List<LivingEntity> hollows = HollowSense.hollowsNear(serverPlayer, CombatStats.BADGE_RANGE);
            for (LivingEntity hollow : hollows) {
                hollow.addEffect(new MobEffectInstance(MobEffects.GLOWING, CombatStats.BADGE_GLOW_TICKS), player);
            }
            player.sendOverlayMessage(Component.translatable("message.bleachmod.badge_reveal", hollows.size()));
            level.playSound(null, player.blockPosition(), SoundEvents.BELL_BLOCK, player.getSoundSource(), 0.6f, 1.6f);
        }
        return InteractionResult.SUCCESS;
    }

    @Override
    @SuppressWarnings("deprecation")
    public void appendHoverText(ItemStack stack, TooltipContext context, TooltipDisplay display, Consumer<Component> builder, TooltipFlag flag) {
        builder.accept(Component.translatable("tooltip.bleachmod.substitute_badge").withStyle(ChatFormatting.GRAY));
    }
}
