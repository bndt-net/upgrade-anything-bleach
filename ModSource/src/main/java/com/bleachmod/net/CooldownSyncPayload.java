package com.bleachmod.net;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.WeakHashMap;

import com.bleachmod.BleachMod;
import com.bleachmod.combat.CombatHooks;
import com.bleachmod.combat.Technique;

import io.netty.buffer.ByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.server.level.ServerPlayer;
import net.neoforged.neoforge.network.PacketDistributor;

/**
 * Server to the owning player only: the ability-key and sword-technique cooldowns, for the HUD pips. Sent from
 * {@code combat.Abilities.handle} after a key press, and only when a ready time actually changed.
 *
 * <p>{@code abilities}: remaining ticks per {@link Ability} ordinal. {@code techniques}: flat pairs of
 * ({@link Technique} ordinal, remaining ticks), only for techniques still cooling down. The client handler is
 * registered in {@code client.HudClient}. COMMON class: nothing client-only here.
 */
public record CooldownSyncPayload(List<Integer> abilities, List<Integer> techniques) implements CustomPacketPayload {
    public static final CustomPacketPayload.Type<CooldownSyncPayload> TYPE =
            new CustomPacketPayload.Type<>(BleachMod.id("cooldown_sync"));

    public static final StreamCodec<ByteBuf, List<Integer>> INTS = ByteBufCodecs.VAR_INT.apply(ByteBufCodecs.list(256));
    public static final StreamCodec<ByteBuf, CooldownSyncPayload> STREAM_CODEC = StreamCodec.composite(
            INTS, CooldownSyncPayload::abilities,
            INTS, CooldownSyncPayload::techniques,
            CooldownSyncPayload::new);

    /** Last ready stamps sent to each player (abilities then techniques, by ordinal; 0 = ready). Server thread only. */
    private static final Map<ServerPlayer, long[]> SENT = new WeakHashMap<>();

    @Override
    public CustomPacketPayload.Type<? extends CustomPacketPayload> type() {
        return TYPE;
    }

    /**
     * Server: sends this player their cooldowns if any changed since the last send. {@code abilityReady} is the game
     * time each ability (by ordinal) is ready again.
     */
    public static void sync(ServerPlayer player, long[] abilityReady) {
        long now = player.level().getGameTime();
        Technique[] all = Technique.values();
        int na = Ability.values().length;
        long[] stamps = new long[na + all.length];
        for (int i = 0; i < na && i < abilityReady.length; i++) {
            stamps[i] = abilityReady[i] > now ? abilityReady[i] : 0L;
        }
        Map<Technique, Long> techniques = techniqueStamps(player.getUUID());
        if (techniques != null) {
            for (Map.Entry<Technique, Long> e : techniques.entrySet()) {
                long at = e.getValue() == null ? 0L : e.getValue();
                stamps[na + e.getKey().ordinal()] = at > now ? at : 0L;
            }
        }
        long[] last = SENT.get(player);
        if (last != null && Arrays.equals(last, stamps)) {
            return;
        }
        SENT.put(player, stamps);
        List<Integer> abilities = new ArrayList<>(na);
        for (int i = 0; i < na; i++) {
            abilities.add(remaining(stamps[i], now));
        }
        List<Integer> techs = new ArrayList<>();
        for (int t = 0; t < all.length; t++) {
            int left = remaining(stamps[na + t], now);
            if (left > 0) {
                techs.add(t);
                techs.add(left);
            }
        }
        PacketDistributor.sendToPlayer(player, new CooldownSyncPayload(abilities, techs));
    }

    private static int remaining(long at, long now) {
        return at > now ? (int) Math.min(Integer.MAX_VALUE, at - now) : 0;
    }

    /** The technique ready times kept by the combat lane, through its read-only hook. */
    private static Map<Technique, Long> techniqueStamps(UUID id) {
        return CombatHooks.techniqueReadyTimes(id);
    }
}
