package com.bleachmod.entity;

import java.util.List;

import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntitySelector;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

import com.bleachmod.vfx.Vfx;
import com.bleachmod.vfx.VfxKind;

/** The Hollows' signature moves, switched by {@link HollowKind}. Server side only. Tuning lives in HollowKind. */
final class HollowMoves {
    private HollowMoves() {
    }

    // ------------------------------------------------------------------ passive, every tick

    static void tickPassive(HollowEntity mob, ServerLevel level) {
        HollowKind k = mob.kind();
        if (!mob.isAlive()) return;
        if (k.has(HollowKind.Special.WITHER_AURA) && mob.tickCount % HollowKind.AURA_INTERVAL == 0) {
            // Baraggan's Respira: everything near him ages.
            for (LivingEntity e : victims(mob, mob.getBoundingBox().inflate(HollowKind.AURA_RADIUS))) {
                if (e.distanceTo(mob) <= HollowKind.AURA_RADIUS) {
                    e.addEffect(new MobEffectInstance(MobEffects.WITHER, HollowKind.AURA_WITHER_TICKS, 0), mob);
                }
            }
            SpiritSense.particles(mob, ParticleTypes.ASH, mob.getX(), mob.getY() + 1, mob.getZ(), 30,
                    HollowKind.AURA_RADIUS * 0.5, 1.0, HollowKind.AURA_RADIUS * 0.5, 0.01);
        }
        if (k.has(HollowKind.Special.SUMMON_GILLIANS) && mob.getTarget() != null && mob.summonCooldown <= 0) {
            mob.summonCooldown = HollowKind.SUMMON_INTERVAL;
            summonGillian(mob, level);
        }
    }

    private static void summonGillian(HollowEntity mob, ServerLevel level) {
        List<HollowEntity> near = level.getEntitiesOfClass(HollowEntity.class, mob.getBoundingBox().inflate(32), h -> h.summoned);
        if (near.size() >= HollowKind.SUMMON_MAX) return;
        HollowEntity gillian = EntityInit.type(HollowKind.GILLIAN).create(level, EntitySpawnReason.MOB_SUMMONED);
        if (gillian == null) return;
        double angle = mob.getRandom().nextDouble() * Math.PI * 2;
        double r = mob.getBbWidth() * 0.5 + 3;
        gillian.snapTo(mob.getX() + Math.cos(angle) * r, mob.getY(), mob.getZ() + Math.sin(angle) * r, mob.getYRot(), 0);
        if (!level.noCollision(gillian, gillian.getBoundingBox())) return;
        gillian.summoned = true;
        gillian.setTarget(mob.getTarget());
        level.addFreshEntity(gillian);
        mob.playAnim(HollowEntity.ANIM_SPECIAL, 20);
        SpiritSense.particles(mob, ParticleTypes.SQUID_INK, gillian.getX(), gillian.getY() + 2, gillian.getZ(), 60, 1.5, 3, 1.5, 0.05);
        CreatureSounds.playVoiced(mob, gillian.getX(), gillian.getY(), gillian.getZ(), CreatureSounds.Cue.SUMMON_GILLIAN);
    }

    // ------------------------------------------------------------------ melee riders

