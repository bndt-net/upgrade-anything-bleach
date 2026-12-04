package com.bleachmod.client.anim;

import org.jspecify.annotations.Nullable;

import com.bleachmod.anim.Pose;
import com.bleachmod.anim.PosePayload;
import com.bleachmod.client.vfx.VfxCamera;

import it.unimi.dsi.fastutil.ints.Int2ObjectMap;
import it.unimi.dsi.fastutil.ints.Int2ObjectOpenHashMap;
import it.unimi.dsi.fastutil.objects.ObjectIterator;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.player.Player;

/**
 * The pose each player is playing, client-side: started by a {@link PosePayload}, timed on the player's own tick count
 * (so a frame's {@code ageInTicks} samples it smoothly), ended by its own timeline, a {@link Pose#NONE} notice, death or
 * leaving the world. A new pose that arrives while another plays starts from where the body is, so nothing snaps.
 */
final class PoseTracks {
    /** Ticks a cancelled pose takes to let go. */
    private static final float FADE_TICKS = 3f;
    /** Shake of the arms while a charge gathers, in degrees at full wind-up. */
    private static final float TREMBLE = 1.2f;
    /** A charge at least this long pushes the local camera in while it gathers. */
    private static final int PUSH_MIN_TICKS = 12;
    /** Overshoot of the strike (easeOutBack constant; 1.70158 is about 10 percent). */
    private static final float OVERSHOOT = 1.4f;
    /** Torso and legs move this much more per unit of strength over 1 (strength 1.6: 18 percent more). */
    private static final float STRENGTH_GAIN = 0.3f;

    private static final class Track {
        final PoseTable.@Nullable Row row;
        final float start;
        final float hold;
        final float strength;
        final float @Nullable [] from;
        final float fromWeight;
        boolean kicked;

        Track(PoseTable.@Nullable Row row, float start, float hold, float strength, float @Nullable [] from, float fromWeight) {
            this.row = row;
            this.start = start;
            this.hold = hold;
            this.strength = strength;
            this.from = from;
            this.fromWeight = fromWeight;
        }

        /** Ticks from the notice to the peak (the end of the held wind-up). */
        float peakAt() {
            return this.row == null ? 0f : Math.max(this.hold, this.row.in());
        }

        float end() {
            if (this.row == null) {
                return FADE_TICKS;
            }
            return peakAt() + this.row.strike() + this.row.follow() + this.row.out();
        }
    }

    private static final Int2ObjectOpenHashMap<Track> TRACKS = new Int2ObjectOpenHashMap<>();

    private PoseTracks() {
    }

    /** A notice from the server (main thread). */
    static void notice(PosePayload payload) {
        Minecraft mc = Minecraft.getInstance();
        ClientLevel level = mc.level;
        if (level == null) {
            return;
        }
        Entity entity = level.getEntity(payload.entityId());
        if (!(entity instanceof Player player)) {
            return;
        }
        float now = player.tickCount;
        PoseSample current = sample(player.getId(), now);
        Pose pose = Pose.byId(payload.pose());
        PoseTable.Row row = pose == null || pose == Pose.NONE ? null : PoseTable.get(pose.key());
        if (row == null) {
            if (current != null && current.weight() > 0.01f) {
                TRACKS.put(player.getId(), new Track(null, now, 0f, 1f, current.v().clone(), current.weight()));
            } else {
                TRACKS.remove(player.getId());
            }
            return;
        }
        float hold = payload.ticks() > 0 ? payload.ticks() : row.hold();
        float strength = Float.isFinite(payload.strength()) ? Mth.clamp(payload.strength(), 0f, 2f) : 1f;
        TRACKS.put(player.getId(), new Track(row, now, hold, strength,
                current == null ? null : current.v().clone(), current == null ? 0f : current.weight()));
        if (player == mc.player && row.charge() && hold >= PUSH_MIN_TICKS && AnimConfig.enabled()) {
            VfxCamera.poseCharge(Math.round(hold), strength);
        }
    }

