package com.bleachmod.progression;

import com.mojang.serialization.Codec;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;

import io.netty.buffer.ByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;

/**
 * Everything the mod remembers about one player. Immutable: change it with the
 * {@code with...} methods and store the result with {@link Progression#set}.
 *
 * @param stage   highest stage reached, one of the {@link Stage} constants
 * @param level   spirit level, 0..{@link Progression#MAX_LEVEL}
 * @param xp      spirit XP gathered towards the next level
 * @param reiatsu current spirit energy
 * @param release Zanpakuto form in use right now: 0 sealed, 1 Shikai, 2 Bankai
 * @param masked  true while Hollowfication is active
 * @param flags   bit set of one-off achievements, see the FLAG_ constants
 * @param path    which kind of spirit user the player is, one of the PATH_ constants
 * @param rank    Gotei 13 rank, 0 (none) to 6 (Captain-Commander); see Design/Factions.md
 */
public record SoulData(int stage, int level, int xp, float reiatsu, int release, boolean masked, int flags, int path, int rank) {
    /** Meditated with the sword (Jinzen); needed for Shikai. */
    public static final int FLAG_JINZEN = 1;
    /** Killed a Vasto Lorde; needed for Bankai. */
    public static final int FLAG_VASTO_SLAIN = 1 << 1;
    /** Killed the Horned Hollow; needed for Hollowfication. */
    public static final int FLAG_INNER_HOLLOW = 1 << 2;

    /** No path chosen yet. A player saved before paths existed with stage 1+ counts as a Soul Reaper. */
    public static final int PATH_NONE = 0;
    public static final int PATH_SOUL_REAPER = 1;
    public static final int PATH_QUINCY = 2;
    public static final int PATH_FULLBRINGER = 3;
    public static final int MAX_RANK = 6;

    public static final SoulData DEFAULT = new SoulData(Stage.HUMAN, 0, 0, 0f, 0, false, 0, PATH_NONE, 0);

    public static final MapCodec<SoulData> CODEC = RecordCodecBuilder.mapCodec(i -> i.group(
            Codec.INT.optionalFieldOf("stage", 0).forGetter(SoulData::stage),
            Codec.INT.optionalFieldOf("level", 0).forGetter(SoulData::level),
            Codec.INT.optionalFieldOf("xp", 0).forGetter(SoulData::xp),
            Codec.FLOAT.optionalFieldOf("reiatsu", 0f).forGetter(SoulData::reiatsu),
            Codec.INT.optionalFieldOf("release", 0).forGetter(SoulData::release),
            Codec.BOOL.optionalFieldOf("masked", false).forGetter(SoulData::masked),
            Codec.INT.optionalFieldOf("flags", 0).forGetter(SoulData::flags),
            Codec.INT.optionalFieldOf("path", 0).forGetter(SoulData::path),
            Codec.INT.optionalFieldOf("rank", 0).forGetter(SoulData::rank)
    ).apply(i, SoulData::new));

    public static final StreamCodec<ByteBuf, SoulData> STREAM_CODEC = StreamCodec.composite(
            ByteBufCodecs.VAR_INT, SoulData::stage,
            ByteBufCodecs.VAR_INT, SoulData::level,
            ByteBufCodecs.VAR_INT, SoulData::xp,
            ByteBufCodecs.FLOAT, SoulData::reiatsu,
            ByteBufCodecs.VAR_INT, SoulData::release,
            ByteBufCodecs.BOOL, SoulData::masked,
            ByteBufCodecs.VAR_INT, SoulData::flags,
            ByteBufCodecs.VAR_INT, SoulData::path,
            ByteBufCodecs.VAR_INT, SoulData::rank,
            SoulData::new);

    public boolean hasFlag(int flag) {
        return (flags & flag) != 0;
    }

    /** Has awakened spirit power on any path (Soul Reaper, Quincy or Fullbringer). */
    public boolean isAwakened() {
        return stage >= Stage.SOUL_REAPER;
    }

    /** Awakened and on the Soul Reaper path (the default path for players saved before paths existed). */
    public boolean isSoulReaper() {
        return stage >= Stage.SOUL_REAPER && (path == PATH_SOUL_REAPER || path == PATH_NONE);
    }

    public boolean isQuincy() {
        return stage >= Stage.SOUL_REAPER && path == PATH_QUINCY;
    }

    public boolean isFullbringer() {
        return stage >= Stage.SOUL_REAPER && path == PATH_FULLBRINGER;
    }

    public SoulData withPath(int v) {
        return new SoulData(stage, level, xp, reiatsu, release, masked, flags, v, rank);
    }

    public SoulData withRank(int v) {
        return new SoulData(stage, level, xp, reiatsu, release, masked, flags, path, v);
    }

    public SoulData withStage(int v) {
        return new SoulData(v, level, xp, reiatsu, release, masked, flags, path, rank);
    }

    public SoulData withLevel(int v) {
        return new SoulData(stage, v, xp, reiatsu, release, masked, flags, path, rank);
    }

    public SoulData withXp(int v) {
        return new SoulData(stage, level, v, reiatsu, release, masked, flags, path, rank);
    }

    public SoulData withReiatsu(float v) {
        return new SoulData(stage, level, xp, v, release, masked, flags, path, rank);
    }

    public SoulData withRelease(int v) {
        return new SoulData(stage, level, xp, reiatsu, v, masked, flags, path, rank);
    }

    public SoulData withMasked(boolean v) {
        return new SoulData(stage, level, xp, reiatsu, release, v, flags, path, rank);
    }

    public SoulData withoutFlag(int flag) {
        return new SoulData(stage, level, xp, reiatsu, release, masked, flags & ~flag, path, rank);
    }

    public SoulData withFlag(int flag) {
        return new SoulData(stage, level, xp, reiatsu, release, masked, flags | flag, path, rank);
    }
}
