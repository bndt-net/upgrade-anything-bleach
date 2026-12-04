package com.bleachmod.combat;

import com.bleachmod.core.SpiritPressure;

import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

/**
 * Urahara's folding fan. Use: one sweep of the fan sends a gust that shoves every living thing in front of the holder
 * back a step. No damage and no Reiatsu; the wait between sweeps is the item's use-cooldown component. Numbers in
 * {@link CombatStats} (FAN_*). The tooltip line comes from {@link ArtifactItem}.
 */
public class FoldingFanItem extends ArtifactItem {
    public FoldingFanItem(Properties properties) {
        super(properties);
    }

    @Override
    public InteractionResult use(Level level, Player player, InteractionHand hand) {
        if (!(player instanceof ServerPlayer holder) || !(level instanceof ServerLevel server)) {
            return InteractionResult.SUCCESS;
        }
        Vec3 look = player.getLookAngle();
        Vec3 from = player.getEyePosition();
        double range = CombatStats.FAN_RANGE;
        for (LivingEntity target : server.getEntitiesOfClass(LivingEntity.class, player.getBoundingBox().inflate(range),
                e -> e != player && e.isAlive() && !e.isSpectator())) {
            Vec3 to = target.getBoundingBox().getCenter().subtract(from);
            double distance = to.length();
            if (distance > range || (distance > 1.0e-3 && to.scale(1.0 / distance).dot(look) < CombatStats.FAN_CONE_DOT)) {
                continue;
            }
            if (target instanceof ServerPlayer other && !SpiritPressure.pvpAllowed.test(holder, other)) {
                continue;
            }
            if (!SpiritPressure.contact.test(player, target)) {
                continue;
            }
            // knockback() pushes against the given direction, so hand it the way back to the holder
            target.knockback(CombatStats.FAN_PUSH, -look.x, -look.z, player.damageSources().playerAttack(player), 0f);
        }
        Vec3 mouth = from.add(look.scale(1.2));
        server.sendParticles(ParticleTypes.GUST, mouth.x, mouth.y - 0.2, mouth.z, 1, 0.0, 0.0, 0.0, 0.0);
        Vec3 far = from.add(look.scale(range * 0.6));
        server.sendParticles(ParticleTypes.CLOUD, far.x, far.y - 0.3, far.z, 14, 0.8, 0.4, 0.8, 0.06);
        level.playSound(null, player.blockPosition(), SoundEvents.WIND_CHARGE_BURST.value(), player.getSoundSource(), 0.5f, 1.5f);
        player.getItemInHand(hand).hurtAndBreak(1, holder, hand);
        return InteractionResult.SUCCESS;
    }
}
