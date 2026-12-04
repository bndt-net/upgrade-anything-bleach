package com.bleachmod.client.vfx;

import net.minecraft.client.DeltaTracker;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;

/**
 * Screen-space VFX, drawn as a GUI layer above the camera overlays: the full-screen impact / white-out flash and the
 * Reiatsu-pressure vignette. Flashes and the vignette's pulse are off under {@link VfxConfig#reducedMotion()}; the
 * vignette itself stays (it tells the player they are being crushed), steady instead of pulsing.
 */
public final class VfxScreen {
    private static int flashColor;
    private static float flashAlpha;
    private static int flashAge;
    private static int flashLife;
    private static int pressure;
    private static int pressureAge;
    private static int clock;

    /** A full-screen flash for the local camera if it is within {@code radius} of (x, y, z), weaker farther away. */
    static void flashNear(double x, double y, double z, float radius, int color, float alpha, int ticks) {
        Minecraft mc = Minecraft.getInstance();
        Vec3 cam = mc.gameRenderer.mainCamera().position();
        double d = Math.sqrt(cam.distanceToSqr(x, y, z));
        if (d < radius) {
            float k = (float) (1.0 - d / radius);
            flash(color, alpha * (0.35f + 0.65f * k), ticks);
        }
    }

    static void flash(int color, float alpha, int ticks) {
        if (VfxConfig.reducedMotion()) {
            return;
        }
        float left = flashLife > 0 ? flashAlpha * (1f - (float) flashAge / flashLife) : 0f;
        if (alpha >= left) {
            flashColor = color & 0xFFFFFF;
            flashAlpha = Math.min(alpha, VfxTune.FLASH_MAX_ALPHA);
            flashAge = 0;
            flashLife = Math.max(1, ticks);
        }
    }

    /** Reiatsu pressure on the local player: 0 off, 1 to 3 heavier. */
    static void pressure(int level) {
        int l = Mth.clamp(level, 0, 3);
        if (l > 0 && pressure == 0) {
            pressureAge = 0;
        }
        pressure = l;
    }

    private static int pulseLevel;
    private static int pulseUntil;

    /** A short pressure pulse (server-called PRESSURE_CRUSH) if the local camera is within {@code radius}. */
    static void pressurePulseNear(double x, double y, double z, float radius, int level, int ticks) {
        // Only a player on the Spiritual Pressure path feels pressure; others still see the particles.
        var p = Minecraft.getInstance().player;
        if (p == null || !com.bleachmod.core.SpiritPressure.feelsPressure(p)) return;
        Vec3 cam = Minecraft.getInstance().gameRenderer.mainCamera().position();
        if (cam.distanceToSqr(x, y, z) < radius * radius) {
            if (pulseUntil <= clock) {
                pressureAge = 0;
            }
            pulseLevel = Mth.clamp(level, 1, 3);
            pulseUntil = clock + ticks;
        }
    }

    static int pressureLevel() {
        return pressure;
    }

    static void tick() {
        clock++;
        if (flashAge < flashLife) {
            flashAge++;
        }
        if (pressure > 0 || pulseUntil > clock) {
            pressureAge++;
        }
    }

    static void clear() {
        flashLife = 0;
        flashAge = 0;
        pressure = 0;
    }

    public static void render(GuiGraphicsExtractor g, DeltaTracker delta) {
        float partial = delta.getGameTimeDeltaPartialTick(false);
        int w = g.guiWidth();
        int h = g.guiHeight();
        int level = Math.max(pressure, pulseUntil > clock ? pulseLevel : 0);
        if (level > 0) {
            float fadeOut = pressure > 0 ? 1f : Math.min(1f, (pulseUntil - clock - partial) / 6f);
            float base = (0.22f + 0.13f * level) * fadeOut;
            float pulse = VfxConfig.reducedMotion() ? 0f : 0.12f * (0.5f + 0.5f * Mth.sin((clock + partial) * (0.35f + 0.1f * level)));
            float rise = Math.min(1f, (pressureAge + partial) / 8f);
            vignette(g, w, h, VfxTune.PRESSURE_VIGNETTE, (base + pulse) * rise);
        }
        if (flashAge < flashLife && !VfxConfig.reducedMotion()) {
            float t = Math.min(1f, (flashAge + partial) / flashLife);
            float a = flashAlpha * (1f - t) * (1f - t);
            if (a > 0.004f) {
                g.fill(0, 0, w, h, argb(flashColor, a));
            }
        }
    }

    private static final int VIGNETTE_STEPS = 12;

    /** Dark edges: gradient bands top and bottom, stepped strips on the sides. */
    private static void vignette(GuiGraphicsExtractor g, int w, int h, int rgb, float alpha) {
        int band = h / 3;
        g.fillGradient(0, 0, w, band, argb(rgb, alpha), argb(rgb, 0f));
        g.fillGradient(0, h - band, w, h, argb(rgb, 0f), argb(rgb, alpha));
        int side = w / 4;
        int strip = Math.max(1, side / VIGNETTE_STEPS);
        for (int i = 0; i < VIGNETTE_STEPS; i++) {
            float k = 1f - (float) i / VIGNETTE_STEPS;
            int c = argb(rgb, alpha * k * k * 0.9f);
            g.fill(i * strip, 0, (i + 1) * strip, h, c);
            g.fill(w - (i + 1) * strip, 0, w - i * strip, h, c);
        }
    }

    private static int argb(int rgb, float a) {
        return ((int) (Math.clamp(a, 0f, 1f) * 255f) << 24) | (rgb & 0xFFFFFF);
    }

    private VfxScreen() {
    }
}
