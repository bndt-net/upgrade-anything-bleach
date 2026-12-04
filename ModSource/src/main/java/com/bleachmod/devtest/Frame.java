package com.bleachmod.devtest;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.phys.Vec3;

/**
 * The gallery's local grid: {@code a} runs forward (away from where the player stood), {@code r} runs to the right,
 * {@code dy} is up from the floor's walking level ({@code origin.getY()}). Everything is axis-aligned.
 */
record Frame(BlockPos origin, Direction forward) {
    Direction right() {
        return this.forward.getClockWise();
    }

    BlockPos at(int a, int r, int dy) {
        Direction rd = right();
        return new BlockPos(this.origin.getX() + this.forward.getStepX() * a + rd.getStepX() * r,
                this.origin.getY() + dy,
                this.origin.getZ() + this.forward.getStepZ() * a + rd.getStepZ() * r);
    }

    /** A point at block-centre coordinates (a, r may be fractional, e.g. the middle of a 2-block cell). */
    Vec3 point(double a, double r, double dy) {
        Direction rd = right();
        return new Vec3(this.origin.getX() + 0.5 + this.forward.getStepX() * a + rd.getStepX() * r,
                this.origin.getY() + dy,
                this.origin.getZ() + 0.5 + this.forward.getStepZ() * a + rd.getStepZ() * r);
    }

    BoundingBox box(int a0, int r0, int a1, int r1, int dy0, int dy1) {
        return BoundingBox.fromCorners(at(a0, r0, dy0), at(a1, r1, dy1));
    }

    /** Local {a, r} of a world position. */
    int[] local(BlockPos pos) {
        int dx = pos.getX() - this.origin.getX();
        int dz = pos.getZ() - this.origin.getZ();
        Direction rd = right();
        return new int[] {dx * this.forward.getStepX() + dz * this.forward.getStepZ(), dx * rd.getStepX() + dz * rd.getStepZ()};
    }

    /** Yaw of someone looking down the gallery (forward). */
    float yawForward() {
        return this.forward.toYRot();
    }

    /** Yaw that faces back toward the walkways (what mobs, stands and labels face). */
    float yawBack() {
        return this.forward.getOpposite().toYRot();
    }
}
