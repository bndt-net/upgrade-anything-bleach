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
 * Everything runs on the server. Nothing here breaks or lights blocks; the wielder, their allies and their tamed
 * animals are never hit.
 */
final class Techniques {
    private static final int PETAL_COLOR = 0xFFB7D5;
    private static final int BLOOD_COLOR = 0xB0102C;
    private static final int RED_BEAM_COLOR = 0xE0201A;
    private static final int STING_COLOR = 0xFFD23A;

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
        ready.put(technique, now + Math.round(technique.cooldown() * Skills.bonus(player, SkillStat.TECHNIQUE_COOLDOWN)));
        technique.act.run(player, level);
        player.sendOverlayMessage(Component.translatable(technique.nameKey()));
        // A technique only Creative allows (a form not yet earned, someone else's sword) counts for no quest.
        if (Unbound.earned(player, player.getMainHandItem(), form)) {
            Quests.trigger(player, QuestEvent.ABILITY, technique.id(), 1);
            Quests.trigger(player, QuestEvent.ABILITY, form == ZanpakutoItem.BANKAI ? "bankai_special" : "shikai_special", 1);
        }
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

    static void getsugaBlack(ServerPlayer player, ServerLevel level) {
        Projectiles.shoot(player, ProjectileKind.GETSUGA_BLACK, CombatStats.GETSUGA_BLACK_DAMAGE, CombatStats.GETSUGA_SPEED);
        sound(level, player, SoundEvents.PLAYER_ATTACK_SWEEP, 1f, 0.5f);
    }

    // ================================================================== Hyorinmaru

    static void iceDragon(ServerPlayer player, ServerLevel level) {
        Projectiles.shoot(player, ProjectileKind.ICE_DRAGON, CombatStats.ICE_DRAGON_DAMAGE, CombatStats.ICE_DRAGON_SPEED);
        sound(level, player, SoundEvents.PLAYER_HURT_FREEZE, 1f, 0.6f);
        sound(level, player, SoundEvents.ENDER_DRAGON_GROWL, 0.3f, 1.8f);
    }

    static void ryusenka(ServerPlayer player, ServerLevel level) {
        Projectiles.shoot(player, ProjectileKind.RYUSENKA, CombatStats.RYUSENKA_DAMAGE, CombatStats.RYUSENKA_SPEED);
        sound(level, player, SoundEvents.PLAYER_HURT_FREEZE, 1f, 0.4f);
        sound(level, player, SoundEvents.ENDER_DRAGON_GROWL, 0.5f, 1.4f);
    }

    // ================================================================== Sode no Shirayuki

