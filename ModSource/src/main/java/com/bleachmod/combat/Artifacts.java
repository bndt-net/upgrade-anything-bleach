package com.bleachmod.combat;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

import com.bleachmod.progression.Progression;
import com.bleachmod.quest.QuestEvent;
import com.bleachmod.quest.Quests;
import com.bleachmod.skill.SkillStat;
import com.bleachmod.skill.Skills;

import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundSource;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;

/**
 * What the section 9 artifacts do from outside their own item class (Design/Expansion.md sections 9.1 and 9.3): the
 * Tentoken's hover, the Shunko Wraps' wind burst, the quiver's discount and the Sekkiseki Buckler's guard.
 */
final class Artifacts {
    private static final int SLOW_FALL_TICKS = 6;
    private static final int SECOND = 20;
    /** Game time until which each hovering player has paid. */
    private static final Map<UUID, Long> PAID_UNTIL = new HashMap<>();
    /** Game time until which a player who could not pay is not asked again. */
    private static final Map<UUID, Long> BROKE_UNTIL = new HashMap<>();

    // ------------------------------------------------------------------ Tentoken

    /**
     * The Heavenly Cloak, every tick on the server. Hover rule: worn in the chest slot, in the air, falling, and the jump
     * key held (read from the movement input the client already sends every tick, {@code getLastClientInput}). While it
     * holds, the server gives a short Slow Falling (no fall damage, slow glide), levels out a fast fall now and then,
     * and charges 3 Reiatsu a second, paid a second ahead. No Reiatsu: no hover.
     */
    static void tentoken(ServerPlayer player) {
        if (!player.getItemBySlot(EquipmentSlot.CHEST).is(CombatItems.TENTOKEN.get())) {
            PAID_UNTIL.remove(player.getUUID());
            return;
        }
        Vec3 motion = player.getDeltaMovement();
        boolean hovering = player.getLastClientInput().jump() && !player.onGround() && motion.y < 0 && !player.isInWater()
                && !player.isInLava() && !player.isPassenger() && !player.isFallFlying() && !player.getAbilities().flying
                && !player.isSpectator();
        if (!hovering) {
            return;
        }
        long now = player.level().getGameTime();
        Long paid = PAID_UNTIL.get(player.getUUID());
        if (paid == null || now >= paid || paid - now > SECOND) {
            Long broke = BROKE_UNTIL.get(player.getUUID());
            if (broke != null && now < broke && broke - now <= SECOND) {
                return;
            }
            if (!Progression.spend(player, CombatStats.TENTOKEN_COST_PER_SECOND)) {
                // Could not pay: wait a second before asking again, so the message is not repeated every tick.
                BROKE_UNTIL.put(player.getUUID(), now + SECOND);
                return;
            }
            PAID_UNTIL.put(player.getUUID(), now + SECOND);
        }
        player.addEffect(new MobEffectInstance(MobEffects.SLOW_FALLING, SLOW_FALL_TICKS, 0, true, false, false), player);
        player.resetFallDistance();
        if (motion.y < -CombatStats.TENTOKEN_MAX_SINK && player.tickCount % CombatStats.TENTOKEN_NUDGE_TICKS == 0) {
            Techniques.launch(player, new Vec3(motion.x, 0, motion.z));
        }
        if (player.tickCount % 4 == 0) {
            player.level().sendParticles(ParticleTypes.CLOUD, player.getX(), player.getY() + 0.2, player.getZ(), 1, 0.3, 0.05, 0.3, 0.0);
        }
    }

    // ------------------------------------------------------------------ Shunko Wraps

    static boolean holdsWraps(Player player) {
        return player.getMainHandItem().is(CombatItems.SHUNKO_WRAPS.get());
    }

    /** Special key with the wraps in the main hand: a wind burst in a 4-block cone. Returns the cooldown, 0 if nothing happened. */
    static int shunkoBurst(ServerPlayer player) {
        if (!Progression.spend(player, CombatStats.SHUNKO_BURST_COST * Skills.bonus(player, SkillStat.SHUNKO_COST))) {
            return 0;
        }
        ServerLevel level = player.level();
        Vec3 look = player.getLookAngle();
        Vec3 flat = new Vec3(look.x, 0, look.z);
        Vec3 push = flat.lengthSqr() < 1.0E-6 ? Vec3.ZERO : flat.normalize();
        Vec3 eye = player.getEyePosition();
        double range = CombatStats.SHUNKO_BURST_RANGE;
        float damage = CombatStats.SHUNKO_BURST_DAMAGE * Skills.bonus(player, SkillStat.SHUNKO_DAMAGE); // Shunko node
        AABB box = player.getBoundingBox().inflate(range);
        for (LivingEntity target : level.getEntitiesOfClass(LivingEntity.class, box, e -> Techniques.isFoe(player, e))) {
            Vec3 to = target.getBoundingBox().getCenter().subtract(eye);
            double distance = to.length();
            if (distance > range + target.getBbWidth() / 2 || distance < 1.0E-6 || to.normalize().dot(look) < CombatStats.SHUNKO_BURST_CONE_COS) {
                continue;
            }
            if (Techniques.hurt(player, target, damage) && target.isAlive()) {
                Techniques.push(target, target.getDeltaMovement().add(push.scale(CombatStats.SHUNKO_BURST_KNOCKBACK)).add(0, 0.3, 0));
            }
        }
        com.bleachmod.vfx.Vfx.play(level, player.position(), com.bleachmod.vfx.VfxKind.SHUNKO_BURST, look, 1f, com.bleachmod.vfx.Vfx.DEFAULT_COLOR);
        level.playSound(null, player.getX(), player.getY(), player.getZ(), SoundEvents.BREEZE_WIND_CHARGE_BURST, SoundSource.PLAYERS, 1f, 1.1f);
        Quests.trigger(player, QuestEvent.ABILITY, "shunko", 1);
        return CombatStats.SHUNKO_BURST_COOLDOWN;
    }

    // ------------------------------------------------------------------ Spirit Arrow Quiver

    /** Reishi bow shots cost this times as much: 0.75 with a Spirit Arrow Quiver in the inventory, else 1. */
    static float quiverMultiplier(Player player) {
        return Paths.carries(player, CombatItems.SPIRIT_ARROW_QUIVER.get()) ? CombatStats.QUIVER_COST_MULTIPLIER : 1f;
    }

    // ------------------------------------------------------------------ Sekkiseki Buckler

    /**
     * While the buckler is raised, ability projectiles and Cero (every {@link BleachProjectile}, direct hit or burst) do
     * no damage. Melee is halved by the buckler's own blocking component.
     */
    static void onIncomingDamage(LivingIncomingDamageEvent event) {
        LivingEntity victim = event.getEntity();
        if (victim.isBlocking() && victim.getUseItem().is(CombatItems.SEKKISEKI_BUCKLER.get())
                && event.getSource().getDirectEntity() instanceof BleachProjectile) {
            event.setCanceled(true);
            victim.level().playSound(null, victim.blockPosition(), SoundEvents.SHIELD_BLOCK.value(), victim.getSoundSource(), 1f, 1.3f);
        }
    }

    static void forget(Player player) {
        PAID_UNTIL.remove(player.getUUID());
        BROKE_UNTIL.remove(player.getUUID());
    }

    private Artifacts() {
    }
}
