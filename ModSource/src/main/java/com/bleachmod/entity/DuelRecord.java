package com.bleachmod.entity;

import java.util.HashMap;
import java.util.List;
import java.util.Map;

import com.mojang.serialization.Codec;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;

/**
 * A player's duel history (saved on the player, kept through death): captains beaten at least once, and the game
 * time from which each captain may be challenged again. Immutable; change with the with... methods.
 */
public record DuelRecord(List<String> wins, Map<String, Long> retryAt, Map<String, Long> espadaRewardAt) {
    public static final DuelRecord EMPTY = new DuelRecord(List.of(), Map.of(), Map.of());

    public static final MapCodec<DuelRecord> CODEC = RecordCodecBuilder.mapCodec(i -> i.group(
            Codec.STRING.listOf().optionalFieldOf("wins", List.of()).forGetter(DuelRecord::wins),
            Codec.unboundedMap(Codec.STRING, Codec.LONG).optionalFieldOf("retry_at", Map.of()).forGetter(DuelRecord::retryAt),
            Codec.unboundedMap(Codec.STRING, Codec.LONG).optionalFieldOf("espada_reward_at", Map.of()).forGetter(DuelRecord::espadaRewardAt)
    ).apply(i, DuelRecord::new));

    public boolean beat(String captainId) {
        return this.wins.contains(captainId);
    }

    public long retryAt(String captainId) {
        return this.retryAt.getOrDefault(captainId, 0L);
    }

    public DuelRecord withWin(String captainId) {
        if (beat(captainId)) return this;
        List<String> w = new java.util.ArrayList<>(this.wins);
        w.add(captainId);
        return new DuelRecord(List.copyOf(w), this.retryAt, this.espadaRewardAt);
    }

    public DuelRecord withRetryAt(String captainId, long gameTime) {
        Map<String, Long> r = new HashMap<>(this.retryAt);
        r.put(captainId, gameTime);
        return new DuelRecord(this.wins, Map.copyOf(r), this.espadaRewardAt);
    }

    /** Real time (epoch ms) this player last earned an Espada's full reward, or 0. */
    public long espadaRewardAt(String espadaId) {
        return this.espadaRewardAt.getOrDefault(espadaId, 0L);
    }

    public DuelRecord withEspadaReward(String espadaId, long epochMillis) {
        Map<String, Long> r = new HashMap<>(this.espadaRewardAt);
        r.put(espadaId, epochMillis);
        return new DuelRecord(this.wins, this.retryAt, Map.copyOf(r));
    }
}
