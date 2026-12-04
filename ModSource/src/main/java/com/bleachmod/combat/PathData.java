package com.bleachmod.combat;

import com.mojang.serialization.Codec;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;

/**
 * The Quincy and Fullbringer counters the stage requirements and the balance of souls need. Saved on the player
 * ({@link CombatAttachments#PATH}), kept through death, never synced (only the server reads it).
 *
 * @param arrowsLanded  Heilig Pfeil arrows that hit a living target (Ginrei Kojaku needs 500)
 * @param fragments     Hollow Fragments absorbed through the Fullbring Focus (Clad Fullbring needs 50)
 * @param core          a Vasto Core was absorbed through the Focus (Completed Fullbring)
 * @param dayStart      game time at which the current balance-of-souls day began
 * @param dayKills      Hollows destroyed by this Quincy since {@code dayStart}
 * @param balanceUntil  game time until which Hollow spawns rise near this Quincy
 */
public record PathData(int arrowsLanded, int fragments, boolean core, long dayStart, int dayKills, long balanceUntil) {
    public static final PathData DEFAULT = new PathData(0, 0, false, 0L, 0, 0L);

    public static final MapCodec<PathData> CODEC = RecordCodecBuilder.mapCodec(i -> i.group(
            Codec.INT.optionalFieldOf("arrows_landed", 0).forGetter(PathData::arrowsLanded),
            Codec.INT.optionalFieldOf("fragments", 0).forGetter(PathData::fragments),
            Codec.BOOL.optionalFieldOf("core", false).forGetter(PathData::core),
            Codec.LONG.optionalFieldOf("day_start", 0L).forGetter(PathData::dayStart),
            Codec.INT.optionalFieldOf("day_kills", 0).forGetter(PathData::dayKills),
            Codec.LONG.optionalFieldOf("balance_until", 0L).forGetter(PathData::balanceUntil)
    ).apply(i, PathData::new));

    public PathData withArrowsLanded(int v) {
        return new PathData(v, fragments, core, dayStart, dayKills, balanceUntil);
    }

    public PathData withFragments(int v) {
        return new PathData(arrowsLanded, v, core, dayStart, dayKills, balanceUntil);
    }

    public PathData withCore(boolean v) {
        return new PathData(arrowsLanded, fragments, v, dayStart, dayKills, balanceUntil);
    }

    public PathData withDay(long start, int kills) {
        return new PathData(arrowsLanded, fragments, core, start, kills, balanceUntil);
    }

    public PathData withBalanceUntil(long v) {
        return new PathData(arrowsLanded, fragments, core, dayStart, dayKills, v);
    }
}
