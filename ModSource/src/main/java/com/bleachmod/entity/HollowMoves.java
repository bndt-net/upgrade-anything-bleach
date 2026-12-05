package com.bleachmod.entity;

import java.util.Iterator;
import java.util.List;

import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntitySelector;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

import com.bleachmod.combat.BleachProjectile;
import com.bleachmod.combat.ProjectileKind;
import com.bleachmod.combat.TerrainMarks;
import com.bleachmod.entity.HollowEntity.Pending;
import com.bleachmod.entity.HollowKind.Move;
import com.bleachmod.vfx.Vfx;
import com.bleachmod.vfx.VfxKind;

/**
 * The Hollows' attacks (Design/MobAttacks.md), switched by {@link Move}. Server side only; every number is in
 * {@link HollowKind}. A move is started by {@link #start}, which stores where it was aimed in a {@link Pending} on the
 * Hollow, and is then ticked by {@link #tickMove} until it ends: the wind-up (animation, tell), the hit at the hit tick
 * of its timing class, and any follow-through (a run, a hold, a blade on its chain). Nothing lands on the tick a move
 * starts, and a hit is checked against where the move was aimed, so a player who moves out in time is not hit.
 *
 * <p>Everything a Hollow shows or sounds goes only to players who perceive it, and only players who sense it can be
 * hurt ({@link #victims}).
 */
final class HollowMoves {
    private HollowMoves() {
    }

    // ------------------------------------------------------------------ passive, every tick

    static void tickPassive(HollowEntity mob, ServerLevel level) {
        HollowKind k = mob.kind();
        if (!mob.isAlive()) return;
        if (k.has(HollowKind.Special.WITHER_AURA) && mob.tickCount % HollowKind.AURA_INTERVAL == 0 && !mob.isShowcase()) {
            // Baraggan's presence: everything near him ages a little (Respira proper is his first signature).
            for (LivingEntity e : victims(mob, mob.getBoundingBox().inflate(HollowKind.AURA_RADIUS))) {
                if (e.distanceTo(mob) <= HollowKind.AURA_RADIUS) {
                    e.addEffect(new MobEffectInstance(MobEffects.WITHER, HollowKind.AURA_WITHER_TICKS, 0), mob);
                }
            }
            SpiritSense.particles(mob, ParticleTypes.ASH, mob.getX(), mob.getY() + 1, mob.getZ(), 16,
                    HollowKind.AURA_RADIUS * 0.5, 1.0, HollowKind.AURA_RADIUS * 0.5, 0.01);
        }
        if (k.has(HollowKind.Special.SUMMON_GILLIANS) && mob.getTarget() != null && mob.summonCooldown <= 0 && mob.move == null) {
            mob.summonCooldown = HollowKind.SUMMON_INTERVAL;
            summonGillian(mob, level);
        }
    }

    private static void summonGillian(HollowEntity mob, ServerLevel level) {
        List<HollowEntity> near = level.getEntitiesOfClass(HollowEntity.class, mob.getBoundingBox().inflate(HollowKind.SUMMON_COUNT_RADIUS), h -> h.summoned);
        if (near.size() >= HollowKind.SUMMON_MAX) return;
        HollowEntity gillian = EntityInit.type(HollowKind.GILLIAN).create(level, EntitySpawnReason.MOB_SUMMONED);
        if (gillian == null) return;
        double angle = mob.getRandom().nextDouble() * Math.PI * 2;
        double r = mob.getBbWidth() * 0.5 + HollowKind.SUMMON_DISTANCE;
        gillian.snapTo(mob.getX() + Math.cos(angle) * r, mob.getY(), mob.getZ() + Math.sin(angle) * r, mob.getYRot(), 0);
        if (!level.noCollision(gillian, gillian.getBoundingBox())) return;
        gillian.summoned = true;
        gillian.setTarget(mob.getTarget());
        level.addFreshEntity(gillian);
        mob.playAnim(HollowEntity.ANIM_ROAR, 20);
        SpiritSense.particles(mob, ParticleTypes.SQUID_INK, gillian.getX(), gillian.getY() + 2, gillian.getZ(), 60, 1.5, 3, 1.5, 0.05);
        CreatureSounds.playVoiced(mob, gillian.getX(), gillian.getY(), gillian.getZ(), CreatureSounds.Cue.SUMMON_GILLIAN);
    }

    // ------------------------------------------------------------------ the plain bite of a regular Hollow

    static void onMeleeHit(HollowEntity mob, LivingEntity target, ServerLevel level) {
        HollowKind k = mob.kind();
        if (k.regular() != null) return; // a boss's regular attack plays its own sound and effect
        CreatureSounds.playVoiced(mob, CreatureSounds.melee(k));
        if (k.has(HollowKind.Special.HEAVY_CLAW)) {
            fling(target, horizontal(mob.position(), target.position()).scale(HollowKind.HEAVY_CLAW_KNOCKBACK).add(0, HollowKind.HEAVY_CLAW_LIFT, 0));
        }
        slash(mob, level, target, horizontal(mob.position(), target.position()), 0.8f);
    }

    // ------------------------------------------------------------------ Cero (Design/MobAttacks.md section 2)

    /** Kept for the NPC lane: the old Cero colours (red, green, black). */
    static final int CERO_RED = HollowKind.CERO_RED, CERO_GREEN = HollowKind.CERO_GREEN, CERO_BLACK = 0x14080F;

    /** CERO_CHARGE scale from body size: about 0.6 for a person-sized Hollow, up to 4 for a Gillian. */
    static float ceroScale(LivingEntity mob) {
        return Math.clamp(mob.getBbWidth() * 0.5f + mob.getBbHeight() * 0.2f, 0.6f, 4.0f);
    }

    /** This Hollow's Cero size (section 2): fixed for the Adjuchas and Vasto Lordes, by body for the Gillians. */
    static float ceroSize(HollowEntity mob) {
        float s = mob.kind().ceroSize();
        return s > 0 ? s : ceroScale(mob);
    }

    /** Where this Hollow's Cero gathers: the mouth, between the antlers, the fingertip or between the horns. */
    static Vec3 ceroMuzzle(HollowEntity mob, Vec3 dir) {
        Vec3 eye = mob.getEyePosition();
        Vec3 flat = flat(dir);
        return switch (mob.kind().ceroMuzzle()) {
            case ANTLERS -> eye.add(0, 0.45, 0).add(flat.scale(0.25));
            case HORNS -> eye.add(0, 0.3, 0).add(flat.scale(0.35));
            case FINGERTIP -> mob.position().add(0, mob.getBbHeight() * 0.72, 0).add(dir.normalize().scale(mob.getBbWidth() * 0.5 + 0.7));
            case MOUTH -> eye.add(dir.normalize().scale(mob.getBbWidth() * 0.5 + 0.3));
        };
    }

    // ------------------------------------------------------------------ choosing and starting

    /** True if this move can start now against this target (range, sight, footing, Sekkiseki). Cooldowns are the caller's. */
    static boolean usable(HollowEntity mob, Move move, LivingEntity target, boolean sees) {
        double gap = gap(mob, target);
        double dy = target.getY() - mob.getY();
        switch (move) {
            case CERO:
                double d = mob.distanceTo(target);
                if (!sees || d < move.minRange || d > move.maxRange) return false;
                return !sealed(mob);
            case QUAKE_STOMP, KILL_SWEEP:
                return gap <= move.maxRange && Math.abs(dy) <= 3;
            case SENESCENCIA:
                return mob.distanceTo(target) <= move.maxRange;
            case BLADE_CUT, AXE_SWING:
                return sees && mob.isWithinMeleeAttackRange(target);
            default:
                break;
        }
        if (!sees || gap < move.minRange || gap > move.maxRange) return false;
        return switch (move) {
            case SKITTER_LEAP, PANTHER_POUNCE, BULL_CHARGE, BLADE_RUSH -> mob.onGround() && Math.abs(dy) <= 3;
            case SKULL_CLEAVER, REACHING_RAKE, BUCK_KICK, CONSTRICT -> Math.abs(dy) <= 2;
            case OLA_AZUL, CASCADA -> !sealed(mob);
            case SONIDO_STRIKE -> behind(mob, target) != null;
            default -> true;
        };
    }

