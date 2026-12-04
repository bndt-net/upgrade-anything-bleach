package com.bleachmod.client.look;

import java.util.Iterator;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;

import org.jspecify.annotations.Nullable;

import com.bleachmod.client.look.LookPieces.Look;
import com.bleachmod.client.look.LookPieces.Piece;

/**
 * The transformation between two looks, client-side only: when a player's look changes (stage up or down, release on
 * or off) the pieces only the old look had shrink away into their roots, then the new look's own pieces grow out with
 * a small overshoot, over {@link #CHANGE_MS} (12 ticks). Pieces both looks share stay as they are. The first time a
 * player is seen nothing animates, so players walking into view do not sprout.
 */
final class LookMotion {
    /** Length of a change of look: 12 ticks. */
    static final long CHANGE_MS = 600L;
    /** Share of the change in which the old pieces shrink away. */
    private static final float OUT_END = 0.45f;
    /** Share of the change at which the new pieces start to grow. */
    private static final float IN_START = 0.3f;
    /** Overshoot of the growing pieces (easeOutBack constant: about 10 percent past full size). */
    private static final float OVERSHOOT = 1.70158f;
    /** Players not drawn for this long are forgotten. */
    private static final long FORGET_MS = 30_000L;

    /** A player's last look, the one before it and when it changed. */
    private record Track(@Nullable Look current, @Nullable Look previous, long since, long seen) {
    }

    private static final Map<UUID, Track> TRACKS = new ConcurrentHashMap<>();
    private static long lastSweep;

    /** What to draw for one player this frame: the current look and, during a change, the look it is leaving. */
    record Frame(@Nullable Look current, @Nullable Look previous, float progress) {
        boolean changing() {
            return this.progress < 1f;
        }

        /** Scale of a piece of the current look: 1, or growing in during a change (0 = not drawn yet). */
        float in(Piece piece) {
            if (!changing() || this.previous != null && this.previous.pieces().contains(piece)) {
                return 1f;
            }
            float q = (this.progress - IN_START) / (1f - IN_START);
            if (q <= 0f) {
                return 0f;
            }
            float c3 = OVERSHOOT + 1f;
            float r = q - 1f;
            return 1f + c3 * r * r * r + OVERSHOOT * r * r;
        }

        /** Scale of a piece only the old look has: shrinking away during a change (0 = gone). */
        float out(Piece piece) {
            if (!changing() || this.current != null && this.current.pieces().contains(piece)) {
                return 0f;
            }
            float q = this.progress / OUT_END;
            return q >= 1f ? 0f : 1f - q * q;
        }
    }

    /** Records this frame's look for the player and returns what to draw, or null when there is nothing. */
    static @Nullable Frame update(UUID id, @Nullable Look look, long now) {
        Track t = TRACKS.get(id);
        if (t == null) {
            if (look == null) {
                return null;
            }
            t = new Track(look, null, Long.MIN_VALUE / 2, now);
        } else if (t.current() != look) {
            t = new Track(look, t.current(), now, now);
        } else {
            t = new Track(t.current(), t.previous(), t.since(), now);
        }
        TRACKS.put(id, t);
        sweep(now);
        float progress = Math.min(1f, (now - t.since()) / (float) CHANGE_MS);
        if (progress >= 1f && look == null) {
            return null;
        }
        return new Frame(look, progress >= 1f ? null : t.previous(), progress);
    }

    private static void sweep(long now) {
        if (now - lastSweep < FORGET_MS) {
            return;
        }
        lastSweep = now;
        for (Iterator<Track> it = TRACKS.values().iterator(); it.hasNext(); ) {
            if (now - it.next().seen() > FORGET_MS) {
                it.remove();
            }
        }
    }

    private LookMotion() {
    }
}
