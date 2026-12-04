package com.bleachmod.entity;

import java.util.Iterator;
import java.util.List;

import com.bleachmod.BleachMod;
import com.bleachmod.combat.BleachProjectile;
import com.bleachmod.combat.ProjectileKind;
import com.bleachmod.combat.Projectiles;
import com.bleachmod.vfx.Vfx;
import com.bleachmod.vfx.VfxKind;

import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/**
 * The fighting styles of the Gotei 13 and Las Noches (Design/Factions.md), switched by {@link NpcKind} and phase.
 * Server side only. Every number is in NpcKind.
 */
final class NpcMoves {
    private static final Identifier EYEPATCH_DAMAGE = BleachMod.id("kenpachi_eyepatch_damage");
    private static final Identifier EYEPATCH_SPEED = BleachMod.id("kenpachi_eyepatch_speed");
    private static final ParticleOptions PETAL = new DustParticleOptions(0xFFA6C9, 1.0f);
    private static final ParticleOptions BLUE_CLAW = new DustParticleOptions(0x6FD3FF, 1.4f);
    private static final ParticleOptions WOLF_FLAME = new DustParticleOptions(0x7FB8FF, 1.6f);
    private static final ParticleOptions WIND = new DustParticleOptions(0xC8F0C8, 1.5f);
    private static final ParticleOptions DISC_GLINT = new DustParticleOptions(0xC890F0, 1.2f);
    private static final ParticleOptions DRAGON_FIRE = new DustParticleOptions(0xFF7A2A, 1.8f);

    private NpcMoves() {
    }

    /** Signature colour, for release bursts and roars. */
    static int color(NpcKind k) {
        return switch (k) {
            case CAPTAIN_SOI_FON -> 0xFFD23A;
            case CAPTAIN_BYAKUYA -> 0xFFA6C9;
            case CAPTAIN_HITSUGAYA -> 0x7FD8FF;
            case CAPTAIN_KENPACHI -> 0xF0E040;
            case CAPTAIN_YAMAMOTO -> 0xFF7A1A;
            case ESPADA_GRIMMJOW -> 0x6FD3FF;
            case ESPADA_NNOITRA -> 0xE8C547;
            case ESPADA_ULQUIORRA -> 0x3CFF6A;
            case ESPADA_STARRK -> 0x7FB8FF;
            case PRIVARON_DORDONI -> 0x9FE09F;
            case PRIVARON_CIRUCCI -> 0xB070E0;
            case PRIVARON_GANTENBAINNE -> 0xFF7A2A;
            default -> 0xE0162B;
        };
    }

    // ------------------------------------------------------------------ every tick

    static void tickPassive(NpcEntity npc, ServerLevel level) {
        if (!npc.isAlive()) return;
        tickHazards(npc, level);
        NpcKind k = npc.kind();
        LivingEntity target = npc.getTarget();
        if (k == NpcKind.CAPTAIN_HITSUGAYA && npc.phase() >= 2 && npc.tickCount % 20 == 0) {
            // Daiguren Hyorinmaru: the ice wings stay attached while the call repeats.
            Vfx.play(level, npc.position(), VfxKind.ICE_WINGS, Vec3.ZERO, npc.getBbHeight() / 1.8f, Vfx.DEFAULT_COLOR);
        }
        if (k == NpcKind.CAPTAIN_YAMAMOTO && target != null && npc.tickCount % 10 == 0) {
            flameRing(npc, level);
            if (npc.phase() >= 2) zankaNoTachi(npc, level);
        }
        if (k.flies(npc.phase()) && target == null && !npc.onGround()) {
            // Settle back down when the fight is over.
            npc.setDeltaMovement(npc.getDeltaMovement().multiply(0.8, 0, 0.8).add(0, -0.08, 0));
        }
    }

    /** Phase change extras (the release pose, VFX and boss roar are done by NpcEntity.enterPhase). */
    static void onPhase(NpcEntity npc, ServerLevel level, int phase) {
        NpcKind k = npc.kind();
        if (k == NpcKind.CAPTAIN_KENPACHI) setEyepatch(npc, phase >= 2);
        npc.setNoGravity(k.flies(phase));
        if (k == NpcKind.CAPTAIN_BYAKUYA && phase >= 2) {
            SpiritSense.particles(npc, PETAL, npc.getX(), npc.getY() + 1, npc.getZ(), 200, 3, 1.5, 3, 0.2);
        }
    }

    /** Kenpachi's eyepatch: off means +50% damage and speed. */
    static void setEyepatch(NpcEntity npc, boolean off) {
        modifier(npc.getAttribute(Attributes.ATTACK_DAMAGE), EYEPATCH_DAMAGE, off ? NpcKind.EYEPATCH_BONUS : 0);
        modifier(npc.getAttribute(Attributes.MOVEMENT_SPEED), EYEPATCH_SPEED, off ? NpcKind.EYEPATCH_BONUS : 0);
    }

