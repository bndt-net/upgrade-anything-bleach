package com.bleachmod.client.anim;

import java.util.HashMap;
import java.util.Map;

import org.jspecify.annotations.Nullable;

/**
 * Every pose's angles and timing, in one table. {@code ModSource/tools/anim/preview_poses.py} reads this file to draw
 * the preview sheet, so keep each {@code row(...)} in this shape: a name, six timing numbers, then three
 * {@code key(...)} of {@link #SIZE} numbers each (wind-up, peak, follow-through).
 *
 * <p>Angles are degrees in the player model's own terms, for a right-handed player (a left-handed one is mirrored):
 * <ul>
 * <li>arms (x, y, z), relative to the torso, replacing the walk's arm swing while the pose plays: x -90 holds the arm
 * straight forward, -180 straight up, positive swings it back; y turns a raised arm (negative: the right arm across the
 * body, positive: out to the right; the left arm the other way); z lifts a hanging arm out to its side (right arm +,
 * left arm -);</li>
 * <li>pitch, twist, roll: the upper body (torso, head and both arms together) turned about the hips. Pitch + leans
 * forward, twist + takes the right shoulder back, roll + leans to the player's left;</li>
 * <li>head: added to the look's pitch (+ down); RL, LL: added to the walking legs (- forward);</li>
 * <li>aim (0..1): how much the arms follow where the player looks (a Cero goes where you look);</li>
 * <li>fpX, fpY, fpZ (blocks), fpR (degrees): the first-person main hand's shift: right, up, toward you, tip up.</li>
 * </ul>
 * Timing (ticks): {@code in} blends from the walk into the wind-up, which is held {@code hold} ticks (or as long as the
 * server says: a charge's wind-up), then {@code strike} to the peak with a little overshoot, {@code follow} to the
 * follow-through, {@code out} back to the walk. {@code kick}: the local camera's kick at the peak, in degrees (0 none).
 * The three melee cuts ({@code swing_*}) run on the swing's own progress instead and ignore the timing.
 */
public final class PoseTable {
    public static final int RAX = 0, RAY = 1, RAZ = 2, LAX = 3, LAY = 4, LAZ = 5, PITCH = 6, TWIST = 7, ROLL = 8,
            HEAD = 9, RL = 10, LL = 11, AIM = 12, FPX = 13, FPY = 14, FPZ = 15, FPR = 16;
    /** Numbers per key frame. */
    public static final int SIZE = 17;

    /** One pose: its timing and three key frames. */
    public record Row(String name, float in, float hold, float strike, float follow, float out, float kick,
                      float[] windUp, float[] peak, float[] through) {
        /** A wind-up the server times (it gathers until it fires). */
        public boolean charge() {
            return this.name.startsWith("charge_");
        }
    }

    private static final Map<String, Row> ROWS = new HashMap<>();

