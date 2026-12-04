package com.bleachmod.client.skill;

import com.bleachmod.BleachMod;

import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.renderer.RenderPipelines;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;
import org.joml.Matrix3x2fStack;

/** Drawing helpers and the colour theme of the skill tree screen and its inventory button. CLIENT class. */
final class SkillDraw {
    static final int BG = 0xF00C0D14;
    static final int PANEL = 0xEE161825;
    static final int PANEL_HI = 0xFF1E2133;
    static final int BORDER = 0xFF3A3F5C;
    static final int TEXT = 0xFFE8E6F0;
    static final int DIM = 0xFF8A8FA8;
    static final int DARK_LINE = 0xFF2A2E44;
    static final int LOCKED = 0xFF4A4F66;
    static final int GOLD = 0xFFE4B64C;
    static final int RED = 0xFFE0504A;
    static final int GOOD = 0xFF8FDF8A;
    static final int VIOLET = 0xFFB06BFF;

    static Identifier tex(String name) {
        return BleachMod.id("textures/gui/skill/" + name + ".png");
    }

    static int argb(float alpha, int rgb) {
        return (Mth.clamp(Math.round(alpha * 255f), 0, 255) << 24) | (rgb & 0xFFFFFF);
    }

    static int lerpRgb(int a, int b, float t) {
        t = Mth.clamp(t, 0f, 1f);
        int r = Math.round(((a >> 16) & 255) + (((b >> 16) & 255) - ((a >> 16) & 255)) * t);
        int gr = Math.round(((a >> 8) & 255) + (((b >> 8) & 255) - ((a >> 8) & 255)) * t);
        int bl = Math.round((a & 255) + ((b & 255) - (a & 255)) * t);
        return (r << 16) | (gr << 8) | bl;
    }

    static int darken(int rgb, float f) {
        return lerpRgb(rgb, 0, f);
    }

    /** 0..1..0 over {@code seconds}. */
    static float pulse(float seconds) {
        double t = (System.currentTimeMillis() % (long) (seconds * 1000)) / (seconds * 1000.0);
        return (float) (0.5 - 0.5 * Math.cos(t * Math.PI * 2));
    }

    static void panel(GuiGraphicsExtractor g, int x, int y, int w, int h, int fill, int border) {
        g.fill(x, y, x + w, y + h, fill);
        g.outline(x, y, w, h, border);
    }

    /** A straight line {@code thick} wide from (x0, y0) to (x1, y1). */
    static void line(GuiGraphicsExtractor g, float x0, float y0, float x1, float y1, float thick, int color) {
        float dx = x1 - x0, dy = y1 - y0;
        float len = (float) Math.sqrt(dx * dx + dy * dy);
        if (len < 0.5f) {
            return;
        }
        Matrix3x2fStack pose = g.pose();
        pose.pushMatrix();
        pose.translate(x0, y0);
        pose.rotate((float) Math.atan2(dy, dx));
        pose.scale(1f, thick / 2f);
        g.fill(0, -1, Math.round(len), 1, color);
        pose.popMatrix();
    }

    /** A dotted line (alteration groups). */
    static void dotted(GuiGraphicsExtractor g, float x0, float y0, float x1, float y1, int color) {
        float dx = x1 - x0, dy = y1 - y0;
        float len = (float) Math.sqrt(dx * dx + dy * dy);
        int dots = (int) (len / 6f);
        for (int i = 0; i <= dots; i++) {
            float t = dots == 0 ? 0 : i / (float) dots;
            int x = Math.round(x0 + dx * t), y = Math.round(y0 + dy * t);
            g.fill(x - 1, y - 1, x + 1, y + 1, color);
        }
    }

    /** A soft square glow centred on (cx, cy). */
    static void glow(GuiGraphicsExtractor g, int cx, int cy, int half, int rgb, float strength) {
        if (strength <= 0.01f) {
            return;
        }
        for (int i = 4; i >= 1; i--) {
            int r = half + i * 2;
            g.fill(cx - r, cy - r, cx + r, cy + r, argb(strength * 0.11f * (5 - i), rgb));
        }
    }

    static void icon(GuiGraphicsExtractor g, Identifier tex, int x, int y, int size, int color) {
        g.blit(RenderPipelines.GUI_TEXTURED, tex, x, y, 0f, 0f, size, size, 16, 16, 16, 16, color);
    }

    /** Text drawn at {@code scale}, left-aligned, centred or right-aligned ({@code align} -1, 0, 1). */
    static void text(GuiGraphicsExtractor g, Font font, String s, float x, float y, float scale, int color, boolean shadow, int align) {
        Matrix3x2fStack pose = g.pose();
        pose.pushMatrix();
        pose.translate(x, y);
        pose.scale(scale, scale);
        int w = font.width(s);
        int ox = align < 0 ? 0 : align == 0 ? -w / 2 : -w;
        g.text(font, s, ox, 0, color, shadow);
        pose.popMatrix();
    }

    /** A small padlock (requirement missing). */
    static void padlock(GuiGraphicsExtractor g, int x, int y, int color) {
        g.fill(x + 1, y, x + 5, y + 1, color);
        g.fill(x + 1, y, x + 2, y + 3, color);
        g.fill(x + 4, y, x + 5, y + 3, color);
        g.fill(x, y + 3, x + 6, y + 8, color);
        g.fill(x + 2, y + 5, x + 4, y + 6, 0xFF000000);
    }

    /** A red cross over a node (other path, or the alteration taken). */
    static void cross(GuiGraphicsExtractor g, int cx, int cy, int half, int color) {
        line(g, cx - half, cy - half, cx + half, cy + half, 2f, color);
        line(g, cx - half, cy + half, cx + half, cy - half, 2f, color);
    }

    private SkillDraw() {
    }
}
