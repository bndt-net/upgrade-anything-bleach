package com.bleachmod.combat;

import com.bleachmod.core.ModKeys;
import com.bleachmod.progression.Progression;
import com.bleachmod.progression.SoulData;

import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;

/**
 * Sekkiseki Dagger (Design/Expansion.md section 9.1): each hit burns Reiatsu from a player, or adds Sealed time (no Cero)
 * to a Hollow. Not a Zanpakuto, so the one-sword rule ignores it.
 */
public class SekkisekiDaggerItem extends ArtifactItem {
    public SekkisekiDaggerItem(Properties properties) {
        super(properties);
    }

    @Override
    public void hurtEnemy(ItemStack stack, LivingEntity target, LivingEntity attacker) {
        super.hurtEnemy(stack, target, attacker);
        if (!(target.level() instanceof ServerLevel level)) {
            return;
        }
        if (target instanceof ServerPlayer victim) {
            SoulData data = Progression.get(victim);
            if (data.isAwakened() && data.reiatsu() > 0) {
                Progression.set(victim, data.withReiatsu(Math.max(0f, data.reiatsu() - CombatStats.DAGGER_REIATSU_BURN)));
            }
        } else if (ModKeys.tierOf(target) > 0) {
            MobEffectInstance current = target.getEffect(CombatEffects.SEALED);
            int ticks = (current == null ? 0 : current.getDuration()) + CombatStats.DAGGER_SEALED_TICKS;
            target.addEffect(new MobEffectInstance(CombatEffects.SEALED, ticks), attacker);
        } else {
            return;
        }
        level.sendParticles(ParticleTypes.WHITE_ASH, target.getX(), target.getY(0.6), target.getZ(), 10, 0.3, 0.4, 0.3, 0.01);
    }
}
