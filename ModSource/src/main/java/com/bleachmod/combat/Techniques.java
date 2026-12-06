package com.bleachmod.combat;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.EnumMap;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;

import org.jspecify.annotations.Nullable;

import com.bleachmod.core.SpiritPressure;
import com.bleachmod.quest.QuestEvent;
import com.bleachmod.quest.Quests;
import com.bleachmod.skill.SkillStat;
import com.bleachmod.skill.Skills;
import com.bleachmod.vfx.Vfx;
import com.bleachmod.vfx.VfxKind;

import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.effect.MobEffectCategory;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.OwnableEntity;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

/**
 * What each {@link Technique} does, and the shared rules: cooldowns, quest triggers, who may be hit.
 * Everything runs on the server. Marks on the world go through {@link TerrainMarks} (rules in {@link WorldDamage}); the
 * wielder, their allies and their tamed animals are never hit.
 */
final class Techniques {
    private static final int PETAL_COLOR = 0xFFB7D5;
    private static final int BLOOD_COLOR = 0xB0102C;
    private static final int RED_BEAM_COLOR = 0xE0201A;
    private static final int STING_COLOR = 0xFFD23A;
    /** Bankai Getsuga Tensho's black-red (the GETSUGA_BLACK projectile's colour). */
    private static final int TENSA_RED = 0x9A0F12;

    /** Game time at which each player's techniques are ready again. */
    private static final Map<UUID, Map<Technique, Long>> READY = new HashMap<>();

    /** Read-only view of a player's technique ready times (game time), or null when none is cooling down. For the HUD sync. */
    static Map<Technique, Long> readyTimes(UUID player) {
        Map<Technique, Long> ready = READY.get(player);
        return ready == null ? null : java.util.Collections.unmodifiableMap(ready);
    }

    /** True while a technique is dealing damage, so melee-only passives (Homonka) ignore it. */
    static boolean dealing;
    /** True while petals deal damage: half the target's armour is ignored (see {@link FormEffects}). */
    static boolean halfArmor;

