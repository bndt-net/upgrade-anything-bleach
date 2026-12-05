package com.bleachmod.client.vfx;

import com.bleachmod.vfx.VfxKind;

import net.minecraft.world.entity.Entity;

/** One running effect: where, which way, how big, and how much of its budget is left. Mutable; one per play. */
final class VfxInstance {
    VfxKind kind;
    VfxGraph.Effect graph;
    /** Origin; follows {@link #follow} each tick when set. */
    double x, y, z;
    /** Direction, normalised (all zero when the caller gave none); {@link #dirLen} is the length it came with. */
    float dx, dy, dz;
    float dirLen;
    float scale = 1f;
    /** Where a travelling effect ({@link VfxGraph.Effect#travel}) started, and how far it moved on its last tick. */
    double x0, y0, z0;
    float tvx, tvy, tvz;
    /** 0xRRGGBB tint from the caller, or -1; {@link #effectColor} is the effect's own. */
    int color = -1;
    int effectColor;
    Entity follow;
    /** Origin at the middle of the followed entity's box (projectiles) instead of its feet. */
    boolean followMid;
    /** Direction follows the followed entity's motion each tick (projectiles). */
    boolean trackVelocity;
    /** The follow entity is the local player. */
    boolean local;
    /** ... and the camera is in first person (keep things out of the player's face). */
    boolean firstPerson;
    /**
     * The effect belongs to the camera's own player (its charge, its shot, its release) and is seen from its eyes in first
     * person ({@link VfxOwnView}); refreshed every tick. {@link #shooter}: whose it is when no follow says so.
     */
    boolean own;
    Entity shooter;
    /** The scale the effect was started at; {@link #scale} is drawn smaller while an own charge is held at the mouth. */
    float baseScale = 1f;
    int age;
    /** How many times a looping or held instance has restarted at age 0 (0 during the first run). */
    int cycle;
    /** Looping instances stop when the clock passes this (the driver refreshes it every tick). */
    int keepUntil;
    /** Secondary layers allowed (near enough and particle setting above Minimal). */
    boolean secondary = true;
    /** Count multiplier from the particle setting (and distance, for continuous sources). */
    float density = 1f;
    int budget;
    int spawned;
    /** Fractional spawn accumulator for per-tick rates. */
    float acc;
    /** Stepped once already this tick (started from a packet or watcher). */
    boolean justAdded;
    /** Held alive like a looping effect while its driver keeps refreshing {@link #keepUntil} (projectile trails). */
    boolean hold;
    /** Ended and removed from the timeline. */
    boolean dead;
    /**
     * A charge: the origin rides the followed entity's eyes (shifted to the hand in first person) and the direction its
     * look, every tick; particles emitted during the wind-up are carried with it. Ends early if the caster dies.
     */
    boolean aim;
    /**
     * Graph ticks run per client tick during the wind-up ({@link VfxGraph.Effect#charge}): the graph's own wind-up over
     * the caller's length. 1 = the graph's own timing. {@link #vclock} is the graph time reached so far.
     */
    float rate = 1f;
    float vclock;
    /**
     * A held charge ({@link com.bleachmod.vfx.Vfx#chargeHold}): its wind-up runs over {@link #heldTicks} and then holds,
     * looping its last few graph ticks, until {@link VfxTimeline#endCharge} fires or cancels it. {@link #born}: the
     * {@link VfxMesh#clock()} it started on.
     */
    boolean held;
    int heldTicks;
    int born;
    /** The ribbon this instance feeds (MRIBBON layer), released when the instance ends. */
    VfxMesh.Ribbon ribbon;
    /** A field's anchor ({@link VfxField}): chases the origin with a lag; -1 tick = not placed yet. */
    double fieldX, fieldZ;
    int fieldTick = -1;
    int fieldSeed;

    /** {@code count} scaled by density, never below 1. */
    int n(float count) {
        return Math.max(1, Math.round(count * density));
    }

    /** How many to spawn this tick for an average of {@code perTick} (scaled by density). */
    int take(float perTick) {
        acc += perTick * density;
        int k = (int) acc;
        acc -= k;
        return k;
    }

    /** In a stretched wind-up: lifetimes, velocities and mesh timings are re-timed by {@link #rate}. */
    boolean stretched() {
        return rate != 1f && age < graph.charge;
    }

    /**
     * How far a charge has built, 0 to 1: a held charge by the time held over its full length, any other by how far its
     * (possibly stretched) wind-up has run. 1 for an effect with no wind-up.
     */
    float chargeLevel() {
        if (graph == null || graph.charge <= 0) {
            return 1f;
        }
        if (held) {
            return Math.min(1f, Math.max(0f, (VfxMesh.clock() - born) / (float) Math.max(1, heldTicks)));
        }
        return Math.min(1f, Math.max(vclock, age) / graph.charge);
    }

    boolean hasDir() {
        return dirLen > 1.0e-4f;
    }

    /** Length for beams and lines along the direction: the direction's own length (callers pass reach that way). */
    float beamLength() {
        return hasDir() ? Math.min(dirLen, 64f) : 4f * scale;
    }

    /** Height of the face above the origin: the follow entity's eyes, or a standing player's. */
    double faceY() {
        return follow != null ? follow.getEyeY() : y + 1.62 * scale;
    }
}
