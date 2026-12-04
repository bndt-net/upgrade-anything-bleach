package com.bleachmod.entity;

import com.bleachmod.core.ModKeys;

import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.ItemTags;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;

/**
 * Acidwire gland (Design/Expansion.md section 13.1): use it with a weapon (sword, axe or Zanpakuto) in the other hand to
 * coat that weapon. The next {@link EncounterStats#ACID_COAT_HITS} melee hits add Poison II for 3 s
 * ({@link RelicEffects#onDamagePost}). The coat is the {@link BossDrops#ACID_COAT} component on the weapon.
 */
public class AcidwireGlandItem extends RelicItem {
    public AcidwireGlandItem(Properties properties) {
        super(properties);
    }

    public static boolean coatable(ItemStack stack) {
        return !stack.isEmpty() && (stack.is(ItemTags.SWORDS) || stack.is(ItemTags.AXES) || stack.is(ModKeys.ZANPAKUTO));
    }

    @Override
    public InteractionResult use(Level level, Player player, InteractionHand hand) {
        ItemStack gland = player.getItemInHand(hand);
        ItemStack weapon = player.getItemInHand(hand == InteractionHand.MAIN_HAND ? InteractionHand.OFF_HAND : InteractionHand.MAIN_HAND);
        if (!coatable(weapon)) {
            if (!level.isClientSide()) {
                player.sendOverlayMessage(Component.translatable("message.bleachmod.acid_coat.no_weapon").withStyle(ChatFormatting.GRAY));
            }
            return InteractionResult.FAIL;
        }
        if (!level.isClientSide()) {
            weapon.set(BossDrops.ACID_COAT.get(), EncounterStats.ACID_COAT_HITS);
            gland.consume(1, player);
            level.playSound(null, player.blockPosition(), SoundEvents.SLIME_SQUISH, SoundSource.PLAYERS, 1.0f, 0.7f);
            player.sendOverlayMessage(Component.translatable("message.bleachmod.acid_coat", EncounterStats.ACID_COAT_HITS)
                    .withStyle(ChatFormatting.DARK_GREEN));
        }
        return InteractionResult.SUCCESS;
    }
}
