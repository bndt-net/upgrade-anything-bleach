package com.bleachmod.client.vfx;

import java.util.HashMap;
import java.util.Iterator;
import java.util.Map;

import com.bleachmod.combat.CombatStats;
import com.bleachmod.vfx.VfxKind;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;

import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.util.LightCoordsUtil;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.client.event.ExtractLevelRenderStateEvent;
import net.neoforged.neoforge.client.event.SubmitCustomGeometryEvent;

/**
 * The spiritual-pressure aura (Design/VFX.md, "Pressure aura"), client only. The server shows spiritual pressure with a
 * plain {@code AURA} call that has no direction: Reikaku and the Reiatsu Goggles once every {@code SENSE_INTERVAL}
 * ticks for each being in reach, a raised guard, an awakening. Each call used to start one more Shikai flame aura on top
 * of the last; here instead:
 * <ul>
 * <li>one aura per being, attached to it; the next call only keeps it alive and takes its colour;</li>
 * <li>the aura is one enveloping shell round the body, anime style: a teardrop of light hugging the figure, wider low,
 * closing over the head into flame tongues that lick upward. Drawn as camera-facing quads with the flipbook sheet
 * {@link VfxRender#AURA_SHEET}: a plane behind the body (the shell and, for Heavy and up, its near-white hot rim) and a
 * fainter one in front of it, so the body stands inside the light. A handful of quads per being, no particles;</li>
 * <li>the call's scale is read back as the being's class (Faint .. Overwhelming, the goggles' words): Faint is a thin
 * faint outline closing just over the head, Overwhelming a thick bright shell twice the body's height licking fast,
 * flickering, with a ground ripple, dust and sparks (the tier graphs {@code PRESSURE_AURA_0..4},
 * tools/vfx/vfx_pressure.py, played attached under the shell). The shell's size also follows the body.</li>
 * </ul>
 * A lighter call for a being that already shows a heavier aura (a guard under the goggles' gaze) is ignored; the heavier
 * one fades {@link VfxTune#PRESSURE_KEEP} ticks after it stops being sent. A call with nobody this client can see at its
 * position draws nothing.
 */
final class VfxPressure {
    private static final VfxGraph.Effect[] TIERS = {VfxGraphData.PRESSURE_AURA_0, VfxGraphData.PRESSURE_AURA_1,
            VfxGraphData.PRESSURE_AURA_2, VfxGraphData.PRESSURE_AURA_3, VfxGraphData.PRESSURE_AURA_4};
    /** Sheet layout (tools/vfx/draw_particles.py, AURA_*): 8 frames of 32 x 64 per row, rows thin / shell / rim. */
    private static final int SHEET_FRAMES = 8, SHEET_W = 256, SHEET_H = 192, FRAME_W = 32, FRAME_H = 64;
    private static final int ROW_THIN = 0, ROW_SHELL = 1, ROW_RIM = 2;
    private static final int LIGHT = LightCoordsUtil.FULL_BRIGHT;

    /** One being's aura. */
    private static final class Shell {
        LivingEntity body;
        int tier, color, born, keepUntil, seed;
        VfxInstance extras;
    }

    private static final Map<Integer, Shell> SHELLS = new HashMap<>();
    private static double camX, camY, camZ;