    /** Sekkiseki near the Hollow seals its spirit techniques (Cero, Harribel's water). */
    private static boolean sealed(HollowEntity mob) {
        return SpiritSense.sealed(mob);
    }

    /** Starts a move: stores the aim, plays the animation and the wind-up (tell, charge, sound). */
    static void start(HollowEntity mob, Move move, LivingEntity target, ServerLevel level) {
        HollowKind k = mob.kind();
        Vec3 aimPos = target.position();
        Vec3 aimDir = horizontal(mob.position(), aimPos);
        if (aimDir.lengthSqr() < 1.0e-6) aimDir = flat(mob.getLookAngle());
        int hit = move == Move.CERO ? Math.max(1, k.chargeTicks) : move.timing.hit;
        int end = switch (move) {
            case CERO -> hit + 8;
            case CONSTRICT -> hit + HollowKind.CONSTRICT_HOLD_TICKS;
            case OLA_AZUL -> hit + (int) Math.ceil(move.maxRange / HollowKind.OLA_SPEED);
            case THROWN_BLADE -> hit + 2 * HollowKind.BLADE_OUT_TICKS + 1;
            case SKITTER_LEAP -> HollowKind.LEAP_COIL_TICKS + HollowKind.LEAP_MAX_TICKS;
            case PANTHER_POUNCE -> HollowKind.POUNCE_CROUCH_TICKS + HollowKind.POUNCE_MAX_TICKS
                    + HollowKind.POUNCE_BITES * HollowKind.POUNCE_BITE_INTERVAL + 2;
            case BULL_CHARGE -> HollowKind.CHARGE_PAW_TICKS + HollowKind.CHARGE_RUN_TICKS;
            case BLADE_RUSH -> HollowKind.RUSH_CROUCH_TICKS + HollowKind.RUSH_TICKS + 2;
            case WING_DIVE -> HollowKind.DIVE_RISE_TICKS + HollowKind.DIVE_MAX_TICKS + 2;
            default -> move.timing.anim;
        };
        Pending p = new Pending(move, target, aimPos, aimDir, hit, end);
        mob.move = p;
        mob.getNavigation().stop();
        byte anim = move == Move.CERO ? HollowEntity.ANIM_CAST
                : move == k.signature2() ? Anim.A_SPECIAL2
                : move == k.regular() ? HollowEntity.ANIM_STRIKE
                : HollowEntity.ANIM_SPECIAL;
        int animTicks = Math.max(move.timing.anim, end);
        if (move == Move.CONSTRICT) animTicks = end + HollowKind.CONSTRICT_RELEASE_TICKS; // the clip holds the coil all through
        mob.playAnim(anim, animTicks);
        if (move == k.regular()) mob.swingForAttack(net.minecraft.world.InteractionHand.MAIN_HAND);

        int color = k.color();
        switch (move) {
            case CERO -> {
                Vec3 dir = target.getBoundingBox().getCenter().subtract(mob.getEyePosition());
                HollowProjectiles.ceroCharge(mob, ceroMuzzle(mob, dir), dir, hit);
            }
            case DETONATING_SCREECH -> {
                // The leeches go out now, slow and high, and are still in the air when the screech sets them off.
                Vec3 side = new Vec3(-aimDir.z, 0, aimDir.x);
                float dmg = damage(mob, move.damage);
                for (int i = 0; i < HollowKind.SCREECH_LEECHES; i++) {
                    double off = (i - (HollowKind.SCREECH_LEECHES - 1) / 2.0) * HollowKind.SCREECH_SPREAD;
                    HollowProjectiles.lob(mob, ProjectileKind.LEECH_BOMB, dmg, muzzle(mob), aimPos.add(side.scale(off)),
                            HollowKind.SCREECH_FLIGHT_TICKS);
                }
                CreatureSounds.playVoiced(mob, CreatureSounds.Cue.LEECH_BOMB);
            }
            case SAND_GRAB -> CreatureSounds.playVoiced(mob, CreatureSounds.Cue.SAND_GRAB); // the rumble is the tell
            case BULL_CHARGE -> CreatureSounds.playVoiced(mob, CreatureSounds.Cue.CHARGE);
            case CONSTRICT -> CreatureSounds.playVoiced(mob, CreatureSounds.Cue.CONSTRICT);
            case CASCADA -> {
                // One call: the warning ring on the ground now, the torrent at the Channel hit tick.
                Vfx.play(level, aimPos.add(0, 0.05, 0), VfxKind.BOSS_CASCADA, Vec3.ZERO,
                        (float) (HollowKind.CASCADA_RADIUS / 3), color, seen(mob));
                CreatureSounds.play(mob, mob.getX(), mob.getY(), mob.getZ(), CreatureSounds.Cue.WATER_SLASH, 1f, 0.6f);
            }
            case RESPIRA -> CreatureSounds.playVoiced(mob, CreatureSounds.Cue.RESPIRA);
            case SENESCENCIA -> CreatureSounds.play(mob, mob.getX(), mob.getY(), mob.getZ(), CreatureSounds.Cue.ESPADA_NOTICE, 1f, 0.6f);
            case SONIDO_STRIKE -> {
                Vec3 from = mob.position();
                Vec3 dest = behind(mob, target);
                if (dest != null) {
                    Vfx.play(level, from.add(0, 1, 0), VfxKind.SHUNPO, dest.subtract(from), 1f, color, seen(mob));
                    mob.teleportTo(dest.x, dest.y, dest.z);
                    mob.getNavigation().stop();
                    Vfx.play(level, dest.add(0, 1, 0), VfxKind.SHUNPO, Vec3.ZERO, 1f, color, seen(mob));
                    p.aimDir = horizontal(dest, target.position());
                    face(mob, p.aimDir);
                }
                CreatureSounds.play(mob, CreatureSounds.Cue.SONIDO);
            }
            default -> {
            }
        }
    }

    /** Stops the move in progress without its hit (death, lost target, showcase, a roar). */
    static void cancel(HollowEntity mob) {
        if (mob.move == null) return;
        mob.move = null;
        mob.playAnim(HollowEntity.ANIM_NONE, 0);
    }

    private static void finish(HollowEntity mob) {
        Pending p = mob.move;
        mob.move = null;
        if (p != null && p.move.timing == HollowKind.Timing.MOTION) {
            mob.setDeltaMovement(mob.getDeltaMovement().multiply(0.2, 1, 0.2));
            mob.playAnim(HollowEntity.ANIM_NONE, 0);
        }
    }

    // ------------------------------------------------------------------ the move in progress

    /** One tick of the move in progress. Called by HollowCombatGoal while {@code mob.move} is set. */
    static void tickMove(HollowEntity mob, ServerLevel level) {
        Pending p = mob.move;
        LivingEntity target = p.target;
        if (!target.isAlive() || mob.getTarget() != target || mob.isShowcase() || !mob.isAlive()) {
            cancel(mob);
            return;
        }
        p.age++;
        if (p.move.timing != HollowKind.Timing.MOTION) {
            mob.getNavigation().stop();
            if (!mob.kind().flies()) mob.setDeltaMovement(mob.getDeltaMovement().multiply(0, 1, 0));
        }
        switch (p.move) {
            case CERO -> tickCero(mob, p, level);
            case SKULL_CLEAVER -> {
                if (p.age == p.hit) skullCleaver(mob, p, level);
            }
            case SKITTER_LEAP -> tickLeap(mob, p, level);
            case ACID_SPRAY -> {
                if (p.age == p.hit) acidSpray(mob, p, level);
            }
            case DETONATING_SCREECH -> {
                if (p.age == p.hit) screech(mob, level);
            }
            case HAIR_LASH -> {
                if (p.age == p.hit) hairLash(mob, p, level);
            }
            case QUAKE_STOMP -> {
                if (p.age == p.hit) quakeStomp(mob, level);
            }
            case TONGUE_SPEAR -> {
                if (p.age == p.hit) tongueSpear(mob, p, level);
            }
            case ABYSSAL_BREATH -> {
                if (p.age == p.hit) abyssalBreath(mob, p, level);
            }
            case SAND_GRAB -> {
                if (p.age == p.hit) sandGrab(mob, p, level);
            }
            case PANTHER_POUNCE -> tickPounce(mob, p, level);
            case REACHING_RAKE -> {
                if (p.age == p.hit) reachingRake(mob, p, level);
            }
            case BULL_CHARGE -> tickCharge(mob, p, level);
            case BUCK_KICK -> {
                if (p.age == p.hit) buckKick(mob, p, level);
            }
            case CONSTRICT -> tickConstrict(mob, p, level);
            case BLADE_CUT, AXE_SWING -> {
                if (p.age == p.hit) regularBlow(mob, p, level);
            }
            case OLA_AZUL -> tickOlaAzul(mob, p, level);
            case CASCADA -> {
                if (p.age == p.hit) cascada(mob, p, level);
            }
            case RESPIRA -> {
                if (p.age == p.hit) respira(mob, p, level);
            }
            case SENESCENCIA -> {
                if (p.age == p.hit) senescencia(mob, level);
            }
            case WING_DIVE -> tickWingDive(mob, p, level);
            case LUZ_DE_LA_LUNA -> {
                if (p.age == p.hit) luzDeLaLuna(mob, p, level);
            }
            case BLADE_RUSH -> tickBladeRush(mob, p, level);
            case KILL_SWEEP -> {
                if (p.age == p.hit) killSweep(mob, p, level);
            }
            case SONIDO_STRIKE -> {
                if (p.age == p.hit) sonidoCut(mob, p, level);
            }
            case THROWN_BLADE -> tickThrownBlade(mob, p, level);
        }
        if (mob.move == p && p.age >= p.end) finish(mob);
    }

