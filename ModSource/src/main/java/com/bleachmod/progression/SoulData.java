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
 * @param bonusSkillPoints skill points from outside the level formula (the pack's Awakening Insight, through
 *                pack compat), 0 or more; added by {@link Progression#addBonusSkillPoints}. Kept through death, a
 *                change of path and a skill-tree reset; only {@code /bleach reset} clears it.
 * @param zanpakuto the Zanpakuto spirit id the player rolled ({@code combat.ZanpakutoSpirit#id()}), "" none yet: what
 *                their Asauchi becomes (Design/Zanpakuto.md, "Which sword"). Rolled once on becoming a Soul Reaper
 *                ({@code combat.SpiritRoll}); kept through death; changed only by an operator, a Name Slip, the
 *                Reforging Pool or the Ritual of Surrender; cleared when the player leaves the Soul Reaper path.
 */
public record SoulData(int stage, int level, int xp, float reiatsu, int release, boolean masked, int flags, int path, int rank,
        int bonusSkillPoints, String zanpakuto) {
    /** Meditated with the sword (Jinzen); needed for Shikai. */
    public static final int FLAG_JINZEN = 1;
    /** Killed a Vasto Lorde; needed for Bankai. */
    public static final int FLAG_VASTO_SLAIN = 1 << 1;
    /** Killed the Horned Hollow; needed for Hollowfication. */
    public static final int FLAG_INNER_HOLLOW = 1 << 2;
    /**
     * Awakened with no discipline taken yet (the pack's Awaken screen woke the Reiatsu; an Asauchi, a Quincy Cross or
     * a memento still decides Soul Reaper, Quincy or Fullbringer). Not an achievement: it only counts together with
     * stage 1+ and {@link #PATH_NONE}, see {@link #isUndecided()}. Set by {@link Progression#awaken} alone and cleared
     * by every {@link #withPath}. Without it, stage 1+ and {@link #PATH_NONE} is a save from before paths existed and
     * counts as a Soul Reaper.
     */
    public static final int FLAG_UNDECIDED = 1 << 3;
    /**
     * The rolled {@link #zanpakuto} has not been shown to the player yet: its reveal plays at the next chance (also after
     * a logout in the middle of it). Not an achievement. Set and cleared by {@code combat.SpiritRoll} only.
     */
    public static final int FLAG_SPIRIT_UNSEEN = 1 << 4;

    /**
     * No path chosen yet. A player saved before paths existed with stage 1+ counts as a Soul Reaper; one with
     * {@link #FLAG_UNDECIDED} is awakened and has not chosen ({@link #isUndecided()}).
     */
    public static final int PATH_NONE = 0;
    public static final int PATH_SOUL_REAPER = 1;
    public static final int PATH_QUINCY = 2;
    public static final int PATH_FULLBRINGER = 3;
    /** The Hollow (Arrancar) path, Design/Paths.md "Hollow (Arrancar)": Hollow, Adjuchas, Arrancar, Resurrección. */
    public static final int PATH_HOLLOW = 4;
    /** The highest PATH_ constant: loops over every path run {@code PATH_NONE..MAX_PATH} or {@code PATH_SOUL_REAPER..MAX_PATH}. */
    public static final int MAX_PATH = PATH_HOLLOW;
    public static final int MAX_RANK = 6;

    public static final SoulData DEFAULT = new SoulData(Stage.HUMAN, 0, 0, 0f, 0, false, 0, PATH_NONE, 0, 0, "");

    public static final MapCodec<SoulData> CODEC = RecordCodecBuilder.mapCodec(i -> i.group(
            Codec.INT.optionalFieldOf("stage", 0).forGetter(SoulData::stage),
            Codec.INT.optionalFieldOf("level", 0).forGetter(SoulData::level),
            Codec.INT.optionalFieldOf("xp", 0).forGetter(SoulData::xp),
            Codec.FLOAT.optionalFieldOf("reiatsu", 0f).forGetter(SoulData::reiatsu),
            Codec.INT.optionalFieldOf("release", 0).forGetter(SoulData::release),
            Codec.BOOL.optionalFieldOf("masked", false).forGetter(SoulData::masked),
            Codec.INT.optionalFieldOf("flags", 0).forGetter(SoulData::flags),
            Codec.INT.optionalFieldOf("path", 0).forGetter(SoulData::path),
            Codec.INT.optionalFieldOf("rank", 0).forGetter(SoulData::rank),
            Codec.INT.optionalFieldOf("bonus_skill_points", 0).forGetter(SoulData::bonusSkillPoints),
            Codec.STRING.optionalFieldOf("zanpakuto", "").forGetter(SoulData::zanpakuto)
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
            ByteBufCodecs.VAR_INT, SoulData::bonusSkillPoints,
            ByteBufCodecs.STRING_UTF8, SoulData::zanpakuto,
            SoulData::new);

    public boolean hasFlag(int flag) {
        return (flags & flag) != 0;
    }

    /** Has awakened spirit power: on a path (Soul Reaper, Quincy or Fullbringer), or with none taken yet. */
    public boolean isAwakened() {
        return stage >= Stage.SOUL_REAPER;
    }

    /**
     * Awakened, and no discipline taken yet: Reiatsu, spirit levels and the shared skills, but no path's abilities,
     * ranks or stages, and Hollows notice this player no sooner than a Human ({@link #hasDiscipline()}). Never true for
     * a save from before paths existed (that one is a Soul Reaper).
     */
    public boolean isUndecided() {
        return stage >= Stage.SOUL_REAPER && path == PATH_NONE && (flags & FLAG_UNDECIDED) != 0;
    }

    /**
     * Awakened as a Soul Reaper, a Quincy, a Fullbringer or a Hollow. Only then does the awakened spirit show to Hollows by
     * itself; a Human and an undecided player are judged by latent Reiatsu ({@code SpiritPressure.noticeable}).
     */
    public boolean hasDiscipline() {
        return isAwakened() && !isUndecided();
    }

    /** Awakened and on the Soul Reaper path (the default path for players saved before paths existed). */
    public boolean isSoulReaper() {
        return stage >= Stage.SOUL_REAPER && (path == PATH_SOUL_REAPER || path == PATH_NONE && (flags & FLAG_UNDECIDED) == 0);
    }

    public boolean isQuincy() {
        return stage >= Stage.SOUL_REAPER && path == PATH_QUINCY;
    }

    public boolean isFullbringer() {
        return stage >= Stage.SOUL_REAPER && path == PATH_FULLBRINGER;
    }

    /** Awakened on the Hollow (Arrancar) path. A Hollow player is not a Hollow mob: it is never in {@code ModKeys.HOLLOWS}. */
    public boolean isHollow() {
        return stage >= Stage.SOUL_REAPER && path == PATH_HOLLOW;
    }

    /** Sets the path (or none) and ends the undecided state: only {@link Progression#awaken} makes a player undecided. */
    public SoulData withPath(int v) {
        return new SoulData(stage, level, xp, reiatsu, release, masked, flags & ~FLAG_UNDECIDED, v, rank, bonusSkillPoints, zanpakuto);
    }

    public SoulData withRank(int v) {
        return new SoulData(stage, level, xp, reiatsu, release, masked, flags, path, v, bonusSkillPoints, zanpakuto);
    }

    public SoulData withStage(int v) {
        return new SoulData(v, level, xp, reiatsu, release, masked, flags, path, rank, bonusSkillPoints, zanpakuto);
    }

    public SoulData withLevel(int v) {
        return new SoulData(stage, v, xp, reiatsu, release, masked, flags, path, rank, bonusSkillPoints, zanpakuto);
    }

    public SoulData withXp(int v) {
        return new SoulData(stage, level, v, reiatsu, release, masked, flags, path, rank, bonusSkillPoints, zanpakuto);
    }

    public SoulData withReiatsu(float v) {
        return new SoulData(stage, level, xp, v, release, masked, flags, path, rank, bonusSkillPoints, zanpakuto);
    }

    public SoulData withRelease(int v) {
        return new SoulData(stage, level, xp, reiatsu, v, masked, flags, path, rank, bonusSkillPoints, zanpakuto);
    }

    public SoulData withMasked(boolean v) {
        return new SoulData(stage, level, xp, reiatsu, release, v, flags, path, rank, bonusSkillPoints, zanpakuto);
    }

    public SoulData withoutFlag(int flag) {
        return new SoulData(stage, level, xp, reiatsu, release, masked, flags & ~flag, path, rank, bonusSkillPoints, zanpakuto);
    }

    /** Sets the bonus skill points (never below 0). */
    public SoulData withBonusSkillPoints(int v) {
        return new SoulData(stage, level, xp, reiatsu, release, masked, flags, path, rank, Math.max(0, v), zanpakuto);
    }

    /** Sets the rolled Zanpakuto spirit id ("" = none rolled yet; null counts as ""). */
    public SoulData withZanpakuto(String v) {
        return new SoulData(stage, level, xp, reiatsu, release, masked, flags, path, rank, bonusSkillPoints, v == null ? "" : v);
    }

    /** True once a Zanpakuto spirit has been rolled (or set) for this player. */
    public boolean hasZanpakuto() {
        return !zanpakuto.isEmpty();
    }

    public SoulData withFlag(int flag) {
        return new SoulData(stage, level, xp, reiatsu, release, masked, flags | flag, path, rank, bonusSkillPoints, zanpakuto);
    }
}
