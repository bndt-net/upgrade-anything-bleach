package com.bleachmod.progression;

/** The progression ladder. Stored as an int in {@link SoulData#stage()}. */
public final class Stage {
    public static final int HUMAN = 0;
    public static final int SOUL_REAPER = 1;
    public static final int SHIKAI = 2;
    public static final int BANKAI = 3;
    public static final int VISORED = 4;

    /** Spirit level needed before each stage can be earned (index = stage). */
    public static final int[] LEVEL_REQUIRED = {0, 0, 10, 30, 40};

    private static final String[] KEYS = {"human", "soul_reaper", "shikai", "bankai", "visored"};

    /** Translation key for a stage's display name, e.g. {@code stage.bleachmod.shikai}. */
    public static String key(int stage) {
        return "stage.bleachmod." + KEYS[Math.clamp(stage, 0, KEYS.length - 1)];
    }

    private Stage() {
    }
}
