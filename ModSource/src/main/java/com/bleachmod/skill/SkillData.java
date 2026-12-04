package com.bleachmod.skill;

import java.util.HashMap;
import java.util.Map;

import com.mojang.serialization.Codec;

import io.netty.buffer.ByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;

/**
 * A player's skill ranks: node id to rank (1..max). Immutable; change it with {@link #with} and store it through
 * {@link Skills}. Ids the table no longer knows are kept but count for nothing. COMMON class.
 */
public record SkillData(Map<String, Integer> ranks) {
    public static final SkillData EMPTY = new SkillData(Map.of());

    public static final Codec<SkillData> CODEC = Codec.unboundedMap(Codec.STRING, Codec.INT)
            .xmap(SkillData::new, SkillData::ranks);

    public static final StreamCodec<ByteBuf, SkillData> STREAM_CODEC = ByteBufCodecs.<ByteBuf, String, Integer, Map<String, Integer>>map(
                    HashMap::new, ByteBufCodecs.STRING_UTF8, ByteBufCodecs.VAR_INT, 256)
            .map(SkillData::new, SkillData::ranks);

    public SkillData {
        ranks = Map.copyOf(ranks);
    }

    public int rank(String id) {
        return ranks.getOrDefault(id, 0);
    }

    public boolean isEmpty() {
        return ranks.isEmpty();
    }

    /** A copy with {@code id} at {@code rank} (0 removes it). */
    public SkillData with(String id, int rank) {
        Map<String, Integer> next = new HashMap<>(ranks);
        if (rank <= 0) {
            next.remove(id);
        } else {
            next.put(id, rank);
        }
        return new SkillData(next);
    }
}
