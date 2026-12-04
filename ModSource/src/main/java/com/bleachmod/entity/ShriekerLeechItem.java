package com.bleachmod.entity;

import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.Projectile;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;

/** Shrieker leech (Design/Expansion.md section 13.1): thrown like a snowball; see {@link ShriekerLeech}. */
public class ShriekerLeechItem extends RelicItem {
    public ShriekerLeechItem(Properties properties) {
        super(properties);
    }

    @Override
    public InteractionResult use(Level level, Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        level.playSound(null, player.getX(), player.getY(), player.getZ(), SoundEvents.SNOWBALL_THROW, SoundSource.PLAYERS, 0.5f, 0.6f);
        if (level instanceof ServerLevel server) {
            Projectile.spawnProjectileFromRotation(ShriekerLeech::new, server, stack, player, 0.0f, EncounterStats.LEECH_THROW_SPEED, 1.0f);
        }
        stack.consume(1, player);
        return InteractionResult.SUCCESS;
    }
}
