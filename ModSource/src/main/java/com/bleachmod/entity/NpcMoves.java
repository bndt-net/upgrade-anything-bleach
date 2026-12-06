package com.bleachmod.entity;

import java.util.ArrayList;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Set;

import com.bleachmod.BleachMod;
import com.bleachmod.combat.BleachProjectile;
import com.bleachmod.combat.ProjectileKind;
import com.bleachmod.combat.Projectiles;
import com.bleachmod.combat.TerrainMarks;
import com.bleachmod.vfx.Vfx;
import com.bleachmod.vfx.VfxKind;

import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/**
 * The fighting styles of the Gotei 13 and Las Noches (Design/Factions.md, Design/MobAttacks.md sections 3 and 4),
 * switched by {@link NpcKind} and phase. Server side only. Every number is in NpcKind.
 *
 * <p>Every attack is a {@link NpcEntity.Move}: it starts with its animation and tell, and its hit lands at the hit tick
 * of its timing class, aimed where the move was aimed when it started. A boss has two signatures (slot 0 plays
 * {@code attack.special}, slot 1 {@code attack.special2}) with their own cooldowns, and a regular blow
 * ({@code attack.strike}); a regular fighter has one unique attack (slot 0).
 */
final class NpcMoves {
    private static final Identifier EYEPATCH_DAMAGE = BleachMod.id("kenpachi_eyepatch_damage");
    private static final Identifier EYEPATCH_SPEED = BleachMod.id("kenpachi_eyepatch_speed");
    /** Mob.DEFAULT_ATTACK_REACH (private in Mob): the horizontal reach of a mob's blow before its own extra reach. */
    private static final double MOB_REACH = Math.sqrt(2.04) - 0.6;

    private NpcMoves() {
    }

