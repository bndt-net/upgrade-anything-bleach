package com.bleachmod.combat;

import java.util.function.Consumer;

import com.bleachmod.core.ModKeys;
import com.bleachmod.progression.Progression;
import com.bleachmod.progression.SoulData;

import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.TooltipDisplay;
import net.minecraft.world.level.Level;

/**
 * The blank sword. First use binds it to the player and makes them a Soul Reaper. It grows ({@link Imprint}) from its
 * owner's fighting and rituals and becomes the sealed Zanpakuto at {@link CombatStats#imprintMax()}.
 */
public class AsauchiItem extends BladeItem {
    private static final int BAR_COLOR = 0x7FD4FF;
    private static final int TOOLTIP_BAR_LENGTH = 20;
    private static final int BAR_PIXELS = 13;

    public AsauchiItem(Properties properties) {
        super(properties);
    }

    @Override
    public InteractionResult use(Level level, Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        if (stack.get(CombatComponents.OWNER.get()) == null) {
            if (player instanceof ServerPlayer serverPlayer) {
                if (!Progression.get(serverPlayer).isSoulReaper() && !Paths.mayChoose(serverPlayer, SoulData.PATH_SOUL_REAPER)) {
                    return InteractionResult.FAIL;
                }
                // Awaken first and bind only on success: a refused player (another mod's power) keeps an unbound sword
                // and their power. Nothing is ever swapped by using a sword.
                if (!Progression.get(serverPlayer).isSoulReaper() && !Progression.becomeSoulReaper(serverPlayer)) {
                    return InteractionResult.FAIL;
                }
                stack.set(CombatComponents.OWNER.get(), player.getUUID());
                stack.set(CombatComponents.IMPRINT.get(), Imprint.get(stack));
                player.sendSystemMessage(Component.translatable("message.bleachmod.asauchi_bound").withStyle(ChatFormatting.AQUA));
                level.playSound(null, player.blockPosition(), SoundEvents.AMETHYST_BLOCK_CHIME, player.getSoundSource(), 1f, 0.8f);
            }
            return InteractionResult.SUCCESS;
        }
        return super.use(level, player, hand);
    }

    @Override
    public void postHurtEnemy(ItemStack stack, LivingEntity mob, LivingEntity attacker) {
        super.postHurtEnemy(stack, mob, attacker);
        if (attacker instanceof ServerPlayer player && (mob instanceof Enemy || ModKeys.tierOf(mob) > 0)) {
            if (!Imprint.isOwner(stack, player) || !Imprint.countHit(player, mob)) {
                return;
            }
            SoulAffinity.onHit(player, stack, mob);
            Imprint.addToStack(player, stack, CombatStats.IMPRINT_HIT);
        }
    }

    @Override
    public boolean isBarVisible(ItemStack stack) {
        return stack.has(CombatComponents.OWNER.get());
    }

    @Override
    public int getBarWidth(ItemStack stack) {
        return Mth.clamp(Math.round(BAR_PIXELS * (float) Imprint.get(stack) / CombatStats.imprintMax()), 0, BAR_PIXELS);
    }

    @Override
    public int getBarColor(ItemStack stack) {
        return BAR_COLOR;
    }

    @Override
    @SuppressWarnings("deprecation")
    public void appendHoverText(ItemStack stack, TooltipContext context, TooltipDisplay display, Consumer<Component> builder, TooltipFlag flag) {
        int imprint = Imprint.get(stack);
        int filled = Math.max(0, Math.min(TOOLTIP_BAR_LENGTH, imprint * TOOLTIP_BAR_LENGTH / CombatStats.imprintMax()));
        builder.accept(Component.translatable("tooltip.bleachmod.imprint",
                Component.literal("|".repeat(filled)).withStyle(ChatFormatting.AQUA)
                        .append(Component.literal("|".repeat(TOOLTIP_BAR_LENGTH - filled)).withStyle(ChatFormatting.DARK_GRAY)),
                imprint, CombatStats.imprintMax()).withStyle(ChatFormatting.GRAY));
        builder.accept(Component.translatable(stack.has(CombatComponents.OWNER.get()) ? "tooltip.bleachmod.bound" : "tooltip.bleachmod.unbound")
                .withStyle(ChatFormatting.DARK_AQUA));
        // From half the Imprint on, SpiritRoll's tooltip listener whispers the owner's rolled spirit above this line.
        builder.accept(Component.translatable("tooltip.bleachmod.jinzen_hint").withStyle(ChatFormatting.DARK_GRAY));
    }
}
