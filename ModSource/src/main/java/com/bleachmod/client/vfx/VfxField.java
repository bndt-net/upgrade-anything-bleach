package com.bleachmod.client.vfx;

import static com.bleachmod.client.vfx.VfxSpawn.RAND;

import net.minecraft.util.Mth;

/**
 * The field emitter ({@link VfxGraph#FIELD}, pass 7) and the shared wind. A field spreads particles over a wide area
 * unevenly: five cluster centres wander on slow Lissajous paths around an anchor that chases the wielder with a lag,
 * each cluster swells and fades on its own beat, the centres lean downwind, and each sample is stretched downwind
 * into a stream. Seen from above it is clumps, gaps and streaks, never a ring or an evenly filled disc.
 * <p>The wind is one gusting vector for the whole client (it turns slowly and gusts), applied to every particle whose
 * layer has a {@code wind} weight ({@link BleachParticle#wind}), so a whole field drifts together.
 * <p>The offline previewer ({@code tools/vfx/preview_vfx.py}, {@code field_sample} and {@code wind_at}) implements the
 * same formulas; keep the two in step.
 */
final class VfxField {
    /** Cluster weights (each swells and fades about them) and spreads (times the layer's spread). */
    private static final float[] WEIGHT = {1f, 0.75f, 0.55f, 0.4f, 0.3f};
    private static final float[] SPREAD = {1.2f, 0.8f, 1.0f, 0.6f, 0.9f};
    private static final int CLUSTERS = WEIGHT.length;

    /** Client ticks the wind has run. */
    static int clock;
    /** The wind's push this tick (heading times gust strength, 0 to 1), and its lift. */
    static float windX = 1f, windY, windZ;
    /** The wind's unit heading and gust strength (0.1 to 1). */
    static float dirX = 1f, dirZ, gust = 0.5f;

    /** The sample written by {@link #sample}: world x and z. */
    static double px, pz;

    static void tick() {
        clock++;
        wind(clock);
    }

    /** The wind at tick {@code t}. */
    static void wind(int t) {
        float angle = VfxTune.WIND_BASE + 0.9f * Mth.sin(t * 0.0045f) + 0.5f * Mth.sin(t * 0.0113f + 1.3f);
        gust = 0.55f + 0.3f * Mth.sin(t * 0.031f) + 0.15f * Mth.sin(t * 0.077f + 2.1f);
        dirX = Mth.cos(angle);
        dirZ = Mth.sin(angle);
        windX = dirX * gust;
        windZ = dirZ * gust;
        windY = VfxTune.WIND_LIFT * gust * Math.max(0f, Mth.sin(t * 0.043f + 0.7f));
    }

    /** Moves the instance's anchor toward its origin (once a tick); the field is spread around the anchor. */
    static void anchor(VfxInstance e) {
        if (e.fieldTick == clock) {
            return;
        }
        if (e.fieldTick < 0) {
            e.fieldSeed = RAND.nextInt(4000);
        }
        double dx = e.x - e.fieldX, dz = e.z - e.fieldZ;
        if (e.fieldTick < 0 || dx * dx + dz * dz > VfxTune.FIELD_SNAP * VfxTune.FIELD_SNAP) {
            e.fieldX = e.x;
            e.fieldZ = e.z;
        } else {
            e.fieldX += dx * VfxTune.FIELD_LAG;
            e.fieldZ += dz * VfxTune.FIELD_LAG;
        }
        e.fieldTick = clock;
    }

    /**
     * One position in the field (into {@link #px}, {@link #pz}): {@code radius} = how far the cluster centres wander
     * from the anchor, {@code spread} = a cluster's own size, {@code stretch0..1} = how far a sample is pulled downwind.
     * All in blocks (already scaled). False: rejected (first person, too near the wielder's eyes); spawn nothing.
     */
    static boolean sample(VfxInstance e, float spread, float radius, float stretch0, float stretch1) {
        anchor(e);
        float t = clock + e.fieldSeed;
        float x, z;
        if (RAND.nextFloat() < VfxTune.FIELD_LOOSE) {
            float a = RAND.nextFloat() * Mth.TWO_PI, r = radius * Mth.sqrt(RAND.nextFloat());
            x = Mth.cos(a) * r;
            z = Mth.sin(a) * r;
        } else {
            float total = 0f;
            for (int j = 0; j < CLUSTERS; j++) {
                total += weight(j, t);
            }
            float pick = RAND.nextFloat() * total;
            int j = 0;
            while (j < CLUSTERS - 1) {
                pick -= weight(j, t);
                if (pick < 0f) {
                    break;
                }
                j++;
            }
            float ph = j * 2.399f;
            float ox = 0.62f * Mth.sin(t * (0.011f + 0.004f * j) + ph) + 0.28f * Mth.sin(t * (0.027f + 0.003f * j) + 1.7f * ph);
            float oz = 0.62f * Mth.cos(t * (0.009f + 0.005f * j) + 1.3f * ph) + 0.28f * Mth.sin(t * (0.023f + 0.002f * j) + 0.6f * ph);
            ox += dirX * gust * VfxTune.FIELD_SKEW;
            oz += dirZ * gust * VfxTune.FIELD_SKEW;
            float sp = spread * SPREAD[j];
            float d = stretch0 + RAND.nextFloat() * (stretch1 - stretch0);
            x = ox * radius + tri() * sp + dirX * d;
            z = oz * radius + tri() * sp + dirZ * d;
        }
        px = e.fieldX + x;
        pz = e.fieldZ + z;
        if (e.firstPerson) {
            double hx = px - e.x, hz = pz - e.z;
            if (hx * hx + hz * hz < VfxTune.FIELD_CLEAR_FP * VfxTune.FIELD_CLEAR_FP) {
                return false;
            }
        }
        return true;
    }

    private static float weight(int j, float t) {
        return WEIGHT[j] * (0.55f + 0.45f * Mth.sin(t * 0.02f + j * 1.9f));
    }

    /** -1..1, peaked at 0 (the sum of three uniforms). */
    private static float tri() {
        return (RAND.nextFloat() + RAND.nextFloat() + RAND.nextFloat() - 1.5f) / 1.5f;
    }

    private VfxField() {
    }
}
