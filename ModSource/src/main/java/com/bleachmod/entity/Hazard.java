package com.bleachmod.entity;

import com.bleachmod.vfx.VfxKind;

import net.minecraft.world.phys.Vec3;

/**
 * A lingering danger left by an NPC's technique (Byakuya's petal storm, Starrk's wolves, Dordoni's cyclones, Cirucci's
 * disc). Lives only on the server inside its owner; ticked by {@link NpcMoves#tickHazards}, which plays {@link #vfx}
 * at it every {@link #vfxEvery} ticks in the owner's colour.
 */
final class Hazard {
    enum Type {
        /** Damages everything inside every pulse; may drift after the owner's target. */
        DAMAGE,
        /** Runs at the target and bursts on contact (gated blast, no block damage). */
        WOLF,
        /** Dordoni's cyclone: drifts after the target; on contact lifts and throws, then is spent. */
        CYCLONE,
        /** Cirucci's disc blade: flies out along {@link #dir}, then returns to its owner; cuts what it passes. */
        DISC,
        /** Cirucci's disc guard: circles its owner at {@link #radius} plus one block, cutting what comes near. */
        ORBIT
    }

    final Type type;
    Vec3 pos;
    final double radius;
    final double followSpeed;
    final float damage;
    int life;
    final VfxKind vfx;
    final int vfxEvery;
    final float vfxScale;
    /** DISC only: flight direction and ticks left before it turns back. ORBIT: angle in radians. */
    Vec3 dir = Vec3.ZERO;
    int outTicks;
    double angle;
    /** Ticks since it was made: its effect plays at age 0 and every {@link #vfxEvery} ticks after. */
    int age;
    /** Entity id to the age at which this hazard may hit it again (a per-victim cooldown). */
    private final java.util.Map<Integer, Integer> nextHit = new java.util.HashMap<>();

    Hazard(Type type, Vec3 pos, double radius, double followSpeed, float damage, int life, VfxKind vfx, int vfxEvery, float vfxScale) {
        this.type = type;
        this.pos = pos;
        this.radius = radius;
        this.followSpeed = followSpeed;
        this.damage = damage;
        this.life = life;
        this.vfx = vfx;
        this.vfxEvery = Math.max(1, vfxEvery);
        this.vfxScale = vfxScale;
    }

    /** True (and starts its cooldown of {@code every} ticks) if this hazard may hit {@code e} now. */
    boolean mayHit(net.minecraft.world.entity.Entity e, int every) {
        Integer at = this.nextHit.get(e.getId());
        if (at != null && this.age < at) return false;
        this.nextHit.put(e.getId(), this.age + every);
        return true;
    }
}