    static void tsukishiro(ServerPlayer player, ServerLevel level) {
        Vec3 spot = lookSpot(player, CombatStats.TSUKISHIRO_RANGE);
        ring(level, ParticleTypes.SNOWFLAKE, spot.add(0, 0.1, 0), CombatStats.TSUKISHIRO_RADIUS, 40);
        sound(level, spot, SoundEvents.AMETHYST_BLOCK_RESONATE, 1f, 1.6f);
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
            for (int i = 0; i < 6; i++) {
                level.sendParticles(ParticleTypes.SNOWFLAKE, spot.x, spot.y + i * 0.6, spot.z, 12, 0.6, 0.2, 0.6, 0.02);
            }
            level.sendParticles(ParticleTypes.ITEM_SNOWBALL, spot.x, spot.y + 1, spot.z, 30, 1.0, 1.2, 1.0, 0.1);
            sound(level, spot, SoundEvents.GLASS_BREAK, 1f, 0.7f);
        });
    }

    static void hakuren(ServerPlayer player, ServerLevel level) {
        for (LivingEntity target : inCone(player, CombatStats.HAKUREN_RANGE, CombatStats.HAKUREN_HALF_ANGLE)) {
            if (!hurt(player, target, CombatStats.HAKUREN_DAMAGE)) {
                continue;
            }
            target.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, CombatStats.HAKUREN_SLOW_TICKS, CombatStats.HAKUREN_SLOW_AMPLIFIER), player);
        }
        coneParticles(level, player, ParticleTypes.SNOWFLAKE, CombatStats.HAKUREN_RANGE, CombatStats.HAKUREN_HALF_ANGLE);
        sound(level, player, SoundEvents.POWDER_SNOW_BREAK, 1f, 0.6f);
        sound(level, player, SoundEvents.PLAYER_HURT_FREEZE, 0.8f, 0.8f);
    }

    static void hakkaNoTogame(ServerPlayer player, ServerLevel level) {
        Vec3 center = player.position().add(0, 1, 0);
        for (LivingEntity target : around(player, center, CombatStats.HAKKA_RADIUS)) {
            if (hurt(player, target, CombatStats.HAKKA_DAMAGE)) {
                freeze(player, target, CombatStats.HAKKA_FREEZE_TICKS);
            }
        }
        player.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, CombatStats.HAKKA_SELF_SLOW_TICKS, CombatStats.HAKKA_SELF_SLOW_AMPLIFIER), player);
        ring(level, ParticleTypes.SNOWFLAKE, player.position().add(0, 0.2, 0), CombatStats.HAKKA_RADIUS, 80);
        level.sendParticles(ParticleTypes.SNOWFLAKE, center.x, center.y, center.z, 150, 3.5, 1.5, 3.5, 0.02);
        sound(level, player, SoundEvents.GLASS_BREAK, 1f, 0.4f);
        sound(level, player, SoundEvents.PLAYER_HURT_FREEZE, 1f, 0.5f);
    }

    // ================================================================== Senbonzakura

    static void scatter(ServerPlayer player, ServerLevel level) {
        sound(level, player, SoundEvents.CHERRY_LEAVES_BREAK, 1f, 0.8f);
        Delayed.repeat(0, CombatStats.SCATTER_INTERVAL, CombatStats.SCATTER_HITS, i -> {
            if (!stillThere(player, level)) {
                return;
            }
            for (LivingEntity target : inCone(player, CombatStats.SCATTER_RANGE, CombatStats.SCATTER_HALF_ANGLE)) {
                hurtPetals(player, target, CombatStats.SCATTER_DAMAGE);
            }
            coneParticles(level, player, ParticleTypes.CHERRY_LEAVES, CombatStats.SCATTER_RANGE, CombatStats.SCATTER_HALF_ANGLE);
            coneParticles(level, player, new DustParticleOptions(PETAL_COLOR, 0.8f), CombatStats.SCATTER_RANGE, CombatStats.SCATTER_HALF_ANGLE);
        });
    }

    static void kageyoshi(ServerPlayer player, ServerLevel level) {
        Vec3 spot = lookSpot(player, CombatStats.KAGEYOSHI_RANGE);
        sound(level, spot, SoundEvents.CHERRY_LEAVES_BREAK, 1f, 0.5f);
        Delayed.repeat(0, CombatStats.KAGEYOSHI_INTERVAL, CombatStats.KAGEYOSHI_HITS, i -> {
            if (!stillThere(player, level)) {
                return;
            }
            double r = CombatStats.KAGEYOSHI_RADIUS;
            for (LivingEntity target : around(player, spot, r)) {
                hurtPetals(player, target, CombatStats.KAGEYOSHI_DAMAGE);
            }
            level.sendParticles(ParticleTypes.CHERRY_LEAVES, spot.x, spot.y + 1, spot.z, 50, r / 2, 1.2, r / 2, 0.05);
            level.sendParticles(new DustParticleOptions(PETAL_COLOR, 1f), spot.x, spot.y + 1, spot.z, 30, r / 2, 1.2, r / 2, 0.0);
            if (i % 3 == 0) {
                sound(level, spot, SoundEvents.CHERRY_LEAVES_BREAK, 0.7f, 1.2f);
            }
        });
    }

    static void senkei(ServerPlayer player, ServerLevel level) {
        FormEffects.startSenkei(player);
        ring(level, ParticleTypes.CHERRY_LEAVES, player.position().add(0, 0.5, 0), 3, 60);
        sound(level, player, SoundEvents.BELL_BLOCK, 0.8f, 0.6f);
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
        line(level, ParticleTypes.CRIT, from.add(0, -0.2, 0), to, 0.4);
        line(level, new DustParticleOptions(0xC8463A, 1.2f), from.add(0, -0.2, 0), to, 0.5);
        sound(level, player, SoundEvents.CHAIN_HIT, 1f, 0.7f);
    }

    static void hikotsuTaiho(ServerPlayer player, ServerLevel level) {
        level.sendParticles(new DustParticleOptions(RED_BEAM_COLOR, 2f), player.getX(), player.getEyeY(), player.getZ(), 40, 0.8, 0.8, 0.8, 0.0);
        sound(level, player, SoundEvents.WARDEN_SONIC_CHARGE, 1f, 1.2f);
        Delayed.after(CombatStats.HIKOTSU_CHARGE_TICKS, () -> {
            if (!stillThere(player, level)) {
                return;
            }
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
        coneParticles(level, player, ParticleTypes.FLAME, CombatStats.KYOKUJITSUJIN_RANGE, CombatStats.KYOKUJITSUJIN_HALF_ANGLE);
        coneParticles(level, player, ParticleTypes.LARGE_SMOKE, CombatStats.KYOKUJITSUJIN_RANGE, CombatStats.KYOKUJITSUJIN_HALF_ANGLE);
        Vfx.play(level, player.getEyePosition(), VfxKind.SLASH, player.getLookAngle(), 3f, ZanpakutoSpirit.RYUJIN_JAKKA.color());
        sound(level, player, SoundEvents.FIRECHARGE_USE, 1f, 0.5f);
        sound(level, player, SoundEvents.BLAZE_SHOOT, 1f, 0.4f);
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
        line(level, ParticleTypes.END_ROD, from.add(0, -0.15, 0), to, 0.5);
        sound(level, player, SoundEvents.TRIDENT_THROW.value(), 1f, bankai ? 0.6f : 1.3f);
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
        level.sendParticles(new DustParticleOptions(BLOOD_COLOR, 1.5f), player.getX(), player.getY() + 1, player.getZ(), 60, 0.9, 1.0, 0.9, 0.0);
        sound(level, player, SoundEvents.BREWING_STAND_BREW, 1f, 0.8f);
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
            level.sendParticles(ParticleTypes.HEART, other.getX(), other.getY() + 1.8, other.getZ(), 4, 0.4, 0.3, 0.4, 0.0);
        }
        ring(level, new DustParticleOptions(BLOOD_COLOR, 1.2f), player.position().add(0, 0.2, 0), r, 60);
        sound(level, player, SoundEvents.ZOMBIE_VILLAGER_CURE, 0.6f, 1.6f);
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
        Vec3 offset = Abilities.clearPath(player, dir, distance);
        Vfx.play(level, player.position().add(0, 1, 0), VfxKind.SHUNPO, offset, 1f, STING_COLOR);
        player.teleportTo(player.getX() + offset.x, player.getY() + offset.y, player.getZ() + offset.z);
        player.resetFallDistance();
        float damage = FormEffects.homonka(player, target, (float) player.getAttributeValue(Attributes.ATTACK_DAMAGE));
        hurt(player, target, damage);
        level.sendParticles(ParticleTypes.ENCHANTED_HIT, target.getX(), target.getY(0.5), target.getZ(), 15, 0.3, 0.4, 0.3, 0.2);
        sound(level, player, SoundEvents.BEE_STING, 1f, 0.7f);
    }

    static void jakuhoRaikoben(ServerPlayer player, ServerLevel level) {
        Projectiles.shoot(player, ProjectileKind.RAIKOBEN_MISSILE, CombatStats.RAIKOBEN_DAMAGE, CombatStats.RAIKOBEN_SPEED);
        Vec3 look = player.getLookAngle();
        launch(player, new Vec3(-look.x * CombatStats.RAIKOBEN_RECOIL, 0.35, -look.z * CombatStats.RAIKOBEN_RECOIL));
        level.sendParticles(ParticleTypes.LARGE_SMOKE, player.getX(), player.getY() + 1, player.getZ(), 30, 0.6, 0.6, 0.6, 0.05);
        sound(level, player, SoundEvents.FIREWORK_ROCKET_LAUNCH, 1f, 0.5f);
        sound(level, player, SoundEvents.GENERIC_EXPLODE.value(), 0.6f, 1.4f);
    }

    // ================================================================== shared rules

    /** Something a player's technique may hurt: alive, attackable, not the wielder, an ally or the wielder's pet. */
    static boolean isFoe(ServerPlayer player, Entity entity) {
        return entity instanceof LivingEntity living && entity != player && living.isAlive() && entity.isAttackable()
                && !entity.isSpectator() && !player.isAlliedTo(entity)
                && !(entity instanceof OwnableEntity pet && pet.getOwner() == player);
    }

    /** Technique damage, credited to the player. Ignores the target's hurt cooldown so multi-hit techniques land. */
    static boolean hurt(ServerPlayer player, LivingEntity target, float amount) {
        // Forged sword fittings (Temper, Cross tsuba) strengthen techniques (Design/Expansion.md section 10).
        amount *= com.bleachmod.forge.ForgeHooks.techniqueMultiplier(player.getMainHandItem());
        target.setInvulnerableTime(0);
        dealing = true;
        try {
            return target.hurtServer(player.level(), player.damageSources().playerAttack(player), amount);
        } finally {
            dealing = false;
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
        player.level().sendParticles(ParticleTypes.SNOWFLAKE, target.getX(), target.getY(0.5), target.getZ(), 20, 0.4, 0.6, 0.4, 0.02);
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
