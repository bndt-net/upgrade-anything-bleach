package com.bleachmod.entity;

import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.world.phys.Vec3;

/**
 * A lingering danger zone left by an NPC's technique (Byakuya's petal storm, Hitsugaya's frozen ground, Starrk's wolves).
 * Lives only on the server inside its owner; ticked by {@link NpcMoves#tickHazards}.
 */
final class Hazard {
    enum Type {
        /** Damages everything inside every pulse; may drift after the owner's target. */
        DAMAGE,
        /** Slows everything inside. */
        FROST,
        /** Runs at the target and explodes on contact (no block damage). */
        WOLF,
        /** Dordoni's cyclone: drifts after the target; on contact lifts and throws, then is spent. */
        CYCLONE,
        /** Cirucci's disc blade: flies out along {@link #dir}, then returns to its owner; cuts what it passes. */
        DISC
    }

    final Type type;
    Vec3 pos;
    final double radius;
    final double followSpeed;
    final float damage;
    final ParticleOptions particle;
    int life;
    /** DISC only: flight direction and ticks left before it turns back. */
    Vec3 dir = Vec3.ZERO;
    int outTicks;

    Hazard(Type type, Vec3 pos, double radius, double followSpeed, float damage, int life, ParticleOptions particle) {
        this.type = type;
        this.pos = pos;
        this.radius = radius;
        this.followSpeed = followSpeed;
        this.damage = damage;
        this.life = life;
        this.particle = particle;
    }
}
