package com.bleachmod.client.vfx;

import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.util.Mth;
import net.neoforged.neoforge.client.event.ViewportEvent;

/**
 * Camera shake and FOV kicks with distance falloff. Fixed slot arrays, no allocation. Both are off under
 * {@link VfxConfig#reducedMotion()}. Only used where Design/VFX.md's Camera column says so.
 */
public final class VfxCamera {
    private static final int SLOTS = 8;
    private static final float[] SHAKE_AMP = new float[SLOTS];
    private static final int[] SHAKE_AGE = new int[SLOTS];
    private static final int[] SHAKE_LIFE = new int[SLOTS];
    private static final float[] FOV_AMP = new float[SLOTS];
    private static final int[] FOV_AGE = new int[SLOTS];
    private static final int[] FOV_LIFE = new int[SLOTS];
    private static int clock;
    /** The kick of a big moment's hit: the view jolts up and settles back (one at a time; the stronger one wins). */
    private static float kickAmp;
    private static int kickAge, kickLife;

    /**
     * Shakes the local camera if it is within {@code radius} of (x, y, z): full {@code degrees} at the source,
     * quadratic falloff to zero at the radius.
     */
    public static void shake(double x, double y, double z, double radius, float degrees, int ticks) {
        LocalPlayer player = Minecraft.getInstance().player;
        if (player == null || VfxConfig.reducedMotion()) {
            return;
        }
        double d = Math.sqrt(player.distanceToSqr(x, y, z));
        if (d >= radius) {
            return;
        }
        float k = (float) (1.0 - d / radius);
        shakeSelf(degrees * k * k, ticks);
    }

    /** Shakes the local camera at full strength (effects on the local player). */
    public static void shakeSelf(float degrees, int ticks) {
        if (degrees <= 0.01f || VfxConfig.reducedMotion()) {
            return;
        }
        int slot = weakest(SHAKE_AMP, SHAKE_AGE, SHAKE_LIFE);
        SHAKE_AMP[slot] = degrees;
        SHAKE_AGE[slot] = 0;
        SHAKE_LIFE[slot] = Math.max(1, ticks);
    }

    /**
     * Briefly widens the local FOV by {@code fraction} (0.05 = 5 %): the kick of a release or a shot. A negative
     * fraction narrows it instead: the punch-in of a wind-up, the breath held before the release.
     */
    public static void fovKick(float fraction, int ticks) {
        if (VfxConfig.reducedMotion() || fraction == 0f) {
            return;
        }
        int slot = weakestFov();
        FOV_AMP[slot] = fraction;
        FOV_AGE[slot] = 0;
        FOV_LIFE[slot] = Math.max(1, ticks);
    }

    /**
     * Jolts the local view upward by {@code degrees} in one tick and lets it settle back over {@code ticks}: the recoil
     * of a big moment's hit, under the shake. Off under {@link VfxConfig#reducedMotion()}.
     */
    public static void kick(float degrees, int ticks) {
        if (VfxConfig.reducedMotion() || degrees <= 0.01f) {
            return;
        }
        float left = kickAge < kickLife ? kickAmp * (1f - (float) kickAge / kickLife) : 0f;
        if (degrees >= left) {
            kickAmp = degrees;
            kickAge = 0;
            kickLife = Math.max(2, ticks);
        }
    }

    // ------------------------------------------------------------------ pose animations (client.anim)

    /** Field of view taken in at most over a long wind-up of the local player (0.025 = 2.5 %), at strength 1. */
    private static final float POSE_PUSH_IN = 0.025f;
    /** A wind-up this long or longer gets the full push-in; shorter ones less. */
    private static final int POSE_PUSH_FULL_TICKS = 30;
    /** Ticks the release kick of a pose takes to settle. */
    private static final int POSE_KICK_TICKS = 7;

    /**
     * The local player started a wind-up of {@code ticks}: the view slowly pushes in and lets go on the release beat.
     * Scaled by {@link VfxConfig#screenEffects()} (off at 0, half at 1) and off under reduced motion.
     */
    public static void poseCharge(int ticks, float strength) {
        float k = poseScale() * Math.min(1f, ticks / (float) POSE_PUSH_FULL_TICKS) * Math.clamp(strength, 0f, 2f);
        if (k > 0f) {
            fovKick(-POSE_PUSH_IN * k, ticks + 1);
        }
    }

    /** The local player's pose reached its strike: a short upward kick of {@code degrees}, scaled as {@link #poseCharge}. */
    public static void poseRelease(float degrees, float strength) {
        float k = poseScale() * Math.clamp(strength, 0f, 2f);
        if (k > 0f) {
            kick(degrees * k, POSE_KICK_TICKS);
        }
    }

    private static float poseScale() {
        return VfxConfig.reducedMotion() ? 0f : VfxConfig.screenEffects() / 2f;
    }

