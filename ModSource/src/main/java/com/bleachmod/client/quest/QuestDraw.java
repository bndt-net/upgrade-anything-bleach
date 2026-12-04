package com.bleachmod.client.quest;

import java.util.List;

import com.bleachmod.quest.QuestState;

import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.network.chat.Component;
import net.minecraft.util.FormattedCharSequence;
import net.minecraft.util.Mth;
import org.joml.Matrix3x2fStack;

/** Flat drawing for the quest book: ink panels, paper text, the red Gotei seal. Everything is fills and text, no textures. */
public final class QuestDraw {
    /** Night ink, the paper of the page, and the vermilion of a seal. */
    public static final int INK = 0xF2121016;
    public static final int INK_DEEP = 0xFF0A090C;
    public static final int INK_LIGHT = 0xFF1F1B22;
    public static final int INK_HOVER = 0xFF2A2430;
    public static final int PAPER = 0xFFEAE1CA;
    public static final int PAPER_DIM = 0xFFA89F8A;
    public static final int FAINT = 0xFF5F594F;
    public static final int RED = 0xFFB4262C;
    public static final int RED_DARK = 0xFF5C1418;
    public static final int GOLD = 0xFFE4B64C;
    public static final int GOOD = 0xFF8FBF8A;

    public static void rect(GuiGraphicsExtractor g, float x, float y, float w, float h, int argb) {
        g.fill(Math.round(x), Math.round(y), Math.round(x + w), Math.round(y + h), argb);
    }

    public static void frame(GuiGraphicsExtractor g, float x, float y, float w, float h, int argb) {
        g.outline(Math.round(x), Math.round(y), Math.round(w), Math.round(h), argb);
    }

    /** An ink panel with a thin paper border and a second, fainter inner line, like a mounted scroll. */
    public static void panel(GuiGraphicsExtractor g, float x, float y, float w, float h) {
        rect(g, x, y, w, h, INK);
        frame(g, x, y, w, h, withAlpha(PAPER, 0.55f));
        frame(g, x + 2, y + 2, w - 4, h - 4, withAlpha(PAPER, 0.12f));
    }

    public static void text(GuiGraphicsExtractor g, Font font, String s, float x, float y, int argb, float scale) {
        Matrix3x2fStack pose = g.pose();
        pose.pushMatrix();
        pose.translate(x, y);
        pose.scale(scale, scale);
        g.text(font, s, 0, 0, argb, false);
        pose.popMatrix();
    }

    public static void text(GuiGraphicsExtractor g, Font font, FormattedCharSequence s, float x, float y, int argb, float scale) {
        Matrix3x2fStack pose = g.pose();
        pose.pushMatrix();
        pose.translate(x, y);
        pose.scale(scale, scale);
        g.text(font, s, 0, 0, argb, false);
        pose.popMatrix();
    }

    public static void textRight(GuiGraphicsExtractor g, Font font, String s, float right, float y, int argb, float scale) {
        text(g, font, s, right - font.width(s) * scale, y, argb, scale);
    }

    public static void textCentered(GuiGraphicsExtractor g, Font font, String s, float cx, float y, int argb, float scale) {
        text(g, font, s, cx - font.width(s) * scale / 2f, y, argb, scale);
    }

    /** Shortens a string with "..." so it fits a width at a scale. */
    public static String fit(Font font, String s, float width, float scale) {
        if (font.width(s) * scale <= width) {
            return s;
        }
        int n = s.length();
        while (n > 1 && font.width(s.substring(0, n).stripTrailing() + "...") * scale > width) {
            n--;
        }
        return s.substring(0, n).stripTrailing() + "...";
    }

    public static List<FormattedCharSequence> wrap(Font font, String s, float width, float scale) {
        return font.split(Component.literal(s), Math.max(8, (int) (width / scale)));
    }

