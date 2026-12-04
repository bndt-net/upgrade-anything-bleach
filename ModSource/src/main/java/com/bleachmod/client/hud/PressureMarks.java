package com.bleachmod.client.hud;

import java.util.List;

import com.bleachmod.core.pressure.PressureGapPayload;

import it.unimi.dsi.fastutil.ints.Int2IntOpenHashMap;

/**
 * Client copy of the outrank list the server last sent ({@link PressureGapPayload}): entity id to gap tier (1..4) and
 * whether that mob targets the local player, plus the tier of whatever is weighing on the player. Decides nothing.
 * Client only.
 */
public final class PressureMarks {
    private static final Int2IntOpenHashMap CODES = new Int2IntOpenHashMap();
    private static int feltTier;

    private PressureMarks() {
    }

    /** Network thread hands this to the main thread through the payload context; called on the client main thread. */
    public static void receive(PressureGapPayload payload) {
        CODES.clear();
        List<Integer> marks = payload.marks();
        for (int i = 0; i + 1 < marks.size(); i += 2) {
            CODES.put((int) marks.get(i), (int) marks.get(i + 1));
        }
        feltTier = payload.feltTier();
    }

    /** Gap tier of this entity over the local player, 0 if it does not outrank them (or the server did not say so). */
    public static int tier(int entityId) {
        return CODES.get(entityId) & PressureGapPayload.TIER_MASK;
    }

    public static boolean targetsYou(int entityId) {
        return (CODES.get(entityId) & PressureGapPayload.TARGETS_YOU) != 0;
    }

    public static Int2IntOpenHashMap all() {
        return CODES;
    }

    public static int feltTier() {
        return feltTier;
    }

    public static void clear() {
        CODES.clear();
        feltTier = 0;
    }
}