    static {
        //                                in  hold strike follow out  kick
        row("charge_palm",                4f, 8f,  2f,  5f,  7f, 2.0f,
                //  RA x    y     z    LA x    y     z   pitch twist roll head   RL    LL  aim   fpX    fpY    fpZ   fpR
                key(-85f, -10f,   0f,  -80f,  50f,   0f,   4f,  10f, 0f,  0f, 10f, -12f, 1f, -0.12f, 0.08f, -0.05f, 0f),
                key(-90f,  -4f,   0f,  -82f,  46f,   0f,  -9f, -14f, 0f, -4f, 10f, -12f, 1f, -0.10f, 0.10f, -0.18f, 0f),
                key(-80f,  -6f,   0f,  -70f,  40f,   0f,  -3f,  -8f, 0f,  0f, 10f, -12f, 0.9f, -0.06f, 0.05f, -0.08f, 0f));
        row("charge_blade_high",          5f, 10f, 2f,  6f,  8f, 2.5f,
                key(-150f, -15f,  5f, -150f,  15f,  -5f,  -8f,   6f, 0f,  2f, 12f, -14f, 0f, 0f, 0.30f, 0.05f, 25f),
                key(-55f, -18f,   0f,  -50f,  22f,   0f,  22f,  -6f, 0f, -16f, 14f, -20f, 0f, 0f, -0.12f, -0.15f, -20f),
                key(-30f, -14f,   0f,  -28f,  18f,   0f,  14f,  -4f, 0f, -10f, 12f, -18f, 0f, 0f, -0.08f, -0.05f, -10f));
        row("charge_blade_low",           5f, 10f, 2f,  6f,  8f, 2.0f,
                key( 25f,  25f,  15f,  -60f,  35f,   0f,   4f,  28f, 0f,  0f, 16f, -18f, 0f, 0.08f, -0.10f, 0.10f, 0f),
                key(-88f, -12f,   0f,  -15f,  10f, -18f,  10f, -22f, 0f, -8f, 16f, -22f, 0.7f, -0.05f, 0.05f, -0.22f, 0f),
                key(-82f, -20f,   0f,   -5f,   0f, -14f,   6f, -16f, 0f, -5f, 16f, -20f, 0.5f, -0.04f, 0.03f, -0.10f, 0f));
        row("cut_down",                   2f, 3f,  2f,  6f,  7f, 1.5f,
                key(-150f, -15f,  5f, -150f,  15f,  -5f,  -8f,   6f, 0f,  2f, 12f, -14f, 0f, 0f, 0.25f, 0.05f, 20f),
                key(-55f, -18f,   0f,  -50f,  22f,   0f,  22f,  -6f, 0f, -16f, 14f, -20f, 0f, 0f, -0.12f, -0.15f, -20f),
                key(-30f, -14f,   0f,  -28f,  18f,   0f,  14f,  -4f, 0f, -10f, 12f, -18f, 0f, 0f, -0.08f, -0.05f, -10f));
        row("cut_sweep",                  2f, 3f,  2f,  6f,  7f, 1.2f,
                key(-80f,  60f,  20f,  -20f,   0f, -10f,   2f,  30f, 0f,  0f, 10f, -12f, 0f, 0.15f, 0.02f, 0f, 0f),
                key(-85f, -30f,   0f,  -25f,   0f, -12f,   6f, -15f, 0f, -4f, 10f, -14f, 0f, -0.10f, 0.02f, -0.10f, 0f),
                key(-78f, -55f,  -4f,  -30f,  10f, -14f,   4f, -30f, 0f, -2f, 10f, -14f, 0f, -0.15f, 0f, -0.04f, 0f));
        row("thrust",                     2f, 3f,  2f,  6f,  7f, 1.2f,
                key( 25f,  25f,  15f,  -60f,  35f,   0f,   4f,  28f, 0f,  0f, 16f, -18f, 0f, 0.08f, -0.08f, 0.08f, 0f),
                key(-88f, -12f,   0f,  -15f,  10f, -18f,  10f, -22f, 0f, -8f, 16f, -22f, 0.7f, -0.05f, 0.05f, -0.22f, 0f),
                key(-82f, -20f,   0f,   -5f,   0f, -14f,   6f, -16f, 0f, -5f, 16f, -20f, 0.5f, -0.04f, 0.03f, -0.10f, 0f));
        row("hado",                       3f, 3f,  2f,  6f,  7f, 1.0f,
                key(-60f,  30f,   8f,  -10f,   0f,  -6f,   0f,  14f, 0f,  0f,  6f,  -8f, 0.5f, 0.04f, 0.05f, 0.05f, 0f),
                key(-92f,  -4f,   0f,   -8f,   0f,  -8f,  -4f, -10f, 0f, -2f,  6f,  -8f, 1f, -0.05f, 0.10f, -0.15f, 0f),
                key(-88f,  -4f,   0f,   -6f,   0f,  -6f,  -2f,  -6f, 0f,  0f,  6f,  -8f, 1f, -0.04f, 0.08f, -0.08f, 0f));
        row("bakudo",                     4f, 5f,  2f,  6f,  7f, 0.8f,
                key(-75f, -38f,   0f,  -75f,  38f,   0f,   2f,   0f, 0f,  0f,  6f,  -6f, 0.5f, -0.18f, 0.06f, -0.02f, 0f),
                key(-85f,  30f,   0f,  -85f, -30f,   0f,  -4f,   0f, 0f, -2f,  8f,  -8f, 0.5f, 0.06f, 0.10f, -0.10f, 0f),
                key(-80f,  35f,   0f,  -80f, -35f,   0f,  -2f,   0f, 0f,  0f,  8f,  -8f, 0.4f, 0.08f, 0.06f, -0.05f, 0f));
        row("punch",                      4f, 6f,  2f,  5f,  7f, 2.5f,
                key( 30f,  20f,  15f,  -70f,  25f,   0f,   0f,  32f, 0f,  0f, 14f, -16f, 0f, 0.10f, -0.12f, 0.12f, 0f),
                key(-92f,  -8f,   0f,  -10f,   0f, -12f,  10f, -26f, 0f, -8f, 18f, -22f, 0.8f, -0.06f, 0.05f, -0.28f, 0f),
                key(-85f, -10f,   0f,   -5f,   0f, -10f,   6f, -18f, 0f, -5f, 16f, -20f, 0.6f, -0.04f, 0.03f, -0.12f, 0f));
        row("stomp",                      4f, 6f,  2f,  6f,  7f, 3.0f,
                key(-30f,   0f,  25f,  -30f,   0f, -25f,  -6f,   0f, -6f,  0f, -70f,  0f, 0f, 0f, 0.06f, 0f, 0f),
                key(-10f,   0f,  35f,  -10f,   0f, -35f,  14f,   0f, 0f,  -8f,  0f,  4f, 0f, 0f, -0.10f, 0f, 0f),
                key( -5f,   0f,  30f,   -5f,   0f, -30f,  10f,   0f, 0f,  -6f,  6f,  4f, 0f, 0f, -0.06f, 0f, 0f));
        row("roar",                       4f, 6f,  3f, 14f,  8f, 1.5f,
                key( 15f,   0f,  20f,   15f,   0f, -20f, -10f,   0f, 0f, -15f,  8f,  -8f, 0f, 0f, -0.10f, 0.05f, 0f),
                key( 40f,  15f,  30f,   40f, -15f, -30f,  18f,   0f, 0f, -20f,  8f,  -8f, 0f, 0.10f, -0.25f, 0.10f, 0f),
                key( 35f,  12f,  28f,   35f, -12f, -28f,  15f,   0f, 0f, -18f,  8f,  -8f, 0f, 0.10f, -0.22f, 0.10f, 0f));
        row("rend",                       3f, 4f,  2f,  6f,  7f, 1.5f,
                key(-150f,  0f, -30f, -150f,   0f,  30f,  -8f,   0f, 0f, -4f,  8f, -10f, 0f, 0.10f, 0.30f, 0.05f, 20f),
                key(-60f, -35f,   0f,  -60f,  35f,   0f,  18f,   0f, 0f, -14f, 10f, -14f, 0f, -0.10f, -0.05f, -0.12f, -10f),
                key(-40f, -45f,   0f,  -40f,  45f,   0f,  12f,   0f, 0f, -10f, 10f, -14f, 0f, -0.12f, -0.10f, -0.05f, -5f));
        row("pounce",                     3f, 4f,  2f,  6f,  8f, 1.0f,
                key( 20f,   0f,  10f,   20f,   0f, -10f,  20f,   0f, 0f, -18f, 15f, -15f, 0f, 0f, -0.10f, 0.05f, 0f),
                key(-125f, -5f,   0f, -125f,   5f,   0f,  35f,   0f, 0f, -30f, -10f, 25f, 0f, 0f, 0.05f, -0.20f, 0f),
                key(-110f, -5f,   0f, -110f,   5f,   0f,  28f,   0f, 0f, -25f, -5f,  20f, 0f, 0f, 0.02f, -0.10f, 0f));
        row("cero_mouth",                 4f, 6f,  2f,  6f,  7f, 1.0f,
                key( 15f,   0f,  15f,   15f,   0f, -15f, -10f,   0f, 0f, -20f,  6f,  -8f, 0f, 0f, -0.10f, 0.05f, 0f),
                key( 30f,   0f,  22f,   30f,   0f, -22f,  16f,   0f, 0f,  -8f,  8f, -10f, 0f, 0f, -0.20f, 0.08f, 0f),
                key( 20f,   0f,  18f,   20f,   0f, -18f,  10f,   0f, 0f,  -6f,  8f, -10f, 0f, 0f, -0.15f, 0.05f, 0f));
        row("counter",                    3f, 20f, 2f,  4f,  6f, 0f,
                key(-60f, -40f,   0f,  -55f,  30f,   0f,   4f, -12f, 0f, -2f, 12f, -14f, 0f, -0.15f, 0.05f, 0f, 10f),
                key(-70f, -35f,   0f,  -62f,  28f,   0f,   2f,  -6f, 0f, -2f, 12f, -14f, 0f, -0.12f, 0.08f, -0.06f, 10f),
                key(-70f, -35f,   0f,  -62f,  28f,   0f,   2f,  -6f, 0f, -2f, 12f, -14f, 0f, -0.12f, 0.08f, -0.06f, 10f));
        row("flash",                      1f, 1f,  2f,  4f,  6f, 0f,
                key( 25f,   0f,   8f,   25f,   0f,  -8f,  10f,   0f, 0f, -8f,  4f,  -4f, 0f, 0f, -0.08f, 0.05f, 0f),
                key( 55f,   0f,  12f,   55f,   0f, -12f,  28f,   0f, 0f, -24f, 10f, -15f, 0f, 0f, -0.25f, 0.10f, 0f),
                key( 40f,   0f,  10f,   40f,   0f, -10f,  18f,   0f, 0f, -15f,  6f, -10f, 0f, 0f, -0.15f, 0.06f, 0f));
        row("release",                    4f, 10f, 3f,  6f,  8f, 1.5f,
                key(-92f,   8f,   0f,  -25f,   0f, -22f,  -6f,   6f, 0f, -5f, 14f, -16f, 0.3f, 0f, 0.12f, -0.10f, 10f),
                key(-100f,  6f,   0f,  -30f,   0f, -26f,  -9f,   4f, 0f, -7f, 14f, -16f, 0.3f, 0f, 0.15f, -0.14f, 15f),
                key(-85f,   6f,   0f,  -18f,   0f, -16f,  -3f,   3f, 0f, -2f, 14f, -16f, 0.2f, 0f, 0.08f, -0.06f, 5f));
        // melee cuts with a released Zanpakuto, the Sealed Blade or Hollow claws (swing progress, not ticks)
        row("swing_down",                 0f, 0f,  0f,  0f,  0f, 0f,
                key(-150f, 10f, -25f,  -30f,   0f, -10f,  -4f,  22f, 0f,  2f,  6f,  -6f, 0f, 0f, 0f, 0f, 0f),
                key(-80f, -25f,   0f,  -20f,   0f, -12f,   8f,  -8f, 0f, -6f,  8f,  -8f, 0f, 0f, 0f, 0f, 0f),
                key(-40f, -45f,   0f,  -10f,   0f, -12f,  10f, -25f, 0f, -8f,  8f,  -8f, 0f, 0f, 0f, 0f, 0f));
        row("swing_flat",                 0f, 0f,  0f,  0f,  0f, 0f,
                key(-90f, -50f,   0f,  -25f,   0f, -10f,   4f, -30f, 0f, -3f,  6f,  -6f, 0f, 0f, 0f, 0f, 0f),
                key(-92f,  10f,   0f,  -20f,   0f, -12f,   4f,   0f, 0f, -3f,  6f,  -6f, 0f, 0f, 0f, 0f, 0f),
                key(-85f,  65f,  10f,  -35f,  20f,   0f,   2f,  28f, 0f, -2f,  6f,  -6f, 0f, 0f, 0f, 0f, 0f));
        row("swing_rise",                 0f, 0f,  0f,  0f,  0f, 0f,
                key(-35f, -40f,   0f,  -15f,   0f, -10f,  10f, -25f, 0f, -8f,  8f,  -8f, 0f, 0f, 0f, 0f, 0f),
                key(-100f,  0f,  -5f,  -20f,   0f, -12f,   2f,   0f, 0f, -2f,  6f,  -6f, 0f, 0f, 0f, 0f, 0f),
                key(-160f, 15f, -25f,  -25f,   0f, -12f,  -8f,  22f, 0f,  4f,  6f,  -6f, 0f, 0f, 0f, 0f, 0f));
    }

    private PoseTable() {
    }

    public static @Nullable Row get(String name) {
        return ROWS.get(name);
    }

    private static void row(String name, float in, float hold, float strike, float follow, float out, float kick,
                            float[] windUp, float[] peak, float[] followThrough) {
        ROWS.put(name, new Row(name, in, hold, strike, follow, out, kick, windUp, peak, followThrough));
    }

    private static float[] key(float... v) {
        if (v.length != SIZE) {
            throw new IllegalArgumentException("pose key frame needs " + SIZE + " numbers, got " + v.length);
        }
        return v;
    }
}