    /** Shows or keeps the aura of the being at the feet (x, y, z). Always handles the call (true). */
    static boolean play(double x, double y, double z, float scale, int color) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null) {
            return false;
        }
        LivingEntity body = bodyAt(mc, x, y, z);
        if (body == null) {
            return true;
        }
        int tier = tier(scale);
        int now = VfxMesh.clock();
        Shell s = SHELLS.get(body.getId());
        if (s != null && s.body == body && now <= s.keepUntil) {
            if (s.tier > tier) {
                return true;
            }
            s.keepUntil = now + VfxTune.PRESSURE_KEEP;
            s.color = color;
            if (s.tier == tier) {
                keepExtras(s);
                return true;
            }
            // heavier now: the same shell grows into the new class, its extras are replaced
            if (s.extras != null) {
                VfxTimeline.keep(s.extras, 0);
            }
            s.tier = tier;
            s.extras = null;
            keepExtras(s);
            return true;
        }
        if (s != null && s.extras != null) {
            VfxTimeline.keep(s.extras, 0);
        }
        s = new Shell();
        s.body = body;
        s.tier = tier;
        s.color = color;
        s.born = now;
        s.keepUntil = now + VfxTune.PRESSURE_KEEP;
        s.seed = body.getId() * 7;
        keepExtras(s);
        SHELLS.put(body.getId(), s);
        return true;
    }

    /** Keeps the tier graph under the shell alive, starting it when it is not running. */
    private static void keepExtras(Shell s) {
        if (VfxTimeline.running(s.extras)) {
            VfxTimeline.keep(s.extras, VfxTune.PRESSURE_KEEP);
            s.extras.color = s.color;
            return;
        }
        s.extras = VfxTimeline.play(VfxKind.AURA, TIERS[s.tier], s.body.getX(), s.body.getY(), s.body.getZ(), 0f, 0f, 0f,
                fit(s.body), s.color, s.body);
        if (s.extras != null) {
            VfxTimeline.keep(s.extras, VfxTune.PRESSURE_KEEP);
        }
    }

    /** Once per client tick: forget auras whose being is gone or whose fade-out has run. */
    static void tick() {
        int now = VfxMesh.clock();
        for (Iterator<Shell> it = SHELLS.values().iterator(); it.hasNext(); ) {
            Shell s = it.next();
            if (s.body.isRemoved() || !s.body.isAlive() || now > s.keepUntil + VfxTune.PRESSURE_FADE_OUT) {
                if (s.extras != null) {
                    VfxTimeline.keep(s.extras, 0);
                }
                it.remove();
            }
        }
    }

    /**
     * The class (0 Faint .. 4 Overwhelming) of the rating whose aura the server sized at {@code scale}: Reikaku's size
     * curve ({@code Stances.senseScale}) undone, then the goggles' word thresholds.
     */
    static int tier(float scale) {
        float span = CombatStats.SENSE_SCALE_MAX - CombatStats.SENSE_SCALE_MIN;
        float share = span > 0f ? Mth.clamp((scale - CombatStats.SENSE_SCALE_MIN) / span, 0f, 1f) : 0f;
        int rating = Math.round(CombatStats.SENSE_RATING_FULL * (float) Math.pow(share, 1.0 / VfxTune.PRESSURE_SCALE_CURVE));
        return rating >= CombatStats.GOGGLES_OVERWHELMING ? 4
                : rating >= CombatStats.GOGGLES_CRUSHING ? 3
                : rating >= CombatStats.GOGGLES_HEAVY ? 2
                : rating >= CombatStats.GOGGLES_PRESENT ? 1 : 0;
    }

    /** How much bigger than a player this body is, within the fit. */
    private static float fit(LivingEntity body) {
        return Mth.clamp(Math.max(body.getBbWidth() / VfxTune.PRESSURE_BODY_WIDTH, body.getBbHeight() / VfxTune.PRESSURE_BODY_HEIGHT),
                VfxTune.PRESSURE_FIT_MIN, VfxTune.PRESSURE_FIT_MAX);
    }

    /** The living thing standing at these feet (the server sends its position), or null. */
    private static LivingEntity bodyAt(Minecraft mc, double x, double y, double z) {
        double r = VfxTune.PRESSURE_FIND_RANGE;
        LivingEntity best = null;
        double bestD = r * r;
        for (LivingEntity e : mc.level.getEntitiesOfClass(LivingEntity.class, new AABB(x - r, y - r, z - r, x + r, y + r, z + r))) {
            double d = e.distanceToSqr(x, y, z);
            if (!e.isRemoved() && d <= bestD) {
                best = e;
                bestD = d;
            }
        }
        return best;
    }

    static void clear() {
        SHELLS.clear();
    }

    // ------------------------------------------------------------------------------------------------ drawing

    static void onExtract(ExtractLevelRenderStateEvent event) {
        Vec3 cam = event.getCamera().position();
        camX = cam.x;
        camY = cam.y;
        camZ = cam.z;
    }

    private static final SubmitNodeCollector.CustomGeometryRenderer PASS = (pose, buffer) -> draw(buffer);

    static void onSubmit(SubmitCustomGeometryEvent event) {
        if (SHELLS.isEmpty()) {
            return;
        }
        PoseStack poseStack = event.getPoseStack();
        event.getSubmitNodeCollector().submitCustomGeometry(poseStack, VfxRender.auraGlow(), PASS);
    }

    private static void draw(VertexConsumer b) {
        Minecraft mc = Minecraft.getInstance();
        float partial = VfxMesh.partial();
        float now = VfxMesh.clock() + partial;
        boolean firstPerson = mc.options.getCameraType().isFirstPerson();
        for (Shell s : SHELLS.values()) {
            if (s.body == mc.player && firstPerson) {
                continue;   // the wearer's own aura is not drawn round the camera
            }
            Vec3 feet = s.body.getPosition(partial);
            double dx = camX - feet.x, dz = camZ - feet.z;
            double dist2 = dx * dx + dz * dz + (camY - feet.y) * (camY - feet.y);
            if (dist2 > VfxTune.CULL_DISTANCE * VfxTune.CULL_DISTANCE) {
                continue;
            }
            drawShell(b, s, feet, dx, dz, now);
        }
    }

    private static void drawShell(VertexConsumer b, Shell s, Vec3 feet, double dx, double dz, float now) {
        int t = s.tier;
        // fade in from birth, out once no call keeps it
        float fade = Math.min(1f, (now - s.born) / VfxTune.PRESSURE_FADE_IN);
        if (now > s.keepUntil) {
            fade *= Math.max(0f, 1f - (now - s.keepUntil) / VfxTune.PRESSURE_FADE_OUT);
        }
        if (fade <= 0.01f) {
            return;
        }
        int step = VfxTune.PRESSURE_FRAME_TICKS[t];
        int tick = (int) now + s.seed;
        int frame = Math.floorMod(tick / step, SHEET_FRAMES);
        // flicker: a jump in brightness that changes with the frame, not smoothly
        float jump = ((frame * 37 + s.seed * 11) % 7) / 6f;
        float alpha = VfxTune.PRESSURE_SHELL_ALPHA[t] * (1f - VfxTune.PRESSURE_FLICKER[t] * jump) * fade;

        float height = VfxTune.PRESSURE_BODY_HEIGHT * fit(s.body) * VfxTune.PRESSURE_SHELL_HEIGHT[t];
        float half = height / 4f;           // the quad is half as wide as tall: square pixels
        // camera-facing about Y: R across the view, D toward the camera (both flat)
        double len = Math.sqrt(dx * dx + dz * dz);
        float ux, uz;
        if (len < 1.0e-4) {
            ux = 0f;
            uz = 1f;
        } else {
            ux = (float) (dx / len);
            uz = (float) (dz / len);
        }
        float rx = -uz, rz = ux;
        float depth = s.body.getBbWidth() * VfxTune.PRESSURE_PLANE_DEPTH;
        boolean thin = t < 2;
        int row = thin ? ROW_THIN : ROW_SHELL;
        // behind the body: the shell, and its hot rim; in front: the same shell fainter, mirrored and a half-loop on
        quad(b, feet.x - ux * depth, feet.y, feet.z - uz * depth, rx, rz, half, height, row, frame, false, s.color, alpha);
        if (!thin) {
            quad(b, feet.x - ux * depth, feet.y, feet.z - uz * depth, rx, rz, half, height, ROW_RIM, frame, false,
                    VfxGraph.mix(s.color, VfxTune.WHITE, VfxTune.PRESSURE_RIM_WHITE), VfxTune.PRESSURE_RIM_ALPHA[t] * fade);
        }
        quad(b, feet.x + ux * depth, feet.y, feet.z + uz * depth, rx, rz, half * 1.04f, height * 1.02f, row,
                (frame + SHEET_FRAMES / 2) % SHEET_FRAMES, true, s.color, alpha * VfxTune.PRESSURE_FRONT);
    }

    private static void quad(VertexConsumer b, double x, double y, double z, float rx, float rz, float half, float height, int row,
                             int frame, boolean mirror, int rgb, float alpha) {
        if (alpha <= 0.01f) {
            return;
        }
        float u0 = (frame * FRAME_W) / (float) SHEET_W, u1 = ((frame + 1) * FRAME_W) / (float) SHEET_W;
        if (mirror) {
            float sw = u0;
            u0 = u1;
            u1 = sw;
        }
        float v0 = (row * FRAME_H) / (float) SHEET_H, v1 = ((row + 1) * FRAME_H) / (float) SHEET_H;
        int argb = ((int) (Math.clamp(alpha, 0f, 1f) * 255f) << 24) | (rgb & 0xFFFFFF);
        double lx = x - rx * half, lz = z - rz * half, hx = x + rx * half, hz = z + rz * half;
        vtx(b, lx, y, lz, u0, v1, argb);
        vtx(b, hx, y, hz, u1, v1, argb);
        vtx(b, hx, y + height, hz, u1, v0, argb);
        vtx(b, lx, y + height, lz, u0, v0, argb);
    }

    private static void vtx(VertexConsumer b, double x, double y, double z, float u, float v, int argb) {
        b.addVertex((float) (x - camX), (float) (y - camY), (float) (z - camZ)).setUv(u, v).setColor(argb).setLight(LIGHT);
    }

    private VfxPressure() {
    }
}
