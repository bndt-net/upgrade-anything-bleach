package com.bleachmod.client.vfx;

import net.minecraft.client.Minecraft;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.projectile.Projectile;
import net.minecraft.world.phys.Vec3;

/**
 * The caster's own first-person view (2026-12-05). An effect that belongs to the camera's own player (a charge at its
 * hand, the shot it fired, a release on its body) is drawn from inside its eyes when the camera is in first person;
 * drawn at full size there, a Gran Rey Cero's charge, ring and held beam filled the whole screen for seconds. In that
 * view only, the effect is kept readable (numbers in {@link VfxTune}, {@code OWN_*}):
 * <ul>
 * <li>an aimed charge is held lower and further out, under the crosshair, and drawn smaller ({@link VfxTimeline});</li>
 * <li>its particles and ribbons fade near the eye and never grow past a small share of their distance
 * ({@link BleachParticle}, {@link VfxMesh});</li>
 * <li>rings, domes, arcs and beams that would wrap the camera are shrunk and thinned, or left out ({@link VfxGraph});</li>
 * <li>its screen layers are short and translucent, and its big-moment shapes keep the middle of the screen clear and
 * dim the border less; a Cero's beam starts ahead of and below the eye ({@link VfxBigMoment}, {@code big_moment.fsh}).</li>
 * </ul>
 * Third person and every other player's view are untouched. {@link #enabled} off restores the old look everywhere (the
 * screenshot run's "before" pictures).
 */
final class VfxOwnView {
    /** Off: every rule here is skipped and effects draw as they did before (dev comparison only). */
    static boolean enabled = true;

    /** Whether an effect belonging to {@code who} is seen from {@code who}'s own eyes: the camera entity, in first person. */
    static boolean seenFromEyes(Entity who) {
        if (!enabled || who == null) {
            return false;
        }
        Minecraft mc = Minecraft.getInstance();
        return who == mc.getCameraEntity() && mc.options.getCameraType().isFirstPerson();
    }

    /**
     * Works out {@link VfxInstance#own}: the effect's owner is its shooter (set for a shot the screenshot run stands in
     * for, or a server effect at the camera player's feet), else the owner of the shot it rides, else the being it follows.
     */
    static void update(VfxInstance e) {
        Entity who = e.shooter;
        if (who == null && e.follow != null) {
            who = e.follow instanceof Projectile p ? p.getOwner() : e.follow;
        }
        e.own = seenFromEyes(who);
    }

    /** The camera player when an effect starting at (x, y, z) with no one to follow stands at that player's feet, else null. */
    static Entity atFeet(double x, double y, double z) {
        Minecraft mc = Minecraft.getInstance();
        Entity cam = mc.getCameraEntity();
        if (!enabled || cam == null || cam.distanceToSqr(x, y, z) > VfxTune.OWN_FEET * VfxTune.OWN_FEET) {
            return null;
        }
        return cam;
    }

    /** Alpha share of an own particle or ribbon point this far (blocks) from the eye: 0 at the eye, 1 from OWN_NEAR_FULL. */
    static float nearAlpha(double dist) {
        float t = Mth.clamp((float) ((dist - VfxTune.OWN_NEAR_HIDE) / (VfxTune.OWN_NEAR_FULL - VfxTune.OWN_NEAR_HIDE)), 0f, 1f);
        return t * t * (3f - 2f * t);
    }

    /** The largest half size an own particle or ribbon may have this far from the eye. */
    static float sizeCap(double dist) {
        return (float) dist * VfxTune.OWN_SIZE_FIT;
    }

    /** Distance from the camera to a point. */
    static double fromCamera(double x, double y, double z) {
        Vec3 cam = Minecraft.getInstance().gameRenderer.mainCamera().position();
        return Math.sqrt(cam.distanceToSqr(x, y, z));
    }

    /** Distance from the camera to the segment from (x, y, z) to (ex, ey, ez). */
    static double fromCamera(double x, double y, double z, double ex, double ey, double ez) {
        Vec3 cam = Minecraft.getInstance().gameRenderer.mainCamera().position();
        double vx = ex - x, vy = ey - y, vz = ez - z;
        double wx = cam.x - x, wy = cam.y - y, wz = cam.z - z;
        double vv = vx * vx + vy * vy + vz * vz;
        double t = vv < 1.0e-9 ? 0.0 : Mth.clamp((wx * vx + wy * vy + wz * vz) / vv, 0.0, 1.0);
        double dx = wx - vx * t, dy = wy - vy * t, dz = wz - vz * t;
        return Math.sqrt(dx * dx + dy * dy + dz * dz);
    }

    /**
     * How much an own mesh of this radius, centred this far from the camera, is shrunk: 1 when it fits within
     * {@link VfxTune#OWN_MESH_FIT} of its distance, less when it would fill the view, 0 (left out) when it would reach the
     * camera from nearer than {@link VfxTune#OWN_MESH_SKIP}.
     */
    static float fit(double dist, float radius) {
        if (radius <= 1.0e-4f) {
            return 1f;
        }
        if (dist < VfxTune.OWN_MESH_SKIP && radius >= dist) {
            return 0f;
        }
        return Math.min(1f, (float) dist * VfxTune.OWN_MESH_FIT / radius);
    }

    private VfxOwnView() {
    }
}
