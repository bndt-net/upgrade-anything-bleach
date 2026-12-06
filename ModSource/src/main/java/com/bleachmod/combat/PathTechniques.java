package com.bleachmod.combat;

import java.util.EnumMap;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

import com.bleachmod.core.SpiritPressure;
import com.bleachmod.progression.Progression;
import com.bleachmod.quest.QuestEvent;
import com.bleachmod.quest.Quests;
import com.bleachmod.skill.SkillStat;
import com.bleachmod.skill.Skills;
import com.bleachmod.vfx.Vfx;
import com.bleachmod.vfx.VfxKind;

import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;

/**
 * The shared rules of the Quincy, Fullbringer and Hollow techniques: suppression, cooldowns, costs, quest triggers,
 * and the flash-step the paths use. Everything runs on the server.
 */
final class PathTechniques {
    /** Game time at which each player's path techniques are ready again. */
    private static final Map<UUID, Map<PathTechnique, Long>> READY = new HashMap<>();
    /** Set by a technique's act that found, once paid, that it could not happen (Descorrer with no room for a rift). */
    private static boolean aborted;

    /** Called from inside a technique's act: it did not happen. {@link #use} refunds it, clears the cooldown, fires nothing. */
    static void abort() {
        aborted = true;
    }

    /**
     * Fires a technique if spirit power is not sealed, it is off cooldown, allowed and paid for, then fires the quest
     * triggers. Returns true if it fired.
     */
    static boolean use(ServerPlayer player, PathTechnique technique) {
        if (refuseSuppressed(player)) {
            return false;
        }
        ServerLevel level = player.level();
        long now = level.getGameTime();
        Map<PathTechnique, Long> ready = READY.computeIfAbsent(player.getUUID(), id -> new EnumMap<>(PathTechnique.class));
        long at = ready.getOrDefault(technique, 0L);
        if (now < at) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.technique_cooldown",
                    Component.translatable(technique.nameKey()), (at - now + 19) / 20));
            return false;
        }
        if (technique.arrow && Quincy.veneActive(player)) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.quincy.vene_no_shot"));
            return false;
        }
        if (technique.check != null && !technique.check.ok(player, level)) {
            return false;
        }
        float cost = technique.arrow && Quincy.sklavereiActive(player) ? 0f
                : technique.path() == com.bleachmod.progression.SoulData.PATH_FULLBRINGER ? Fullbring.cost(player, technique) : technique.cost();
        if (technique.airCost && !player.onGround()) {
            cost *= PathStats.HOLLOW_AIR_COST_MULTIPLIER; // Lunge, Sonído
        }
        if (technique.arrow) {
            cost *= Artifacts.quiverMultiplier(player);
        }
        if (Progression.get(player).isQuincy()) {
            cost *= com.bleachmod.world.WorldHooks.quincyCostMultiplier(player); // Reishi-dense air in Hueco Mundo
        }
        // Skill tree. Flash steps and the bow's shots have their own nodes; entering a form (like a Soul Reaper's
        // release) is not a technique and keeps its price and toggle delay.
        boolean flash = technique == PathTechnique.HIRENKYAKU || technique == PathTechnique.BRINGER_LIGHT
                || technique == PathTechnique.HOLLOW_LUNGE || technique == PathTechnique.SONIDO;
        boolean form = technique == PathTechnique.VOLLSTANDIG || technique == PathTechnique.CLAD_FULLBRING
                || technique == PathTechnique.COMPLETED_FULLBRING || technique == PathTechnique.BLUT_VENE
                || technique == PathTechnique.HIERRO || technique == PathTechnique.RESURRECCION;
        if (!form) {
            cost *= Skills.bonus(player, flash ? SkillStat.FLASH_COST : technique.arrow ? SkillStat.ARROW_COST : SkillStat.TECHNIQUE_COST);
        }
        cost *= Hollow.costMultiplier(player, technique); // the Hollow tab's Cero, Bala and Gonzui nodes; 1 for anything else
        boolean paid = !Unbound.free(player) && cost > 0f;
        if (!Unbound.pay(player, cost)) { // free only for a Creative player with no Reiatsu bar (Unbound.free)
            return false;
        }
        if (technique.cooldown() > 0) {
            float cooldown = form ? 1f : Skills.bonus(player, flash ? SkillStat.FLASH_COOLDOWN : SkillStat.TECHNIQUE_COOLDOWN);
            cooldown *= Hollow.cooldownMultiplier(player, technique); // Descorrer's node; 1 for anything else
            // Never under 0.5 s (CombatStats.MIN_ABILITY_COOLDOWN), whatever the nodes take off.
            ready.put(technique, now + Math.max(CombatStats.MIN_ABILITY_COOLDOWN, Math.round(technique.cooldown() * cooldown)));
        }
        aborted = false;
        paidNow = paid ? cost : 0f;
        Delayed.beginAct();
        technique.act.run(player, level);
        if (aborted) {
            Delayed.endAct(null);
            aborted = false;
            ready.remove(technique);
            if (paid) {
                var data = Progression.get(player);
                Progression.set(player, data.withReiatsu(Math.min(data.reiatsu() + cost, Math.max(data.reiatsu(), Progression.maxReiatsu(player)))));
            }
            return false;
        }
        com.bleachmod.anim.Poses.path(player, technique); // the body's pose (anim lane)
        if (!technique.arrow) {
            player.sendOverlayMessage(Component.translatable(technique.nameKey()));
        }
        // A technique only Creative allows (another path's, or a stage not yet earned) counts for no quest. A charged one
        // counts when its shot leaves (Delayed.charge), not at the press.
        Delayed.endAct(!Unbound.earned(player, technique) ? null : () -> {
            Quests.trigger(player, QuestEvent.ABILITY, technique.id(), 1);
            if (technique.tier.questId != null) {
                Quests.trigger(player, QuestEvent.ABILITY, technique.tier.questId, 1);
            }
        });
        return true;
    }

    /** Reiatsu paid for the technique whose act runs now (0 when free): what a fizzled held Cero gives part of back. */
    private static float paidNow;

    static float paidNow() {
        return paidNow;
    }

    /** Gives {@code amount} Reiatsu back, never above the maximum (or above what the player had, if that was more). */
    static void refund(ServerPlayer player, float amount) {
        if (amount <= 0f) {
            return;
        }
        var data = Progression.get(player);
        Progression.set(player, data.withReiatsu(Math.min(data.reiatsu() + amount, Math.max(data.reiatsu(), Progression.maxReiatsu(player)))));
    }

    /** Sekkiseki: true (and tells the player) while spirit power is sealed, or while Bound by Sekkiseki Cuffs. */
    static boolean refuseSuppressed(ServerPlayer player) {
        if (CombatHooks.bound(player)) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.bound"));
            Vfx.play(player.level(), player.position(), VfxKind.SEKKISEKI_FIZZLE);
            return true;
        }
        if (SpiritPressure.suppressed(player)) {
            player.sendOverlayMessage(Component.translatable(SpiritPressure.sealMessage(player, "message.bleachmod.sekkiseki_suppressed")));
            Vfx.play(player.level(), player.position(), VfxKind.SEKKISEKI_FIZZLE);
            return true;
        }
        return false;
    }

    /** The landing {@link #canDash} worked out, kept for the {@link #dash} that follows it in the same press. */
    private static @org.jspecify.annotations.Nullable Vec3 planned;
    private static @org.jspecify.annotations.Nullable UUID plannedFor;
    private static long plannedAt;

    /** A dash is possible: somewhere safe to stand within reach along {@code direction} ({@link FlashStep}); else says so. */
    static boolean canDash(ServerPlayer player, Vec3 direction, double max) {
        Vec3 offset = FlashStep.landing(player, direction, max);
        if (offset == null) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.flash_step_nowhere"));
            return false;
        }
        planned = offset;
        plannedFor = player.getUUID();
        plannedAt = player.level().getGameTime();
        return true;
    }

    /**
     * Flash-steps along {@code direction} onto the nearest safe footing ({@link FlashStep}: up onto a ledge, down off one,
     * short of a wall), with the VFX lane's {@code effect} in {@code color}.
     */
    static void dash(ServerPlayer player, Vec3 direction, double max, VfxKind effect, int color) {
        Vec3 offset = player.getUUID().equals(plannedFor) && plannedAt == player.level().getGameTime() && planned != null ? planned
                : FlashStep.offsetOrStay(player, direction, max);
        planned = null;
        plannedFor = null;
        Vec3 start = player.position();
        player.teleportTo(player.getX() + offset.x, player.getY() + offset.y, player.getZ() + offset.z);
        player.resetFallDistance();
        Skills.onFlashStep(player);
        Vfx.play(player.level(), start, effect, offset, 1f, color);
        player.level().playSound(null, player.blockPosition(), SoundEvents.PLAYER_ATTACK_SWEEP, player.getSoundSource(), 0.5f, 1.9f);
    }

    static void forget(Player player) {
        READY.remove(player.getUUID());
    }

    static Map<PathTechnique, Long> readyTimes(UUID player) {
        Map<PathTechnique, Long> ready = READY.get(player);
        return ready == null ? null : java.util.Collections.unmodifiableMap(ready);
    }

    private PathTechniques() {
    }
}