    // ------------------------------------------------------------------ Cero

    private static void tickCero(HollowEntity mob, Pending p, ServerLevel level) {
        if (p.age != p.hit) return;
        HollowKind k = mob.kind();
        mob.shotCooldown = k.shotCooldown;
        if (sealed(mob)) return; // Sekkiseki came near during the charge: it fizzles
        Vec3 aim = p.target.getBoundingBox().getCenter();
        Vec3 dir = aim.subtract(mob.getEyePosition());
        Vec3 from = ceroMuzzle(mob, dir);
        HollowProjectiles.cero(mob, from, aim.subtract(from), shotDamage(mob));
    }

    // ------------------------------------------------------------------ regular Hollows

    /** Fishbone D: a shock runs straight ahead from the slam and throws up whoever stands on it. */
    private static void skullCleaver(HollowEntity mob, Pending p, ServerLevel level) {
        Vec3 dir = p.aimDir;
        Vec3 from = mob.position().add(dir.scale(mob.getBbWidth() * 0.5));
        double len = p.move.maxRange;
        float dmg = damage(mob, p.move.damage);
        for (LivingEntity e : victims(mob, new AABB(from, from.add(dir.scale(len))).inflate(HollowKind.CLEAVER_HALF_WIDTH + 0.5, 2, HollowKind.CLEAVER_HALF_WIDTH + 0.5))) {
            if (!inLane(from, dir, len, HollowKind.CLEAVER_HALF_WIDTH, e) || Math.abs(e.getY() - mob.getY()) > 2) continue;
            if (hurt(mob, e, dmg, level)) fling(e, dir.scale(HollowKind.CLEAVER_PUSH).add(0, HollowKind.CLEAVER_LIFT, 0));
        }
        Vfx.play(level, from.add(0, 0.1, 0), VfxKind.MOB_CLEAVER_SHOCK, dir.scale(len), bodyScale(mob), mob.kind().color(), seen(mob));
        TerrainMarks.skullCleaver(level, mob, from, dir, len);
        CreatureSounds.playVoiced(mob, CreatureSounds.Cue.HEAVY_CLAW);
    }

    /** Hexapodus: legs coil, a high arc at where the target stood, six legs stab around the landing. */
    private static void tickLeap(HollowEntity mob, Pending p, ServerLevel level) {
        mob.getNavigation().stop();
        if (p.step == 0) {
            mob.setDeltaMovement(mob.getDeltaMovement().multiply(0, 1, 0));
            if (p.age >= HollowKind.LEAP_COIL_TICKS) {
                double d = horizontalDist(mob.position(), p.aimPos);
                double speed = Math.clamp(d / HollowKind.LEAP_BLOCKS_PER_SPEED, HollowKind.LEAP_MIN_SPEED, HollowKind.LEAP_SPEED);
                mob.setDeltaMovement(p.aimDir.scale(speed).add(0, HollowKind.LEAP_LIFT, 0));
                mob.syncVelocity = true;
                p.step = 1;
                CreatureSounds.playVoiced(mob, CreatureSounds.Cue.LEAP);
            }
            return;
        }
        face(mob, p.aimDir);
        if (p.age > HollowKind.LEAP_COIL_TICKS + 2 && mob.onGround()) {
            double r = HollowKind.LEAP_STAB_RADIUS + mob.getBbWidth() * 0.5;
            float dmg = damage(mob, p.move.damage);
            for (LivingEntity e : victims(mob, mob.getBoundingBox().inflate(r, 1.5, r))) {
                if (horizontalDist(mob.position(), e.position()) <= r + e.getBbWidth() * 0.5) hurt(mob, e, dmg, level);
            }
            Vfx.play(level, mob.position().add(0, 0.1, 0), VfxKind.MOB_LEG_STAB_RING, Vec3.ZERO, (float) (r / 2.0),
                    mob.kind().color(), seen(mob));
            CreatureSounds.playVoiced(mob, CreatureSounds.Cue.BITE);
            finish(mob);
        }
    }

    /** Acidwire: an arcing glob at where the target stood; where it lands a bubbling pool poisons for 4 s. */
    private static void acidSpray(HollowEntity mob, Pending p, ServerLevel level) {
        Vec3 from = muzzle(mob);
        int flight = (int) Math.clamp(Math.ceil(from.distanceTo(p.aimPos) / HollowKind.ACID_SPEED), 6, 30);
        HollowProjectiles.lob(mob, ProjectileKind.ACID_SPIT, damage(mob, p.move.damage), from, p.aimPos, flight);
        mob.lingers.add(new Linger(Linger.Type.ACID_POOL, p.aimPos, null, flight, HollowKind.ACID_POOL_TICKS, 0f));
        CreatureSounds.playVoiced(mob, CreatureSounds.Cue.ACID_SPIT);
    }

    /** Shrieker: the screech sets off every leech of its own still out there. */
    private static void screech(HollowEntity mob, ServerLevel level) {
        double r = HollowKind.SCREECH_REACH;
        for (BleachProjectile leech : level.getEntitiesOfClass(BleachProjectile.class, mob.getBoundingBox().inflate(r),
                b -> b.getOwner() == mob && b.kind() == ProjectileKind.LEECH_BOMB)) {
            leech.setLifetime(0); // bursts on its next tick, with its own blast
        }
        Vfx.play(level, muzzle(mob), VfxKind.MOB_SCREECH_RING, Vec3.ZERO, bodyScale(mob),
                mob.kind().color(), seen(mob));
        CreatureSounds.play(mob, mob.getX(), mob.getY(), mob.getZ(), CreatureSounds.Cue.LEECH_BOMB, 1.5f, 1.4f);
    }

    /** Grand Fisher: the hair shoots out along the aim, wraps the first thing it meets and drags it in. A wall stops it. */
    private static void hairLash(HollowEntity mob, Pending p, ServerLevel level) {
        Vec3 from = mob.getEyePosition();
        Vec3 aim = p.aimPos.add(0, p.target.getBbHeight() * 0.5, 0);
        Vec3 dir = aim.subtract(from).normalize();
        double len = clipLength(mob, level, from, dir, p.move.maxRange + mob.getBbWidth() * 0.5);
        LivingEntity caught = firstOnLine(mob, from, dir, len, HollowKind.HAIR_HALF_WIDTH);
        Vec3 to = from.add(dir.scale(len));
        if (caught != null) {
            to = caught.getBoundingBox().getCenter();
            if (hurt(mob, caught, damage(mob, p.move.damage), level)) {
                fling(caught, horizontal(caught.position(), mob.position()).scale(HollowKind.HAIR_PULL).add(0, HollowKind.HAIR_LIFT, 0));
            }
        }
        Vfx.play(level, from, VfxKind.MOB_HAIR_TENDRIL, to.subtract(from), 1f, mob.kind().color(), seen(mob));
        CreatureSounds.playVoiced(mob, CreatureSounds.Cue.PULL);
    }