    private static void modifier(AttributeInstance attribute, Identifier id, double amount) {
        if (attribute == null) return;
        if (amount == 0) attribute.removeModifier(id);
        else attribute.addOrUpdateTransientModifier(new AttributeModifier(id, amount, AttributeModifier.Operation.ADD_MULTIPLIED_BASE));
    }

    // ------------------------------------------------------------------ melee riders

    static void onMeleeHit(NpcEntity npc, LivingEntity target, ServerLevel level) {
        NpcKind k = npc.kind();
        CreatureSounds.Cue blow = CreatureSounds.melee(k);
        if (blow != null) CreatureSounds.play(npc, target.getX(), target.getY(), target.getZ(), blow);
        if (k == NpcKind.CAPTAIN_SOI_FON) {
            // Nigeki Kessatsu: the first sting marks, a second sting on the mark hits for triple.
            long now = level.getGameTime();
            Long until = npc.marks.get(target.getId());
            if (until != null && until > now) {
                npc.marks.remove(target.getId());
                target.setInvulnerableTime(0);
                float extra = (float) npc.getAttributeValue(Attributes.ATTACK_DAMAGE) * (NpcKind.STING_MULTIPLIER - 1f);
                target.hurtServer(level, npc.damageSources().mobAttack(npc), extra);
                SpiritSense.particles(npc, ParticleTypes.ELECTRIC_SPARK, target.getX(), target.getY() + 1, target.getZ(), 30, 0.3, 0.5, 0.3, 0.2);
                CreatureSounds.play(npc, target.getX(), target.getY(), target.getZ(), CreatureSounds.Cue.STING);
            } else {
                npc.marks.put(target.getId(), now + NpcKind.STING_MARK_TICKS);
                target.addEffect(new MobEffectInstance(MobEffects.GLOWING, NpcKind.STING_MARK_TICKS, 0), npc);
            }
        } else if (k == NpcKind.ESPADA_NNOITRA && npc.phase() >= 2) {
            // Santa Teresa: six arms, six hits per swing.
            float per = (float) npc.getAttributeValue(Attributes.ATTACK_DAMAGE) * NpcKind.SANTA_TERESA_SHARE;
            for (int i = 1; i < NpcKind.SANTA_TERESA_HITS && target.isAlive(); i++) {
                target.setInvulnerableTime(0);
                target.hurtServer(level, npc.damageSources().mobAttack(npc), per);
            }
            SpiritSense.particles(npc, ParticleTypes.SWEEP_ATTACK, target.getX(), target.getY() + 1, target.getZ(), 6, 0.6, 0.6, 0.6, 0);
        } else if (k == NpcKind.PRIVARON_DORDONI) {
            // Kick combos: follow-up kicks, the last one sends the target flying.
            int kicks = npc.phase() >= 2 ? NpcKind.KICKS_RELEASED : NpcKind.KICKS_SEALED;
            float per = (float) npc.getAttributeValue(Attributes.ATTACK_DAMAGE) * NpcKind.KICK_SHARE;
            for (int i = 0; i < kicks && target.isAlive(); i++) {
                target.setInvulnerableTime(0);
                target.hurtServer(level, npc.damageSources().mobAttack(npc), per);
            }
            Vec3 away = new Vec3(target.getX() - npc.getX(), 0, target.getZ() - npc.getZ());
            if (away.lengthSqr() > 1.0e-4) HollowMoves.fling(target, away.normalize().scale(NpcKind.KICK_KNOCKBACK).add(0, 0.3, 0));
            SpiritSense.particles(npc, ParticleTypes.CLOUD, target.getX(), target.getY() + 1, target.getZ(), 6, 0.3, 0.3, 0.3, 0.05);
        } else if (k == NpcKind.PRIVARON_GANTENBAINNE) {
            // Punch flurry.
            int punches = npc.phase() >= 2 ? NpcKind.PUNCHES_RELEASED : NpcKind.PUNCHES_SEALED;
            float per = (float) npc.getAttributeValue(Attributes.ATTACK_DAMAGE) * NpcKind.PUNCH_SHARE;
            for (int i = 0; i < punches && target.isAlive(); i++) {
                target.setInvulnerableTime(0);
                target.hurtServer(level, npc.damageSources().mobAttack(npc), per);
            }
            SpiritSense.particles(npc, ParticleTypes.CRIT, target.getX(), target.getY() + 1, target.getZ(), 10, 0.4, 0.4, 0.4, 0.2);
            CreatureSounds.play(npc, target.getX(), target.getY(), target.getZ(), CreatureSounds.Cue.PUNCH);
        } else if (k == NpcKind.CAPTAIN_HITSUGAYA) {
            target.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 40, 1), npc);
        } else if (k == NpcKind.CAPTAIN_YAMAMOTO) {
            target.igniteForSeconds(4);
        }
    }

    // ------------------------------------------------------------------ signature moves

    /** Tries the NPC's signature move for its phase; true if one started. */
    static boolean trySpecial(NpcEntity npc, LivingEntity target, double dist, boolean sees, ServerLevel level) {
        NpcKind k = npc.kind();
        int phase = npc.phase();
        switch (k) {
            case CAPTAIN_SOI_FON, ESPADA_ULQUIORRA -> {
                // Shunpo / Sonido behind the target.
                if (dist >= 3 && dist <= 20) return teleportBehind(npc, target, level, true);
            }
            case CAPTAIN_BYAKUYA -> {
                if (phase >= 2) {
                    // Senbonzakura Kageyoshi: a storm zone that follows the target.
                    npc.hazards.add(new Hazard(Hazard.Type.DAMAGE, target.position(), 2.5, 0.12, NpcKind.PETAL_STORM_DAMAGE, 120, PETAL));
                    npc.playAnim(Anim.A_SPECIAL, 20);
                    CreatureSounds.play(npc, CreatureSounds.Cue.PETAL_STORM);
                    return true;
                }
                if (sees && dist <= NpcKind.PETAL_RANGE) {
                    cone(npc, target, level, NpcKind.PETAL_RANGE, NpcKind.PETAL_HALF_ANGLE,
                            (float) npc.getAttributeValue(Attributes.ATTACK_DAMAGE) * NpcKind.PETAL_DAMAGE, PETAL);
                    CreatureSounds.play(npc, CreatureSounds.Cue.PETAL_CONE);
                    npc.playAnim(Anim.A_SPECIAL, 16);
                    return true;
                }
            }
            case CAPTAIN_HITSUGAYA -> {
                // Freezes the ground under the target: a slowing zone.
                npc.hazards.add(new Hazard(Hazard.Type.FROST, target.position(), 3.5, 0, 0, NpcKind.FROST_ZONE_TICKS, ParticleTypes.SNOWFLAKE));
                npc.playAnim(Anim.A_SPECIAL, 16);
                CreatureSounds.play(npc, target.getX(), target.getY(), target.getZ(), CreatureSounds.Cue.FROST);
                return true;
            }
            case CAPTAIN_YAMAMOTO -> {
                if (sees) {
                    // Three fire waves in a fan.
                    for (int i = -1; i <= 1; i++) {
                        Vec3 dir = aim(npc, target).yRot((float) Math.toRadians(15 * i));
                        Projectiles.shoot(npc, ProjectileKind.FLAME_WAVE, NpcKind.FLAME_WAVE_DAMAGE, 1.4f, dir);
                    }
                    npc.playAnim(Anim.A_SPECIAL, 16);
                    CreatureSounds.play(npc, CreatureSounds.Cue.FLAME_WAVE);
                    return true;
                }
            }
            case JIDANBO -> {
                if (dist <= 5) {
                    // Both axes down.
                    stomp(npc, level, 4.5, (float) npc.getAttributeValue(Attributes.ATTACK_DAMAGE) * 1.2f);
                    npc.playAnim(Anim.A_SLAM, 20);
                    return true;
                }
            }
            case ESPADA_GRIMMJOW -> {
                if (phase >= 2) {
                    if (dist >= 5 && sees) {
                        // Desgarrón: five long claw waves.
                        for (int i = -2; i <= 2; i++) {
                            lineStrike(npc, aim(npc, target).yRot((float) Math.toRadians(8 * i)), NpcKind.DESGARRON_LENGTH, 1.2,
                                    NpcKind.DESGARRON_DAMAGE, BLUE_CLAW, level);
                        }
                        npc.playAnim(Anim.A_SPECIAL, 20);
                        CreatureSounds.play(npc, CreatureSounds.Cue.DESGARRON);
                        return true;
                    }
                    if (npc.onGround() && dist >= 3 && dist <= 12) return pounce(npc, target, level);
                }
            }
            case ESPADA_NNOITRA -> {
                if (dist >= 4 && dist <= 10 && sees) {
                    // The crescent axe thrown on its chain.
                    lineStrike(npc, aim(npc, target), 10, 1.0, (float) npc.getAttributeValue(Attributes.ATTACK_DAMAGE),
                            ParticleTypes.SWEEP_ATTACK, level);
                    npc.playAnim(Anim.A_SPECIAL, 16);
                    CreatureSounds.play(npc, CreatureSounds.Cue.CHAIN_AXE);
                    return true;
                }
            }
            case ESPADA_STARRK -> {
                if (phase >= 2) {
                    for (int i = 0; i < NpcKind.WOLVES; i++) {
                        Vec3 at = npc.position().add(npc.getRandom().nextGaussian(), 0.3, npc.getRandom().nextGaussian());
                        npc.hazards.add(new Hazard(Hazard.Type.WOLF, at, 1.2, 0.35 + 0.05 * i, NpcKind.WOLF_DAMAGE, 120, WOLF_FLAME));
                    }
                    npc.playAnim(Anim.A_SPECIAL, 20);
                    CreatureSounds.play(npc, CreatureSounds.Cue.CERO_WOLVES);
                    return true;
                }
            }
            case PRIVARON_DORDONI -> {
                if (sees && dist >= 3 && dist <= 18) {
                    // Remolino: a cyclone (two when released) that drifts at the target, lifts and throws.
                    int n = phase >= 2 ? 2 : 1;
                    for (int i = 0; i < n; i++) {
                        Vec3 dir = aim(npc, target).multiply(1, 0, 1).normalize().yRot((float) Math.toRadians(n == 1 ? 0 : (i == 0 ? -25 : 25)));
                        npc.hazards.add(new Hazard(Hazard.Type.CYCLONE, npc.position().add(dir.scale(2)), NpcKind.CYCLONE_RADIUS,
                                NpcKind.CYCLONE_SPEED, NpcKind.CYCLONE_DAMAGE, NpcKind.CYCLONE_TICKS, WIND));
                    }
                    npc.playAnim(Anim.A_SPECIAL, 16);
                    CreatureSounds.play(npc, CreatureSounds.Cue.REMOLINO);
                    return true;
                }
            }
            case PRIVARON_CIRUCCI -> {
                if (phase >= 2 && sees && dist <= NpcKind.FEATHER_LENGTH) {
                    // Wing blades: a fan of feather blades.
                    Vec3 dir = aim(npc, target);
                    for (int i = 0; i < NpcKind.FEATHERS; i++) {
                        double a = -NpcKind.FEATHER_HALF_ANGLE + 2 * NpcKind.FEATHER_HALF_ANGLE * i / (NpcKind.FEATHERS - 1);
                        lineStrike(npc, dir.yRot((float) Math.toRadians(a)), NpcKind.FEATHER_LENGTH, 0.5, NpcKind.FEATHER_DAMAGE, DISC_GLINT, level);
                    }
                    npc.playAnim(Anim.A_SPECIAL, 18);
                    CreatureSounds.play(npc, CreatureSounds.Cue.FEATHERS);
                    return true;
                }
            }
            case PRIVARON_GANTENBAINNE -> {
                if (npc.onGround() && dist >= 3 && dist <= 16) {
                    // A lightning-fast dash straight in; the fight loop lands the blow on contact.
                    Vec3 dir = new Vec3(target.getX() - npc.getX(), 0, target.getZ() - npc.getZ()).normalize();
                    npc.setDeltaMovement(dir.scale(NpcKind.DASH_SPEED).add(0, 0.15, 0));
                    npc.leaping = 14;
                    npc.playAnim(Anim.A_SPECIAL, 10);
                    Vfx.play(level, npc.position().add(0, 1, 0), VfxKind.SHUNPO, dir, 1f, color(k), p -> SpiritSense.perceives(p, npc));
                    CreatureSounds.play(npc, CreatureSounds.Cue.DASH);
                    return true;
                }
            }
            default -> {
            }
        }
        return false;
    }

    // ------------------------------------------------------------------ ranged

    /** Starts (or fires) this NPC's ranged attack; true if one started. */
    static boolean tryShot(NpcEntity npc, LivingEntity target, double dist, ServerLevel level) {
        NpcKind k = npc.kind();
        int phase = npc.phase();
        switch (k) {
            case ARRANCAR -> fire(npc, target, ProjectileKind.BALA, NpcKind.BALA_DAMAGE, NpcKind.BALA_SPEED, level);
            case CAPTAIN_HITSUGAYA -> fire(npc, target, phase >= 2 ? ProjectileKind.RYUSENKA : ProjectileKind.ICE_DRAGON,
                    phase >= 2 ? NpcKind.RYUSENKA_DAMAGE : NpcKind.ICE_DRAGON_DAMAGE, 1.6f, level);
            case ESPADA_GRIMMJOW -> {
                if (phase >= 2) {
                    // Darts: a quick volley from the forearms.
                    for (int i = -1; i <= 1; i++) {
                        lineStrike(npc, aim(npc, target).yRot((float) Math.toRadians(5 * i)), 18, 0.6, NpcKind.DART_DAMAGE,
                                ParticleTypes.CRIT, level);
                    }
                    npc.playAnim(Anim.A_CAST, 10);
                } else {
                    startCharge(npc, level, 20);
                }
            }
            case ESPADA_ULQUIORRA -> {
                if (phase >= 3 && npc.getRandom().nextInt(3) == 0) {
                    // Lanza del Relámpago: long charge, huge blast at the target, no block damage.
                    startCharge(npc, level, NpcKind.LANZA_CHARGE_TICKS);
                    npc.burstShots = -1;
                } else if (phase >= 3) {
                    startCharge(npc, level, 20);
                } else if (npc.getRandom().nextBoolean()) {
                    startCharge(npc, level, 20);
                } else {
                    // Green javelins (Luz de la Luna when released: three).
                    int n = phase >= 2 ? 3 : 1;
                    for (int i = 0; i < n; i++) {
                        Vec3 dir = aim(npc, target).yRot((float) Math.toRadians((i - (n - 1) / 2.0) * 6));
                        Projectiles.shoot(npc, ProjectileKind.LUZ_DE_LA_LUNA, NpcKind.JAVELIN_DAMAGE, NpcKind.JAVELIN_SPEED, dir);
                    }
                    npc.playAnim(Anim.A_CAST, 10);
                    CreatureSounds.play(npc, CreatureSounds.Cue.JAVELIN);
                }
            }
            case ESPADA_STARRK -> {
                if (phase >= 2) {
                    npc.burstShots = NpcKind.METRALLETA_SHOTS;
                    npc.playAnim(Anim.A_CAST, NpcKind.METRALLETA_SHOTS * 3 + 6);
                } else {
                    startCharge(npc, level, 30); // one lazy Cero
                }
            }
            case ESPADA_NNOITRA -> startCharge(npc, level, 25);
            case PRIVARON_DORDONI -> {
                if (phase < 2) return false;
                startCharge(npc, level, 25);
            }
            case PRIVARON_CIRUCCI -> {
                // A returning disc blade on its cord.
                Hazard h = new Hazard(Hazard.Type.DISC, muzzle(npc), NpcKind.DISC_RADIUS, NpcKind.DISC_SPEED, NpcKind.DISC_DAMAGE,
                        NpcKind.DISC_OUT_TICKS * 4, DISC_GLINT);
                h.dir = aim(npc, target);
                h.outTicks = NpcKind.DISC_OUT_TICKS;
                npc.hazards.add(h);
                npc.playAnim(Anim.A_CAST, 10);
                CreatureSounds.play(npc, CreatureSounds.Cue.DISC);
            }
            case PRIVARON_GANTENBAINNE -> {
                if (phase < 2) return false;
                startCharge(npc, level, NpcKind.DRAGON_FIST_CHARGE); // Dragon Fist
            }
            default -> {
                return false;
            }
        }
        return true;
    }

    /** Ticks between shots, by kind (Starrk barely bothers until released). */
    static int shotCooldown(NpcEntity npc) {
        NpcKind k = npc.kind();
        if (k == NpcKind.ESPADA_STARRK && npc.phase() < 2) return NpcKind.SHOT_COOLDOWN * 3;
        if (k == NpcKind.ARRANCAR) return 50;
        return NpcKind.SHOT_COOLDOWN;
    }

    private static void startCharge(NpcEntity npc, ServerLevel level, int ticks) {
        npc.charging = ticks;
        npc.burstShots = 0;
        npc.getNavigation().stop();
        npc.playAnim(Anim.A_CAST, ticks + 8);
        Vfx.play(level, muzzle(npc), VfxKind.CERO_CHARGE, npc.getLookAngle(), HollowMoves.ceroScale(npc), ceroColor(npc), p -> SpiritSense.perceives(p, npc));
        CreatureSounds.play(npc, npc.getX(), npc.getY(), npc.getZ(), CreatureSounds.Cue.CERO_CHARGE_CUE, 1.5f, 1f);
    }

    private static int ceroColor(NpcEntity npc) {
        if (npc.kind() == NpcKind.ESPADA_ULQUIORRA) return npc.phase() >= 3 ? HollowMoves.CERO_BLACK : HollowMoves.CERO_GREEN;
        return HollowMoves.CERO_RED;
    }

    /** A charge-up ended: fire the Cero (or Ulquiorra's Lanza). */
    static void fireCharged(NpcEntity npc, LivingEntity target, ServerLevel level) {
        if (npc.kind() == NpcKind.PRIVARON_GANTENBAINNE) {
            // Dragon Fist: a burning beam of force along the punch.
            lineStrike(npc, aim(npc, target), NpcKind.DRAGON_FIST_LENGTH, NpcKind.DRAGON_FIST_WIDTH, NpcKind.DRAGON_FIST_DAMAGE, DRAGON_FIRE, level);
            Vfx.play(level, muzzle(npc), VfxKind.CERO_IMPACT, aim(npc, target), 2f, color(npc.kind()), p -> SpiritSense.perceives(p, npc));
            npc.playAnim(Anim.A_SPECIAL, 12);
            CreatureSounds.play(npc, CreatureSounds.Cue.DRAGON_FIST);
            return;
        }
        if (npc.burstShots < 0) {
            npc.burstShots = 0;
            Vec3 at = target.position();
            gatedExplode(npc, level, at.x, at.y + 0.5, at.z, NpcKind.LANZA_POWER);
            Vfx.play(level, at, VfxKind.CERO_IMPACT, Vec3.ZERO, 4f, HollowMoves.CERO_GREEN, p -> SpiritSense.perceives(p, npc));
            return;
        }
        ProjectileKind kind = npc.kind() == NpcKind.ESPADA_ULQUIORRA
                ? (npc.phase() >= 3 ? ProjectileKind.CERO_BLACK : ProjectileKind.CERO_GREEN) : ProjectileKind.CERO;
        float damage = kind == ProjectileKind.CERO_BLACK ? NpcKind.CERO_OSCURAS_DAMAGE : NpcKind.CERO_DAMAGE;
        fire(npc, target, kind, damage, com.bleachmod.combat.CombatStats.CERO_SPEED, level);
    }

    /** One shot of a Cero Metralleta burst; called every 3 ticks while burstShots > 0. */
    static void burst(NpcEntity npc, LivingEntity target, ServerLevel level) {
        Vec3 dir = aim(npc, target).add(npc.getRandom().nextGaussian() * 0.05, npc.getRandom().nextGaussian() * 0.05,
                npc.getRandom().nextGaussian() * 0.05);
        BleachProjectile shot = Projectiles.shoot(npc, ProjectileKind.CERO, NpcKind.METRALLETA_DAMAGE, 2.4f, dir);
        if (shot != null) {
            // Ten Ceros a burst: each leaves a pock-mark, not a full Cero crater.
            shot.setCrater(com.bleachmod.combat.CombatStats.CERO_CRATER_METRALLETA);
        }
        if (npc.burstShots % 2 == 0) CreatureSounds.play(npc, CreatureSounds.Cue.METRALLETA); // every other shot
        npc.burstShots--;
    }

    private static void fire(NpcEntity npc, LivingEntity target, ProjectileKind kind, float damage, float speed, ServerLevel level) {
        BleachProjectile p = Projectiles.shootAt(npc, kind, damage, speed, target);
        if (p != null) {
            Vec3 m = muzzle(npc);
            p.setPos(m.x, m.y, m.z);
        }
        npc.playAnim(Anim.A_CAST, 10);
        CreatureSounds.play(npc, shotCue(kind));
    }

    /** The release sound of a shot: Cero, Bala, or Hitsugaya's ice. */
    private static CreatureSounds.Cue shotCue(ProjectileKind kind) {
        if (kind == ProjectileKind.CERO || kind == ProjectileKind.CERO_GREEN || kind == ProjectileKind.CERO_BLACK) {
            return CreatureSounds.Cue.CERO_FIRE_CUE;
        }
        if (kind == ProjectileKind.ICE_DRAGON || kind == ProjectileKind.RYUSENKA) return CreatureSounds.Cue.ICE_DRAGON;
        return CreatureSounds.Cue.BALA;
    }

    /**
     * {@code level.explode(npc, x, y, z, power, NONE)} with the same damage and knockback, but the vanilla blast sound
     * and particles (sent to every player within 64 blocks) replaced by gated ones, so a player who cannot perceive
     * an Arrancar or Espada neither hears nor sees its blast.
     */
    private static void gatedExplode(NpcEntity npc, ServerLevel level, double x, double y, double z, float power) {
        level.explode(npc, net.minecraft.world.level.Explosion.getDefaultDamageSource(level, npc), null, x, y, z, power, false,
                Level.ExplosionInteraction.NONE, SILENT_BLAST, SILENT_BLAST, net.minecraft.util.random.WeightedList.of(),
                net.minecraft.core.registries.BuiltInRegistries.SOUND_EVENT.wrapAsHolder(SoundEvents.EMPTY));
        SpiritSense.particles(npc, power >= 2f ? ParticleTypes.EXPLOSION_EMITTER : ParticleTypes.EXPLOSION, x, y, z, 1, 0, 0, 0, 0);
        CreatureSounds.play(npc, x, y, z, CreatureSounds.Cue.BLAST);
    }

    /** The one particle the explosion packet must carry: a speck too small to see. */
    private static final ParticleOptions SILENT_BLAST = new DustParticleOptions(0xFFFFFF, 0.01f);

    // ------------------------------------------------------------------ hazards

    static void tickHazards(NpcEntity npc, ServerLevel level) {
        if (npc.hazards.isEmpty()) return;
        LivingEntity target = npc.getTarget();
        Iterator<Hazard> it = npc.hazards.iterator();
        while (it.hasNext()) {
            Hazard h = it.next();
            if (--h.life <= 0 || target == null) {
                it.remove();
                continue;
            }
            if (h.type == Hazard.Type.DISC) {
                // Out along its line, then back to Cirucci's hand.
                if (h.outTicks > 0) {
                    h.outTicks--;
                    h.pos = h.pos.add(h.dir.scale(h.followSpeed));
                } else {
                    Vec3 back = npc.getEyePosition().subtract(h.pos);
                    if (back.length() < 1.2) {
                        it.remove();
                        continue;
                    }
                    h.pos = h.pos.add(back.normalize().scale(Math.min(h.followSpeed, back.length())));
                }
            } else if (h.followSpeed > 0) {
                Vec3 to = target.position().subtract(h.pos);
                if (to.lengthSqr() > 1.0e-4) h.pos = h.pos.add(to.normalize().scale(Math.min(h.followSpeed, to.length())));
            }
            if (npc.tickCount % 2 == 0) {
                SpiritSense.particles(npc, h.particle, h.pos.x, h.pos.y + 0.6, h.pos.z, h.type == Hazard.Type.WOLF ? 4 : 10,
                        h.radius * 0.5, 0.5, h.radius * 0.5, 0.02);
            }
            AABB box = new AABB(h.pos, h.pos).inflate(h.radius, 1.5, h.radius).move(0, 0.75, 0);
            List<LivingEntity> inside = victims(npc, box);
            switch (h.type) {
                case DAMAGE -> {
                    if (npc.tickCount % 10 == 0) inside.forEach(e -> e.hurtServer(level, npc.damageSources().mobAttack(npc), h.damage));
                }
                case FROST -> inside.forEach(e -> e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 30, 2), npc));
                case CYCLONE -> {
                    if (!inside.isEmpty()) {
                        for (LivingEntity e : inside) {
                            e.hurtServer(level, npc.damageSources().mobAttack(npc), h.damage);
                            Vec3 out = new Vec3(e.getX() - npc.getX(), 0, e.getZ() - npc.getZ());
                            out = out.lengthSqr() < 1.0e-4 ? Vec3.ZERO : out.normalize().scale(NpcKind.CYCLONE_THROW);
                            HollowMoves.fling(e, out.add(0, NpcKind.CYCLONE_LIFT, 0));
                        }
                        SpiritSense.particles(npc, ParticleTypes.GUST, h.pos.x, h.pos.y + 1, h.pos.z, 2, 0.3, 0.5, 0.3, 0);
                        it.remove();
                    }
                }
                case DISC -> {
                    if (npc.tickCount % NpcKind.DISC_HIT_INTERVAL == 0) inside.forEach(e -> e.hurtServer(level, npc.damageSources().mobAttack(npc), h.damage));
                }
                case WOLF -> {
                    if (!inside.isEmpty()) {
                        gatedExplode(npc, level, h.pos.x, h.pos.y + 0.5, h.pos.z, 1.5f);
                        inside.forEach(e -> e.hurtServer(level, npc.damageSources().mobAttack(npc), h.damage));
                        it.remove();
                    }
                }
            }
        }
    }

    /** Yamamoto's ring of flame around the duel ring: burns whatever stands on its edge. */
    private static void flameRing(NpcEntity npc, ServerLevel level) {
        Vec3 c = npc.hasHome() ? Vec3.atBottomCenterOf(npc.getHomePosition()) : npc.position();
        double r = NpcKind.RING_RADIUS + 1;
        for (int i = 0; i < 24; i++) {
            double a = Math.PI * 2 * i / 24;
            SpiritSense.particles(npc, ParticleTypes.FLAME, c.x + Math.cos(a) * r, c.y + 0.3, c.z + Math.sin(a) * r, 2, 0.1, 0.4, 0.1, 0.01);
        }
        for (LivingEntity e : victims(npc, new AABB(c, c).inflate(r + 2, 3, r + 2))) {
            double d = Math.hypot(e.getX() - c.x, e.getZ() - c.z);
            if (Math.abs(d - r) <= 1.5) {
                e.igniteForSeconds(3);
                e.hurtServer(level, npc.damageSources().mobAttack(npc), NpcKind.FLAME_RING_DAMAGE);
            }
        }
    }

    /** Zanka no Tachi: touching him burns. */
    private static void zankaNoTachi(NpcEntity npc, ServerLevel level) {
        SpiritSense.particles(npc, ParticleTypes.FLAME, npc.getX(), npc.getY() + 1, npc.getZ(), 12, 0.5, 0.8, 0.5, 0.02);
        for (LivingEntity e : victims(npc, npc.getBoundingBox().inflate(1.5))) {
            e.igniteForSeconds(5);
            e.hurtServer(level, npc.damageSources().mobAttack(npc), NpcKind.ZANKA_DAMAGE);
        }
    }

    // ------------------------------------------------------------------ shared helpers

    static List<LivingEntity> victims(NpcEntity npc, AABB box) {
        return npc.level().getEntitiesOfClass(LivingEntity.class, box, npc::canHarm);
    }

    static Vec3 muzzle(NpcEntity npc) {
        return npc.getEyePosition().add(npc.getLookAngle().scale(npc.getBbWidth() * 0.5 + 0.3));
    }

    static Vec3 aim(NpcEntity npc, LivingEntity target) {
        return target.getBoundingBox().getCenter().subtract(npc.getEyePosition()).normalize();
    }

    /** An instant cut along a line (claw waves, darts, the chained axe). */
    static void lineStrike(NpcEntity npc, Vec3 dir, double len, double width, float damage, ParticleOptions particle, ServerLevel level) {
        Vec3 from = npc.getEyePosition().add(0, -0.4, 0);
        for (double d = 0.5; d < len; d += 0.6) {
            Vec3 p = from.add(dir.scale(d));
            SpiritSense.particles(npc, particle, p.x, p.y, p.z, 1, 0.05, 0.05, 0.05, 0);
        }
        AABB lane = new AABB(from, from.add(dir.scale(len))).inflate(width);
        for (LivingEntity e : victims(npc, lane)) {
            Vec3 rel = e.getBoundingBox().getCenter().subtract(from);
            double along = rel.dot(dir);
            if (along < 0 || along > len || rel.subtract(dir.scale(along)).length() > width + e.getBbWidth() * 0.5) continue;
            e.hurtServer(level, npc.damageSources().mobAttack(npc), damage);
        }
    }

    private static void cone(NpcEntity npc, LivingEntity target, ServerLevel level, double range, double halfAngle, float damage,
                             ParticleOptions particle) {
        Vec3 from = npc.getEyePosition();
        Vec3 dir = aim(npc, target);
        for (int i = 0; i < 50; i++) {
            double d = npc.getRandom().nextDouble() * range;
            Vec3 p = from.add(dir.scale(d));
            double s = d * 0.35;
            SpiritSense.particles(npc, particle, p.x, p.y, p.z, 2, s * 0.5, s * 0.5, s * 0.5, 0.05);
        }
        double cos = Math.cos(Math.toRadians(halfAngle));
        for (LivingEntity e : victims(npc, npc.getBoundingBox().inflate(range))) {
            Vec3 rel = e.getBoundingBox().getCenter().subtract(from);
            if (rel.length() > range || rel.normalize().dot(dir) < cos) continue;
            e.hurtServer(level, npc.damageSources().mobAttack(npc), damage);
        }
    }

    private static void stomp(NpcEntity npc, ServerLevel level, double radius, float damage) {
        for (LivingEntity e : victims(npc, npc.getBoundingBox().inflate(radius, 2, radius))) {
            if (e.hurtServer(level, npc.damageSources().mobAttack(npc), damage)) {
                Vec3 away = new Vec3(e.getX() - npc.getX(), 0, e.getZ() - npc.getZ());
                if (away.lengthSqr() > 1.0e-4) HollowMoves.fling(e, away.normalize().scale(0.9).add(0, 0.5, 0));
            }
        }
        SpiritSense.particles(npc, ParticleTypes.EXPLOSION, npc.getX(), npc.getY() + 0.2, npc.getZ(), 4, radius * 0.4, 0.1, radius * 0.4, 0);
        CreatureSounds.play(npc, CreatureSounds.Cue.JIDANBO_SLAM);
    }

    private static boolean pounce(NpcEntity npc, LivingEntity target, ServerLevel level) {
        Vec3 dir = new Vec3(target.getX() - npc.getX(), 0, target.getZ() - npc.getZ()).normalize();
        npc.setDeltaMovement(dir.scale(1.3).add(0, 0.5, 0));
        npc.leaping = 20;
        npc.playAnim(Anim.A_SPECIAL, 14);
        CreatureSounds.play(npc, CreatureSounds.Cue.POUNCE);
        return true;
    }

    /** Shunpo / Sonido: vanish and reappear behind the target, striking at once. */
    static boolean teleportBehind(NpcEntity npc, LivingEntity target, ServerLevel level, boolean strike) {
        Vec3 look = target.getLookAngle();
        Vec3 back = new Vec3(-look.x, 0, -look.z);
        if (back.lengthSqr() < 1.0e-4) back = new Vec3(npc.getX() - target.getX(), 0, npc.getZ() - target.getZ());
        if (back.lengthSqr() < 1.0e-4) return false;
        Vec3 dest = target.position().add(back.normalize().scale(1.5 + npc.getBbWidth() * 0.5));
        if (!npc.isWithinHome(dest)) return false;
        AABB box = npc.getBoundingBox().move(dest.subtract(npc.position()));
        if (!level.noCollision(npc, box)) return false;
        Vec3 start = npc.position();
        Vfx.play(level, start.add(0, 1, 0), VfxKind.SHUNPO, dest.subtract(start), 1f, color(npc.kind()), p -> SpiritSense.perceives(p, npc));
        npc.teleportTo(dest.x, dest.y, dest.z);
        npc.getNavigation().stop();
        npc.getLookControl().setLookAt(target);
        Vfx.play(level, dest.add(0, 1, 0), VfxKind.SHUNPO, dest.subtract(start), 1f, color(npc.kind()), p -> SpiritSense.perceives(p, npc));
        CreatureSounds.play(npc, CreatureSounds.Cue.FLASH_STEP);
        if (strike) {
            npc.playAnim(Anim.A_STRIKE, 10);
            npc.doHurtTarget(level, target);
            npc.meleeCooldown = npc.kind().meleeCooldown;
        }
        return true;
    }

    /** Starrk's lazy dodge: a short sidestep when struck (sealed phase). */
    static void dodge(NpcEntity npc, LivingEntity attacker, ServerLevel level) {
        Vec3 away = new Vec3(npc.getX() - attacker.getX(), 0, npc.getZ() - attacker.getZ());
        if (away.lengthSqr() < 1.0e-4) return;
        Vec3 side = away.normalize().yRot((float) Math.toRadians(npc.getRandom().nextBoolean() ? 70 : -70)).scale(4);
        Vec3 dest = npc.position().add(side);
        if (!npc.isWithinHome(dest) || !level.noCollision(npc, npc.getBoundingBox().move(side))) return;
        Vfx.play(level, npc.position().add(0, 1, 0), VfxKind.SHUNPO, side, 0.8f, color(npc.kind()), p -> SpiritSense.perceives(p, npc));
        CreatureSounds.play(npc, CreatureSounds.Cue.FLASH_STEP);
        npc.teleportTo(dest.x, dest.y, dest.z);
    }
}