    /** Signature colour: every effect of this NPC's attacks, release bursts and roars. */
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
            case SOUL_REAPER -> 0xFF3A1E;
            case JIDANBO -> 0xC8A070;
            case ARRANCAR -> 0xD8202A;
            case VISORED_SHINJI -> NpcKind.MASK_CERO_COLOR;
            case XCUTION_GINJO -> 0xE8F5E0;
            case QUINCY_WANDERER -> 0xBFE8FF;
            case PIT_MASTER -> NpcKind.PIT_CERO_COLOR;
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
        if (k == NpcKind.CAPTAIN_KENPACHI) {
            setEyepatch(npc, phase >= 2);
            // The eyepatch comes off: his pressure erupts as soon as the release pose ends.
            npc.forcedSignature = phase >= 2 ? 1 : -1;
        }
        if (k == NpcKind.VISORED_SHINJI) setMask(npc, phase >= 2);
        npc.setNoGravity(k.flies(phase));
    }

    private static final Identifier MASK_DAMAGE = BleachMod.id("visored_mask_damage");
    private static final Identifier MASK_SPEED = BleachMod.id("visored_mask_speed");

    /** Shinji's Hollow mask: on means MASK_BONUS more damage and speed. */
    static void setMask(NpcEntity npc, boolean on) {
        modifier(npc.getAttribute(Attributes.ATTACK_DAMAGE), MASK_DAMAGE, on ? NpcKind.MASK_BONUS : 0);
        modifier(npc.getAttribute(Attributes.MOVEMENT_SPEED), MASK_SPEED, on ? NpcKind.MASK_BONUS : 0);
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

    // ------------------------------------------------------------------ the regular blow

    /** Starts the regular blow: attack.strike, the hit at the timing class's tick if the target is still in reach. */
    static void startStrike(NpcEntity npc, LivingEntity target, ServerLevel level) {
        NpcKind k = npc.kind();
        boolean heavy = k == NpcKind.ESPADA_NNOITRA;
        int hitAt = heavy ? NpcKind.HEAVY_HIT : NpcKind.QUICK_HIT;
        int animLength = heavy ? NpcKind.HEAVY_LENGTH : NpcKind.QUICK_LENGTH;
        NpcEntity.Move m = new NpcEntity.Move(npc, target, Anim.A_STRIKE, hitAt, hitAt, true);
        m.hit = (n, l, mv) -> {
            LivingEntity t = mv.target;
            if (!n.getAttackBoundingBox(MOB_REACH + NpcKind.STRIKE_GRACE).intersects(t.getHitbox())) return; // stepped out
            n.swingForAttack(InteractionHand.MAIN_HAND);
            if (n.doHurtTarget(l, t)) {
                fx(n, l, t.getBoundingBox().getCenter(), VfxKind.SLASH, t.position().subtract(n.position()), heavy ? 1.4f : 1f);
            }
        };
        // Never longer than the gap to the next blow, so the next strike restarts the animation.
        npc.startMove(m, Math.max(hitAt + 2, Math.min(animLength, k.meleeCooldown - 1)));
    }

    // ------------------------------------------------------------------ melee riders

    static void onMeleeHit(NpcEntity npc, LivingEntity target, ServerLevel level) {
        NpcKind k = npc.kind();
        CreatureSounds.Cue blow = CreatureSounds.melee(k);
        if (blow != null) CreatureSounds.play(npc, target.getX(), target.getY(), target.getZ(), blow);
        if (k == NpcKind.ESPADA_NNOITRA && npc.phase() >= 2) {
            // Santa Teresa: six arms, six hits per swing.
            float per = atk(npc, NpcKind.SANTA_TERESA_SHARE);
            for (int i = 1; i < NpcKind.SANTA_TERESA_HITS && target.isAlive(); i++) hurt(npc, level, target, per);
        } else if (k == NpcKind.PRIVARON_DORDONI) {
            // Kick combos: follow-up kicks, the last one sends the target flying.
            int kicks = npc.phase() >= 2 ? NpcKind.KICKS_RELEASED : NpcKind.KICKS_SEALED;
            float per = atk(npc, NpcKind.KICK_SHARE);
            for (int i = 0; i < kicks && target.isAlive(); i++) hurt(npc, level, target, per);
            Vec3 away = new Vec3(target.getX() - npc.getX(), 0, target.getZ() - npc.getZ());
            if (away.lengthSqr() > 1.0e-4) HollowMoves.fling(target, away.normalize().scale(NpcKind.KICK_KNOCKBACK).add(0, 0.3, 0));
        } else if (k == NpcKind.PRIVARON_GANTENBAINNE) {
            // Punch flurry.
            int punches = npc.phase() >= 2 ? NpcKind.PUNCHES_RELEASED : NpcKind.PUNCHES_SEALED;
            float per = atk(npc, NpcKind.PUNCH_SHARE);
            for (int i = 0; i < punches && target.isAlive(); i++) hurt(npc, level, target, per);
            CreatureSounds.play(npc, target.getX(), target.getY(), target.getZ(), CreatureSounds.Cue.PUNCH);
        } else if (k == NpcKind.CAPTAIN_HITSUGAYA) {
            target.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, NpcKind.HITSUGAYA_CHILL_TICKS, NpcKind.HITSUGAYA_CHILL_LEVEL), npc);
        } else if (k == NpcKind.CAPTAIN_YAMAMOTO) {
            target.igniteForSeconds(NpcKind.YAMAMOTO_CUT_BURN_SECONDS);
        }
    }

    // ------------------------------------------------------------------ choosing a signature

    /**
     * Starts a signature (a regular fighter: its unique attack) if one is ready and fits; true if one started. A boss
     * never uses the same signature twice in a row while the other is ready.
     */
    static boolean trySignature(NpcEntity npc, LivingEntity target, double dist, boolean sees, ServerLevel level) {
        if (!npc.kind().isBoss()) {
            if (npc.sigCooldown[0] > 0) return false;
            int cd = startUnique(npc, target, dist, sees, level);
            if (cd <= 0) return false;
            npc.sigCooldown[0] = cd + npc.getRandom().nextInt(NpcKind.SIGNATURE_JITTER + 1);
            return true;
        }
        if (npc.forcedSignature >= 0) {
            int slot = npc.forcedSignature;
            int cd = startSignature(npc, slot, target, dist, sees, level);
            if (cd > 0) {
                npc.forcedSignature = -1;
                used(npc, slot, cd);
                return true;
            }
        }
        int first = npc.lastSignature == 0 ? 1 : 0;
        for (int i = 0; i < 2; i++) {
            int slot = i == 0 ? first : 1 - first;
            if (npc.sigCooldown[slot] > 0) continue;
            // The other one goes first, but only if it could be used right now.
            if (slot == npc.lastSignature && ready(npc, 1 - slot) && fits(npc, 1 - slot, target, dist, sees)) continue;
            int cd = startSignature(npc, slot, target, dist, sees, level);
            if (cd > 0) {
                used(npc, slot, cd);
                return true;
            }
        }
        return false;
    }

    private static void used(NpcEntity npc, int slot, int cooldown) {
        npc.sigCooldown[slot] = cooldown + npc.getRandom().nextInt(NpcKind.SIGNATURE_JITTER + 1);
        npc.sigCooldown[1 - slot] = Math.max(npc.sigCooldown[1 - slot], NpcKind.SIGNATURE_GAP);
        npc.lastSignature = slot;
    }

    /** A slot that is off cooldown and usable in this phase (a reactive slot, Starrk's counter step, never counts). */
    private static boolean ready(NpcEntity npc, int slot) {
        if (npc.sigCooldown[slot] > 0) return false;
        return !(npc.kind() == NpcKind.ESPADA_STARRK && slot == 1 && npc.phase() < 2);
    }

    /** Starts signature {@code slot}; returns its cooldown, or 0 if it does not fit right now. */
    private static int startSignature(NpcEntity npc, int slot, LivingEntity target, double dist, boolean sees, ServerLevel level) {
        return fits(npc, slot, target, dist, sees) ? launch(npc, slot, target, level) : 0;
    }

    /** Whether signature {@code slot} could start right now (range, sight, phase, health, Sekkiseki); no side effects. */
    private static boolean fits(NpcEntity npc, int slot, LivingEntity target, double dist, boolean sees) {
        boolean released = npc.phase() >= 2;
        boolean ranged = sees && dist >= NpcKind.SHOT_MIN && dist <= NpcKind.SHOT_MAX;
        // Sekkiseki nearby, or the dagger / cuffs / Negacion on it: no Cero, Bala or Lanza
        boolean spirit = !SpiritSense.sealed(npc) && !com.bleachmod.combat.CombatHooks.sealed(npc);
        return switch (npc.kind()) {
            case CAPTAIN_SOI_FON -> slot == 0 ? sees && dist <= NpcKind.STING_LUNGE
                    : raikobenPhase(npc) ? ranged && dist >= NpcKind.RAIKOBEN_MIN
                    : dist >= NpcKind.SHUNPO_STING_MIN && dist <= NpcKind.SHUNPO_STING_MAX;
            case CAPTAIN_BYAKUYA -> slot == 0
                    ? (released ? dist <= NpcKind.SHOT_MAX : sees && dist <= NpcKind.PETAL_RANGE)
                    : sees && dist <= NpcKind.BYAKURAI_LENGTH;
            case CAPTAIN_HITSUGAYA -> slot == 0 ? ranged : dist <= NpcKind.SENNEN_HYORO_RANGE;
            case CAPTAIN_KENPACHI -> slot == 0 ? sees && dist <= NpcKind.KENDO_CLEAVE_LENGTH - 1
                    : dist <= NpcKind.FLARE_RADIUS - 1 || npc.forcedSignature == 1;
            case CAPTAIN_YAMAMOTO -> slot == 0 ? sees && dist <= NpcKind.SHOT_MAX : dist <= NpcKind.ENNETSU_RANGE;
            case ESPADA_GRIMMJOW -> slot == 0 ? ranged && spirit
                    : released ? sees && dist <= NpcKind.DESGARRON_LENGTH
                    : npc.onGround() && dist >= NpcKind.RUSH_MIN && dist <= NpcKind.RUSH_MAX;
            case ESPADA_NNOITRA -> slot == 0 ? sees && dist >= NpcKind.CHAIN_AXE_MIN && dist <= NpcKind.CHAIN_AXE_LENGTH
                    : ranged && spirit;
            case ESPADA_ULQUIORRA -> slot == 0 ? ranged && spirit
                    : npc.phase() >= 3 ? ranged && spirit && dist >= NpcKind.LANZA_MIN : ranged;
            case ESPADA_STARRK -> slot == 0 ? ranged && spirit
                    : released && dist <= NpcKind.SHOT_MAX; // sealed: the counter step answers blows instead
            case PRIVARON_DORDONI -> slot == 0 ? sees && dist >= NpcKind.REMOLINO_MIN && dist <= NpcKind.REMOLINO_MAX
                    : dist >= NpcKind.UNICO_TIRO_MIN && dist <= NpcKind.UNICO_TIRO_MAX;
            case PRIVARON_CIRUCCI -> slot == 0 ? sees && dist >= NpcKind.GOLONDRINA_MIN && dist <= NpcKind.GOLONDRINA_MAX
                    : released ? sees && dist <= NpcKind.FEATHER_LENGTH : dist <= NpcKind.DISC_GUARD_RANGE;
            case PRIVARON_GANTENBAINNE -> slot == 0
                    ? npc.onGround() && dist >= NpcKind.DASH_MIN && dist <= NpcKind.DASH_MAX
                    : sees && dist <= (released ? NpcKind.DRAGON_FIST_LENGTH : NpcKind.DRAGON_FIST_LENGTH / 2);
            default -> false;
        };
    }

    /** Soi Fon below half health: her second signature is Jakuho Raikoben. */
    private static boolean raikobenPhase(NpcEntity npc) {
        return npc.getHealth() <= npc.getMaxHealth() * NpcKind.RAIKOBEN_BELOW;
    }

    /** Starts signature {@code slot} (its conditions already checked by {@link #fits}); returns its cooldown, or 0. */
    private static int launch(NpcEntity npc, int slot, LivingEntity target, ServerLevel level) {
        boolean released = npc.phase() >= 2;
        return switch (npc.kind()) {
            case CAPTAIN_SOI_FON -> slot == 0 ? nigeki(npc, target)
                    : raikobenPhase(npc) ? raikoben(npc, target, level) : shunpoSting(npc, target, level);
            case CAPTAIN_BYAKUYA -> slot == 0 ? (released ? kageyoshi(npc, target, level) : petalCone(npc, target)) : byakurai(npc, target);
            case CAPTAIN_HITSUGAYA -> slot == 0 ? iceDragon(npc, target) : sennenHyoro(npc, target, level);
            case CAPTAIN_KENPACHI -> slot == 0 ? kendoCleave(npc, target) : reiatsuFlare(npc, target);
            case CAPTAIN_YAMAMOTO -> slot == 0 ? taimatsu(npc, target) : ennetsuJigoku(npc, target, level);
            case ESPADA_GRIMMJOW -> slot == 0 ? granReyCero(npc, target, level)
                    : released ? desgarron(npc, target) : rushCombo(npc, target, level);
            case ESPADA_NNOITRA -> slot == 0 ? chainAxe(npc, target) : tongueCero(npc, target, level);
            case ESPADA_ULQUIORRA -> slot == 0 ? ulquiorraCero(npc, target, level)
                    : npc.phase() >= 3 ? lanza(npc, target, level) : luzDeLaLuna(npc, target);
            case ESPADA_STARRK -> slot == 0 ? (released ? metralleta(npc, target, level) : starrkCero(npc, target, level))
                    : released ? wolves(npc, target) : 0;
            case PRIVARON_DORDONI -> slot == 0 ? remolino(npc, target) : unicoTiro(npc, target, level);
            case PRIVARON_CIRUCCI -> slot == 0 ? golondrina(npc, target) : released ? alaCortadora(npc, target) : discGuard(npc, target);
            case PRIVARON_GANTENBAINNE -> slot == 0 ? unoDosCientos(npc, target, level) : rugirDelDragon(npc, target);
            default -> 0;
        };
    }

    /** A regular fighter's one unique attack (Design/MobAttacks.md section 3); returns its cooldown, or 0. */
    private static int startUnique(NpcEntity npc, LivingEntity target, double dist, boolean sees, ServerLevel level) {
        return switch (npc.kind()) {
            case ARRANCAR -> sees && dist >= NpcKind.SHOT_MIN && dist <= NpcKind.SHOT_MAX && !SpiritSense.sealed(npc)
                    ? balaVolley(npc, target) : 0;
            case JIDANBO -> dist <= NpcKind.JIDANBO_SLAM_REACH ? jidanboSlam(npc, target) : 0;
            case SOUL_REAPER -> sees && dist >= NpcKind.SHAKKAHO_MIN && dist <= NpcKind.SHAKKAHO_MAX ? shakkaho(npc, target) : 0;
            // Shinji: Hado 31 while sealed, a red Cero once the mask is on
            case VISORED_SHINJI -> npc.phase() >= 2
                    ? sees && dist >= NpcKind.SHOT_MIN && dist <= NpcKind.SHOT_MAX && !com.bleachmod.combat.CombatHooks.sealed(npc)
                            ? cero(npc, target, level, channel(npc, target, Anim.A_SPECIAL), false, NpcKind.MASK_CERO_MULT,
                                    NpcKind.MASK_CERO_COLOR, NpcKind.MASK_CERO_SIZE, NpcKind.MASK_CERO_COOLDOWN)
                            : 0
                    : sees && dist >= NpcKind.SHAKKAHO_MIN && dist <= NpcKind.SHAKKAHO_MAX ? shakkaho(npc, target) : 0;
            case XCUTION_GINJO -> sees && dist >= NpcKind.SHOT_MIN && dist <= NpcKind.GINJO_WAVE_RANGE ? bladeWave(npc, target) : 0;
            case QUINCY_WANDERER -> sees && dist >= NpcKind.SHOT_MIN && dist <= NpcKind.SHOT_MAX ? heiligVolley(npc, target) : 0;
            case PIT_MASTER -> sees && dist >= NpcKind.SHOT_MIN && dist <= NpcKind.SHOT_MAX && !SpiritSense.sealed(npc)
                    && !com.bleachmod.combat.CombatHooks.sealed(npc)
                    ? cero(npc, target, level, channel(npc, target, Anim.A_SPECIAL), false, NpcKind.PIT_CERO_MULT, NpcKind.PIT_CERO_COLOR,
                            NpcKind.PIT_CERO_SIZE, NpcKind.PIT_CERO_COOLDOWN)
                    : 0;
            default -> 0;
        };
    }

    // ------------------------------------------------------------------ move builders

    private static byte slotAnim(int slot) {
        return slot == 0 ? Anim.A_SPECIAL : Anim.A_SPECIAL2;
    }

    private static NpcEntity.Move quick(NpcEntity npc, LivingEntity target, byte anim) {
        return new NpcEntity.Move(npc, target, anim, NpcKind.QUICK_HIT, NpcKind.QUICK_LENGTH, false);
    }

    private static NpcEntity.Move heavy(NpcEntity npc, LivingEntity target, byte anim) {
        return new NpcEntity.Move(npc, target, anim, NpcKind.HEAVY_HIT, NpcKind.HEAVY_LENGTH, false);
    }

    private static NpcEntity.Move channel(NpcEntity npc, LivingEntity target, byte anim) {
        return new NpcEntity.Move(npc, target, anim, NpcKind.CHANNEL_HIT, NpcKind.CHANNEL_LENGTH, false);
    }

    /** A Motion move: no timed hit; its tick drives the body and lands the blow. */
    private static NpcEntity.Move motion(NpcEntity npc, LivingEntity target, byte anim, int length) {
        NpcEntity.Move m = new NpcEntity.Move(npc, target, anim, -1, length, false);
        m.motion = true;
        return m;
    }

    private static int begin(NpcEntity npc, NpcEntity.Move m, int cooldown) {
        npc.startMove(m, 0);
        return cooldown;
    }

    // ------------------------------------------------------------------ Soi Fon

    /** Nigeki Kessatsu: a lunging sting at where the target stood. The first leaves the crest; a second on the crest hits for triple. */
    private static int nigeki(NpcEntity npc, LivingEntity target) {
        NpcEntity.Move m = quick(npc, target, Anim.A_SPECIAL);
        m.hit = (n, l, mv) -> {
            Vec3 flat = flat(mv.aimDir);
            Vec3 start = n.position();
            Vec3 stop = mv.aimPoint.subtract(flat.scale(n.getBbWidth() * 0.5 + 0.7));
            Vec3 step = stop.subtract(start);
            if (step.horizontalDistance() > NpcKind.STING_LUNGE) step = flat.scale(NpcKind.STING_LUNGE);
            Vec3 dest = start.add(step.x, 0, step.z);
            if (n.isWithinHome(dest) && l.noCollision(n, n.getBoundingBox().move(dest.subtract(start)))) {
                fx(n, l, start.add(0, 1, 0), VfxKind.FLASH_STING, dest.subtract(start), 1f);
                n.teleportTo(dest.x, dest.y, dest.z);
            }
            CreatureSounds.play(n, CreatureSounds.Cue.FLASH_STEP);
            LivingEntity t = mv.target;
            if (horizontal(t.position(), mv.aimPoint) <= NpcKind.STING_RADIUS
                    && n.getAttackBoundingBox(MOB_REACH + NpcKind.STRIKE_GRACE + 0.5).intersects(t.getHitbox())) {
                sting(n, l, t);
            }
        };
        return begin(npc, m, NpcKind.STING_COOLDOWN);
    }

    /** Above half health: Shunpo behind where the target stood and sting from there (the same crest rule). */
    private static int shunpoSting(NpcEntity npc, LivingEntity target, ServerLevel level) {
        NpcEntity.Move m = quick(npc, target, Anim.A_SPECIAL);
        Vec3 look = target.getLookAngle();
        Vec3 back = new Vec3(-look.x, 0, -look.z);
        if (back.lengthSqr() < 1.0e-4) back = new Vec3(npc.getX() - target.getX(), 0, npc.getZ() - target.getZ());
        if (back.lengthSqr() < 1.0e-4) return 0;
        Vec3 dest = target.position().add(back.normalize().scale(NpcKind.SHUNPO_STING_BEHIND + npc.getBbWidth() * 0.5));
        if (!npc.isWithinHome(dest) || !level.noCollision(npc, npc.getBoundingBox().move(dest.subtract(npc.position())))) return 0;
        // She vanishes and appears behind at once; the sting then has its full Quick wind-up from there.
        Vec3 from = npc.position();
        fx(npc, level, from.add(0, 1, 0), VfxKind.SHUNPO, dest.subtract(from), 1f);
        npc.teleportTo(dest.x, dest.y, dest.z);
        npc.getNavigation().stop();
        fx(npc, level, dest.add(0, 1, 0), VfxKind.SHUNPO, dest.subtract(from), 1f);
        CreatureSounds.play(npc, CreatureSounds.Cue.FLASH_STEP);
        m.hit = (n, l, mv) -> {
            if (n.getAttackBoundingBox(MOB_REACH + NpcKind.STRIKE_GRACE).intersects(mv.target.getHitbox())) sting(n, l, mv.target);
        };
        return begin(npc, m, NpcKind.SHUNPO_STING_COOLDOWN);
    }

    private static void sting(NpcEntity npc, ServerLevel level, LivingEntity target) {
        long now = level.getGameTime();
        Long until = npc.marks.get(target.getId());
        Vec3 mid = target.getBoundingBox().getCenter();
        if (until != null && until > now) {
            npc.marks.remove(target.getId());
            hurt(npc, level, target, atk(npc, NpcKind.STING_MULT) * NpcKind.STING_MULTIPLIER);
            target.removeEffect(MobEffects.GLOWING);
            fx(npc, level, mid, VfxKind.HOMONKA_TRIGGER, Vec3.ZERO, 1f);
        } else {
            hurt(npc, level, target, atk(npc, NpcKind.STING_MULT));
            npc.marks.put(target.getId(), now + NpcKind.STING_MARK_TICKS);
            target.addEffect(new MobEffectInstance(MobEffects.GLOWING, NpcKind.STING_MARK_TICKS, 0), npc);
            fx(npc, level, mid, VfxKind.HOMONKA_MARK, Vec3.ZERO, 1f);
        }
        CreatureSounds.play(npc, target.getX(), target.getY(), target.getZ(), CreatureSounds.Cue.STING);
    }

    /** Jakuho Raikoben (below half health, rare): the missile at where the target stood; the recoil throws her back. */
    private static int raikoben(NpcEntity npc, LivingEntity target, ServerLevel level) {
        NpcEntity.Move m = channel(npc, target, Anim.A_SPECIAL2);
        Vec3 aim = aimFrom(hand(npc), m);
        fx(npc, level, hand(npc), VfxKind.RAIKOBEN_CHARGE, aim, 1.6f);
        CreatureSounds.play(npc, CreatureSounds.Cue.CERO_CHARGE_CUE);
        m.hit = (n, l, mv) -> {
            Vec3 from = hand(n);
            Vec3 dir = aimFrom(from, mv);
            BleachProjectile shot = Projectiles.shoot(n, ProjectileKind.RAIKOBEN_MISSILE, atk(n, NpcKind.RAIKOBEN_MULT), NpcKind.RAIKOBEN_SPEED, dir);
            if (shot != null) shot.setPos(from.x, from.y, from.z);
            fx(n, l, n.getEyePosition(), VfxKind.RAIKOBEN_LAUNCH, dir, 1f);
            HollowMoves.fling(n, new Vec3(-dir.x * NpcKind.RAIKOBEN_RECOIL, 0.35, -dir.z * NpcKind.RAIKOBEN_RECOIL));
            CreatureSounds.play(n, CreatureSounds.Cue.BLAST);
        };
        return begin(npc, m, NpcKind.RAIKOBEN_COOLDOWN);
    }

    // ------------------------------------------------------------------ Byakuya

    /** Senbonzakura (sealed): the petal cone along the line he aimed. */
    private static int petalCone(NpcEntity npc, LivingEntity target) {
        NpcEntity.Move m = heavy(npc, target, Anim.A_SPECIAL);
        m.hit = (n, l, mv) -> {
            Vec3 from = n.getEyePosition();
            fx(n, l, hand(n), VfxKind.PETAL_CONE, mv.aimDir.scale(NpcKind.PETAL_RANGE), 1f);
            for (LivingEntity e : coneVictims(n, from, mv.aimDir, NpcKind.PETAL_RANGE, NpcKind.PETAL_HALF_ANGLE)) {
                hurt(n, l, e, atk(n, NpcKind.PETAL_MULT));
            }
            CreatureSounds.play(n, CreatureSounds.Cue.PETAL_CONE);
        };
        return begin(npc, m, NpcKind.PETAL_COOLDOWN);
    }

    /** Senbonzakura Kageyoshi (released): a petal storm forms where the target stood and follows it. */
    private static int kageyoshi(NpcEntity npc, LivingEntity target, ServerLevel level) {
        NpcEntity.Move m = channel(npc, target, Anim.A_SPECIAL);
        m.hit = (n, l, mv) -> {
            n.hazards.add(new Hazard(Hazard.Type.DAMAGE, mv.aimPoint, NpcKind.PETAL_STORM_RADIUS, NpcKind.PETAL_STORM_SPEED,
                    NpcKind.PETAL_STORM_DAMAGE, NpcKind.PETAL_STORM_TICKS, VfxKind.PETAL_STORM, NpcKind.PETAL_STORM_PULSE,
                    (float) (NpcKind.PETAL_STORM_RADIUS / 2.5)));
            CreatureSounds.play(n, CreatureSounds.Cue.PETAL_STORM);
        };
        return begin(npc, m, NpcKind.PETAL_STORM_COOLDOWN);
    }

    /** Hado 4 Byakurai: a pale lightning lance from two fingers, along the line he aimed. */
    private static int byakurai(NpcEntity npc, LivingEntity target) {
        NpcEntity.Move m = quick(npc, target, Anim.A_SPECIAL2);
        m.hit = (n, l, mv) -> {
            Vec3 from = hand(n);
            Vec3 dir = aimFrom(from, mv);
            fx(n, l, from, VfxKind.BOSS_BYAKURAI, dir.scale(NpcKind.BYAKURAI_LENGTH), 1f);
            for (LivingEntity e : lineVictims(n, from, dir, NpcKind.BYAKURAI_LENGTH, NpcKind.BYAKURAI_WIDTH)) {
                hurt(n, l, e, atk(n, NpcKind.BYAKURAI_MULT));
            }
            TerrainMarks.byakurai(l, n, from, dir, NpcKind.BYAKURAI_LENGTH);
            CreatureSounds.play(n, CreatureSounds.Cue.STING);
        };
        return begin(npc, m, NpcKind.BYAKURAI_COOLDOWN);
    }

    // ------------------------------------------------------------------ Hitsugaya

    /** Hyorinmaru's ice dragon (sealed) / Ryusenka (released), launched along the line he aimed. */
    private static int iceDragon(NpcEntity npc, LivingEntity target) {
        NpcEntity.Move m = heavy(npc, target, Anim.A_SPECIAL);
        m.hit = (n, l, mv) -> {
            boolean released = n.phase() >= 2;
            Vec3 from = hand(n);
            BleachProjectile shot = Projectiles.shoot(n, released ? ProjectileKind.RYUSENKA : ProjectileKind.ICE_DRAGON,
                    atk(n, released ? NpcKind.RYUSENKA_MULT : NpcKind.ICE_DRAGON_MULT), NpcKind.ICE_DRAGON_SPEED, aimFrom(from, mv));
            if (shot != null) shot.setPos(from.x, from.y, from.z);
            CreatureSounds.play(n, CreatureSounds.Cue.ICE_DRAGON);
        };
        return begin(npc, m, NpcKind.ICE_DRAGON_COOLDOWN);
    }

    /** Sennen Hyoro: ice pillars rise in a ring round where the target stood and close in. */
    private static int sennenHyoro(NpcEntity npc, LivingEntity target, ServerLevel level) {
        NpcEntity.Move m = channel(npc, target, Anim.A_SPECIAL2);
        // One call: the effect draws the ring now and the pillars closing at the Channel hit tick.
        fx(npc, level, m.aimPoint, VfxKind.BOSS_SENNEN_HYORO, Vec3.ZERO, (float) (NpcKind.SENNEN_HYORO_RADIUS / 5));
        CreatureSounds.play(npc, m.aimPoint.x, m.aimPoint.y, m.aimPoint.z, CreatureSounds.Cue.FROST);
        m.hit = (n, l, mv) -> {
            for (LivingEntity e : areaVictims(n, mv.aimPoint, NpcKind.SENNEN_HYORO_RADIUS, 3)) {
                hurt(n, l, e, atk(n, NpcKind.SENNEN_HYORO_MULT));
                e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, NpcKind.SENNEN_HYORO_SLOW_TICKS, 2), n);
            }
            CreatureSounds.play(n, mv.aimPoint.x, mv.aimPoint.y, mv.aimPoint.z, CreatureSounds.Cue.ICE_DRAGON);
            TerrainMarks.sennenHyoro(l, n, mv.aimPoint, NpcKind.SENNEN_HYORO_RADIUS);
        };
        return begin(npc, m, NpcKind.SENNEN_HYORO_COOLDOWN);
    }

    // ------------------------------------------------------------------ Kenpachi

    /** Two-handed strike: both hands on the hilt, straight down; the ground splits along the line he aimed. */
    private static int kendoCleave(NpcEntity npc, LivingEntity target) {
        NpcEntity.Move m = heavy(npc, target, Anim.A_SPECIAL);
        m.hit = (n, l, mv) -> {
            Vec3 dir = flat(mv.aimDir);
            Vec3 from = n.position().add(0, 0.6, 0);
            fx(n, l, n.position().add(dir.scale(n.getBbWidth() * 0.5 + 0.5)), VfxKind.BOSS_KENDO_CLEAVE, dir.scale(NpcKind.KENDO_CLEAVE_LENGTH), 1f);
            for (LivingEntity e : lineVictims(n, from, dir, NpcKind.KENDO_CLEAVE_LENGTH, NpcKind.KENDO_CLEAVE_WIDTH)) {
                hurt(n, l, e, atk(n, NpcKind.KENDO_CLEAVE_MULT));
            }
            TerrainMarks.kendoCleave(l, n, dir, n.getBbWidth() * 0.5 + 0.5, NpcKind.KENDO_CLEAVE_LENGTH);
            CreatureSounds.play(n, CreatureSounds.Cue.HEAVY_BLADE);
        };
        return begin(npc, m, NpcKind.KENDO_CLEAVE_COOLDOWN);
    }

    /** Reiatsu flare: his pressure erupts; everyone near is thrown back and slowed. */
    private static int reiatsuFlare(NpcEntity npc, LivingEntity target) {
        NpcEntity.Move m = channel(npc, target, Anim.A_SPECIAL2);
        m.hit = (n, l, mv) -> {
            Vec3 c = n.position();
            fx(n, l, c, VfxKind.BOSS_REIATSU_FLARE, Vec3.ZERO, (float) (NpcKind.FLARE_RADIUS / 7));
            for (LivingEntity e : areaVictims(n, c, NpcKind.FLARE_RADIUS, 3)) {
                hurt(n, l, e, atk(n, NpcKind.FLARE_MULT));
                Vec3 away = new Vec3(e.getX() - c.x, 0, e.getZ() - c.z);
                if (away.lengthSqr() > 1.0e-4) HollowMoves.fling(e, away.normalize().scale(NpcKind.FLARE_KNOCKBACK).add(0, 0.45, 0));
                e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, NpcKind.FLARE_SLOW_TICKS, 1), n);
            }
            CreatureSounds.play(n, CreatureSounds.Cue.ESPADA_NOTICE);
        };
        return begin(npc, m, NpcKind.FLARE_COOLDOWN);
    }

    // ------------------------------------------------------------------ Yamamoto

    /** Taimatsu: three waves of fire in a fan along the line he aimed. */
    private static int taimatsu(NpcEntity npc, LivingEntity target) {
        NpcEntity.Move m = heavy(npc, target, Anim.A_SPECIAL);
        m.hit = (n, l, mv) -> {
            Vec3 from = hand(n);
            Vec3 aim = aimFrom(from, mv);
            for (int i = -1; i <= 1; i++) {
                BleachProjectile wave = Projectiles.shoot(n, ProjectileKind.FLAME_WAVE, atk(n, NpcKind.TAIMATSU_MULT), NpcKind.TAIMATSU_SPEED,
                        aim.yRot((float) Math.toRadians(NpcKind.TAIMATSU_SPREAD * i)));
                if (wave != null) wave.setPos(from.x, from.y, from.z);
            }
            CreatureSounds.play(n, CreatureSounds.Cue.FLAME_WAVE);
        };
        return begin(npc, m, NpcKind.TAIMATSU_COOLDOWN);
    }

    /** Ennetsu Jigoku: five circles marked round the target; a second later a pillar of fire rises from each. */
    private static int ennetsuJigoku(NpcEntity npc, LivingEntity target, ServerLevel level) {
        NpcEntity.Move m = channel(npc, target, Anim.A_SPECIAL2);
        m.points.add(m.aimPoint);
        double turn = npc.getRandom().nextDouble() * Math.PI * 2;
        for (int i = 1; i < NpcKind.ENNETSU_CIRCLES; i++) {
            double a = turn + Math.PI * 2 * i / (NpcKind.ENNETSU_CIRCLES - 1);
            m.points.add(m.aimPoint.add(Math.cos(a) * NpcKind.ENNETSU_RING, 0, Math.sin(a) * NpcKind.ENNETSU_RING));
        }
        for (Vec3 p : m.points) {
            // One call each: the effect marks the circle now and raises the pillar at the Channel hit tick.
            fx(npc, level, p, VfxKind.BOSS_FLAME_PILLAR, Vec3.ZERO, (float) (NpcKind.ENNETSU_RADIUS / 1.5));
        }
        CreatureSounds.play(npc, CreatureSounds.Cue.FLAME_WAVE);
        m.hit = (n, l, mv) -> {
            Set<LivingEntity> hit = new LinkedHashSet<>();
            for (Vec3 p : mv.points) hit.addAll(areaVictims(n, p, NpcKind.ENNETSU_RADIUS, 4));
            for (LivingEntity e : hit) {
                hurt(n, l, e, atk(n, NpcKind.ENNETSU_MULT));
                e.igniteForSeconds(NpcKind.ENNETSU_BURN_SECONDS);
                HollowMoves.fling(e, new Vec3(0, 0.6, 0));
            }
            for (Vec3 p : mv.points) TerrainMarks.ennetsuPillar(l, n, p);
            CreatureSounds.play(n, mv.aimPoint.x, mv.aimPoint.y, mv.aimPoint.z, CreatureSounds.Cue.FLAME_WAVE);
        };
        return begin(npc, m, NpcKind.ENNETSU_COOLDOWN);
    }

    // ------------------------------------------------------------------ Grimmjow

    /** Gran Rey Cero: cuts his palm, a blue Gran Rey Cero from it. */
    private static int granReyCero(NpcEntity npc, LivingEntity target, ServerLevel level) {
        NpcEntity.Move m = channel(npc, target, Anim.A_SPECIAL);
        Vec3 palm = hand(npc);
        Projectiles.granReyCeroCharge(level, npc, palm, aimFrom(palm, m), NpcKind.CHANNEL_HIT, NpcKind.GRAN_REY_COLOR, NpcKind.GRAN_REY_SIZE,
                p -> SpiritSense.perceives(p, npc));
        CreatureSounds.play(npc, npc.getX(), npc.getY(), npc.getZ(), CreatureSounds.Cue.CERO_CHARGE_CUE, 1.5f, 1f);
        m.hit = (n, l, mv) -> {
            Vec3 from = hand(n);
            if (Projectiles.shootGranReyCero(n, from, aimFrom(from, mv), atk(n, NpcKind.GRAN_REY_MULT), NpcKind.GRAN_REY_COLOR,
                    NpcKind.GRAN_REY_SIZE) != null) CreatureSounds.play(n, CreatureSounds.Cue.CERO_FIRE_CUE);
        };
        return begin(npc, m, NpcKind.GRAN_REY_COOLDOWN);
    }

    /** Sealed: flash step in at where the target stood and four fast blows if it is still there. */
    private static int rushCombo(NpcEntity npc, LivingEntity target, ServerLevel level) {
        NpcEntity.Move m = motion(npc, target, Anim.A_SPECIAL2, NpcKind.MOTION_LENGTH + NpcKind.RUSH_BLOWS * NpcKind.RUSH_BLOW_EVERY);
        fx(npc, level, npc.position().add(0, 1, 0), VfxKind.SHUNPO, flat(m.aimDir), 1f);
        CreatureSounds.play(npc, CreatureSounds.Cue.FLASH_STEP);
        m.tick = (n, l, mv) -> flurry(n, l, mv, NpcKind.RUSH_SPEED, NpcKind.RUSH_BLOWS, NpcKind.RUSH_BLOW_EVERY,
                NpcKind.RUSH_BLOW_MULT, VfxKind.SLASH, CreatureSounds.Cue.PUNCH);
        return begin(npc, m, NpcKind.RUSH_COOLDOWN);
    }

    /** Released: Desgarron, five claw blades of light along the line he aimed. */
    private static int desgarron(NpcEntity npc, LivingEntity target) {
        NpcEntity.Move m = heavy(npc, target, Anim.A_SPECIAL2);
        m.hit = (n, l, mv) -> {
            Vec3 from = hand(n);
            Vec3 aim = aimFrom(from, mv);
            fx(n, l, from, VfxKind.BOSS_DESGARRON, aim.scale(NpcKind.DESGARRON_LENGTH), 1f);
            Set<LivingEntity> hit = new LinkedHashSet<>();
            int half = NpcKind.DESGARRON_BLADES / 2;
            for (int i = -half; i <= half; i++) {
                hit.addAll(lineVictims(n, from, aim.yRot((float) Math.toRadians(NpcKind.DESGARRON_SPREAD * i)),
                        NpcKind.DESGARRON_LENGTH, NpcKind.DESGARRON_WIDTH));
            }
            for (LivingEntity e : hit) hurt(n, l, e, atk(n, NpcKind.DESGARRON_MULT));
            TerrainMarks.desgarron(l, n, aim, n.getBbWidth() * 0.5 + 0.5, NpcKind.DESGARRON_LENGTH, NpcKind.DESGARRON_BLADES,
                    NpcKind.DESGARRON_SPREAD);
            CreatureSounds.play(n, CreatureSounds.Cue.DESGARRON);
        };
        return begin(npc, m, NpcKind.DESGARRON_COOLDOWN);
    }

    // ------------------------------------------------------------------ Nnoitra

    /** Santa Teresa thrown on its chain along the line he aimed, and wrenched back: what it cuts is dragged in. */
    private static int chainAxe(NpcEntity npc, LivingEntity target) {
        NpcEntity.Move m = heavy(npc, target, Anim.A_SPECIAL);
        m.hit = (n, l, mv) -> {
            Vec3 from = hand(n);
            Vec3 dir = aimFrom(from, mv);
            fx(n, l, from, VfxKind.BOSS_CHAIN_AXE, dir.scale(NpcKind.CHAIN_AXE_LENGTH), 1f);
            for (LivingEntity e : lineVictims(n, from, dir, NpcKind.CHAIN_AXE_LENGTH, NpcKind.CHAIN_AXE_WIDTH)) {
                if (hurt(n, l, e, atk(n, NpcKind.CHAIN_AXE_MULT))) {
                    Vec3 in = new Vec3(n.getX() - e.getX(), 0, n.getZ() - e.getZ());
                    if (in.lengthSqr() > 1.0e-4) HollowMoves.fling(e, in.normalize().scale(NpcKind.CHAIN_AXE_PULL).add(0, 0.2, 0));
                }
            }
            CreatureSounds.play(n, CreatureSounds.Cue.CHAIN_AXE);
        };
        return begin(npc, m, NpcKind.CHAIN_AXE_COOLDOWN);
    }

    /** A gold Cero from the tip of his tongue. */
    private static int tongueCero(NpcEntity npc, LivingEntity target, ServerLevel level) {
        return cero(npc, target, level, channel(npc, target, Anim.A_SPECIAL2), true, NpcKind.TONGUE_CERO_MULT,
                NpcKind.TONGUE_CERO_COLOR, NpcKind.TONGUE_CERO_SIZE, NpcKind.TONGUE_CERO_COOLDOWN);
    }

    // ------------------------------------------------------------------ Ulquiorra

    /** A green Cero from the fingertip; in Segunda Etapa the black Cero Oscuras. */
    private static int ulquiorraCero(NpcEntity npc, LivingEntity target, ServerLevel level) {
        boolean oscuras = npc.phase() >= 3;
        return cero(npc, target, level, channel(npc, target, Anim.A_SPECIAL), false,
                oscuras ? NpcKind.OSCURAS_MULT : NpcKind.ULQ_CERO_MULT, oscuras ? NpcKind.OSCURAS_COLOR : NpcKind.ULQ_CERO_COLOR,
                oscuras ? NpcKind.OSCURAS_SIZE : NpcKind.ULQ_CERO_SIZE, NpcKind.ULQ_CERO_COOLDOWN);
    }

    /** Luz de la Luna: a green javelin formed in the hand and thrown (three when released). */
    private static int luzDeLaLuna(NpcEntity npc, LivingEntity target) {
        NpcEntity.Move m = heavy(npc, target, Anim.A_SPECIAL2);
        m.hit = (n, l, mv) -> {
            int count = n.phase() >= 2 ? NpcKind.JAVELINS_RELEASED : 1;
            Vec3 from = hand(n);
            Vec3 aim = aimFrom(from, mv);
            for (int i = 0; i < count; i++) {
                Vec3 dir = aim.yRot((float) Math.toRadians((i - (count - 1) / 2.0) * NpcKind.JAVELIN_SPREAD));
                BleachProjectile shot = Projectiles.shoot(n, ProjectileKind.LUZ_DE_LA_LUNA, atk(n, NpcKind.JAVELIN_MULT), NpcKind.JAVELIN_SPEED, dir);
                if (shot != null) shot.setPos(from.x, from.y, from.z);
            }
            CreatureSounds.play(n, CreatureSounds.Cue.JAVELIN);
        };
        return begin(npc, m, NpcKind.JAVELIN_COOLDOWN);
    }

    /**
     * Lanza del Relampago (Segunda Etapa): the lance forms (a glow gathers in the hand and where it will land), is thrown
     * at the hit tick and blows up where the target stood when he took aim: a gated blast (no vanilla block damage) and
     * the mod's own crater ({@link TerrainMarks#lanza}, under its switches and mob griefing).
     */
    private static int lanza(NpcEntity npc, LivingEntity target, ServerLevel level) {
        Vec3 spot = target.position();
        double reach = hand(npc).distanceTo(spot);
        int flight = Math.max(2, (int) Math.ceil(reach / NpcKind.LANZA_SPEED));
        NpcEntity.Move m = new NpcEntity.Move(npc, target, Anim.A_SPECIAL2, NpcKind.CHANNEL_HIT,
                Math.max(NpcKind.CHANNEL_LENGTH, NpcKind.CHANNEL_HIT + flight + 2), false);
        fx(npc, level, hand(npc), VfxKind.CERO_CHARGE, spot.subtract(hand(npc)), NpcKind.LANZA_HAND_GLOW, NpcKind.ULQ_CERO_COLOR);
        fx(npc, level, spot.add(0, 0.2, 0), VfxKind.CERO_CHARGE, Vec3.ZERO, NpcKind.LANZA_SPOT_GLOW, NpcKind.ULQ_CERO_COLOR);
        CreatureSounds.play(npc, npc.getX(), npc.getY(), npc.getZ(), CreatureSounds.Cue.CERO_CHARGE_CUE, 1.5f, 0.8f);
        m.hit = (n, l, mv) -> CreatureSounds.play(n, CreatureSounds.Cue.JAVELIN); // thrown
        m.tick = (n, l, mv) -> {
            if (mv.age == NpcKind.CHANNEL_HIT + flight) {
                // BOSS_LANZA is the landing: the lance, the dome and the column, where it lands.
                fx(n, l, spot, VfxKind.BOSS_LANZA, spot.subtract(hand(n)), (float) (NpcKind.LANZA_RADIUS / 6), NpcKind.ULQ_CERO_COLOR);
                gatedBlast(n, l, spot.add(0, 0.5, 0), NpcKind.LANZA_RADIUS);
                TerrainMarks.lanza(l, n, spot);
            }
        };
        return begin(npc, m, NpcKind.LANZA_COOLDOWN);
    }

    // ------------------------------------------------------------------ Starrk

    /** Sealed: a Cero fired without a stance (Quick). */
    private static int starrkCero(NpcEntity npc, LivingEntity target, ServerLevel level) {
        return cero(npc, target, level, quick(npc, target, Anim.A_SPECIAL), false, NpcKind.STARRK_CERO_MULT,
                NpcKind.STARRK_CERO_COLOR, NpcKind.STARRK_CERO_SIZE, NpcKind.STARRK_CERO_COOLDOWN);
    }

    /** Released: Cero Metralleta, a stream of ten small Ceros that follows the target loosely. */
    private static int metralleta(NpcEntity npc, LivingEntity target, ServerLevel level) {
        int length = NpcKind.CHANNEL_HIT + NpcKind.METRALLETA_SHOTS * NpcKind.METRALLETA_EVERY + 4;
        NpcEntity.Move m = new NpcEntity.Move(npc, target, Anim.A_SPECIAL, NpcKind.CHANNEL_HIT, length, false);
        Vec3 muzzle = hand(npc);
        Projectiles.ceroCharge(level, npc, muzzle, aimFrom(muzzle, m), NpcKind.CHANNEL_HIT, NpcKind.STARRK_CERO_COLOR,
                NpcKind.METRALLETA_SIZE, p -> SpiritSense.perceives(p, npc));
        CreatureSounds.play(npc, npc.getX(), npc.getY(), npc.getZ(), CreatureSounds.Cue.CERO_CHARGE_CUE, 1.5f, 1.2f);
        m.tick = (n, l, mv) -> {
            if (mv.age < NpcKind.CHANNEL_HIT || (mv.age - NpcKind.CHANNEL_HIT) % NpcKind.METRALLETA_EVERY != 0) return;
            if (mv.count >= NpcKind.METRALLETA_SHOTS) {
                mv.done = true;
                return;
            }
            Vec3 from = hand(n);
            Vec3 dir = mv.target.getBoundingBox().getCenter().subtract(from).normalize().add(n.getRandom().nextGaussian() * 0.05,
                    n.getRandom().nextGaussian() * 0.05, n.getRandom().nextGaussian() * 0.05);
            BleachProjectile shot = Projectiles.shootCero(n, from, dir, NpcKind.METRALLETA_DAMAGE, NpcKind.STARRK_CERO_COLOR, NpcKind.METRALLETA_SIZE);
            if (shot != null) shot.setCrater(com.bleachmod.combat.CombatStats.CERO_CRATER_METRALLETA); // a pock-mark, not a full crater
            if (shot != null && mv.count % 2 == 0) CreatureSounds.play(n, CreatureSounds.Cue.METRALLETA); // every other shot
            mv.count++;
        };
        return begin(npc, m, NpcKind.METRALLETA_COOLDOWN);
    }

    /**
     * Sealed Starrk struck by a blow: the counter step. He sidesteps and answers with a point-blank Cero (Quick). Called
     * by {@link EspadaEntity#hurtServer}; true if he stepped.
     */
    static boolean counterStep(NpcEntity npc, LivingEntity attacker, ServerLevel level) {
        if (npc.phase() >= 2 || npc.sigCooldown[1] > 0 || npc.getTarget() != attacker || SpiritSense.sealed(npc)) return false;
        if (npc.move != null && !npc.move.mobile) return false; // mid-signature: no time to step
        if (!dodge(npc, attacker, level)) return false;
        npc.cancelMove();
        NpcEntity.Move m = quick(npc, attacker, Anim.A_SPECIAL2);
        cero(npc, attacker, level, m, false, NpcKind.STARRK_CERO_MULT, NpcKind.STARRK_CERO_COLOR, NpcKind.STARRK_CERO_SIZE, 0);
        used(npc, 1, NpcKind.COUNTER_COOLDOWN);
        return true;
    }

    /** Released: Los Lobos, three wolves of blue fire that chase the target and burst. */
    private static int wolves(NpcEntity npc, LivingEntity target) {
        NpcEntity.Move m = channel(npc, target, Anim.A_SPECIAL2);
        CreatureSounds.play(npc, CreatureSounds.Cue.CERO_WOLVES);
        m.hit = (n, l, mv) -> {
            for (int i = 0; i < NpcKind.WOLVES; i++) {
                Vec3 at = n.position().add(n.getRandom().nextGaussian(), 0.3, n.getRandom().nextGaussian());
                n.hazards.add(new Hazard(Hazard.Type.WOLF, at, NpcKind.WOLF_RADIUS, NpcKind.WOLF_SPEED + 0.05 * i, NpcKind.WOLF_DAMAGE,
                        NpcKind.WOLF_TICKS, VfxKind.BOSS_WOLF, NpcKind.WOLF_FX_EVERY, 1f));
            }
        };
        return begin(npc, m, NpcKind.WOLF_COOLDOWN);
    }

    // ------------------------------------------------------------------ Dordoni

    /** Remolino: a cyclone (two when released) that drifts at the target, lifts and throws. */
    private static int remolino(NpcEntity npc, LivingEntity target) {
        NpcEntity.Move m = heavy(npc, target, Anim.A_SPECIAL);
        m.hit = (n, l, mv) -> {
            int count = n.phase() >= 2 ? 2 : 1;
            for (int i = 0; i < count; i++) {
                double turn = count == 1 ? 0 : (i == 0 ? -NpcKind.CYCLONE_FAN : NpcKind.CYCLONE_FAN);
                Vec3 dir = flat(mv.aimDir).yRot((float) Math.toRadians(turn));
                n.hazards.add(new Hazard(Hazard.Type.CYCLONE, n.position().add(dir.scale(2)), NpcKind.CYCLONE_RADIUS, NpcKind.CYCLONE_SPEED,
                        atk(n, NpcKind.CYCLONE_MULT), NpcKind.CYCLONE_TICKS, VfxKind.BOSS_CYCLONE, NpcKind.CYCLONE_FX_EVERY, 1f));
            }
            CreatureSounds.play(n, CreatureSounds.Cue.REMOLINO);
        };
        return begin(npc, m, NpcKind.REMOLINO_COOLDOWN);
    }

    /** Unico Tiro: a spinning flying kick straight through where the target stood. */
    private static int unicoTiro(NpcEntity npc, LivingEntity target, ServerLevel level) {
        NpcEntity.Move m = motion(npc, target, Anim.A_SPECIAL2, NpcKind.MOTION_LENGTH);
        Vec3 dir = flat(m.aimDir);
        double travel = horizontal(npc.position(), m.aimPoint) + 3;
        fx(npc, level, npc.position().add(0, 1, 0), VfxKind.BOSS_SPIN_KICK, dir.scale(travel), 1f);
        CreatureSounds.play(npc, CreatureSounds.Cue.DASH);
        m.tick = (n, l, mv) -> {
            n.setDeltaMovement(dir.x * NpcKind.UNICO_TIRO_SPEED, mv.age == 1 ? 0.25 : n.getDeltaMovement().y, dir.z * NpcKind.UNICO_TIRO_SPEED);
            for (LivingEntity e : victims(n, n.getBoundingBox().inflate(0.6))) {
                if (!mv.struck.add(e.getId())) continue;
                if (hurt(n, l, e, atk(n, NpcKind.UNICO_TIRO_MULT))) {
                    HollowMoves.fling(e, dir.scale(NpcKind.UNICO_TIRO_KNOCKBACK).add(0, 0.4, 0));
                    fx(n, l, e.getBoundingBox().getCenter(), VfxKind.SLASH, dir, 1f);
                    CreatureSounds.play(n, e.getX(), e.getY(), e.getZ(), CreatureSounds.Cue.KICK);
                }
            }
            if (mv.age * NpcKind.UNICO_TIRO_SPEED >= travel || (mv.age > 2 && n.horizontalCollision)) {
                mv.done = true;
                n.setDeltaMovement(n.getDeltaMovement().multiply(0.2, 1, 0.2));
            }
        };
        return begin(npc, m, NpcKind.UNICO_TIRO_COOLDOWN);
    }

    // ------------------------------------------------------------------ Cirucci

    /** Golondrina: the disc blade out on its cord along the line she aimed, and back. */
    private static int golondrina(NpcEntity npc, LivingEntity target) {
        NpcEntity.Move m = heavy(npc, target, Anim.A_SPECIAL);
        m.hit = (n, l, mv) -> {
            Vec3 from = hand(n);
            Hazard h = new Hazard(Hazard.Type.DISC, from, NpcKind.DISC_RADIUS, NpcKind.DISC_SPEED, atk(n, NpcKind.DISC_MULT),
                    NpcKind.DISC_OUT_TICKS * 4, VfxKind.BOSS_DISC, NpcKind.DISC_FX_EVERY, 1f);
            h.dir = aimFrom(from, mv);
            h.outTicks = NpcKind.DISC_OUT_TICKS;
            n.hazards.add(h);
            CreatureSounds.play(n, CreatureSounds.Cue.DISC);
        };
        return begin(npc, m, NpcKind.GOLONDRINA_COOLDOWN);
    }

    /** Sealed: the disc circles her for three seconds and cuts whoever comes near. */
    private static int discGuard(NpcEntity npc, LivingEntity target) {
        NpcEntity.Move m = channel(npc, target, Anim.A_SPECIAL2);
        m.hit = (n, l, mv) -> {
            Hazard h = new Hazard(Hazard.Type.ORBIT, n.position(), NpcKind.DISC_RADIUS, 0, atk(n, NpcKind.DISC_GUARD_MULT),
                    NpcKind.DISC_GUARD_TICKS, VfxKind.BOSS_DISC, NpcKind.DISC_FX_EVERY, 1f);
            n.hazards.add(h);
            CreatureSounds.play(n, CreatureSounds.Cue.DISC);
        };
        return begin(npc, m, NpcKind.DISC_GUARD_COOLDOWN);
    }

    /** Released: Ala Cortadora, a fan of nine feather blades along the line she aimed. */
    private static int alaCortadora(NpcEntity npc, LivingEntity target) {
        NpcEntity.Move m = heavy(npc, target, Anim.A_SPECIAL2);
        m.hit = (n, l, mv) -> {
            Vec3 from = n.getEyePosition().add(0, -0.3, 0);
            Vec3 aim = aimFrom(from, mv);
            fx(n, l, from, VfxKind.BOSS_FEATHER_FAN, aim.scale(NpcKind.FEATHER_LENGTH), 1f);
            Set<LivingEntity> hit = new LinkedHashSet<>();
            for (int i = 0; i < NpcKind.FEATHERS; i++) {
                double a = -NpcKind.FEATHER_HALF_ANGLE + 2 * NpcKind.FEATHER_HALF_ANGLE * i / (NpcKind.FEATHERS - 1);
                hit.addAll(lineVictims(n, from, aim.yRot((float) Math.toRadians(a)), NpcKind.FEATHER_LENGTH, NpcKind.FEATHER_WIDTH));
            }
            for (LivingEntity e : hit) hurt(n, l, e, atk(n, NpcKind.FEATHER_MULT));
            CreatureSounds.play(n, CreatureSounds.Cue.FEATHERS);
        };
        return begin(npc, m, NpcKind.FEATHER_COOLDOWN);
    }

    // ------------------------------------------------------------------ Gantenbainne

    /** Uno Dos Cientos: a dash in at where the target stood and a hundred punches if it is still there. */
    private static int unoDosCientos(NpcEntity npc, LivingEntity target, ServerLevel level) {
        NpcEntity.Move m = motion(npc, target, Anim.A_SPECIAL, NpcKind.MOTION_LENGTH + NpcKind.UNO_DOS_PUNCHES * NpcKind.UNO_DOS_EVERY);
        fx(npc, level, npc.position().add(0, 1, 0), VfxKind.SHUNPO, flat(m.aimDir), 1f);
        CreatureSounds.play(npc, CreatureSounds.Cue.DASH);
        m.tick = (n, l, mv) -> flurry(n, l, mv, NpcKind.DASH_SPEED, NpcKind.UNO_DOS_PUNCHES, NpcKind.UNO_DOS_EVERY,
                NpcKind.UNO_DOS_PUNCH_MULT, VfxKind.BOSS_PUNCH_FLURRY, CreatureSounds.Cue.PUNCH);
        return begin(npc, m, NpcKind.UNO_DOS_COOLDOWN);
    }

    /** Rugir del Dragon: a dragon-headed beam of force along the punch he aimed (half size while sealed). */
    private static int rugirDelDragon(NpcEntity npc, LivingEntity target) {
        NpcEntity.Move m = channel(npc, target, Anim.A_SPECIAL2);
        m.hit = (n, l, mv) -> {
            boolean released = n.phase() >= 2;
            double length = released ? NpcKind.DRAGON_FIST_LENGTH : NpcKind.DRAGON_FIST_LENGTH / 2;
            double width = released ? NpcKind.DRAGON_FIST_WIDTH : NpcKind.DRAGON_FIST_WIDTH / 2;
            Vec3 from = hand(n);
            Vec3 dir = aimFrom(from, mv);
            fx(n, l, from, VfxKind.BOSS_DRAGON_FIST, dir.scale(length), released ? 1f : 0.5f);
            for (LivingEntity e : lineVictims(n, from, dir, length, width)) {
                hurt(n, l, e, atk(n, released ? NpcKind.DRAGON_FIST_MULT : NpcKind.DRAGON_FIST_SEALED_MULT));
            }
            TerrainMarks.dragonFist(l, n, from, dir, length, released);
            CreatureSounds.play(n, CreatureSounds.Cue.DRAGON_FIST);
        };
        return begin(npc, m, NpcKind.DRAGON_FIST_COOLDOWN);
    }

    // ------------------------------------------------------------------ regular fighters

    /** Arrancar: Bala Volley, three Bala punched out one after another at the target. */
    private static int balaVolley(NpcEntity npc, LivingEntity target) {
        int length = NpcKind.QUICK_HIT + NpcKind.BALA_SHOTS * NpcKind.BALA_EVERY;
        NpcEntity.Move m = new NpcEntity.Move(npc, target, Anim.A_SPECIAL, NpcKind.QUICK_HIT, length, false);
        m.tick = (n, l, mv) -> {
            if (mv.age < NpcKind.QUICK_HIT || (mv.age - NpcKind.QUICK_HIT) % NpcKind.BALA_EVERY != 0 || mv.count >= NpcKind.BALA_SHOTS) return;
            BleachProjectile shot = Projectiles.shootAt(n, ProjectileKind.BALA, NpcKind.BALA_DAMAGE, NpcKind.BALA_SPEED, mv.target);
            if (shot != null) {
                Vec3 from = hand(n);
                shot.setPos(from.x, from.y, from.z);
            }
            CreatureSounds.play(n, CreatureSounds.Cue.BALA);
            mv.count++;
        };
        return begin(npc, m, NpcKind.BALA_COOLDOWN);
    }

    /** Jidanbo: Banzai Jidanda Matsuri, both axes brought down together in front of him. */
    private static int jidanboSlam(NpcEntity npc, LivingEntity target) {
        NpcEntity.Move m = heavy(npc, target, Anim.A_SLAM);
        m.hit = (n, l, mv) -> {
            Vec3 c = n.position().add(flat(mv.aimDir).scale(n.getBbWidth() * 0.5 + 1));
            fx(n, l, c, VfxKind.MOB_AXE_SLAM, flat(mv.aimDir), 1.5f);
            for (LivingEntity e : areaVictims(n, c, NpcKind.JIDANBO_SLAM_RADIUS, 2)) {
                if (hurt(n, l, e, atk(n, NpcKind.JIDANBO_SLAM_MULT))) {
                    Vec3 away = new Vec3(e.getX() - c.x, 0, e.getZ() - c.z);
                    if (away.lengthSqr() > 1.0e-4) HollowMoves.fling(e, away.normalize().scale(NpcKind.JIDANBO_SLAM_PUSH).add(0, NpcKind.JIDANBO_SLAM_LIFT, 0));
                }
            }
            CreatureSounds.play(n, CreatureSounds.Cue.JIDANBO_SLAM);
            TerrainMarks.jidanboSlam(l, n, c);
        };
        return begin(npc, m, NpcKind.JIDANBO_SLAM_COOLDOWN);
    }

    /** Unseated Soul Reaper at range: Hado 31 Shakkaho, palm out, a red fireball. */
    private static int shakkaho(NpcEntity npc, LivingEntity target) {
        NpcEntity.Move m = heavy(npc, target, Anim.A_SPECIAL);
        m.hit = (n, l, mv) -> {
            BleachProjectile shot = Projectiles.shootAt(n, ProjectileKind.SHAKKAHO, atk(n, NpcKind.SHAKKAHO_MULT), NpcKind.SHAKKAHO_SPEED, mv.target);
            if (shot != null) {
                Vec3 from = hand(n);
                shot.setPos(from.x, from.y, from.z);
                shot.setBlast(NpcKind.SHAKKAHO_BLAST);
            }
            CreatureSounds.play(n, CreatureSounds.Cue.BALA);
        };
        return begin(npc, m, NpcKind.SHAKKAHO_COOLDOWN);
    }

    /** Ginjo: the Cross of Scaffold swung at range, a pale crescent of Fullbring (the player's blade wave). */
    private static int bladeWave(NpcEntity npc, LivingEntity target) {
        NpcEntity.Move m = quick(npc, target, Anim.A_SPECIAL);
        m.hit = (n, l, mv) -> {
            BleachProjectile shot = Projectiles.shootAt(n, ProjectileKind.BRINGER_BLADE, atk(n, NpcKind.GINJO_WAVE_MULT), NpcKind.GINJO_WAVE_SPEED,
                    mv.target);
            if (shot != null) {
                Vec3 from = hand(n);
                shot.setPos(from.x, from.y, from.z);
            }
            CreatureSounds.play(n, CreatureSounds.Cue.BLADE_WAVE);
        };
        return begin(npc, m, NpcKind.GINJO_WAVE_COOLDOWN);
    }

    /** The Quincy: Heilig Pfeil, drawn and loosed one after another from the spirit bow. */
    private static int heiligVolley(NpcEntity npc, LivingEntity target) {
        int length = NpcKind.QUICK_HIT + NpcKind.HEILIG_SHOTS * NpcKind.HEILIG_EVERY;
        NpcEntity.Move m = new NpcEntity.Move(npc, target, Anim.A_SPECIAL, NpcKind.QUICK_HIT, length, false);
        m.tick = (n, l, mv) -> {
            if (mv.age < NpcKind.QUICK_HIT || (mv.age - NpcKind.QUICK_HIT) % NpcKind.HEILIG_EVERY != 0 || mv.count >= NpcKind.HEILIG_SHOTS) return;
            BleachProjectile shot = Projectiles.shootAt(n, ProjectileKind.HEILIG_PFEIL, NpcKind.HEILIG_DAMAGE, NpcKind.HEILIG_SPEED, mv.target);
            if (shot != null) {
                Vec3 from = hand(n);
                shot.setPos(from.x, from.y, from.z);
            }
            CreatureSounds.play(n, CreatureSounds.Cue.HEILIG_PFEIL);
            mv.count++;
        };
        return begin(npc, m, NpcKind.HEILIG_COOLDOWN);
    }

    // ------------------------------------------------------------------ ranged extra

    /**
     * The odd ranged shot between signatures: Dordoni released, a pale green Cero; the pit master, a Bala volley. True
     * if it started.
     */
    static boolean tryShot(NpcEntity npc, LivingEntity target, ServerLevel level) {
        if (npc.kind() == NpcKind.PIT_MASTER && !SpiritSense.sealed(npc)) {
            balaVolley(npc, target);
            return true;
        }
        if (npc.kind() != NpcKind.PRIVARON_DORDONI || npc.phase() < 2 || SpiritSense.sealed(npc)) return false;
        cero(npc, target, level, channel(npc, target, Anim.A_CAST), false, NpcKind.DORDONI_CERO_MULT, NpcKind.DORDONI_CERO_COLOR,
                NpcKind.DORDONI_CERO_SIZE, 0);
        return true;
    }

    // ------------------------------------------------------------------ Cero (Design/MobAttacks.md section 2)

    /**
     * A Cero that looks like the player's in {@code rgb}: the charge at the muzzle (the tongue when {@code tongue}, else
     * the hand) when the move starts, the shot along the line aimed then at the move's hit tick.
     */
    private static int cero(NpcEntity npc, LivingEntity target, ServerLevel level, NpcEntity.Move m, boolean tongue, float mult, int rgb,
                            float size, int cooldown) {
        Vec3 muzzle = tongue ? mouth(npc) : hand(npc);
        Projectiles.ceroCharge(level, npc, muzzle, aimFrom(muzzle, m), m.hitAt, rgb, size, p -> SpiritSense.perceives(p, npc));
        CreatureSounds.play(npc, npc.getX(), npc.getY(), npc.getZ(), CreatureSounds.Cue.CERO_CHARGE_CUE, 1.5f, 1f);
        m.hit = (n, l, mv) -> {
            Vec3 from = tongue ? mouth(n) : hand(n);
            if (Projectiles.shootCero(n, from, aimFrom(from, mv), atk(n, mult), rgb, size) != null) {
                CreatureSounds.play(n, CreatureSounds.Cue.CERO_FIRE_CUE);
            }
        };
        return begin(npc, m, cooldown);
    }

    /**
     * A blast of {@code radius} at {@code centre} that hurts only what this NPC may harm ({@link NpcEntity#canHarm}: no
     * other Arrancar, Hollows, bystanders of a duel or item drops), with the vanilla explosion's falloff and push, no
     * block damage, and its sound and particles sent only to players who perceive the NPC.
     */
    private static void gatedBlast(NpcEntity npc, ServerLevel level, Vec3 centre, double radius) {
        net.minecraft.world.damagesource.DamageSource source = net.minecraft.world.level.Explosion.getDefaultDamageSource(level, npc);
        for (LivingEntity e : victims(npc, new AABB(centre, centre).inflate(radius))) {
            double d = e.position().distanceTo(centre);
            if (d > radius) continue;
            double impact = 1 - d / radius;
            float damage = (float) ((impact * impact + impact) / 2 * NpcKind.BLAST_DAMAGE_PER_RADIUS * radius + 1);
            e.setInvulnerableTime(0);
            if (e.hurtServer(level, source, damage)) {
                Vec3 push = e.getEyePosition().subtract(centre);
                if (push.lengthSqr() > 1.0e-4) HollowMoves.fling(e, push.normalize().scale(impact * NpcKind.BLAST_PUSH));
            }
        }
        SpiritSense.particles(npc, radius >= NpcKind.BLAST_BIG_RADIUS ? ParticleTypes.EXPLOSION_EMITTER : ParticleTypes.EXPLOSION,
                centre.x, centre.y, centre.z, 1, 0, 0, 0, 0);
        CreatureSounds.play(npc, centre.x, centre.y, centre.z, CreatureSounds.Cue.BLAST);
    }

    // ------------------------------------------------------------------ Motion: dash in, then a flurry

    /** The tick of a dash-and-flurry move: run at where the target stood; on contact, {@code blows} blows. */
    private static void flurry(NpcEntity n, ServerLevel l, NpcEntity.Move mv, double speed, int blows, int every, float mult, VfxKind hitFx,
                               CreatureSounds.Cue cue) {
        LivingEntity t = mv.target;
        boolean inReach = n.getAttackBoundingBox(MOB_REACH + NpcKind.STRIKE_GRACE).intersects(t.getHitbox());
        if (!mv.landed) {
            if (inReach) {
                mv.landed = true;
                mv.count = 0;
                n.setDeltaMovement(n.getDeltaMovement().multiply(0.1, 1, 0.1));
                fx(n, l, t.getBoundingBox().getCenter(), hitFx, t.position().subtract(n.position()), 1f);
            } else if (mv.age > NpcKind.MOTION_LENGTH || horizontal(n.position(), mv.aimPoint) < 0.8 || (mv.age > 2 && n.horizontalCollision)) {
                mv.done = true; // the target moved away in time
                return;
            } else {
                Vec3 to = mv.aimPoint.subtract(n.position());
                Vec3 dir = new Vec3(to.x, 0, to.z).normalize();
                n.setDeltaMovement(dir.x * speed, mv.age == 1 ? 0.15 : n.getDeltaMovement().y, dir.z * speed);
                return;
            }
        }
        n.setDeltaMovement(n.getDeltaMovement().multiply(0.2, 1, 0.2));
        if (mv.age % every != 0) return;
        if (inReach && t.isAlive()) {
            hurt(n, l, t, atk(n, mult));
            if (mv.count % 2 == 0) CreatureSounds.play(n, t.getX(), t.getY(), t.getZ(), cue);
            if (hitFx == VfxKind.SLASH) fx(n, l, t.getBoundingBox().getCenter(), VfxKind.SLASH, t.position().subtract(n.position()), 0.8f);
        }
        if (++mv.count >= blows) mv.done = true;
    }

    // ------------------------------------------------------------------ hazards

    /**
     * Moves, draws and fires every hazard. Iterates a copy: a hit can end a duel or reset the boss, which clears
     * {@code npc.hazards}; a hazard that is no longer in the list stops at once.
     */
    static void tickHazards(NpcEntity npc, ServerLevel level) {
        if (npc.hazards.isEmpty()) return;
        LivingEntity target = npc.getTarget();
        for (Hazard h : new ArrayList<>(npc.hazards)) {
            if (!npc.hazards.contains(h)) continue; // cleared or spent while an earlier hazard was hitting
            if (--h.life <= 0 || target == null || !npc.isAlive()) {
                npc.hazards.remove(h);
                continue;
            }
            Vec3 heading = Vec3.ZERO;
            switch (h.type) {
                case DISC -> {
                    // Out along its line, then back to Cirucci's hand.
                    if (h.outTicks > 0) {
                        h.outTicks--;
                        heading = h.dir.scale(h.followSpeed);
                    } else {
                        Vec3 back = npc.getEyePosition().subtract(h.pos);
                        if (back.length() < 1.2) {
                            npc.hazards.remove(h);
                            continue;
                        }
                        heading = back.normalize().scale(Math.min(h.followSpeed, back.length()));
                    }
                    h.pos = h.pos.add(heading);
                }
                case ORBIT -> {
                    h.angle += NpcKind.DISC_GUARD_SPIN;
                    Vec3 old = h.pos;
                    h.pos = npc.position().add(Math.cos(h.angle) * NpcKind.DISC_GUARD_RADIUS, 1.0, Math.sin(h.angle) * NpcKind.DISC_GUARD_RADIUS);
                    heading = h.pos.subtract(old);
                }
                default -> {
                    if (h.followSpeed > 0) {
                        Vec3 to = target.position().subtract(h.pos);
                        if (to.lengthSqr() > 1.0e-4) heading = to.normalize().scale(Math.min(h.followSpeed, to.length()));
                        h.pos = h.pos.add(heading);
                    }
                }
            }
            // Drawn on its first tick and every vfxEvery ticks of its own age, where it is now.
            if (h.age % h.vfxEvery == 0) fx(npc, level, h.pos, h.vfx, heading.scale(h.vfxEvery), h.vfxScale);
            h.age++;
            boolean blade = h.type == Hazard.Type.DISC || h.type == Hazard.Type.ORBIT;
            AABB box = new AABB(h.pos, h.pos).inflate(h.radius, blade ? 0.8 : 1.5, h.radius).move(0, blade ? 0 : 0.75, 0);
            List<LivingEntity> inside = victims(npc, box);
            switch (h.type) {
                case DAMAGE -> {
                    for (LivingEntity e : inside) {
                        if (!h.mayHit(e, NpcKind.PETAL_STORM_PULSE)) continue;
                        e.hurtServer(level, npc.damageSources().mobAttack(npc), h.damage);
                        if (!npc.hazards.contains(h)) break;
                    }
                }
                case CYCLONE -> {
                    if (!inside.isEmpty()) {
                        npc.hazards.remove(h); // spent on contact
                        fx(npc, level, h.pos, VfxKind.BOSS_CYCLONE, Vec3.ZERO, h.vfxScale);
                        for (LivingEntity e : inside) {
                            e.hurtServer(level, npc.damageSources().mobAttack(npc), h.damage);
                            Vec3 out = new Vec3(e.getX() - npc.getX(), 0, e.getZ() - npc.getZ());
                            out = out.lengthSqr() < 1.0e-4 ? Vec3.ZERO : out.normalize().scale(NpcKind.CYCLONE_THROW);
                            HollowMoves.fling(e, out.add(0, NpcKind.CYCLONE_LIFT, 0));
                        }
                    }
                }
                case DISC, ORBIT -> {
                    // Tested every tick; each victim is cut at most once per DISC_HIT_INTERVAL.
                    for (LivingEntity e : inside) {
                        if (!h.mayHit(e, NpcKind.DISC_HIT_INTERVAL)) continue;
                        e.hurtServer(level, npc.damageSources().mobAttack(npc), h.damage);
                        if (!npc.hazards.contains(h)) break;
                    }
                }
                case WOLF -> {
                    if (!inside.isEmpty()) {
                        npc.hazards.remove(h); // spent on contact
                        fx(npc, level, h.pos, VfxKind.BOSS_WOLF_BURST, Vec3.ZERO, 1f);
                        for (LivingEntity e : inside) e.hurtServer(level, npc.damageSources().mobAttack(npc), h.damage);
                        gatedBlast(npc, level, h.pos.add(0, 0.5, 0), NpcKind.WOLF_BLAST_RADIUS);
                        TerrainMarks.wolfBurst(level, npc, h.pos);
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
                e.igniteForSeconds(NpcKind.FLAME_RING_BURN_SECONDS);
                e.hurtServer(level, npc.damageSources().mobAttack(npc), NpcKind.FLAME_RING_DAMAGE);
            }
        }
    }

    /** Zanka no Tachi: touching him burns. */
    private static void zankaNoTachi(NpcEntity npc, ServerLevel level) {
        SpiritSense.particles(npc, ParticleTypes.FLAME, npc.getX(), npc.getY() + 1, npc.getZ(), 12, 0.5, 0.8, 0.5, 0.02);
        for (LivingEntity e : victims(npc, npc.getBoundingBox().inflate(1.5))) {
            e.igniteForSeconds(NpcKind.ZANKA_BURN_SECONDS);
            e.hurtServer(level, npc.damageSources().mobAttack(npc), NpcKind.ZANKA_DAMAGE);
        }
    }

    // ------------------------------------------------------------------ shared helpers

    /** An effect of this NPC's in its colour, shown only to players who perceive it. */
    static void fx(NpcEntity npc, ServerLevel level, Vec3 pos, VfxKind kind, Vec3 dir, float scale) {
        fx(npc, level, pos, kind, dir, scale, color(npc.kind()));
    }

    static void fx(NpcEntity npc, ServerLevel level, Vec3 pos, VfxKind kind, Vec3 dir, float scale, int rgb) {
        Vfx.play(level, pos, kind, dir, scale, rgb, (ServerPlayer p) -> SpiritSense.perceives(p, npc));
    }

    /** The NPC's current attack (Kenpachi's eyepatch included) times {@code mult}. */
    static float atk(NpcEntity npc, float mult) {
        return (float) npc.getAttributeValue(Attributes.ATTACK_DAMAGE) * mult;
    }

    /** A technique's hit: lands even inside the i-frames a regular blow left. */
    static boolean hurt(NpcEntity npc, ServerLevel level, LivingEntity e, float damage) {
        e.setInvulnerableTime(0);
        return e.hurtServer(level, npc.damageSources().mobAttack(npc), damage);
    }

    static List<LivingEntity> victims(NpcEntity npc, AABB box) {
        return npc.level().getEntitiesOfClass(LivingEntity.class, box, npc::canHarm);
    }

    /** The hand a shot or a thrust leaves from: chest high, a little in front and to the right. */
    static Vec3 hand(NpcEntity npc) {
        Vec3 look = npc.getLookAngle();
        Vec3 flat = flat(look);
        Vec3 right = new Vec3(-flat.z, 0, flat.x);
        return npc.position().add(0, npc.getBbHeight() * 0.72, 0).add(look.scale(npc.getBbWidth() * 0.5 + 0.4)).add(right.scale(0.3));
    }

    /** The mouth (Nnoitra's tongue Cero). */
    static Vec3 mouth(NpcEntity npc) {
        return npc.getEyePosition().add(0, -0.15, 0).add(npc.getLookAngle().scale(npc.getBbWidth() * 0.5 + 0.2));
    }

    static Vec3 aim(NpcEntity npc, LivingEntity target) {
        return target.getBoundingBox().getCenter().subtract(npc.getEyePosition()).normalize();
    }

    /** From {@code from} to where the move's target stood (its middle) when the move started. */
    private static Vec3 aimFrom(Vec3 from, NpcEntity.Move m) {
        Vec3 to = m.aimPoint.add(0, m.target.getBbHeight() * 0.5, 0).subtract(from);
        return to.lengthSqr() < 1.0e-4 ? m.aimDir : to.normalize();
    }

    private static Vec3 flat(Vec3 v) {
        Vec3 f = new Vec3(v.x, 0, v.z);
        return f.lengthSqr() < 1.0e-6 ? new Vec3(1, 0, 0) : f.normalize();
    }

    private static double horizontal(Vec3 a, Vec3 b) {
        return Math.hypot(a.x - b.x, a.z - b.z);
    }

    /** Everything a straight cut or beam of {@code width} passes through. */
    private static List<LivingEntity> lineVictims(NpcEntity npc, Vec3 from, Vec3 dir, double len, double width) {
        List<LivingEntity> out = new ArrayList<>();
        AABB lane = new AABB(from, from.add(dir.scale(len))).inflate(width + 1);
        for (LivingEntity e : victims(npc, lane)) {
            Vec3 rel = e.getBoundingBox().getCenter().subtract(from);
            double along = rel.dot(dir);
            if (along < 0 || along > len || rel.subtract(dir.scale(along)).length() > width + e.getBbWidth() * 0.5 + e.getBbHeight() * 0.3) continue;
            out.add(e);
        }
        return out;
    }

    /** Everything within {@code radius} (horizontally) of {@code centre} and {@code height} blocks above or below it. */
    private static List<LivingEntity> areaVictims(NpcEntity npc, Vec3 centre, double radius, double height) {
        List<LivingEntity> out = new ArrayList<>();
        for (LivingEntity e : victims(npc, new AABB(centre, centre).inflate(radius + 1, height, radius + 1))) {
            if (horizontal(e.position(), centre) <= radius + e.getBbWidth() * 0.5) out.add(e);
        }
        return out;
    }

    private static List<LivingEntity> coneVictims(NpcEntity npc, Vec3 from, Vec3 dir, double range, double halfAngle) {
        List<LivingEntity> out = new ArrayList<>();
        double cos = Math.cos(Math.toRadians(halfAngle));
        for (LivingEntity e : victims(npc, new AABB(from, from).inflate(range))) {
            Vec3 rel = e.getBoundingBox().getCenter().subtract(from);
            if (rel.length() > range || rel.normalize().dot(dir) < cos) continue;
            out.add(e);
        }
        return out;
    }

    /** Starrk's lazy sidestep (sealed phase); true if he moved. */
    static boolean dodge(NpcEntity npc, LivingEntity attacker, ServerLevel level) {
        Vec3 away = new Vec3(npc.getX() - attacker.getX(), 0, npc.getZ() - attacker.getZ());
        if (away.lengthSqr() < 1.0e-4) return false;
        Vec3 side = away.normalize().yRot((float) Math.toRadians(npc.getRandom().nextBoolean() ? 70 : -70)).scale(NpcKind.COUNTER_STEP);
        Vec3 dest = npc.position().add(side);
        if (!npc.isWithinHome(dest) || !level.noCollision(npc, npc.getBoundingBox().move(side))) return false;
        fx(npc, level, npc.position().add(0, 1, 0), VfxKind.SHUNPO, side, 0.8f);
        CreatureSounds.play(npc, CreatureSounds.Cue.FLASH_STEP);
        npc.teleportTo(dest.x, dest.y, dest.z);
        return true;
    }
}
