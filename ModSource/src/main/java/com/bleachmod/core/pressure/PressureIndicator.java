package com.bleachmod.core.pressure;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;

import com.bleachmod.BleachMod;
import com.bleachmod.core.SpiritPressure;
import com.bleachmod.progression.Progression;

import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.AABB;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.network.PacketDistributor;
import net.neoforged.neoforge.network.event.RegisterPayloadHandlersEvent;

/**
 * The "this being outranks you" indicator, server half (Design/Expansion.md section 24). Once a second, from
 * {@link SpiritPressure#onPlayerTick}, it works out which spirit beings within {@link SpiritPressure#INDICATOR_RANGE}
 * outrank the player and by which gap tier, and sends that list to the player only when it changed. The client never
 * computes a rating: pack ratings, Sekkiseki and cuffs are all only known here.
 *
 * <p>Who gets a list: a player who is not a spectator and is either Creative or {@link SpiritPressure#noticeable}
 * (a player who cannot sense Hollows must not learn where they are). Which beings: see
 * {@link SpiritPressure#indicates}. Players are never marked. Invisible mobs are never marked.
 */
@EventBusSubscriber(modid = BleachMod.MODID)
public final class PressureIndicator {
    /** Most marks sent at once (nearest first). */
    public static final int MAX_MARKS = 32;

    private record Sent(int feltTier, int yours, int[] marks) {
    }

    /** What each player was last sent. Server thread only. */
    private static final Map<UUID, Sent> SENT = new ConcurrentHashMap<>();
    private static final int[] NONE = new int[0];

    private PressureIndicator() {
    }

    @SubscribeEvent
    static void registerPayloads(RegisterPayloadHandlersEvent event) {
        event.registrar("2").playToClient(PressureGapPayload.TYPE, PressureGapPayload.STREAM_CODEC); // handler: client.HudClient
    }

    /**
     * Called once a second per player by the pressure scan. {@code mine} is the player's rating (sent along so the HUD can
     * set a goggles reading against it); {@code feltTier} the gap tier of the strongest being weighing on them right now
     * (0 if none, always 0 off the Spiritual Pressure path).
     */
    public static void update(ServerPlayer player, ServerLevel level, int mine, int feltTier) {
        int[] marks = NONE;
        // Only a player with the Reiatsu awakening senses other beings' pressure (owner rule 2026-12-05).
        if (!player.isSpectator() && Progression.get(player).isAwakened()
                && (player.isCreative() || SpiritPressure.noticeable(player))) {
            marks = scan(player, level, mine);
        }
        Sent last = SENT.get(player.getUUID());
        if (last != null && last.feltTier() == feltTier && last.yours() == mine && Arrays.equals(last.marks(), marks)) {
            return;
        }
        SENT.put(player.getUUID(), new Sent(feltTier, mine, marks));
        List<Integer> list = new ArrayList<>(marks.length);
        for (int v : marks) {
            list.add(v);
        }
        PacketDistributor.sendToPlayer(player, new PressureGapPayload(feltTier, mine, list));
    }

    private static int[] scan(ServerPlayer player, ServerLevel level, int mine) {
        double range = SpiritPressure.INDICATOR_RANGE;
        AABB box = player.getBoundingBox().inflate(range);
        List<LivingEntity> found = level.getEntitiesOfClass(LivingEntity.class, box, e -> e != player && e.isAlive()
                && !(e instanceof Player) && !e.isInvisibleTo(player) && player.distanceToSqr(e) <= range * range
                && SpiritPressure.indicates(e));
        if (found.isEmpty()) {
            return NONE;
        }
        found.sort((a, b) -> Double.compare(player.distanceToSqr(a), player.distanceToSqr(b)));
        int[] out = new int[Math.min(found.size(), MAX_MARKS) * 2];
        int n = 0;
        for (LivingEntity e : found) {
            if (n >= out.length) {
                break;
            }
            int tier = SpiritPressure.gapTier(SpiritPressure.rating(e), mine);
            if (tier <= 0) {
                continue;
            }
            int code = tier | (e instanceof Mob mob && mob.getTarget() == player ? PressureGapPayload.TARGETS_YOU : 0);
            out[n++] = e.getId();
            out[n++] = code;
        }
        if (n == 0) {
            return NONE;
        }
        int[] trimmed = Arrays.copyOf(out, n);
        // Stable order so an unchanged set compares equal however the distances shuffle.
        sortPairs(trimmed);
        return trimmed;
    }

    /** Sorts (id, code) pairs by id. Tiny arrays: insertion sort. */
    private static void sortPairs(int[] a) {
        for (int i = 2; i < a.length; i += 2) {
            int id = a[i], code = a[i + 1];
            int j = i - 2;
            while (j >= 0 && a[j] > id) {
                a[j + 2] = a[j];
                a[j + 3] = a[j + 1];
                j -= 2;
            }
            a[j + 2] = id;
            a[j + 3] = code;
        }
    }

    public static void forget(UUID player) {
        SENT.remove(player);
    }
}