    private static float kickLevel(float partial) {
        if (kickAge >= kickLife) {
            return 0f;
        }
        float t = kickAge + partial;
        float attack = Math.min(1f, t);                       // one tick up
        float u = 1f - Math.min(1f, t / kickLife);
        return kickAmp * attack * u * u * u;                  // a long settle
    }

    private static int weakestFov() {
        int best = 0;
        float bestLeft = Float.MAX_VALUE;
        for (int i = 0; i < SLOTS; i++) {
            if (FOV_AGE[i] >= FOV_LIFE[i]) {
                return i;
            }
            float left = Math.abs(FOV_AMP[i]) * (1f - (float) FOV_AGE[i] / FOV_LIFE[i]);
            if (left < bestLeft) {
                bestLeft = left;
                best = i;
            }
        }
        return best;
    }

    private static int weakest(float[] amp, int[] age, int[] life) {
        int best = 0;
        float bestLeft = Float.MAX_VALUE;
        for (int i = 0; i < SLOTS; i++) {
            if (age[i] >= life[i]) {
                return i;
            }
            float left = amp[i] * (1f - (float) age[i] / life[i]);
            if (left < bestLeft) {
                bestLeft = left;
                best = i;
            }
        }
        return best;
    }

    static void tick() {
        clock++;
        for (int i = 0; i < SLOTS; i++) {
            if (SHAKE_AGE[i] < SHAKE_LIFE[i]) {
                SHAKE_AGE[i]++;
            }
            if (FOV_AGE[i] < FOV_LIFE[i]) {
                FOV_AGE[i]++;
            }
        }
        if (kickAge < kickLife) {
            kickAge++;
        }
    }

    static void clear() {
        for (int i = 0; i < SLOTS; i++) {
            SHAKE_AGE[i] = SHAKE_LIFE[i];
            FOV_AGE[i] = FOV_LIFE[i];
        }
        kickAge = kickLife;
    }

    private static float shakeLevel(float partial) {
        float s = 0f;
        for (int i = 0; i < SLOTS; i++) {
            if (SHAKE_AGE[i] < SHAKE_LIFE[i]) {
                float p = Math.min(1f, (SHAKE_AGE[i] + partial) / SHAKE_LIFE[i]);
                float u = 1f - p;
                s += SHAKE_AMP[i] * u * u;
            }
        }
        return Math.min(s, VfxTune.SHAKE_MAX);
    }

    private static float fovLevel(float partial) {
        float s = 0f;
        for (int i = 0; i < SLOTS; i++) {
            if (FOV_AGE[i] < FOV_LIFE[i]) {
                float t = FOV_AGE[i] + partial;
                float p = Math.min(1f, t / FOV_LIFE[i]);
                if (FOV_AMP[i] < 0f) {
                    // a punch-in eases in over its first half and lets go quickly: it ends on the release beat
                    float in = VfxTune.ease(VfxTune.SMOOTH, Math.min(1f, p / 0.6f));
                    float out = p < 0.8f ? 1f : 1f - (p - 0.8f) / 0.2f;
                    s += FOV_AMP[i] * in * out;
                } else {
                    float attack = Math.min(1f, t / 2f);          // two-tick rise, then a long ease back
                    s += FOV_AMP[i] * attack * (float) Math.pow(1f - p, 2.5);
                }
            }
        }
        return Mth.clamp(s, -VfxTune.FOV_MAX, VfxTune.FOV_MAX);
    }

    static void onCameraAngles(ViewportEvent.ComputeCameraAngles event) {
        if (VfxConfig.reducedMotion()) {
            return;
        }
        float kick = kickLevel(event.getPartialTick());
        if (kick > 0.002f) {
            event.setPitch(event.getPitch() - kick);
        }
        float s = shakeLevel(event.getPartialTick());
        if (s <= 0.002f) {
            return;
        }
        float t = clock + event.getPartialTick();
        // incommensurate sines: smooth noise that does not depend on frame rate
        float yaw = (Mth.sin(t * 2.31f) * 0.6f + Mth.sin(t * 5.17f + 1.7f) * 0.3f + Mth.sin(t * 9.4f + 0.3f) * 0.1f) * s;
        float pitch = (Mth.sin(t * 2.93f + 0.6f) * 0.6f + Mth.sin(t * 6.31f) * 0.3f + Mth.sin(t * 11.2f + 2.2f) * 0.1f) * s;
        float roll = (Mth.sin(t * 3.71f + 2.1f) * 0.7f + Mth.sin(t * 7.9f) * 0.3f) * s * 0.6f;
        event.setYaw(event.getYaw() + yaw);
        event.setPitch(event.getPitch() + pitch);
        event.setRoll(event.getRoll() + roll);
    }

    static void onFov(ViewportEvent.ComputeFov event) {
        float k = fovLevel(event.getPartialTick());
        if (Math.abs(k) <= 0.0005f || VfxConfig.reducedMotion()) {
            return;
        }
        event.setFOV(Mth.clamp(event.getFOV() * (1f + k), 10f, 170f));
    }

    private VfxCamera() {
    }
}