    /** Menos Forest Gillian: one foot driven down, a ring of cracks 6 blocks out from the body, knock-up. */
    private static void quakeStomp(HollowEntity mob, ServerLevel level) {
        double radius = HollowKind.Move.QUAKE_STOMP.maxRange + mob.getBbWidth() * 0.5;
        float dmg = damage(mob, HollowKind.Move.QUAKE_STOMP.damage);
        for (LivingEntity e : victims(mob, mob.getBoundingBox().inflate(radius, 3, radius))) {
            if (horizontalDist(mob.position(), e.position()) > radius + e.getBbWidth() * 0.5) continue;
            if (hurt(mob, e, dmg, level)) {
                fling(e, horizontal(mob.position(), e.position()).scale(HollowKind.STOMP_PUSH).add(0, HollowKind.STOMP_LIFT, 0));
            }
        }
        Vfx.play(level, mob.position().add(0, 0.1, 0), VfxKind.MOB_STOMP_QUAKE, Vec3.ZERO,
                (float) (radius / HollowKind.Move.QUAKE_STOMP.maxRange), mob.kind().color(), seen(mob));
        TerrainMarks.quakeStomp(level, mob, radius);
        CreatureSounds.playVoiced(mob, CreatureSounds.Cue.STOMP);
    }

    /** Evolving Gillian: the mask splits and the tongue stabs along the aim; it heals on what it pierces. */
    private static void tongueSpear(HollowEntity mob, Pending p, ServerLevel level) {
        Vec3 from = muzzle(mob);
        Vec3 dir = p.aimPos.add(0, p.target.getBbHeight() * 0.5, 0).subtract(from).normalize();
        // "up to 10 blocks" out from the body: from a mouth this high that is the reach plus the drop to the ground
        double len = clipLength(mob, level, from, dir, p.move.maxRange + mob.getBbHeight() * 0.6);
        LivingEntity caught = firstOnLine(mob, from, dir, len, HollowKind.TONGUE_HALF_WIDTH);
        if (caught != null) {
            float dmg = damage(mob, p.move.damage);
            float before = caught.getHealth();
            if (hurt(mob, caught, dmg, level)) mob.heal(Math.max(0f, before - caught.getHealth()) * HollowKind.TONGUE_HEAL);
            len = Math.min(len, from.distanceTo(caught.getBoundingBox().getCenter()));
        }
        Vfx.play(level, from, VfxKind.MOB_TONGUE_SPEAR, dir.scale(len), bodyScale(mob) * 0.4f, mob.kind().color(), seen(mob));
        CreatureSounds.playVoiced(mob, CreatureSounds.Cue.FEED);
    }

    /** Hooleer: a cone of black fog from the great eye, along the aim, that withers. */
    private static void abyssalBreath(HollowEntity mob, Pending p, ServerLevel level) {
        Vec3 from = muzzle(mob);
        Vec3 dir = p.aimPos.add(0, p.target.getBbHeight() * 0.5, 0).subtract(from).normalize();
        double range = p.move.maxRange + mob.getBbWidth() * 0.5;
        float dmg = damage(mob, p.move.damage);
        for (LivingEntity e : inCone(mob, from, dir, range, HollowKind.BREATH_HALF_ANGLE)) {
            if (hurt(mob, e, dmg, level)) e.addEffect(new MobEffectInstance(MobEffects.WITHER, HollowKind.BREATH_WITHER_TICKS, 0), mob);
        }
        Vfx.play(level, from, VfxKind.MOB_ABYSS_BREATH, dir.scale(range), bodyScale(mob) * 0.5f, mob.kind().color(), seen(mob));
        CreatureSounds.playVoiced(mob, CreatureSounds.Cue.BREATH);
    }