    /**
     * Fires a technique of the given form if it is off cooldown, allowed and paid for. Fires the quest triggers.
     * Returns true if it fired.
     */
    static boolean use(ServerPlayer player, Technique technique, int form) {
        ServerLevel level = player.level();
        long now = level.getGameTime();
        Map<Technique, Long> ready = READY.computeIfAbsent(player.getUUID(), id -> new EnumMap<>(Technique.class));
        long at = ready.getOrDefault(technique, 0L);
        if (now < at) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.technique_cooldown",
                    Component.translatable(technique.nameKey()), (at - now + 19) / 20));
            return false;
        }
        if (technique.check != null && !technique.check.ok(player, level)) {
            return false;
        }
        if (!Unbound.pay(player, technique.cost() * Skills.bonus(player, SkillStat.TECHNIQUE_COST))) {
            return false;
        }
        // Never under 0.5 s (CombatStats.MIN_ABILITY_COOLDOWN), whatever the nodes take off.
        ready.put(technique, now + CombatStats.cooldownFloor(Math.round(technique.cooldown() * Skills.bonus(player, SkillStat.TECHNIQUE_COOLDOWN))));
        // A technique only Creative allows (a form not yet earned, someone else's sword) counts for no quest.
        boolean earned = Unbound.earned(player, player.getMainHandItem(), form);
        Delayed.beginAct();
        technique.act.run(player, level);
        com.bleachmod.anim.Poses.technique(player, technique, form); // the body's pose (anim lane)
        player.sendOverlayMessage(Component.translatable(technique.nameKey()));
        // A charged technique counts when its shot leaves (Delayed.charge), not at the press.
        Delayed.endAct(!earned ? null : () -> {
            Quests.trigger(player, QuestEvent.ABILITY, technique.id(), 1);
            Quests.trigger(player, QuestEvent.ABILITY, form == ZanpakutoItem.BANKAI ? "bankai_special" : "shikai_special", 1);
        });
        return true;
    }

    static void forget(Player player) {
        READY.remove(player.getUUID());
    }

    // ================================================================== Zangetsu

    static void getsuga(ServerPlayer player, ServerLevel level) {
        Projectiles.shoot(player, ProjectileKind.GETSUGA, CombatStats.GETSUGA_DAMAGE, CombatStats.GETSUGA_SPEED);
        sound(level, player, SoundEvents.PLAYER_ATTACK_SWEEP, 1f, 0.8f);
    }

    /** Bankai Getsuga Tensho: the black Reiatsu gathers on the blade, then the cut. */
    static void getsugaBlack(ServerPlayer player, ServerLevel level) {
        // GETSUGA_CHARGE: a black crescent with a red edge grows on the blade.
        Delayed.charge(player, CombatStats.GETSUGA_BLACK_CHARGE_TICKS, VfxKind.GETSUGA_CHARGE, CombatStats.GETSUGA_BLACK_CHARGE_SCALE, TENSA_RED, () -> {
            Projectiles.shoot(player, ProjectileKind.GETSUGA_BLACK, CombatStats.GETSUGA_BLACK_DAMAGE, CombatStats.GETSUGA_SPEED);
            sound(level, player, SoundEvents.PLAYER_ATTACK_SWEEP, 1f, 0.5f);
        });
    }

    // ================================================================== Hyorinmaru

    static void iceDragon(ServerPlayer player, ServerLevel level) {
        Projectiles.shoot(player, ProjectileKind.ICE_DRAGON, CombatStats.ICE_DRAGON_DAMAGE, CombatStats.ICE_DRAGON_SPEED);
        sound(level, player, SoundEvents.PLAYER_HURT_FREEZE, 1f, 0.6f);
        sound(level, player, SoundEvents.ENDER_DRAGON_GROWL, 0.3f, 1.8f);
    }

    static void ryusenka(ServerPlayer player, ServerLevel level) {
        // ICE_CHARGE in Hyorinmaru's ice blue.
        Delayed.charge(player, CombatStats.RYUSENKA_CHARGE_TICKS, VfxKind.ICE_CHARGE, CombatStats.RYUSENKA_CHARGE_SCALE,
                ZanpakutoSpirit.HYORINMARU.color(), () -> {
                    Projectiles.shoot(player, ProjectileKind.RYUSENKA, CombatStats.RYUSENKA_DAMAGE, CombatStats.RYUSENKA_SPEED);
                    sound(level, player, SoundEvents.PLAYER_HURT_FREEZE, 1f, 0.4f);
                    sound(level, player, SoundEvents.ENDER_DRAGON_GROWL, 0.5f, 1.4f);
                });
    }

    // ================================================================== Sode no Shirayuki

    static void tsukishiro(ServerPlayer player, ServerLevel level) {
        Vec3 spot = lookSpot(player, CombatStats.TSUKISHIRO_RANGE);
        // The circle, and the pillar at 0.5 s (TSUKISHIRO_DELAY), with its own sounds.
        Vfx.play(level, spot, VfxKind.TSUKISHIRO, Vec3.ZERO, 1f, ZanpakutoSpirit.SODE_NO_SHIRAYUKI.color());
        Delayed.after(CombatStats.TSUKISHIRO_DELAY, () -> {
            if (!stillThere(player, level)) {
                return;
            }
            for (LivingEntity target : around(player, spot, CombatStats.TSUKISHIRO_RADIUS)) {
                if (!hurt(player, target, CombatStats.TSUKISHIRO_DAMAGE)) {
                    continue; // the hit was refused (PvP opt-out, protection): no launch, no freeze either
                }
                push(target, target.getDeltaMovement().add(0, CombatStats.TSUKISHIRO_LAUNCH, 0));
                freeze(player, target, CombatStats.TSUKISHIRO_FREEZE_TICKS);
            }
            TerrainMarks.tsukishiro(player, level, spot);
        });
    }

    static void hakuren(ServerPlayer player, ServerLevel level) {
        for (LivingEntity target : inCone(player, CombatStats.HAKUREN_RANGE, CombatStats.HAKUREN_HALF_ANGLE)) {
            if (!hurt(player, target, CombatStats.HAKUREN_DAMAGE)) {
                continue;
            }
            target.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, CombatStats.HAKUREN_SLOW_TICKS, CombatStats.HAKUREN_SLOW_AMPLIFIER), player);
        }
        TerrainMarks.hakuren(player, level);
        Vfx.play(level, player.position(), VfxKind.HAKUREN, flatLook(player), 1f, ZanpakutoSpirit.SODE_NO_SHIRAYUKI.color());
    }

    static void hakkaNoTogame(ServerPlayer player, ServerLevel level) {
        Vec3 center = player.position().add(0, 1, 0);
        for (LivingEntity target : around(player, center, CombatStats.HAKKA_RADIUS)) {
            if (hurt(player, target, CombatStats.HAKKA_DAMAGE)) {
                freeze(player, target, CombatStats.HAKKA_FREEZE_TICKS);
            }
        }
        player.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, CombatStats.HAKKA_SELF_SLOW_TICKS, CombatStats.HAKKA_SELF_SLOW_AMPLIFIER), player);
        TerrainMarks.hakka(player, level);
        Vfx.play(level, player.position(), VfxKind.HAKKA_NO_TOGAME, Vec3.ZERO, 1f, ZanpakutoSpirit.SODE_NO_SHIRAYUKI.color());
    }

    // ================================================================== Senbonzakura

    static void scatter(ServerPlayer player, ServerLevel level) {
        Delayed.repeat(0, CombatStats.SCATTER_INTERVAL, CombatStats.SCATTER_HITS, i -> {
            if (!stillThere(player, level)) {
                return;
            }
            for (LivingEntity target : inCone(player, CombatStats.SCATTER_RANGE, CombatStats.SCATTER_HALF_ANGLE)) {
                hurtPetals(player, target, CombatStats.SCATTER_DAMAGE);
            }
            if (i == 0) {
                TerrainMarks.scatter(player, level);
                // One cone for the whole stream (26 ticks, the stream lasts 20).
                Vfx.play(level, player.getEyePosition(), VfxKind.PETAL_CONE, player.getLookAngle(), 1f, ZanpakutoSpirit.SENBONZAKURA.color());
            }
        });
    }

    static void kageyoshi(ServerPlayer player, ServerLevel level) {
        Vec3 spot = lookSpot(player, CombatStats.KAGEYOSHI_RANGE);
        Delayed.repeat(0, CombatStats.KAGEYOSHI_INTERVAL, CombatStats.KAGEYOSHI_HITS, i -> {
            if (!stillThere(player, level)) {
                return;
            }
            double r = CombatStats.KAGEYOSHI_RADIUS;
            for (LivingEntity target : around(player, spot, r)) {
                hurtPetals(player, target, CombatStats.KAGEYOSHI_DAMAGE);
            }
            if (i == 0) {
                TerrainMarks.kageyoshi(player, level, spot);
                // One storm for the whole technique (60 ticks, as long as the hits).
                Vfx.play(level, spot, VfxKind.PETAL_STORM, Vec3.ZERO, (float) r, ZanpakutoSpirit.SENBONZAKURA.color());
            }
        });
    }

    static void senkei(ServerPlayer player, ServerLevel level) {
        FormEffects.startSenkei(player);
        TerrainMarks.senkei(player, level);
        Vfx.play(level, player.position(), VfxKind.SENKEI_CAST, Vec3.ZERO, 1f, ZanpakutoSpirit.SENBONZAKURA.color());
    }

    // ================================================================== Zabimaru

    static void howl(ServerPlayer player, ServerLevel level) {
        Vec3 from = player.getEyePosition();
        Vec3 to = blockEnd(player, CombatStats.HOWL_RANGE);
        List<LivingEntity> targets = onLine(player, from, to, 0.6);
        LivingEntity first = null;
        for (LivingEntity target : targets) {
            if (hurt(player, target, CombatStats.HOWL_DAMAGE) && first == null) {
                first = target; // only a target the hit landed on is pulled
            }
        }
        if (first != null) {
            Vec3 pull = player.position().subtract(first.position()).multiply(1, 0, 1);
            if (pull.lengthSqr() > 1.0E-4) {
                push(first, pull.normalize().scale(CombatStats.HOWL_PULL).add(0, 0.25, 0));
            }
        }
        TerrainMarks.howl(player, level);
        Vfx.play(level, from, VfxKind.ZABIMARU_LASH, to.subtract(from), 1f, ZanpakutoSpirit.ZABIMARU.color());
    }

    static void hikotsuTaiho(ServerPlayer player, ServerLevel level) {
        Delayed.charge(player, CombatStats.HIKOTSU_CHARGE_TICKS, VfxKind.HIKOTSU_TAIHO_CHARGE, 1f, ZanpakutoSpirit.ZABIMARU.color(), () -> {
            BleachProjectile beam = Projectiles.shoot(player, ProjectileKind.HIKOTSU_TAIHO, CombatStats.HIKOTSU_DAMAGE, CombatStats.HIKOTSU_SPEED);
            if (beam != null) {
                beam.setBlast(CombatStats.HIKOTSU_BLAST);
            }
            sound(level, player, SoundEvents.WARDEN_SONIC_BOOM, 1f, 0.9f);
        });
    }

    // ================================================================== Ryujin Jakka

    static void flameWave(ServerPlayer player, ServerLevel level) {
        Projectiles.shoot(player, ProjectileKind.FLAME_WAVE, CombatStats.FLAME_WAVE_DAMAGE, CombatStats.FLAME_WAVE_SPEED);
        sound(level, player, SoundEvents.BLAZE_SHOOT, 1f, 0.7f);
    }

    static void kyokujitsujin(ServerPlayer player, ServerLevel level) {
        for (LivingEntity target : inCone(player, CombatStats.KYOKUJITSUJIN_RANGE, CombatStats.KYOKUJITSUJIN_HALF_ANGLE)) {
            if (!hurt(player, target, CombatStats.KYOKUJITSUJIN_DAMAGE)) {
                continue;
            }
            target.igniteForSeconds(CombatStats.KYOKUJITSUJIN_BURN_SECONDS);
        }
        TerrainMarks.kyokujitsujin(player, level);
        Vfx.play(level, player.position(), VfxKind.KYOKUJITSUJIN, flatLook(player), 1f, ZanpakutoSpirit.RYUJIN_JAKKA.color());
    }

    // ================================================================== Shinso

    static void shootToKill(ServerPlayer player, ServerLevel level) {
        thrust(player, level, CombatStats.SHOOT_TO_KILL_RANGE, CombatStats.SHOOT_TO_KILL_DAMAGE, false);
    }

    static void kamishiniNoYari(ServerPlayer player, ServerLevel level) {
        thrust(player, level, CombatStats.KAMISHINI_RANGE, CombatStats.KAMISHINI_DAMAGE, true);
    }

    static void buto(ServerPlayer player, ServerLevel level) {
        Delayed.repeat(0, CombatStats.BUTO_INTERVAL, CombatStats.BUTO_SHOTS, i -> {
            if (stillThere(player, level)) {
                thrust(player, level, CombatStats.KAMISHINI_RANGE, CombatStats.BUTO_DAMAGE, true);
            }
        });
    }

    /** Shinso's blade shoots out along the look line: pierces everything up to the first wall. */
    private static void thrust(ServerPlayer player, ServerLevel level, double range, float damage, boolean bankai) {
        Vec3 from = player.getEyePosition();
        Vec3 to = blockEnd(player, range);
        Vec3 look = player.getLookAngle();
        for (LivingEntity target : onLine(player, from, to, 0.4)) {
            if (!hurt(player, target, damage)) {
                continue;
            }
            if (bankai) {
                target.addEffect(new MobEffectInstance(MobEffects.WITHER, CombatStats.KAMISHINI_WITHER_TICKS,
                        CombatStats.KAMISHINI_WITHER_AMPLIFIER), player);
            } else {
                push(target, target.getDeltaMovement().add(look.x * CombatStats.SHOOT_TO_KILL_KNOCKBACK, 0.3,
                        look.z * CombatStats.SHOOT_TO_KILL_KNOCKBACK));
            }
        }
        TerrainMarks.thrust(player, level, range, bankai);
        Vfx.play(level, from, bankai ? VfxKind.KAMISHINI_EXTEND : VfxKind.SHINSO_EXTEND, to.subtract(from), 1f,
                ZanpakutoSpirit.SHINSO.color());
    }

    // ================================================================== Benihime

    static void nake(ServerPlayer player, ServerLevel level) {
        BleachProjectile shot = Projectiles.shoot(player, ProjectileKind.NAKE, CombatStats.NAKE_DAMAGE, CombatStats.NAKE_SPEED);
        if (shot != null) {
            shot.setBlast(CombatStats.NAKE_BLAST);
        }
        sound(level, player, SoundEvents.FIRECHARGE_USE, 0.8f, 1.4f);
    }

    static void nakeBankai(ServerPlayer player, ServerLevel level) {
        BleachProjectile shot = Projectiles.shoot(player, ProjectileKind.NAKE, CombatStats.NAKE_BANKAI_DAMAGE, CombatStats.NAKE_SPEED);
        if (shot != null) {
            shot.setBlast(CombatStats.NAKE_BANKAI_BLAST);
        }
        sound(level, player, SoundEvents.FIRECHARGE_USE, 1f, 1.1f);
    }

    static void chikasumiNoTate(ServerPlayer player, ServerLevel level) {
        player.addEffect(new MobEffectInstance(MobEffects.ABSORPTION, CombatStats.CHIKASUMI_TICKS, CombatStats.CHIKASUMI_ABSORPTION_AMPLIFIER), player);
        FormEffects.startShield(player);
        Vfx.play(level, player.position(), VfxKind.BLOOD_MIST_SHIELD, Vec3.ZERO, 1f, ZanpakutoSpirit.BENIHIME.color());
    }

    static void restructure(ServerPlayer player, ServerLevel level) {
        double r = CombatStats.RESTRUCTURE_RADIUS;
        for (Player other : level.getEntitiesOfClass(Player.class, player.getBoundingBox().inflate(r),
                p -> p.isAlive() && !p.isSpectator() && p.distanceTo(player) <= r)) {
            other.heal(CombatStats.RESTRUCTURE_HEAL);
            for (MobEffectInstance effect : new ArrayList<>(other.getActiveEffects())) {
                if (effect.getEffect().value().getCategory() == MobEffectCategory.HARMFUL) {
                    other.removeEffect(effect.getEffect());
                }
            }
        }
        Vfx.play(level, player.position(), VfxKind.RESTRUCTURE, Vec3.ZERO, (float) (r / CombatStats.RESTRUCTURE_RADIUS), ZanpakutoSpirit.BENIHIME.color());
    }

    // ================================================================== Suzumebachi

    static boolean hasStingTarget(ServerPlayer player, ServerLevel level) {
        if (stingTarget(player) != null) {
            return true;
        }
        player.sendOverlayMessage(Component.translatable("message.bleachmod.no_target"));
        return false;
    }

    private static @Nullable LivingEntity stingTarget(ServerPlayer player) {
        List<LivingEntity> targets = onLine(player, player.getEyePosition(), blockEnd(player, CombatStats.FLASH_STING_RANGE), 0.5);
        return targets.isEmpty() ? null : targets.getFirst();
    }

    static void flashSting(ServerPlayer player, ServerLevel level) {
        LivingEntity target = stingTarget(player);
        if (target == null) {
            return;
        }
        Vec3 dir = player.getLookAngle().multiply(1, 0, 1);
        if (dir.lengthSqr() < 1.0E-4) {
            dir = player.getLookAngle();
        }
        double distance = Math.min(CombatStats.FLASH_STING_RANGE, player.distanceTo(target) + CombatStats.FLASH_STING_OVERSHOOT);
        Vec3 offset = FlashStep.offsetOrStay(player, dir, distance);
        Vfx.play(level, player.position().add(0, 1, 0), VfxKind.FLASH_STING, offset, 1f, STING_COLOR);
        player.teleportTo(player.getX() + offset.x, player.getY() + offset.y, player.getZ() + offset.z);
        player.resetFallDistance();
        float damage = FormEffects.homonka(player, target, (float) player.getAttributeValue(Attributes.ATTACK_DAMAGE));
        hurt(player, target, damage);
    }

    static void jakuhoRaikoben(ServerPlayer player, ServerLevel level) {
        // RAIKOBEN_CHARGE: reticles lock on along the line of fire, in Suzumebachi's gold.
        Delayed.charge(player, CombatStats.RAIKOBEN_CHARGE_TICKS, VfxKind.RAIKOBEN_CHARGE, CombatStats.RAIKOBEN_CHARGE_SCALE,
                ZanpakutoSpirit.SUZUMEBACHI.color(), () -> {
                    Projectiles.shoot(player, ProjectileKind.RAIKOBEN_MISSILE, CombatStats.RAIKOBEN_DAMAGE, CombatStats.RAIKOBEN_SPEED);
                    Vec3 look = player.getLookAngle();
                    launch(player, new Vec3(-look.x * CombatStats.RAIKOBEN_RECOIL, 0.35, -look.z * CombatStats.RAIKOBEN_RECOIL));
                    Vfx.play(level, player.getEyePosition(), VfxKind.RAIKOBEN_LAUNCH, look, 1f, ZanpakutoSpirit.SUZUMEBACHI.color());
                });
    }

    // ================================================================== shared rules

    /**
     * Something a player's technique may hurt: alive, attackable, not the wielder, an ally, the wielder's pet, or a
     * friend of players ({@link SpiritPressure#friendly}: anyone's pets and summons, and the pack's allies and residents).
     */
    static boolean isFoe(ServerPlayer player, Entity entity) {
        return entity instanceof LivingEntity living && entity != player && living.isAlive() && entity.isAttackable()
                && !entity.isSpectator() && !player.isAlliedTo(entity)
                && !(entity instanceof OwnableEntity pet && pet.getOwner() == player)
                && !SpiritPressure.friendly.test(living);
    }

    /** Technique damage, credited to the player. Every hit lands in full ({@link #hurtFull}), so multi-hit techniques add up. */
    static boolean hurt(ServerPlayer player, LivingEntity target, float amount) {
        // Forged sword fittings (Temper, Cross tsuba) strengthen techniques (Design/Expansion.md section 10).
        amount *= com.bleachmod.forge.ForgeHooks.techniqueMultiplier(player.getMainHandItem());
        dealing = true;
        try {
            return hurtFull(player.level(), target, player.damageSources().playerAttack(player), amount);
        } finally {
            dealing = false;
        }
    }

    /**
     * The multi-hit rule (Design/Balance.md, "Multi-hit rule"): a hit of a player's technique or shot neither waits for
     * the target's hurt cooldown nor starts one. Vanilla drops a hit that arrives within 10 ticks of the last one unless
     * it is larger, and then deals only the difference ({@code LivingEntity.hurtServer}); through here every pulse,
     * petal and arrow lands in full, and the cooldown a sword blow or any other source started runs on untouched. The
     * cooldown is {@code LivingEntity.damageCooldownTime} in 26.3; {@code Entity.setInvulnerableTime} is another timer
     * (spawn protection) and does not reset it.
     */
    static boolean hurtFull(ServerLevel level, LivingEntity target, DamageSource source, float amount) {
        int cooldown = target.damageCooldownTime;
        target.damageCooldownTime = 0;
        try {
            return target.hurtServer(level, source, amount);
        } finally {
            target.damageCooldownTime = cooldown;
        }
    }

    private static void hurtPetals(ServerPlayer player, LivingEntity target, float amount) {
        halfArmor = true;
        try {
            hurt(player, target, amount);
        } finally {
            halfArmor = false;
        }
    }

    /** Frozen: cannot move (Frozen effect) and Slowness IV; see {@link #applyFreeze} for bosses and players. */
    static void freeze(ServerPlayer player, LivingEntity target, int ticks) {
        if (!target.isAlive()) {
            return;
        }
        applyFreeze(target, ticks, player);
        Vfx.play(player.level(), new Vec3(target.getX(), target.getY(0.5), target.getZ()), VfxKind.FREEZE_ENCASE, Vec3.ZERO,
                target.getBbHeight() / 2f, ZanpakutoSpirit.HYORINMARU.color());
    }

    /**
     * The one freeze rule (Balance.md finding 4), used by every freeze and root: Frozen plus Slowness IV; a boss is
     * only slowed (Slowness II, no Frozen); a player is frozen for 40% of the time.
     */
    static void applyFreeze(LivingEntity target, int ticks, @Nullable Entity source) {
        if (SpiritPressure.isBoss(target)) {
            target.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, ticks, CombatStats.BOSS_SLOW_AMPLIFIER), source);
            return;
        }
        int time = target instanceof Player ? Math.max(1, Math.round(ticks * CombatStats.PLAYER_FREEZE_FRACTION)) : ticks;
        target.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, time, CombatStats.FREEZE_SLOWNESS_AMPLIFIER), source);
        target.addEffect(new MobEffectInstance(CombatEffects.FROZEN, time), source);
    }

    /** Knocks a target: like {@link #launch}, scaled by what its knockback resistance leaves (no juggling bosses). */
    static void push(LivingEntity target, Vec3 velocity) {
        double keep = 1.0 - Math.clamp(target.getAttributeValue(Attributes.KNOCKBACK_RESISTANCE), 0.0, 1.0);
        if (keep > 0) {
            launch(target, velocity.scale(keep));
        }
    }

    /** Sets an entity's velocity and makes sure every client (the entity itself too, if a player) sees it. */
    static void launch(Entity entity, Vec3 velocity) {
        entity.setDeltaMovement(velocity);
        entity.needsSync = true;
        entity.syncVelocity = true;
    }

    private static boolean stillThere(ServerPlayer player, ServerLevel level) {
        return player.isAlive() && !player.isRemoved() && player.level() == level;
    }

    /** Where the look line from the eyes meets the first block, or its end if it meets none. */
    static Vec3 blockEnd(ServerPlayer player, double range) {
        Vec3 from = player.getEyePosition();
        Vec3 to = from.add(player.getLookAngle().scale(range));
        BlockHitResult hit = player.level().clip(new ClipContext(from, to, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, player));
        return hit.getType() == HitResult.Type.MISS ? to : hit.getLocation();
    }

    /** The spot the player looks at: the feet of the first foe on the line, else the block hit, else the line's end. */
    static Vec3 lookSpot(ServerPlayer player, double range) {
        Vec3 from = player.getEyePosition();
        Vec3 end = blockEnd(player, range);
        List<LivingEntity> targets = onLine(player, from, end, 0.3);
        return targets.isEmpty() ? end : targets.getFirst().position();
    }

    /** Foes whose box (grown by {@code width}) touches the segment, nearest first. */
    static List<LivingEntity> onLine(ServerPlayer player, Vec3 from, Vec3 to, double width) {
        List<LivingEntity> found = new ArrayList<>();
        for (Entity entity : player.level().getEntities(player, new AABB(from, to).inflate(width + 1), e -> isFoe(player, e))) {
            AABB box = entity.getBoundingBox().inflate(width);
            if (box.contains(from) || box.clip(from, to).isPresent()) {
                found.add((LivingEntity) entity);
            }
        }
        found.sort(Comparator.comparingDouble(e -> e.distanceToSqr(from)));
        return found;
    }

    /** Foes within {@code range} of the eyes and within {@code halfAngle} degrees of the look direction, in sight. */
    static List<LivingEntity> inCone(ServerPlayer player, double range, double halfAngle) {
        Vec3 eye = player.getEyePosition();
        Vec3 look = player.getLookAngle();
        double cos = Math.cos(Math.toRadians(halfAngle));
        List<LivingEntity> found = new ArrayList<>();
        for (Entity entity : player.level().getEntities(player, player.getBoundingBox().inflate(range), e -> isFoe(player, e))) {
            Vec3 to = entity.getBoundingBox().getCenter().subtract(eye);
            double distance = to.length();
            if (distance <= range && (distance < 1.5 || to.scale(1 / distance).dot(look) >= cos) && player.hasLineOfSight(entity)) {
                found.add((LivingEntity) entity);
            }
        }
        return found;
    }

    /** Foes whose centre is within {@code radius} of {@code center} (plus half their width). */
    static List<LivingEntity> around(ServerPlayer player, Vec3 center, double radius) {
        List<LivingEntity> found = new ArrayList<>();
        for (Entity entity : player.level().getEntities(player, new AABB(center, center).inflate(radius + 1), e -> isFoe(player, e))) {
            if (entity.getBoundingBox().getCenter().distanceTo(center) <= radius + entity.getBbWidth() / 2) {
                found.add((LivingEntity) entity);
            }
        }
        return found;
    }

    /** The look direction laid flat (the facing along the ground), or the look itself when looking straight up or down. */
    static Vec3 flatLook(ServerPlayer player) {
        Vec3 h = player.getLookAngle().multiply(1, 0, 1);
        return h.lengthSqr() < 1.0E-4 ? player.getLookAngle() : h.normalize();
    }

    // ------------------------------------------------------------------ particles and sounds

    static void line(ServerLevel level, ParticleOptions particle, Vec3 from, Vec3 to, double step) {
        Vec3 delta = to.subtract(from);
        double length = delta.length();
        if (length < 1.0E-4) {
            return;
        }
        Vec3 dir = delta.scale(1 / length);
        for (double t = 0; t <= length; t += step) {
            level.sendParticles(particle, from.x + dir.x * t, from.y + dir.y * t, from.z + dir.z * t, 1, 0.02, 0.02, 0.02, 0.0);
        }
    }

    static void ring(ServerLevel level, ParticleOptions particle, Vec3 center, double radius, int count) {
        for (int i = 0; i < count; i++) {
            double a = Math.PI * 2 * i / count;
            level.sendParticles(particle, center.x + Math.cos(a) * radius, center.y, center.z + Math.sin(a) * radius, 1, 0.05, 0.05, 0.05, 0.0);
        }
    }

    private static void coneParticles(ServerLevel level, ServerPlayer player, ParticleOptions particle, double range, double halfAngle) {
        Vec3 eye = player.getEyePosition().add(0, -0.2, 0);
        Vec3 look = player.getLookAngle();
        double spread = Math.tan(Math.toRadians(halfAngle));
        for (double d = 1; d <= range; d += 1) {
            double r = d * spread * 0.8;
            Vec3 c = eye.add(look.scale(d));
            level.sendParticles(particle, c.x, c.y, c.z, 3 + (int) d, r * 0.5, r * 0.35, r * 0.5, 0.01);
        }
    }

    private static void sound(ServerLevel level, ServerPlayer player, SoundEvent sound, float volume, float pitch) {
        level.playSound(null, player.blockPosition(), sound, player.getSoundSource(), volume, pitch);
    }

    private static void sound(ServerLevel level, Vec3 at, SoundEvent sound, float volume, float pitch) {
        level.playSound(null, at.x, at.y, at.z, sound, net.minecraft.sounds.SoundSource.PLAYERS, volume, pitch);
    }

    private Techniques() {
    }
}
