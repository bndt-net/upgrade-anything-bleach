package com.bleachmod.combat;

import com.bleachmod.core.ModKeys;
import com.bleachmod.core.SpiritPressure;

import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.memory.MemoryModuleType;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.event.entity.living.LivingChangeTargetEvent;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;

/**
 * The Caja Negacion (Design/Expansion.md 23.2), built on the Sekkiseki cuffs' Bound state ({@link Binding}): a boxed
 * mob is Bound (no Cero, no techniques) and under {@link CombatEffects#NEGACION} (no movement) for 30 s. While boxed it
 * takes no damage (except what bypasses invulnerability, such as /kill), drops its target every tick, and nothing may
 * target it. Mobs only: never players, never bosses. Server side.
 */
final class Negacion {
    private static final DustParticleOptions DUST = new DustParticleOptions(CombatStats.NEGACION_COLOR, 1.2f);

    /** Whether the Caja may hold this entity at all. */
    static boolean boxable(LivingEntity target) {
        return !(target instanceof Player) && target instanceof Mob && !SpiritPressure.isBoss(target) && ModKeys.tierOf(target) < 4;
    }

    /** Boxes the target. The caller has checked {@link #boxable}. */
    static void trap(ServerLevel level, LivingEntity target, Entity source) {
        target.addEffect(new MobEffectInstance(CombatEffects.NEGACION, CombatStats.NEGACION_TICKS, 0, false, true), source);
        target.addEffect(new MobEffectInstance(CombatEffects.BOUND, CombatStats.NEGACION_TICKS, 0, false, false), source);
        target.setDeltaMovement(Vec3.ZERO);
        // Everything that was hunting it forgets it.
        for (Mob hunter : level.getEntitiesOfClass(Mob.class, target.getBoundingBox().inflate(CombatStats.NEGACION_FORGET_RANGE),
                m -> m.getTarget() == target)) {
            hunter.setTarget(null);
            hunter.getBrain().eraseMemory(MemoryModuleType.ATTACK_TARGET);
        }
        level.playSound(null, target.blockPosition(), SoundEvents.AMETHYST_BLOCK_RESONATE, SoundSource.PLAYERS, 1f, 0.6f);
        box(level, target, 60);
    }

    /** Every tick while boxed: no target, no path, no drift. Every half second the yellow box is drawn. */
    static void hold(ServerLevel level, LivingEntity mob) {
        if (mob instanceof Mob m) {
            if (m.getTarget() != null) {
                m.setTarget(null);
                m.getBrain().eraseMemory(MemoryModuleType.ATTACK_TARGET);
            }
            m.getNavigation().stop();
        }
        Vec3 motion = mob.getDeltaMovement();
        mob.setDeltaMovement(0, Math.min(0, motion.y), 0);
        if (mob.tickCount % 10 == 0) {
            box(level, mob, 14);
        }
    }

    /** Yellow sparks along the edges of the mob's box. */
    private static void box(ServerLevel level, LivingEntity mob, int count) {
        AABB b = mob.getBoundingBox().inflate(0.25);
        var random = mob.getRandom();
        for (int i = 0; i < count; i++) {
            // A point on an edge: two coordinates pinned to a face, one free.
            double x = random.nextBoolean() ? b.minX : b.maxX;
            double y = random.nextBoolean() ? b.minY : b.maxY;
            double z = random.nextBoolean() ? b.minZ : b.maxZ;
            switch (random.nextInt(3)) {
                case 0 -> x = b.minX + random.nextDouble() * (b.maxX - b.minX);
                case 1 -> y = b.minY + random.nextDouble() * (b.maxY - b.minY);
                default -> z = b.minZ + random.nextDouble() * (b.maxZ - b.minZ);
            }
            level.sendParticles(DUST, x, y, z, 1, 0, 0, 0, 0);
        }
    }

    static void onIncomingDamage(LivingIncomingDamageEvent event) {
        if (CombatHooks.negacion(event.getEntity()) && !event.getSource().is(DamageTypeTags.BYPASSES_INVULNERABILITY)) {
            event.setCanceled(true);
        }
    }

    static void onChangeTarget(LivingChangeTargetEvent event) {
        LivingEntity target = event.getNewAboutToBeSetTarget();
        if (target != null && (CombatHooks.negacion(event.getEntity()) || CombatHooks.negacion(target))) {
            event.setNewAboutToBeSetTarget(null);
        }
    }

    private Negacion() {
    }
}
