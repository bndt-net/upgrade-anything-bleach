package com.bleachmod.combat;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

import com.bleachmod.BleachMod;
import com.bleachmod.progression.Progression;
import com.bleachmod.progression.SoulData;
import com.bleachmod.quest.QuestEvent;
import com.bleachmod.quest.Quests;

import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.level.Level;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.Vec3;

/**
 * The Jinzen ritual: sneak and hold use with the Asauchi or the sealed sword while standing still.
 * Each full second costs Reiatsu, fires {@link QuestEvent#JINZEN_SECOND}, and grows the Asauchi or adds to the
 * sealed sword's Jinzen time (60 s in total earns the Jinzen flag).
 */
final class Jinzen {
    static final int USE_TICKS = 72000;
    /** The World lane's Dangai (by id, so this lane does not import world classes). */
    private static final ResourceKey<Level> DANGAI = ResourceKey.create(Registries.DIMENSION, BleachMod.id("dangai"));
    private static final int TICKS_PER_SECOND = 20;
    /** Where each meditating player started the current second. Server side only. */
    private static final Map<UUID, Vec3> ANCHOR = new HashMap<>();

    static void begin(Player player) {
        if (player instanceof ServerPlayer) {
            ANCHOR.put(player.getUUID(), player.position());
        }
    }

    static void forget(Player player) {
        ANCHOR.remove(player.getUUID());
    }

    /** Called every use tick on the server. */
    static void tick(ServerPlayer player, ItemStack stack, int usedTicks) {
        if (!player.isShiftKeyDown()) {
            player.stopUsingItem();
            forget(player);
            return;
        }
        if (usedTicks <= 0 || usedTicks % TICKS_PER_SECOND != 0) {
            return;
        }
        Vec3 here = player.position();
        Vec3 anchor = ANCHOR.put(player.getUUID(), here);
        if (anchor == null || anchor.distanceTo(here) > CombatStats.JINZEN_STILL_DISTANCE) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.jinzen_still"));
            return;
        }
        if (!Progression.spend(player, CombatStats.JINZEN_REIATSU_PER_SECOND)) {
            player.stopUsingItem();
            forget(player);
            return;
        }
        Quests.trigger(player, QuestEvent.JINZEN_SECOND, "", 1);
        ((ServerLevel) player.level()).sendParticles(ParticleTypes.ENCHANT, player.getX(), player.getY() + 1, player.getZ(),
                8, 0.6, 0.6, 0.6, 0.4);
        // The Dangai (Balance.md finding 21): x3 Imprint and Jinzen time, and spirit XP every second.
        boolean dangai = player.level().dimension() == DANGAI;
        int times = dangai ? CombatStats.DANGAI_JINZEN_MULTIPLIER : 1;
        if (TrainingGear.onMat(player) && (usedTicks / TICKS_PER_SECOND) % CombatStats.MAT_JINZEN_BONUS_EVERY == 0) {
            // Meditation Mat: every fourth second counts twice, so Jinzen goes 25% faster.
            times += dangai ? CombatStats.DANGAI_JINZEN_MULTIPLIER : 1;
        }
        if (dangai) {
            Progression.awardXp(player, CombatStats.DANGAI_JINZEN_XP_BASE
                    + Progression.get(player).level() / CombatStats.DANGAI_JINZEN_XP_LEVEL_DIVISOR);
        }
        if (stack.is(CombatItems.ASAUCHI.get())) {
            SoulAffinity.onJinzenSecond(stack, usedTicks / TICKS_PER_SECOND);
            Imprint.addToStack(player, stack, CombatStats.JINZEN_IMPRINT_PER_SECOND * times);
            player.sendOverlayMessage(Component.translatable("message.bleachmod.jinzen_imprint",
                    Imprint.get(stack), CombatStats.imprintMax()));
        } else {
            int seconds = stack.getOrDefault(CombatComponents.JINZEN_SECONDS.get(), 0) + times;
            stack.set(CombatComponents.JINZEN_SECONDS.get(), seconds);
            if (seconds >= CombatStats.JINZEN_SECONDS_FOR_FLAG) {
                boolean had = Progression.get(player).hasFlag(SoulData.FLAG_JINZEN);
                Progression.grantFlag(player, SoulData.FLAG_JINZEN);
                if (!had && Progression.get(player).hasFlag(SoulData.FLAG_JINZEN)) {
                    player.sendSystemMessage(Component.translatable("message.bleachmod.jinzen_done"));
                }
            }
            player.sendOverlayMessage(Component.translatable("message.bleachmod.jinzen_seconds",
                    Math.min(seconds, CombatStats.JINZEN_SECONDS_FOR_FLAG), CombatStats.JINZEN_SECONDS_FOR_FLAG));
        }
    }

    private Jinzen() {
    }
}
