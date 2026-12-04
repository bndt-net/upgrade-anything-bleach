package com.bleachmod.client.hud;

import static com.bleachmod.client.hud.HudStyle.*;

import com.bleachmod.progression.Progression;
import com.bleachmod.progression.SoulData;

import org.joml.Matrix3x2fStack;

import net.minecraft.client.DeltaTracker;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.util.Util;

/**
 * Screen-edge effects driven only by synced {@link SoulData}: a short vignette pulse in the new form's colour when
 * the release or mask changes (see {@link SoulWatch}), and a faint breathing red edge while masked.
 * Eight gradient quads at most per frame.
 */
public final class SoulFx {
    private static long lastFrame;
    private static float maskMix;

    public static void render(GuiGraphicsExtractor g, DeltaTracker delta) {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer player = mc.player;
        long now = Util.getMillis();
        float dt = Math.clamp((now - lastFrame) / 1000f, 0f, 0.25f);
        lastFrame = now;
        if (player == null || mc.gui.hud.isHidden() || player.isSpectator()) {
            maskMix = 0f;
            return;
        }
        SoulData data = Progression.get(player);
        // the red edge while masked, and while a Hollow is in Resurrección (release 2)
        float maskGoal = data.isSoulReaper() && data.masked() || data.isHollow() && data.release() == 2 ? 1f : 0f;
        maskMix += (maskGoal - maskMix) * (1f - (float) Math.exp(-4f * dt));
        if (Math.abs(maskGoal - maskMix) < 0.002f) {
            maskMix = maskGoal;
        }

        int w = g.guiWidth();
        int h = g.guiHeight();
        int side = Math.min(w, h);

        if (maskMix > 0.002f) {
            float breath = (float) Math.sin(now / 1000.0 * MASK_EDGE_RATE) * MASK_EDGE_BREATH;
            float a = (MASK_EDGE_ALPHA + breath) * maskMix;
            edges(g, w, h, Math.max(4, Math.round(side * MASK_EDGE_DEPTH)), argb(a, MASK_EDGE));
        }

        float t = SoulWatch.sincePulse();
        if (t >= 0f && t < PULSE_SECONDS) {
            float k = t < PULSE_RISE ? t / PULSE_RISE : 1f - (t - PULSE_RISE) / (PULSE_SECONDS - PULSE_RISE);
            k = k * k * (3f - 2f * k);   // smoothstep
            int depth = Math.max(6, Math.round(side * PULSE_DEPTH * (0.75f + 0.25f * k)));
            edges(g, w, h, depth, argb(PULSE_ALPHA * k, SoulWatch.pulseRgb()));
        }
    }

    /** Four gradients from {@code argb} at the screen edge to transparent {@code depth} units in. */
    private static void edges(GuiGraphicsExtractor g, int w, int h, int depth, int argb) {
        if ((argb >>> 24) == 0) {
            return;
        }
        int clear = argb & 0xFFFFFF;
        g.fillGradient(0, 0, w, depth, argb, clear);
        g.fillGradient(0, h - depth, w, h, clear, argb);
        // Left and right: the same vertical gradient turned a quarter. In the rotated frame local y is screen x and
        // local x is minus screen y, so screen y 0..h is local x -h..0.
        Matrix3x2fStack pose = g.pose();
        pose.pushMatrix();
        pose.rotate((float) (-Math.PI / 2));
        g.fillGradient(-h, 0, 0, depth, argb, clear);
        g.fillGradient(-h, w - depth, 0, w, clear, argb);
        pose.popMatrix();
    }

    private SoulFx() {
    }
}