    /** A thin progress bar: ink trough, paper border, coloured fill. */
    public static void bar(GuiGraphicsExtractor g, float x, float y, float w, float h, float fraction, int fill) {
        rect(g, x, y, w, h, INK_DEEP);
        float f = Mth.clamp(fraction, 0f, 1f);
        if (f > 0f) {
            rect(g, x + 1, y + 1, (w - 2) * f, h - 2, fill);
        }
        frame(g, x, y, w, h, withAlpha(PAPER, 0.3f));
    }

    /** 8x8 state icon at (x, y): padlock, open diamond, gold seal, red stamp with a tick. */
    public static void stateIcon(GuiGraphicsExtractor g, float x, float y, QuestState state, float pulse) {
        int ix = Math.round(x), iy = Math.round(y);
        switch (state) {
            case LOCKED -> {
                g.outline(ix + 2, iy, 4, 4, FAINT);
                g.fill(ix + 1, iy + 3, ix + 7, iy + 8, FAINT);
                g.fill(ix + 3, iy + 5, ix + 5, iy + 7, INK_DEEP);
            }
            case ACTIVE -> {
                g.fill(ix + 3, iy, ix + 5, iy + 1, PAPER);
                g.fill(ix + 2, iy + 1, ix + 3, iy + 2, PAPER);
                g.fill(ix + 5, iy + 1, ix + 6, iy + 2, PAPER);
                g.fill(ix + 1, iy + 2, ix + 2, iy + 3, PAPER);
                g.fill(ix + 6, iy + 2, ix + 7, iy + 3, PAPER);
                g.fill(ix, iy + 3, ix + 1, iy + 5, PAPER);
                g.fill(ix + 7, iy + 3, ix + 8, iy + 5, PAPER);
                g.fill(ix + 1, iy + 5, ix + 2, iy + 6, PAPER);
                g.fill(ix + 6, iy + 5, ix + 7, iy + 6, PAPER);
                g.fill(ix + 2, iy + 6, ix + 3, iy + 7, PAPER);
                g.fill(ix + 5, iy + 6, ix + 6, iy + 7, PAPER);
                g.fill(ix + 3, iy + 7, ix + 5, iy + 8, PAPER);
                g.fill(ix + 3, iy + 3, ix + 5, iy + 5, withAlpha(PAPER, 0.6f));
            }
            case COMPLETE -> {
                g.fill(ix - 1, iy - 1, ix + 9, iy + 9, withAlpha(GOLD, 0.15f + 0.25f * pulse));
                g.fill(ix, iy, ix + 8, iy + 8, GOLD);
                g.fill(ix + 3, iy + 1, ix + 5, iy + 5, INK_DEEP);
                g.fill(ix + 3, iy + 6, ix + 5, iy + 7, INK_DEEP);
            }
            case CLAIMED -> {
                g.fill(ix, iy, ix + 8, iy + 8, RED);
                g.fill(ix + 1, iy + 4, ix + 2, iy + 5, PAPER);
                g.fill(ix + 2, iy + 5, ix + 3, iy + 6, PAPER);
                g.fill(ix + 3, iy + 6, ix + 4, iy + 7, PAPER);
                g.fill(ix + 4, iy + 5, ix + 5, iy + 6, PAPER);
                g.fill(ix + 5, iy + 4, ix + 6, iy + 5, PAPER);
                g.fill(ix + 6, iy + 2, ix + 7, iy + 4, PAPER);
            }
        }
    }

    public static int stateColor(QuestState state) {
        return switch (state) {
            case LOCKED -> FAINT;
            case ACTIVE -> PAPER;
            case COMPLETE -> GOLD;
            case CLAIMED -> PAPER_DIM;
        };
    }

    public static int withAlpha(int argb, float alpha) {
        return ((int) (Mth.clamp(alpha, 0f, 1f) * 255f) << 24) | (argb & 0xFFFFFF);
    }

    /** 0..1..0 once per period, from the wall clock. */
    public static float pulse(float periodSeconds) {
        double t = System.currentTimeMillis() / 1000.0;
        return (float) (0.5 + 0.5 * Math.sin(t * Math.PI * 2.0 / periodSeconds));
    }

    private QuestDraw() {
    }
}