    /** Runuganga: a hand of sand rises where the target stood, holds and drags toward the body. */
    private static void sandGrab(HollowEntity mob, Pending p, ServerLevel level) {
        Vec3 at = p.aimPos;
        double r = HollowKind.SAND_RADIUS;
        float dmg = damage(mob, p.move.damage);
        for (LivingEntity e : victims(mob, new AABB(at, at).inflate(r + 0.5, 2.5, r + 0.5))) {
            if (horizontalDist(at, e.position()) > r + e.getBbWidth() * 0.5 || Math.abs(e.getY() - at.y) > 2) continue;
            if (hurt(mob, e, dmg, level)) {
                e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, HollowKind.SAND_HOLD_TICKS, 3), mob);
                fling(e, horizontal(e.position(), mob.position()).scale(HollowKind.SAND_PULL).add(0, HollowKind.SAND_LIFT, 0));
            }
        }
        Vfx.play(level, at, VfxKind.MOB_SAND_HAND, horizontal(at, mob.position()), 1f, mob.kind().color(), seen(mob));
        CreatureSounds.play(mob, at.x, at.y, at.z, CreatureSounds.Cue.SAND_GRAB);
    }

    /** Grimmjow (Adjuchas): a flat fast spring that knocks the target down, then three rapid bites. */
    private static void tickPounce(HollowEntity mob, Pending p, ServerLevel level) {
        mob.getNavigation().stop();
        LivingEntity t = p.target;
        switch (p.step) {
            case 0 -> { // crouch
                mob.setDeltaMovement(mob.getDeltaMovement().multiply(0, 1, 0));
                if (p.age >= HollowKind.POUNCE_CROUCH_TICKS) {
                    mob.setDeltaMovement(p.aimDir.scale(HollowKind.POUNCE_SPEED).add(0, HollowKind.POUNCE_LIFT, 0));
                    mob.syncVelocity = true;
                    p.step = 1;
                    p.mark = p.age;
                    Vec3 spring = p.aimPos.subtract(mob.position());
                    Vfx.play(level, mob.position().add(0, mob.getBbHeight() * 0.5, 0), VfxKind.MOB_PANTHER_STREAK,
                            new Vec3(spring.x, 0, spring.z), 1f, mob.kind().color(), seen(mob));
                    CreatureSounds.playVoiced(mob, CreatureSounds.Cue.POUNCE);
                }
            }
            case 1 -> { // in the air: the spring lands on whatever it meets
                face(mob, p.aimDir);
                if (touching(mob, t, 0.6)) {
                    if (hurt(mob, t, damage(mob, p.move.damage), level)) {
                        t.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, HollowKind.POUNCE_KNOCKDOWN_TICKS, 3), mob);
                        fling(t, p.aimDir.scale(HollowKind.POUNCE_SHOVE).add(0, HollowKind.POUNCE_SHOVE_LIFT, 0));
                    }
                    mob.setDeltaMovement(mob.getDeltaMovement().multiply(0.1, 1, 0.1));
                    p.step = 2;
                    p.mark = p.age;
                } else if (p.age - p.mark > HollowKind.POUNCE_MAX_TICKS || (p.age - p.mark > 3 && mob.onGround())) {
                    finish(mob); // missed
                }
            }
            default -> { // the bites
                mob.getLookControl().setLookAt(t);
                int since = p.age - p.mark;
                if (since > 0 && since % HollowKind.POUNCE_BITE_INTERVAL == 0) {
                    if (touching(mob, t, 1.0)) {
                        t.setInvulnerableTime(0); // each bite lands, not just the first in the hurt cooldown
                        hurt(mob, t, damage(mob, HollowKind.POUNCE_BITE_SHARE), level);
                        slash(mob, level, t, horizontal(mob.position(), t.position()), 0.6f);
                        CreatureSounds.playVoiced(mob, CreatureSounds.Cue.BITE);
                    }
                    if (++p.count >= HollowKind.POUNCE_BITES) finish(mob);
                }
            }
        }
    }

    /** Shawlong (Adjuchas): one long claw arm swept flat through 120 degrees; cuts bleed. */
    private static void reachingRake(HollowEntity mob, Pending p, ServerLevel level) {
        double reach = p.move.maxRange + mob.getBbWidth() * 0.5;
        float dmg = damage(mob, p.move.damage);
        Vec3 chest = mob.position().add(0, mob.getBbHeight() * 0.55, 0);
        for (LivingEntity e : victims(mob, mob.getBoundingBox().inflate(reach, 1, reach))) {
            if (!inArc(mob.position(), p.aimDir, reach, HollowKind.RAKE_HALF_ANGLE, e) || Math.abs(e.getY() - mob.getY()) > 2.5) continue;
            if (hurt(mob, e, dmg, level)) {
                mob.lingers.add(new Linger(Linger.Type.BLEED, null, e, 0, HollowKind.BLEED_INTERVAL * HollowKind.BLEED_BEATS,
                        HollowKind.BLEED_DAMAGE));
            }
        }
        Vfx.play(level, chest, VfxKind.MOB_LONG_RAKE, p.aimDir.scale(reach), 1f, mob.kind().color(), seen(mob));
        CreatureSounds.playVoiced(mob, CreatureSounds.Cue.CLAW);
    }

    /** Yylfordt (Adjuchas): head down, paws the ground, then runs straight through whatever is in the way. */
    private static void tickCharge(HollowEntity mob, Pending p, ServerLevel level) {
        mob.getNavigation().stop();
        face(mob, p.aimDir);
        if (p.age < HollowKind.CHARGE_PAW_TICKS) {
            mob.setDeltaMovement(mob.getDeltaMovement().multiply(0, 1, 0));
            return;
        }
        mob.setDeltaMovement(p.aimDir.x * HollowKind.CHARGE_SPEED, mob.getDeltaMovement().y, p.aimDir.z * HollowKind.CHARGE_SPEED);
        if (p.age % 2 == 0) {
            Vfx.play(level, mob.position().add(0, 0.1, 0), VfxKind.MOB_CHARGE_DUST, p.aimDir, bodyScale(mob), mob.kind().color(), seen(mob));
        }
        float dmg = damage(mob, p.move.damage);
        for (LivingEntity e : victims(mob, mob.getBoundingBox().inflate(0.6))) {
            if (!p.struck.add(e.getId())) continue;
            if (hurt(mob, e, dmg, level)) {
                fling(e, horizontal(mob.position(), e.position()).add(p.aimDir).normalize().scale(HollowKind.CHARGE_KNOCKBACK)
                        .add(0, HollowKind.CHARGE_LIFT, 0));
                Vfx.play(level, e.getBoundingBox().getCenter(), VfxKind.MOB_HORN_IMPACT, p.aimDir, 1f, mob.kind().color(), seen(mob));
            }
        }
        if (mob.horizontalCollision && p.age > HollowKind.CHARGE_PAW_TICKS + 1) finish(mob);
    }

    /** Apacci (Adjuchas): spins and kicks with both hind legs: big knockback and a short stagger. */
    private static void buckKick(HollowEntity mob, Pending p, ServerLevel level) {
        double reach = p.move.maxRange + mob.getBbWidth() * 0.5;
        float dmg = damage(mob, p.move.damage);
        for (LivingEntity e : victims(mob, mob.getBoundingBox().inflate(reach, 1, reach))) {
            if (!inArc(mob.position(), p.aimDir, reach, HollowKind.KICK_HALF_ANGLE, e) || Math.abs(e.getY() - mob.getY()) > 2) continue;
            if (hurt(mob, e, dmg, level)) {
                fling(e, p.aimDir.scale(HollowKind.KICK_KNOCKBACK).add(0, HollowKind.KICK_LIFT, 0));
                e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, HollowKind.KICK_STAGGER_TICKS, 2), mob);
            }
        }
        Vec3 at = mob.position().add(p.aimDir.scale(mob.getBbWidth() * 0.5 + 1)).add(0, 1, 0);
        Vfx.play(level, at, VfxKind.MOB_KICK_BURST, p.aimDir, 1f, mob.kind().color(), seen(mob));
        CreatureSounds.play(mob, CreatureSounds.Cue.KICK);
    }

    /**
     * Sung-Sun (Adjuchas): the coil closes at the hit tick on a target still where it was aimed; it is held in place,
     * crushed every half second and poisoned. Killing her, or hitting her hard ({@link HollowKind#CONSTRICT_BREAK_SHARE}
     * of her health while she holds), lets go.
     */
    private static void tickConstrict(HollowEntity mob, Pending p, ServerLevel level) {
        LivingEntity t = p.target;
        if (p.age < p.hit) return;
        if (p.age == p.hit) {
            boolean there = horizontalDist(t.position(), p.aimPos) <= HollowKind.AIM_TOLERANCE + 0.8
                    && gap(mob, t) <= p.move.maxRange && victims(mob, t.getBoundingBox()).contains(t);
            if (!there) {
                finish(mob);
                mob.animTicks = Math.min(mob.animTicks, p.move.timing.anim - p.hit); // the clip's own release, not the hold
                return;
            }
            p.step = 1;
            p.point = t.position();
            p.taken = 0;
            t.addEffect(new MobEffectInstance(MobEffects.POISON, HollowKind.CONSTRICT_POISON_TICKS, 0), mob);
            Vfx.play(level, t.position().add(0, t.getBbHeight() * 0.5, 0), VfxKind.MOB_COIL_BIND, Vec3.ZERO, Math.max(1f, t.getBbHeight() / 1.8f), mob.kind().color(), seen(mob));
            CreatureSounds.playVoiced(mob, CreatureSounds.Cue.CONSTRICT);
        }
        if (p.taken >= mob.getMaxHealth() * HollowKind.CONSTRICT_BREAK_SHARE || t.position().distanceTo(p.point) > HollowKind.CONSTRICT_TEAR_DISTANCE) {
            finish(mob); // struck hard enough to let go, or the target was torn away
            mob.animTicks = Math.min(mob.animTicks, HollowKind.CONSTRICT_RELEASE_TICKS);
            return;
        }
        // Held: no walking, no jumping out.
        if (t.position().distanceTo(p.point) > HollowKind.CONSTRICT_PIN_SLACK) t.teleportTo(p.point.x, p.point.y, p.point.z);
        t.setDeltaMovement(0, Math.min(0, t.getDeltaMovement().y), 0);
        t.syncVelocity = true;
        if ((p.age - p.hit) % HollowKind.CONSTRICT_PIN_REFRESH == 0) {
            t.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, HollowKind.CONSTRICT_PIN_SLOW_TICKS,
                    HollowKind.CONSTRICT_PIN_SLOW_AMPLIFIER, false, false), mob);
        }
        int interval = Math.max(1, HollowKind.CONSTRICT_HOLD_TICKS / HollowKind.CONSTRICT_CRUSHES);
        if ((p.age - p.hit) % interval == interval - 1) {
            t.setInvulnerableTime(0);
            hurt(mob, t, damage(mob, p.move.damage), level);
            CreatureSounds.play(mob, t.getX(), t.getY(), t.getZ(), CreatureSounds.Cue.CONSTRICT);
        }
    }

    // ------------------------------------------------------------------ Vasto Lordes: the regular attack

    /** Blade-arm cut, hand thrust, sword cut (Quick) or Baraggan's axe (Heavy): hits if the target is still in reach in front. */
    private static void regularBlow(HollowEntity mob, Pending p, ServerLevel level) {
        LivingEntity t = p.target;
        boolean axe = p.move == Move.AXE_SWING;
        Vec3 dir = horizontal(mob.position(), t.position());
        if (mob.isWithinMeleeAttackRange(t) && angleTo(p.aimDir, dir) <= HollowKind.CUT_HALF_ANGLE && victims(mob, t.getBoundingBox()).contains(t)) {
            if (hurt(mob, t, damage(mob, p.move.damage), level)) {
                fling(t, dir.scale(axe ? HollowKind.AXE_KNOCKBACK : HollowKind.CUT_KNOCKBACK).add(0, HollowKind.CUT_LIFT, 0));
                mob.setLastHurtMob(t);
            }
        }
        slash(mob, level, t, p.aimDir, axe ? 1.4f : 1f);
        CreatureSounds.playVoiced(mob, axe ? CreatureSounds.Cue.HEAVY_BLADE : CreatureSounds.Cue.BLADE);
    }

    // ------------------------------------------------------------------ Harribel

    /** Ola Azul: a crescent of water flies along the ground from her, along the aim, and cuts everything it passes. */
    private static void tickOlaAzul(HollowEntity mob, Pending p, ServerLevel level) {
        if (p.age < p.hit) return;
        if (p.age == p.hit) {
            p.point = mob.position().add(p.aimDir.scale(mob.getBbWidth() * 0.5 + 0.5)).add(0, 0.2, 0);
            p.step = 1;
            Vfx.play(level, p.point, VfxKind.BOSS_OLA_AZUL, p.aimDir.scale(p.move.maxRange), 1f, mob.kind().color(), seen(mob));
            CreatureSounds.playVoiced(mob, CreatureSounds.Cue.WATER_SLASH);
        } else if (p.step == 1) {
            Vec3 next = p.point.add(p.aimDir.scale(HollowKind.OLA_SPEED));
            if (solid(level, next) && solid(level, next.add(0, 1, 0))) {
                p.step = 2; // broke on a wall
                return;
            }
            TerrainMarks.olaAzul(level, mob, p.point, next);
            p.point = next;
            p.travelled += HollowKind.OLA_SPEED;
            if (p.travelled >= p.move.maxRange) p.step = 2;
        }
        if (p.step != 1 && p.age != p.hit) return;
        float dmg = damage(mob, p.move.damage);
        double w = HollowKind.OLA_HALF_WIDTH;
        for (LivingEntity e : victims(mob, new AABB(p.point, p.point).inflate(w + 0.5, HollowKind.OLA_HEIGHT, w + 0.5))) {
            if (horizontalDist(p.point, e.position()) > w + e.getBbWidth() * 0.5 || e.getY() < p.point.y - 1.5
                    || e.getY() > p.point.y + HollowKind.OLA_HEIGHT) continue;
            if (p.struck.add(e.getId())) hurt(mob, e, dmg, level);
        }
    }

    /** Cascada: the torrent drops where the target stood (the ring was drawn at the start): heavy hit, pushed out. */
    private static void cascada(HollowEntity mob, Pending p, ServerLevel level) {
        Vec3 at = p.aimPos;
        double r = HollowKind.CASCADA_RADIUS;
        float dmg = damage(mob, p.move.damage);
        for (LivingEntity e : victims(mob, new AABB(at, at).inflate(r + 0.5, 4, r + 0.5))) {
            if (horizontalDist(at, e.position()) > r + e.getBbWidth() * 0.5 || e.getY() < at.y - 1.5 || e.getY() > at.y + 4) continue;
            if (hurt(mob, e, dmg, level)) {
                Vec3 out = horizontal(at, e.position());
                if (out.lengthSqr() < 1.0e-6) out = p.aimDir;
                fling(e, out.scale(HollowKind.CASCADA_PUSH).add(0, HollowKind.CASCADA_LIFT, 0));
            }
        }
        CreatureSounds.play(mob, at.x, at.y, at.z, CreatureSounds.Cue.WATER_SLASH);
        TerrainMarks.cascada(level, mob, at);
    }

    // ------------------------------------------------------------------ Baraggan

    /** Respira: creeping miasma in a cone along the aim: Wither II, damage, and worn armour wears. */
    private static void respira(HollowEntity mob, Pending p, ServerLevel level) {
        Vec3 from = mob.getEyePosition();
        Vec3 dir = p.aimPos.add(0, p.target.getBbHeight() * 0.5, 0).subtract(from).normalize();
        double range = p.move.maxRange + mob.getBbWidth() * 0.5;
        float dmg = damage(mob, p.move.damage);
        for (LivingEntity e : inCone(mob, from, dir, range, HollowKind.RESPIRA_HALF_ANGLE)) {
            hurt(mob, e, dmg, level);
            e.addEffect(new MobEffectInstance(MobEffects.WITHER, HollowKind.RESPIRA_WITHER_TICKS, 1), mob);
            for (EquipmentSlot slot : EquipmentSlot.VALUES) {
                if (slot.getType() != EquipmentSlot.Type.HUMANOID_ARMOR) continue;
                ItemStack worn = e.getItemBySlot(slot);
                if (!worn.isEmpty() && worn.isDamageableItem()) worn.hurtAndBreak(HollowKind.RESPIRA_ARMOR_WEAR, e, slot);
            }
        }
        Vfx.play(level, from, VfxKind.BOSS_RESPIRA, dir.scale(range), 1f, mob.kind().color(), seen(mob));
    }

    /** Senescencia: time slows around him: heavy Slowness and Mining Fatigue for 5 s on everyone within 8 blocks. */
    private static void senescencia(HollowEntity mob, ServerLevel level) {
        double r = HollowKind.Move.SENESCENCIA.maxRange;
        for (LivingEntity e : victims(mob, mob.getBoundingBox().inflate(r))) {
            if (e.distanceTo(mob) > r) continue;
            e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, HollowKind.SENESCENCIA_TICKS, HollowKind.SENESCENCIA_SLOW_AMPLIFIER), mob);
            e.addEffect(new MobEffectInstance(MobEffects.MINING_FATIGUE, HollowKind.SENESCENCIA_TICKS,
                    HollowKind.SENESCENCIA_FATIGUE_AMPLIFIER), mob);
        }
        Vfx.play(level, mob.position().add(0, 0.1, 0), VfxKind.BOSS_SENESCENCIA, Vec3.ZERO, (float) (r / 8.0), mob.kind().color(), seen(mob));
        CreatureSounds.playVoiced(mob, CreatureSounds.Cue.RESPIRA);
    }

    // ------------------------------------------------------------------ Ulquiorra

    /** Black Wing Dive: rises, folds the wings, dives through where the target is when the dive starts. */
    private static void tickWingDive(HollowEntity mob, Pending p, ServerLevel level) {
        mob.getNavigation().stop();
        if (p.step == 0) {
            mob.setDeltaMovement(0, HollowKind.DIVE_RISE_SPEED, 0);
            mob.syncVelocity = true;
            if (p.age >= HollowKind.DIVE_RISE_TICKS) {
                Vec3 to = p.target.getBoundingBox().getCenter(); // tracks loosely: aimed when the dive begins
                Vec3 d = to.subtract(mob.position().add(0, mob.getBbHeight() * 0.5, 0));
                p.dir = d.lengthSqr() < 1.0e-6 ? new Vec3(0, -1, 0) : d.normalize();
                p.step = 1;
                p.mark = p.age;
                Vfx.play(level, mob.position().add(0, mob.getBbHeight() * 0.5, 0), VfxKind.BOSS_WING_DIVE,
                        p.dir.scale(d.length() + 3), 1f, mob.kind().color(), seen(mob));
                CreatureSounds.play(mob, CreatureSounds.Cue.DASH);
            }
            return;
        }
        mob.setDeltaMovement(p.dir.scale(HollowKind.DIVE_SPEED));
        mob.syncVelocity = true;
        face(mob, p.dir);
        float dmg = damage(mob, p.move.damage);
        for (LivingEntity e : victims(mob, mob.getBoundingBox().inflate(HollowKind.DIVE_HIT_RADIUS))) {
            if (!p.struck.add(e.getId())) continue;
            if (hurt(mob, e, dmg, level)) fling(e, flat(p.dir).scale(HollowKind.DIVE_PUSH).add(0, HollowKind.DIVE_LIFT, 0));
        }
        int flying = p.age - p.mark;
        if (flying >= HollowKind.DIVE_MAX_TICKS || (flying > 2 && (mob.onGround() || mob.horizontalCollision || mob.verticalCollision))) {
            if (flying > 2 && mob.onGround()) TerrainMarks.wingDive(level, mob, mob.position());
            mob.setDeltaMovement(Vec3.ZERO);
            finish(mob);
        }
    }

    /** Luz de la Luna: a green javelin formed in the hand and thrown at the target. */
    private static void luzDeLaLuna(HollowEntity mob, Pending p, ServerLevel level) {
        Vec3 hand = mob.position().add(0, mob.getBbHeight() * 0.75, 0).add(p.aimDir.scale(mob.getBbWidth() * 0.5 + 0.5));
        Vec3 to = p.target.getBoundingBox().getCenter(); // a thrown shot: aimed when it leaves the hand
        HollowProjectiles.javelin(mob, hand, to.subtract(hand), damage(mob, p.move.damage));
    }

    // ------------------------------------------------------------------ White

    /** Blade Rush: a short crouch, then 12 blocks blade first along the aim, through everything. */
    private static void tickBladeRush(HollowEntity mob, Pending p, ServerLevel level) {
        mob.getNavigation().stop();
        face(mob, p.aimDir);
        if (p.age < HollowKind.RUSH_CROUCH_TICKS) {
            mob.setDeltaMovement(mob.getDeltaMovement().multiply(0, 1, 0));
            return;
        }
        if (p.age == HollowKind.RUSH_CROUCH_TICKS) {
            Vfx.play(level, mob.position().add(0, mob.getBbHeight() * 0.55, 0), VfxKind.BOSS_BLADE_RUSH,
                    p.aimDir.scale(HollowKind.RUSH_SPEED * HollowKind.RUSH_TICKS), 1f, mob.kind().color(), seen(mob));
            CreatureSounds.playVoiced(mob, CreatureSounds.Cue.BLADE_RUSH);
        }
        mob.setDeltaMovement(p.aimDir.x * HollowKind.RUSH_SPEED, mob.getDeltaMovement().y, p.aimDir.z * HollowKind.RUSH_SPEED);
        float dmg = damage(mob, p.move.damage);
        for (LivingEntity e : victims(mob, mob.getBoundingBox().inflate(0.7))) {
            if (!p.struck.add(e.getId())) continue;
            if (hurt(mob, e, dmg, level)) fling(e, horizontal(mob.position(), e.position()).scale(HollowKind.RUSH_KNOCKBACK).add(0, HollowKind.RUSH_LIFT, 0));
        }
        if (p.age >= HollowKind.RUSH_CROUCH_TICKS + HollowKind.RUSH_TICKS || (mob.horizontalCollision && p.age > HollowKind.RUSH_CROUCH_TICKS + 1)) {
            finish(mob);
        }
    }

    /** Kill Sweep: a full spin with the blade arm, everything within 4 blocks of the body. */
    private static void killSweep(HollowEntity mob, Pending p, ServerLevel level) {
        double r = p.move.maxRange + mob.getBbWidth() * 0.5;
        float dmg = damage(mob, p.move.damage);
        for (LivingEntity e : victims(mob, mob.getBoundingBox().inflate(r, 1.5, r))) {
            if (horizontalDist(mob.position(), e.position()) > r + e.getBbWidth() * 0.5 || Math.abs(e.getY() - mob.getY()) > 2.5) continue;
            if (hurt(mob, e, dmg, level)) fling(e, horizontal(mob.position(), e.position()).scale(HollowKind.SWEEP_PUSH).add(0, HollowKind.SWEEP_LIFT, 0));
        }
        Vfx.play(level, mob.position().add(0, mob.getBbHeight() * 0.55, 0), VfxKind.BOSS_BLADE_SWEEP, p.aimDir, (float) (r / 4.0),
                mob.kind().color(), seen(mob));
        CreatureSounds.playVoiced(mob, CreatureSounds.Cue.HEAVY_BLADE);
    }

    // ------------------------------------------------------------------ the Horned Hollow

    /** Sonido Strike: it reappeared behind the target at the start; the cut lands if the target is still in reach. */
    private static void sonidoCut(HollowEntity mob, Pending p, ServerLevel level) {
        LivingEntity t = p.target;
        Vec3 dir = horizontal(mob.position(), t.position());
        if (mob.isWithinMeleeAttackRange(t) && angleTo(p.aimDir, dir) <= HollowKind.CUT_HALF_ANGLE && victims(mob, t.getBoundingBox()).contains(t)) {
            if (hurt(mob, t, damage(mob, p.move.damage), level)) fling(t, dir.scale(HollowKind.SONIDO_PUSH).add(0, HollowKind.SONIDO_LIFT, 0));
        }
        Vfx.play(level, t.getBoundingBox().getCenter(), VfxKind.BOSS_SONIDO_CUT, p.aimDir, 1f, mob.kind().color(), seen(mob));
        CreatureSounds.playVoiced(mob, CreatureSounds.Cue.BLADE);
    }

    /**
     * Thrown Blade: the sword flies out along the aim and is wrenched back by its chain on the same line, hitting both
     * ways. Its flight is the drawn BOSS_BLADE_THROW's: {@link Move#THROWN_BLADE} maxRange blocks out over
     * {@link HollowKind#BLADE_OUT_TICKS}, back over as many. A wall stops it short (nothing is hit past it).
     */
    private static void tickThrownBlade(HollowEntity mob, Pending p, ServerLevel level) {
        if (p.age < p.hit) return;
        int out = HollowKind.BLADE_OUT_TICKS;
        double reach = p.move.maxRange;
        if (p.age == p.hit) {
            Vec3 chest = mob.position().add(0, mob.getBbHeight() * 0.6, 0);
            p.point = chest.add(p.aimDir.scale(mob.getBbWidth() * 0.5 + 0.3));
            p.dir = p.aimPos.add(0, p.target.getBbHeight() * 0.5, 0).subtract(p.point).normalize();
            p.travelled = clipLength(mob, level, p.point, p.dir, reach); // how far it can go before a wall
            Vfx.play(level, p.point, VfxKind.BOSS_BLADE_THROW, p.dir.scale(reach), 1f, mob.kind().color(), seen(mob));
            CreatureSounds.playVoiced(mob, CreatureSounds.Cue.CHAIN_AXE);
            return;
        }
        int r = p.age - p.hit; // ticks since release
        if (r > 2 * out) {
            finish(mob);
            return;
        }
        if (r == out + 1) {
            p.struck.clear(); // the way back hits again
            CreatureSounds.play(mob, p.point.x, p.point.y, p.point.z, CreatureSounds.Cue.CHAIN_AXE);
        }
        double along = (r <= out ? r : 2 * out - r) * reach / out;
        Vec3 blade = p.point.add(p.dir.scale(Math.min(along, p.travelled)));
        float dmg = damage(mob, p.move.damage);
        double rad = HollowKind.BLADE_HIT_RADIUS;
        for (LivingEntity e : victims(mob, new AABB(blade, blade).inflate(rad + 1))) {
            if (e.getBoundingBox().inflate(rad).contains(blade) && p.struck.add(e.getId())) {
                e.setInvulnerableTime(0);
                hurt(mob, e, dmg, level);
            }
        }
    }

    // ------------------------------------------------------------------ what lingers after a hit

    /** An acid pool, or a bleeding cut. Ticked by the Hollow that made it (and gone with it). */
    static final class Linger {
        enum Type {
            ACID_POOL, BLEED
        }

        final Type type;
        final Vec3 at;
        final LivingEntity target;
        int delay;
        int ticks;
        final float amount;
        private int age;

        Linger(Type type, Vec3 at, LivingEntity target, int delay, int ticks, float amount) {
            this.type = type;
            this.at = at;
            this.target = target;
            this.delay = delay;
            this.ticks = ticks;
            this.amount = amount;
        }
    }

    static void tickLingers(HollowEntity mob, ServerLevel level) {
        for (Iterator<Linger> it = mob.lingers.iterator(); it.hasNext(); ) {
            Linger l = it.next();
            if (l.delay > 0) {
                if (--l.delay == 0 && l.type == Linger.Type.ACID_POOL) {
                    Vfx.play(level, l.at.add(0, 0.05, 0), VfxKind.MOB_ACID_SPLASH, Vec3.ZERO,
                            (float) (HollowKind.ACID_POOL_RADIUS / 1.5), mob.kind().color(), seen(mob));
                }
                continue;
            }
            l.age++;
            switch (l.type) {
                case ACID_POOL -> {
                    if (l.age % HollowKind.ACID_POOL_INTERVAL == 1) {
                        double r = HollowKind.ACID_POOL_RADIUS;
                        for (LivingEntity e : victims(mob, new AABB(l.at, l.at).inflate(r + 0.5, 1.5, r + 0.5))) {
                            if (horizontalDist(l.at, e.position()) > r + e.getBbWidth() * 0.5 || Math.abs(e.getY() - l.at.y) > 1.2) continue;
                            e.addEffect(new MobEffectInstance(MobEffects.POISON, HollowKind.ACID_POISON_TICKS, HollowKind.ACID_POISON_AMPLIFIER), mob);
                        }
                    }
                }
                case BLEED -> {
                    if (!l.target.isAlive()) {
                        it.remove();
                        continue;
                    }
                    if (l.age % HollowKind.BLEED_INTERVAL == 0 && !(l.target instanceof Player pl && !SpiritSense.senses(mob, pl))) {
                        l.target.hurtServer(level, mob.damageSources().magic(), l.amount);
                        SpiritSense.particles(mob, ParticleTypes.DAMAGE_INDICATOR, l.target.getX(), l.target.getY() + l.target.getBbHeight() * 0.6,
                                l.target.getZ(), 2, 0.2, 0.2, 0.2, 0.0);
                    }
                }
            }
            if (l.age >= l.ticks) it.remove();
        }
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

    /** Who sees this Hollow's effects: players who perceive it. */
    static java.util.function.Predicate<net.minecraft.server.level.ServerPlayer> seen(HollowEntity mob) {
        return pl -> SpiritSense.perceives(pl, mob);
    }

    /** Damage as a share of the Hollow's current attack (first-encounter scaling included). */
    static float damage(HollowEntity mob, float share) {
        return (float) (mob.getAttributeValue(Attributes.ATTACK_DAMAGE) * share);
    }

    /** The kind's Cero damage, scaled as its attack is (first encounters). */
    static float shotDamage(HollowEntity mob) {
        HollowKind k = mob.kind();
        double base = Math.max(1.0, k.attack);
        return (float) (k.shotDamage * mob.getAttributeValue(Attributes.ATTACK_DAMAGE) / base);
    }

    private static boolean hurt(HollowEntity mob, LivingEntity e, float amount, ServerLevel level) {
        return amount > 0 && e.hurtServer(level, mob.damageSources().mobAttack(mob), amount);
    }

    /** A tinted SLASH at the target: the effect of a plain blow. */
    private static void slash(HollowEntity mob, ServerLevel level, LivingEntity target, Vec3 dir, float scale) {
        Vec3 at = new Vec3(target.getX(), target.getY(0.55), target.getZ());
        Vfx.play(level, at, VfxKind.SLASH, dir.lengthSqr() < 1.0e-6 ? mob.getLookAngle() : dir, scale, mob.kind().color(), seen(mob));
    }

    /** Where shots and breath leave the body: in front of the face. */
    static Vec3 muzzle(HollowEntity mob) {
        return mob.getEyePosition().add(mob.getLookAngle().scale(mob.getBbWidth() * 0.5 + 0.3));
    }

    /** Effect scale for a body-sized effect: 1 for a person-sized mob. */
    private static float bodyScale(HollowEntity mob) {
        return Math.clamp((mob.getBbWidth() + mob.getBbHeight()) / 2.4f, 0.5f, 6f);
    }

    /** Horizontal distance from the edge of the Hollow's body to the edge of the target's. */
    static double gap(HollowEntity mob, LivingEntity target) {
        return Math.max(0, horizontalDist(mob.position(), target.position()) - mob.getBbWidth() * 0.5 - target.getBbWidth() * 0.5);
    }

    private static boolean touching(HollowEntity mob, LivingEntity t, double slack) {
        return mob.getBoundingBox().inflate(slack).intersects(t.getBoundingBox());
    }

    /** Where the Horned Hollow lands behind the target (against its look), or null if that spot is blocked. */
    private static Vec3 behind(HollowEntity mob, LivingEntity target) {
        Vec3 look = target.getLookAngle();
        Vec3 back = new Vec3(-look.x, 0, -look.z);
        if (back.lengthSqr() < 1.0e-4) back = horizontal(target.position(), mob.position());
        if (back.lengthSqr() < 1.0e-4) return null;
        Vec3 dest = target.position().add(back.normalize().scale(HollowKind.SONIDO_BEHIND + mob.getBbWidth() * 0.5));
        AABB box = mob.getBoundingBox().move(dest.subtract(mob.position()));
        return mob.level().noCollision(mob, box) ? dest : null;
    }

    /** Length of a line from {@code from} along {@code dir} before it meets a block (at most {@code max}). */
    private static double clipLength(HollowEntity mob, ServerLevel level, Vec3 from, Vec3 dir, double max) {
        Vec3 to = from.add(dir.scale(max));
        HitResult hit = level.clip(new ClipContext(from, to, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, mob));
        return hit.getType() == HitResult.Type.MISS ? max : from.distanceTo(hit.getLocation());
    }

    /** The nearest victim whose body comes within {@code halfWidth} of the line. */
    private static LivingEntity firstOnLine(HollowEntity mob, Vec3 from, Vec3 dir, double len, double halfWidth) {
        LivingEntity best = null;
        double bestAlong = Double.MAX_VALUE;
        for (LivingEntity e : victims(mob, new AABB(from, from.add(dir.scale(len))).inflate(halfWidth + 1))) {
            Vec3 rel = e.getBoundingBox().getCenter().subtract(from);
            double along = rel.dot(dir);
            if (along < 0 || along > len + e.getBbWidth() * 0.5) continue;
            double off = rel.subtract(dir.scale(along)).length();
            if (off > halfWidth + Math.max(e.getBbWidth(), e.getBbHeight()) * 0.5) continue;
            if (along < bestAlong) {
                bestAlong = along;
                best = e;
            }
        }
        return best;
    }

    /** Victims in a cone from {@code from} along {@code dir}. */
    private static List<LivingEntity> inCone(HollowEntity mob, Vec3 from, Vec3 dir, double range, double halfAngle) {
        double cos = Math.cos(Math.toRadians(halfAngle));
        return victims(mob, new AABB(from, from).inflate(range)).stream().filter(e -> {
            Vec3 rel = e.getBoundingBox().getCenter().subtract(from);
            double len = rel.length();
            return len <= range + e.getBbWidth() * 0.5 && (len < 1.0 || rel.normalize().dot(dir) >= cos);
        }).toList();
    }

    /** True if the entity stands in a flat lane from {@code from} along {@code dir}. */
    private static boolean inLane(Vec3 from, Vec3 dir, double len, double halfWidth, LivingEntity e) {
        Vec3 rel = new Vec3(e.getX() - from.x, 0, e.getZ() - from.z);
        double along = rel.dot(dir);
        if (along < -e.getBbWidth() * 0.5 || along > len + e.getBbWidth() * 0.5) return false;
        return rel.subtract(dir.scale(along)).length() <= halfWidth + e.getBbWidth() * 0.5;
    }

    /** True if the entity is within {@code reach} and {@code halfAngle} degrees of {@code dir} (flat). */
    private static boolean inArc(Vec3 origin, Vec3 dir, double reach, double halfAngle, LivingEntity e) {
        double d = horizontalDist(origin, e.position());
        if (d > reach + e.getBbWidth() * 0.5) return false;
        return d < 0.8 || angleTo(dir, horizontal(origin, e.position())) <= halfAngle;
    }

    /** Angle in degrees between two flat directions. */
    private static double angleTo(Vec3 a, Vec3 b) {
        if (a.lengthSqr() < 1.0e-6 || b.lengthSqr() < 1.0e-6) return 0;
        return Math.toDegrees(Math.acos(Math.clamp(a.normalize().dot(b.normalize()), -1.0, 1.0)));
    }

    private static boolean solid(ServerLevel level, Vec3 at) {
        BlockPos pos = BlockPos.containing(at);
        return !level.getBlockState(pos).getCollisionShape(level, pos).isEmpty();
    }

    /** Turns the body to face a direction (moves that hold their aim). */
    private static void face(HollowEntity mob, Vec3 dir) {
        if (dir.x * dir.x + dir.z * dir.z < 1.0e-6) return;
        float yaw = (float) (Math.atan2(dir.z, dir.x) * 180.0 / Math.PI) - 90f;
        mob.setYRot(yaw);
        mob.yBodyRot = yaw;
        mob.yHeadRot = yaw;
    }

    private static Vec3 flat(Vec3 v) {
        Vec3 d = new Vec3(v.x, 0, v.z);
        return d.lengthSqr() < 1.0e-6 ? Vec3.ZERO : d.normalize();
    }

    private static Vec3 horizontal(Vec3 from, Vec3 to) {
        Vec3 d = new Vec3(to.x - from.x, 0, to.z - from.z);
        return d.lengthSqr() < 1.0e-6 ? Vec3.ZERO : d.normalize();
    }

    private static double horizontalDist(Vec3 a, Vec3 b) {
        double dx = a.x - b.x;
        double dz = a.z - b.z;
        return Math.sqrt(dx * dx + dz * dz);
    }

    /** Pushes and makes sure a player's client hears about it. */
    static void fling(LivingEntity e, Vec3 impulse) {
        e.push(impulse.x, impulse.y, impulse.z);
        e.syncVelocity = true;
    }
}