    static void onMeleeHit(HollowEntity mob, LivingEntity target, ServerLevel level) {
        HollowKind k = mob.kind();
        CreatureSounds.playVoiced(mob, CreatureSounds.melee(k));
        if (k.has(HollowKind.Special.HEAVY_CLAW)) {
            Vec3 away = horizontal(mob.position(), target.position());
            fling(target, away.scale(HollowKind.HEAVY_CLAW_KNOCKBACK).add(0, 0.25, 0));
            SpiritSense.particles(mob, ParticleTypes.SWEEP_ATTACK, target.getX(), target.getY() + 1, target.getZ(), 1, 0, 0, 0, 0);
        }
        if (k.has(HollowKind.Special.CONSTRICT)) {
            target.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, HollowKind.CONSTRICT_SLOW_TICKS, 1), mob);
            target.addEffect(new MobEffectInstance(MobEffects.POISON, HollowKind.CONSTRICT_POISON_TICKS, 0), mob);
        }
    }

    // ------------------------------------------------------------------ ranged shots

    /** Cero colours for the VFX lane's CERO_CHARGE (Design/VFX.md): red, green, black. */
    static final int CERO_RED = 0xE0162B, CERO_GREEN = 0x3CFF6A, CERO_BLACK = 0x14080F;

    static int ceroColor(HollowKind.Shot shot) {
        return switch (shot) {
            case CERO_GREEN -> CERO_GREEN;
            case CERO_BLACK -> CERO_BLACK;
            default -> CERO_RED;
        };
    }

    /** CERO_CHARGE scale from body size: about 0.6 for a person-sized Hollow, up to 4 for a Gillian. */
    static float ceroScale(LivingEntity mob) {
        return Math.clamp(mob.getBbWidth() * 0.5f + mob.getBbHeight() * 0.2f, 0.6f, 4.0f);
    }

    /** Glow gathering at the mouth (or horns) while a shot charges: the VFX lane's orb for a Cero, particles otherwise. */
    static void chargeEffects(HollowEntity mob, ServerLevel level) {
        Vec3 at = muzzle(mob);
        HollowKind.Shot shot = mob.kind().shot;
        boolean cero = shot == HollowKind.Shot.CERO || shot == HollowKind.Shot.CERO_GREEN || shot == HollowKind.Shot.CERO_BLACK;
        int total = Math.max(1, mob.kind().chargeTicks);
        if (cero) {
            // One orb per second of charge (the effect lasts about 1 s).
            if ((total - mob.charging) % 20 == 0) {
                Vfx.play(level, at, VfxKind.CERO_CHARGE, mob.getLookAngle(), ceroScale(mob), ceroColor(shot),
                        p -> SpiritSense.perceives(p, mob));
            }
        } else {
            float size = Math.clamp(mob.getBbWidth() * 0.6f, 0.6f, 3.0f);
            SpiritSense.particles(mob, shotParticle(shot, size), at.x, at.y, at.z, 3, size * 0.3, size * 0.3, size * 0.3, 0.0);
        }
        if (mob.charging == total - 1) {
            CreatureSounds.play(mob, mob.getX(), mob.getY(), mob.getZ(), CreatureSounds.Cue.CERO_CHARGE_CUE, Math.max(1.5f, CreatureSounds.hollow(mob.kind()).volume()), 1f);
        }
    }

    static void fireShot(HollowEntity mob, LivingEntity target, ServerLevel level) {
        HollowKind k = mob.kind();
        if (k.shot == HollowKind.Shot.WATER_SLASH) {
            waterSlash(mob, target, level);
        } else if (k.shot.projectileId != null) {
            HollowProjectiles.fire(mob, target, k.shot, k.shotDamage, muzzle(mob));
        }
    }

    /** Harribel's water slash: a sheet of water along a line that cuts everything in it. */
    private static void waterSlash(HollowEntity mob, LivingEntity target, ServerLevel level) {
        Vec3 from = muzzle(mob);
        Vec3 dir = target.getBoundingBox().getCenter().subtract(from).normalize();
        double len = HollowKind.SHOT_MAX * 0.6;
        for (double d = 0; d < len; d += 0.5) {
            Vec3 p = from.add(dir.scale(d));
            SpiritSense.particles(mob, ParticleTypes.SPLASH, p.x, p.y, p.z, 4, 0.4, 0.3, 0.4, 0.1);
            if (((int) (d * 2)) % 4 == 0) SpiritSense.particles(mob, ParticleTypes.BUBBLE, p.x, p.y, p.z, 2, 0.3, 0.3, 0.3, 0.05);
        }
        AABB lane = new AABB(from, from.add(dir.scale(len))).inflate(1.0);
        for (LivingEntity e : victims(mob, lane)) {
            Vec3 rel = e.getBoundingBox().getCenter().subtract(from);
            double along = rel.dot(dir);
            if (along < 0 || along > len || rel.subtract(dir.scale(along)).length() > 1.5) continue;
            e.hurtServer(level, mob.damageSources().mobAttack(mob), mob.kind().shotDamage);
        }
        CreatureSounds.play(mob, CreatureSounds.Cue.WATER_SLASH);
        mob.playAnim(HollowEntity.ANIM_SPECIAL, 12);
    }

    // ------------------------------------------------------------------ active signature moves

    /** Tries this Hollow's active signature move; true if one started. */
    static boolean trySpecial(HollowEntity mob, LivingEntity target, double dist, boolean sees, ServerLevel level) {
        HollowKind k = mob.kind();
        if ((k.has(HollowKind.Special.LEAP) || k.has(HollowKind.Special.POUNCE)) && mob.onGround() && sees && dist >= 3 && dist <= 12) {
            boolean pounce = k.has(HollowKind.Special.POUNCE);
            Vec3 dir = horizontal(mob.position(), target.position());
            mob.setDeltaMovement(dir.scale(pounce ? HollowKind.POUNCE_SPEED : HollowKind.LEAP_SPEED)
                    .add(0, pounce ? HollowKind.POUNCE_LIFT : HollowKind.LEAP_LIFT, 0));
            mob.leaping = 20;
            mob.playAnim(HollowEntity.ANIM_SPECIAL, 14);
            CreatureSounds.playVoiced(mob, pounce ? CreatureSounds.Cue.POUNCE : CreatureSounds.Cue.LEAP);
            return true;
        }
        if (k.has(HollowKind.Special.PULL) && sees && dist >= 4 && dist <= HollowKind.PULL_RANGE) {
            pull(mob, target, level, ParticleTypes.SQUID_INK, 0.4f, null);
            return true;
        }
        if (k.has(HollowKind.Special.SAND_GRAB) && dist <= HollowKind.SAND_GRAB_RANGE) {
            pull(mob, target, level, ParticleTypes.WHITE_ASH, 0.5f,
                    new MobEffectInstance(MobEffects.SLOWNESS, 60, 2));
            return true;
        }
        if (k.has(HollowKind.Special.STOMP) && horizontalDist(mob, target) <= HollowKind.STOMP_RADIUS + mob.getBbWidth() * 0.5) {
            stomp(mob, level);
            return true;
        }
        if (k.has(HollowKind.Special.BREATH) && sees && dist <= HollowKind.BREATH_RANGE + mob.getBbWidth() * 0.5) {
            breath(mob, target, level);
            return true;
        }
        if ((k.has(HollowKind.Special.CHARGE) || k.has(HollowKind.Special.BLADE_RUSH)) && mob.onGround() && sees && dist >= 5 && dist <= 16) {
            Vec3 dir = horizontal(mob.position(), target.position());
            mob.dashX = dir.x;
            mob.dashZ = dir.z;
            mob.dashHits.clear();
            boolean rush = k.has(HollowKind.Special.BLADE_RUSH);
            mob.dashing = rush ? HollowKind.RUSH_TICKS : HollowKind.CHARGE_TICKS;
            mob.playAnim(HollowEntity.ANIM_SPECIAL, mob.dashing);
            CreatureSounds.playVoiced(mob, rush ? CreatureSounds.Cue.BLADE_RUSH : CreatureSounds.Cue.CHARGE);
            return true;
        }
        if (k.has(HollowKind.Special.TELEPORT_DASH) && dist >= HollowKind.TELEPORT_MIN && dist <= HollowKind.TELEPORT_MAX) {
            return teleportBehind(mob, target, level);
        }
        if (k.has(HollowKind.Special.WITHER_AURA) && dist <= HollowKind.AURA_RADIUS) {
            // Respira cast: a stronger pulse on top of the passive aura.
            for (LivingEntity e : victims(mob, mob.getBoundingBox().inflate(HollowKind.AURA_RADIUS))) {
                if (e.distanceTo(mob) <= HollowKind.AURA_RADIUS) {
                    e.addEffect(new MobEffectInstance(MobEffects.WITHER, HollowKind.AURA_WITHER_TICKS * 2, 1), mob);
                }
            }
            SpiritSense.particles(mob, ParticleTypes.ASH, mob.getX(), mob.getY() + 1, mob.getZ(), 80,
                    HollowKind.AURA_RADIUS * 0.6, 1.0, HollowKind.AURA_RADIUS * 0.6, 0.02);
            CreatureSounds.playVoiced(mob, CreatureSounds.Cue.RESPIRA);
            mob.playAnim(HollowEntity.ANIM_SPECIAL, 30);
            return true;
        }
        return false;
    }

    static void tickLeap(HollowEntity mob, LivingEntity target, ServerLevel level) {
        mob.leaping--;
        if (mob.isWithinMeleeAttackRange(target)) {
            mob.doHurtTarget(level, target);
            mob.meleeCooldown = mob.kind().meleeCooldown;
            mob.leaping = 0;
        } else if (mob.leaping < 16 && mob.onGround()) {
            mob.leaping = 0;
        }
    }

    static void tickDash(HollowEntity mob, LivingEntity target, ServerLevel level) {
        boolean rush = mob.kind().has(HollowKind.Special.BLADE_RUSH);
        double speed = rush ? HollowKind.RUSH_SPEED : HollowKind.CHARGE_SPEED;
        mob.getNavigation().stop();
        mob.setDeltaMovement(mob.dashX * speed, mob.getDeltaMovement().y, mob.dashZ * speed);
        mob.setYRot((float) (Math.atan2(mob.dashZ, mob.dashX) * 180.0 / Math.PI) - 90f);
        mob.yBodyRot = mob.getYRot();
        SpiritSense.particles(mob, rush ? ParticleTypes.SWEEP_ATTACK : ParticleTypes.CLOUD, mob.getX(), mob.getY() + 0.3, mob.getZ(),
                rush ? 1 : 3, 0.3, 0.1, 0.3, 0.0);
        float damage = (float) mob.getAttributeValue(Attributes.ATTACK_DAMAGE)
                * (rush ? HollowKind.RUSH_DAMAGE : HollowKind.CHARGE_DAMAGE);
        boolean hitTarget = false;
        for (LivingEntity e : victims(mob, mob.getBoundingBox().inflate(0.6))) {
            if (!mob.dashHits.add(e.getId())) continue;
            if (e.hurtServer(level, mob.damageSources().mobAttack(mob), damage)) {
                Vec3 away = horizontal(mob.position(), e.position());
                fling(e, away.scale(rush ? 0.6 : HollowKind.CHARGE_KNOCKBACK).add(0, rush ? 0.2 : 0.5, 0));
            }
            if (e == target) hitTarget = true;
        }
        if (--mob.dashing <= 0 || mob.horizontalCollision || (hitTarget && !rush)) {
            mob.dashing = 0;
            mob.setDeltaMovement(mob.getDeltaMovement().multiply(0.2, 1, 0.2));
        }
    }

    private static void pull(HollowEntity mob, LivingEntity target, ServerLevel level, ParticleOptions trail, float damageShare,
                             MobEffectInstance effect) {
        Vec3 from = target.position().add(0, target.getBbHeight() * 0.5, 0);
        Vec3 to = mob.position().add(0, Math.min(mob.getBbHeight() * 0.5, 2.0), 0);
        Vec3 line = to.subtract(from);
        for (double d = 0; d < line.length(); d += 0.4) {
            Vec3 p = from.add(line.normalize().scale(d));
            SpiritSense.particles(mob, trail, p.x, p.y, p.z, 1, 0.05, 0.05, 0.05, 0.0);
        }
        target.hurtServer(level, mob.damageSources().mobAttack(mob), (float) mob.kind().attack * damageShare);
        fling(target, horizontal(target.position(), mob.position()).scale(HollowKind.PULL_STRENGTH).add(0, 0.35, 0));
        if (effect != null) target.addEffect(effect, mob);
        mob.playAnim(HollowEntity.ANIM_SPECIAL, 14);
        CreatureSounds.playVoiced(mob, effect != null ? CreatureSounds.Cue.SAND_GRAB : CreatureSounds.Cue.PULL);
    }

    private static void stomp(HollowEntity mob, ServerLevel level) {
        double radius = HollowKind.STOMP_RADIUS + mob.getBbWidth() * 0.5;
        float damage = (float) mob.kind().attack * HollowKind.STOMP_DAMAGE;
        for (LivingEntity e : victims(mob, mob.getBoundingBox().inflate(radius, 2, radius))) {
            if (horizontalDist(mob, e) > radius) continue;
            if (e.hurtServer(level, mob.damageSources().mobAttack(mob), damage)) {
                fling(e, horizontal(mob.position(), e.position()).scale(0.8).add(0, 0.6, 0));
            }
        }
        SpiritSense.particles(mob, ParticleTypes.EXPLOSION, mob.getX(), mob.getY() + 0.2, mob.getZ(), 6, radius * 0.4, 0.1, radius * 0.4, 0.0);
        SpiritSense.particles(mob, ParticleTypes.CLOUD, mob.getX(), mob.getY() + 0.2, mob.getZ(), 40, radius * 0.5, 0.1, radius * 0.5, 0.05);
        CreatureSounds.playVoiced(mob, CreatureSounds.Cue.STOMP);
        mob.playAnim(HollowEntity.ANIM_SPECIAL, 16);
    }

    private static void breath(HollowEntity mob, LivingEntity target, ServerLevel level) {
        Vec3 from = muzzle(mob);
        Vec3 dir = target.getBoundingBox().getCenter().subtract(from).normalize();
        double range = HollowKind.BREATH_RANGE + mob.getBbWidth() * 0.5;
        double cos = Math.cos(Math.toRadians(HollowKind.BREATH_HALF_ANGLE));
        for (int i = 0; i < 40; i++) {
            double d = mob.getRandom().nextDouble() * range;
            Vec3 p = from.add(dir.scale(d));
            double spread = d * 0.4;
            SpiritSense.particles(mob, ParticleTypes.SQUID_INK, p.x, p.y, p.z, 2, spread * 0.5, spread * 0.5, spread * 0.5, 0.02);
        }
        float damage = (float) mob.kind().attack * HollowKind.BREATH_DAMAGE;
        for (LivingEntity e : victims(mob, mob.getBoundingBox().inflate(range))) {
            Vec3 rel = e.getBoundingBox().getCenter().subtract(from);
            if (rel.length() > range || rel.normalize().dot(dir) < cos) continue;
            if (e.hurtServer(level, mob.damageSources().mobAttack(mob), damage)) {
                e.addEffect(new MobEffectInstance(MobEffects.WITHER, 60, 0), mob);
            }
        }
        mob.playAnim(HollowEntity.ANIM_SPECIAL, 20);
        CreatureSounds.playVoiced(mob, CreatureSounds.Cue.BREATH);
    }

    private static boolean teleportBehind(HollowEntity mob, LivingEntity target, ServerLevel level) {
        Vec3 look = target.getLookAngle();
        Vec3 back = new Vec3(-look.x, 0, -look.z);
        if (back.lengthSqr() < 1.0e-4) back = horizontal(target.position(), mob.position());
        Vec3 dest = target.position().add(back.normalize().scale(1.5 + mob.getBbWidth() * 0.5));
        AABB box = mob.getBoundingBox().move(dest.subtract(mob.position()));
        if (!level.noCollision(mob, box)) return false;
        Vec3 start = mob.position();
        SpiritSense.particles(mob, ParticleTypes.REVERSE_PORTAL, start.x, start.y + 1, start.z, 30, 0.3, 0.8, 0.3, 0.05);
        mob.teleportTo(dest.x, dest.y, dest.z);
        mob.getNavigation().stop();
        mob.getLookControl().setLookAt(target);
        SpiritSense.particles(mob, ParticleTypes.REVERSE_PORTAL, dest.x, dest.y + 1, dest.z, 30, 0.3, 0.8, 0.3, 0.05);
        CreatureSounds.play(mob, CreatureSounds.Cue.SONIDO);
        mob.playAnim(HollowEntity.ANIM_SPECIAL, 10);
        mob.doHurtTarget(level, target);
        mob.meleeCooldown = mob.kind().meleeCooldown;
        return true;
    }

    // ------------------------------------------------------------------ helpers

    /**
     * Living things in the box this Hollow may hurt: not itself, not fellow Hollows, not creative players, not players
     * who cannot sense it (they stand in its auras, stomps and breath untouched).
     */
    static List<LivingEntity> victims(HollowEntity mob, AABB box) {
        return mob.level().getEntitiesOfClass(LivingEntity.class, box,
                e -> e != mob && e.isAlive() && !mob.spares(e) && EntitySelector.NO_CREATIVE_OR_SPECTATOR.test(e)
                        && !(e instanceof Player p && !SpiritSense.senses(mob, p)));
    }

    /** Where shots leave the body: in front of the face. */
    static Vec3 muzzle(HollowEntity mob) {
        return mob.getEyePosition().add(mob.getLookAngle().scale(mob.getBbWidth() * 0.5 + 0.3));
    }

    static ParticleOptions shotParticle(HollowKind.Shot shot, float size) {
        return switch (shot) {
            case CERO -> new DustParticleOptions(0xE02020, size);
            case CERO_GREEN -> new DustParticleOptions(0x30E070, size);
            case CERO_BLACK -> new DustParticleOptions(0x200008, size);
            case ACID_SPIT -> ParticleTypes.ITEM_SLIME;
            case LEECH_BOMB -> ParticleTypes.SQUID_INK;
            case WATER_SLASH -> ParticleTypes.SPLASH;
            case NONE -> ParticleTypes.CRIT;
        };
    }

    private static Vec3 horizontal(Vec3 from, Vec3 to) {
        Vec3 d = new Vec3(to.x - from.x, 0, to.z - from.z);
        return d.lengthSqr() < 1.0e-6 ? Vec3.ZERO : d.normalize();
    }

    private static double horizontalDist(LivingEntity a, LivingEntity b) {
        double dx = a.getX() - b.getX();
        double dz = a.getZ() - b.getZ();
        return Math.sqrt(dx * dx + dz * dz);
    }

    /** Pushes and makes sure a player's client hears about it. */
    static void fling(LivingEntity e, Vec3 impulse) {
        e.push(impulse.x, impulse.y, impulse.z);
        e.syncVelocity = true;
    }
}
