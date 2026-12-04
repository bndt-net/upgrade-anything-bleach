package com.bleachmod.combat;

import java.util.EnumMap;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

import com.bleachmod.core.SpiritPressure;
import com.bleachmod.progression.Progression;
import com.bleachmod.quest.QuestEvent;
import com.bleachmod.quest.Quests;
import com.bleachmod.vfx.Vfx;
import com.bleachmod.vfx.VfxKind;

import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;

/**
 * The shared rules of the Quincy and Fullbringer techniques: suppression, cooldowns, costs, quest triggers, and the
 * flash-step both paths use. Everything runs on the server.
 */
final class PathTechniques {
    /** Game time at which each player's path techniques are ready again. */
    private static final Map<UUID, Map<PathTechnique, Long>> READY = new HashMap<>();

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
        float cost = technique.arrow && Quincy.sklavereiActive(player) ? 0f : technique.cost();
        if (technique.arrow) {
            cost *= Artifacts.quiverMultiplier(player);
        }
        if (Progression.get(player).isQuincy()) {
            cost *= com.bleachmod.world.WorldHooks.quincyCostMultiplier(player); // Reishi-dense air in Hueco Mundo
        }
        if (!Progression.spend(player, cost)) {
            return false;
        }
        if (technique.cooldown() > 0) {
            ready.put(technique, now + technique.cooldown());
        }
        technique.act.run(player, level);
        if (!technique.arrow) {
            player.sendOverlayMessage(Component.translatable(technique.nameKey()));
        }
        Quests.trigger(player, QuestEvent.ABILITY, technique.id(), 1);
        if (technique.tier.questId != null) {
            Quests.trigger(player, QuestEvent.ABILITY, technique.tier.questId, 1);
        }
        return true;
    }

    /** Sekkiseki: true (and tells the player) while spirit power is sealed, or while Bound by Sekkiseki Cuffs. */
    static boolean refuseSuppressed(ServerPlayer player) {
        if (CombatHooks.bound(player)) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.bound"));
            Vfx.play(player.level(), player.position(), VfxKind.SEKKISEKI_FIZZLE);
            return true;
        }
        if (SpiritPressure.suppressed(player)) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.sekkiseki_suppressed"));
            Vfx.play(player.level(), player.position(), VfxKind.SEKKISEKI_FIZZLE);
            return true;
        }
        return false;
    }

    /** A dash is possible: at least {@link CombatStats#SHUNPO_MIN_DISTANCE} of open space along {@code direction}. */
    static boolean canDash(ServerPlayer player, Vec3 direction, double max) {
        if (Abilities.clearPath(player, direction, max).length() < CombatStats.SHUNPO_MIN_DISTANCE) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.shunpo_blocked"));
            return false;
        }
        return true;
    }

    /** Flash-steps along {@code direction} through open space only, with the VFX lane's {@code effect} in {@code color}. */
    static void dash(ServerPlayer player, Vec3 direction, double max, VfxKind effect, int color) {
        Vec3 offset = Abilities.clearPath(player, direction, max);
        Vec3 start = player.position();
        player.teleportTo(player.getX() + offset.x, player.getY() + offset.y, player.getZ() + offset.z);
        player.resetFallDistance();
        Vfx.play(player.level(), start, effect, offset, 1f, color);
        player.level().playSound(null, player.blockPosition(), SoundEvents.PLAYER_ATTACK_SWEEP, player.getSoundSource(), 0.5f, 1.9f);
    }

    static void forget(Player player) {
        READY.remove(player.getUUID());
    }

    private PathTechniques() {
    }
}
