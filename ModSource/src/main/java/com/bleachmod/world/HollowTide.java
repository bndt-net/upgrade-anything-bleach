package com.bleachmod.world;

import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.UUID;

import com.bleachmod.core.ModKeys;
import com.bleachmod.entity.HollowSpawns;
import com.bleachmod.entity.SpawnStats;
import com.bleachmod.entity.SpiritSense;
import com.bleachmod.quest.QuestEvent;
import com.bleachmod.quest.Quests;

import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.network.protocol.game.ClientboundSetSubtitleTextPacket;
import net.minecraft.network.protocol.game.ClientboundSetTitleTextPacket;
import net.minecraft.network.protocol.game.ClientboundSetTitlesAnimationPacket;
import net.minecraft.network.protocol.game.ClientboundSoundPacket;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.Difficulty;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.gamerules.GameRules;
import net.minecraft.world.level.levelgen.Heightmap;
import net.neoforged.neoforge.event.server.ServerStoppedEvent;

/**
 * The Hollow tide (Design/Expansion.md 21.2): every third Hueco Mundo night-cycle, for five minutes, Hollow packs led by
 * an Adjuchas pour in around every player in Hueco Mundo (packs: {@link HollowSpawns#tidePack}, numbers in {@link SpawnStats}). Hueco Mundo's time is fixed, so the cycle is counted in game
 * time ({@link WorldRules#TIDE_PERIOD_TICKS}); the tide is the last {@link WorldRules#TIDE_LENGTH_TICKS} of each
 * period. Because the client also knows the game time, it works out the tide (the red fog) itself: nothing is synced.
 * Hollows are chosen by the {@code bleachmod:hollow_tier_N} tags, never by class.
 */
public final class HollowTide {
    /** The server has announced the current tide. Reset when the server stops. */
    private static boolean running;
    /** Players who were above ground in Hueco Mundo when the tide began and have stayed so. */
    private static final Set<UUID> SURVIVORS = new HashSet<>();

    /** Whether a tide is running in {@code level}: only in Hueco Mundo, in the last stretch of each period. */
    public static boolean active(Level level) {
        return level.dimension() == ModKeys.HUECO_MUNDO && elapsed(level.getGameTime()) >= 0;
    }

    /** Ticks since the current tide began (negative between tides). */
    static long elapsed(long gameTime) {
        return Math.floorMod(gameTime, WorldRules.TIDE_PERIOD_TICKS) - (WorldRules.TIDE_PERIOD_TICKS - WorldRules.TIDE_LENGTH_TICKS);
    }

    /** 0..1: how strongly the red moon shows, fading in and out over {@link WorldRules#TIDE_FOG_FADE_TICKS}. */
    public static float redness(Level level, float partialTick) {
        if (!active(level)) {
            return 0f;
        }
        float since = elapsed(level.getGameTime()) + partialTick;
        float left = WorldRules.TIDE_LENGTH_TICKS - since;
        return Mth.clamp(Math.min(since, left) / WorldRules.TIDE_FOG_FADE_TICKS, 0f, 1f);
    }

    /** Server tick of Hueco Mundo (from WorldInit). */
    static void tick(ServerLevel level) {
        boolean now = active(level);
        long time = level.getGameTime();
        if (now && !running) {
            start(level, elapsed(time) <= WorldRules.TIDE_JOIN_GRACE_TICKS);
        } else if (!now && running) {
            end(level);
        }
        running = now;
        // Ambient Hollows (paused while a tide runs: the tide packs below take their place, so the two never stack).
        HollowSpawns.tickHueco(level, now);
        if (!now) {
            return;
        }
        if (time % 20 == 0) {
            SURVIVORS.removeIf(id -> {
                ServerPlayer player = level.getServer().getPlayerList().getPlayer(id);
                return player == null || player.level() != level || !eligible(level, player);
            });
        }
        if (time % SpawnStats.TIDE_PACK_INTERVAL == 0 && level.getDifficulty() != Difficulty.PEACEFUL
                && level.getGameRules().get(GameRules.SPAWN_MOBS)) {
            for (ServerPlayer player : List.copyOf(level.players())) {
                if (SpiritSense.hunts(player)) {
                    HollowSpawns.tidePack(level, player);
                }
            }
        }
    }

    static void onServerStopped(ServerStoppedEvent event) {
        running = false;
        SURVIVORS.clear();
        HollowSpawns.reset();
    }

    private static void start(ServerLevel level, boolean fresh) {
        SURVIVORS.clear();
        for (ServerPlayer player : level.players()) {
            if (!SpiritSense.hunts(player)) {
                continue; // a player Hollows cannot notice feels no tide: no title, no horn, no packs, no quest
            }
            announce(player, "title.bleachmod.tide", "title.bleachmod.tide.subtitle");
            if (fresh && eligible(level, player)) {
                SURVIVORS.add(player.getUUID());
            }
        }
    }

    private static void end(ServerLevel level) {
        for (ServerPlayer player : level.players()) {
            if (SURVIVORS.contains(player.getUUID()) && eligible(level, player)) {
                Quests.trigger(player, QuestEvent.ABILITY, WorldRules.TIDE_QUEST_TARGET, 1);
                player.sendSystemMessage(Component.translatable("message.bleachmod.tide_survived").withStyle(ChatFormatting.GOLD));
            } else if (SpiritSense.hunts(player)) {
                player.sendSystemMessage(Component.translatable("message.bleachmod.tide_end").withStyle(ChatFormatting.GRAY));
            }
        }
        SURVIVORS.clear();
    }

    /** Title, subtitle and a raid horn heard by this player alone. */
    private static void announce(ServerPlayer player, String title, String subtitle) {
        player.connection.send(new ClientboundSetTitlesAnimationPacket(10, 70, 20));
        player.connection.send(new ClientboundSetTitleTextPacket(Component.translatable(title).withStyle(ChatFormatting.DARK_RED)));
        player.connection.send(new ClientboundSetSubtitleTextPacket(Component.translatable(subtitle).withStyle(ChatFormatting.RED)));
        player.connection.send(new ClientboundSoundPacket(SoundEvents.RAID_HORN, SoundSource.HOSTILE, player.getX(), player.getY(), player.getZ(),
                64f, 1f, player.getRandom().nextLong()));
    }

    /** Alive, hunted by Hollows (spirit sense), not a spectator, and above ground (feet near the surface at their X/Z). */
    private static boolean eligible(ServerLevel level, ServerPlayer player) {
        if (!player.isAlive() || player.isSpectator() || !SpiritSense.hunts(player)) {
            return false;
        }
        int surface = level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, player.getBlockX(), player.getBlockZ());
        return player.getBlockY() >= surface - WorldRules.TIDE_SURFACE_TOLERANCE;
    }

    private HollowTide() {
    }
}