    /** The pose of player {@code id} at {@code age} ticks (its tick count plus the partial tick), or null for none. */
    static @Nullable PoseSample sample(int id, float age) {
        Track t = TRACKS.get(id);
        if (t == null) {
            return null;
        }
        float time = Math.max(0f, age - t.start);
        if (time >= t.end()) {
            return null;
        }
        PoseTable.Row row = t.row;
        if (row == null) {
            float w = t.fromWeight * (1f - smooth(time / FADE_TICKS));
            return new PoseSample(t.from, w, w > 0.5f);
        }
        float[] v = new float[PoseTable.SIZE];
        float weight = 1f;
        float peak = t.peakAt();
        float follow = peak + row.strike();
        float out = follow + row.follow();
        if (time < row.in()) {
            float e = smooth(time / Math.max(0.5f, row.in()));
            float[] from = t.from != null ? t.from : row.windUp();
            lerp(from, row.windUp(), e, v);
            weight = t.from != null ? Mth.lerp(e, t.fromWeight, 1f) : e;
        } else if (time < peak) {
            System.arraycopy(row.windUp(), 0, v, 0, PoseTable.SIZE);
            if (row.charge()) {
                // the gathered power shakes the arms more the longer it builds
                float k = TREMBLE * Math.min(1f, (time - row.in()) / Math.max(1f, peak - row.in()));
                v[PoseTable.RAX] += Mth.sin(age * 2.7f) * k;
                v[PoseTable.LAX] += Mth.sin(age * 3.1f + 1.3f) * k;
                v[PoseTable.RAY] += Mth.sin(age * 2.3f + 0.7f) * k * 0.6f;
            }
        } else if (time < follow) {
            lerp(row.windUp(), row.peak(), backOut((time - peak) / Math.max(0.5f, row.strike())), v);
        } else if (time < out) {
            lerp(row.peak(), row.through(), smooth((time - follow) / Math.max(0.5f, row.follow())), v);
        } else {
            System.arraycopy(row.through(), 0, v, 0, PoseTable.SIZE);
            weight = 1f - smooth((time - out) / Math.max(0.5f, row.out()));
        }
        float gain = 1f + STRENGTH_GAIN * (t.strength - 1f);
        v[PoseTable.PITCH] *= gain;
        v[PoseTable.TWIST] *= gain;
        v[PoseTable.RL] *= gain;
        v[PoseTable.LL] *= gain;
        return new PoseSample(v, weight, weight > 0.5f);
    }

    /** Every client tick: forget finished poses and the dead; kick the local camera at a peak. */
    static void tick(Minecraft mc) {
        ClientLevel level = mc.level;
        if (level == null) {
            TRACKS.clear();
            return;
        }
        ObjectIterator<Int2ObjectMap.Entry<Track>> it = TRACKS.int2ObjectEntrySet().fastIterator();
        while (it.hasNext()) {
            Int2ObjectMap.Entry<Track> entry = it.next();
            Track t = entry.getValue();
            Entity entity = level.getEntity(entry.getIntKey());
            if (!(entity instanceof Player player) || !player.isAlive() || player.isRemoved()
                    || player.tickCount - t.start >= t.end() || player.tickCount < t.start) {
                it.remove();
                continue;
            }
            if (player == mc.player && !t.kicked && t.row != null && player.tickCount - t.start >= t.peakAt()) {
                t.kicked = true;
                if (t.row.kick() > 0f && AnimConfig.enabled() && !AnimBlock.blocked(player)) {
                    VfxCamera.poseRelease(t.row.kick(), t.strength);
                }
            }
        }
    }

    static void clear() {
        TRACKS.clear();
    }

    // ------------------------------------------------------------------ easing

    private static void lerp(float[] a, float[] b, float e, float[] out) {
        for (int i = 0; i < PoseTable.SIZE; i++) {
            out[i] = a[i] + (b[i] - a[i]) * e;
        }
    }

    static float smooth(float x) {
        float t = Mth.clamp(x, 0f, 1f);
        return t * t * (3f - 2f * t);
    }

    /** Fast out with a small overshoot past 1, settling back: the strike. */
    static float backOut(float x) {
        float t = Mth.clamp(x, 0f, 1f) - 1f;
        return 1f + (OVERSHOOT + 1f) * t * t * t + OVERSHOOT * t * t;
    }
}
