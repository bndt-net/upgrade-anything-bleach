package com.bleachmod.client.skill;

import org.joml.Matrix3x2f;
import org.joml.Matrix3x2fStack;
import org.joml.Vector2f;
import org.jspecify.annotations.Nullable;

import com.bleachmod.BleachMod;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.renderpearl.api.pipeline.BlendFunction;
import com.mojang.renderpearl.api.pipeline.ColorTargetState;
import com.mojang.renderpearl.api.pipeline.RenderPipeline;
import com.mojang.renderpearl.api.textures.AddressMode;
import com.mojang.renderpearl.api.textures.FilterMode;
import com.mojang.renderpearl.api.textures.GpuSampler;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.navigation.ScreenRectangle;
import net.minecraft.client.gui.render.TextureSetup;
import net.minecraft.client.renderer.RenderPipelines;
import net.minecraft.client.renderer.state.gui.GuiElementRenderState;
import net.minecraft.client.renderer.texture.AbstractTexture;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;
import net.neoforged.neoforge.client.event.RegisterRenderPipelinesEvent;

/**
 * Drawing helpers and the colour theme of the skill tree screen and its inventory button, built to sit in the same
 * family as the pack's other awaken trees: nine-slice panels, shaped node frames, rims and glows, all our own pixel art
 * ({@code textures/gui/skill/ui/}, drawn by {@code tools/textures/skill_ui.py}).
 *
 * <p>Vanilla's blit only takes whole-pixel rectangles and has no additive blending, so everything here goes through
 * one custom GUI element ({@link Quad}): four free corners with float positions, texture coordinates and colours. The
 * textures are sampled NEAREST so the pixel art stays hard-edged at any GUI scale. CLIENT class.
 */
final class SkillDraw {
    // ------------------------------------------------------------------ theme
    static final int GOLD = 0xFFD75E;
    static final int TEXT = 0xE8ECFF;
    static final int TEXT_DIM = 0x9AA2C4;
    static final int TEXT_FAINT = 0x626A8C;
    static final int GOOD = 0x7AE88C;
    static final int BAD = 0xFF6A6A;
    static final int WARN = 0xE0A040;
    static final int VIOLET = 0xC77DFF;
    static final int LOCKED_LINE = 0x2A2E44;
    /** Bleach's own accent: the Reiatsu blue of the path in the pack's Awaken screen. */
    static final int ACCENT = 0x5FB8E8;
    static final int RESERVE = 0x9CC8FF;

    // ------------------------------------------------------------------ pipelines and textures
    /** Alpha blending, no culling (so corner order never matters). */
    static final RenderPipeline BLEND = RenderPipeline.builder(RenderPipelines.GUI_TEXTURED_SNIPPET)
            .withLocation(BleachMod.id("pipeline/skill_blend"))
            .withCull(false)
            .build();
    /** Additive (source alpha, one): glows, rims and bursts. */
    static final RenderPipeline ADD = RenderPipeline.builder(RenderPipelines.GUI_TEXTURED_SNIPPET)
            .withLocation(BleachMod.id("pipeline/skill_add"))
            .withColorTargetState(new ColorTargetState(BlendFunction.LIGHTNING))
            .withCull(false)
            .build();

    static final Identifier WHITE = ui("white");
    static final Identifier GLOW = ui("glow");
    static final Identifier SPARK = ui("spark");
    static final Identifier RAYS = ui("rays");
    static final Identifier RING = ui("ring");
    static final Identifier PANEL = ui("panel");
    static final Identifier PANEL_TIP = ui("panel_tip");
    static final Identifier PANEL_INSET = ui("panel_inset");
    static final Identifier DIVIDER = ui("divider");
    static final Identifier PIP = ui("pip");
    static final Identifier PIP_EMPTY = ui("pip_empty");
    static final Identifier LOCK = ui("lock");
    static final Identifier BG = ui("bg");
    static final Identifier RUNES = ui("runes");
    static final Identifier ROUNDEL = ui("roundel");
    static final Identifier ROUNDEL_RING = ui("roundel_ring");
    /** The Reiatsu emblem of the pack's Awaken card: a 48 x 48 frame strip, the first frame is used. */
    static final Identifier EMBLEM = BleachMod.id("textures/gui/awaken/reiatsu.png");
    static final float EMBLEM_V = 48f / 768f;

    static void registerPipelines(RegisterRenderPipelinesEvent event) {
        event.registerPipeline(BLEND);
        event.registerPipeline(ADD);
    }

    /** textures/gui/skill/&lt;name&gt;.png: node icons, seals, the button icon. */
    static Identifier tex(String name) {
        return BleachMod.id("textures/gui/skill/" + name + ".png");
    }

    /** textures/gui/skill/ui/&lt;name&gt;.png: the screen's chrome. */
    static Identifier ui(String name) {
        return BleachMod.id("textures/gui/skill/ui/" + name + ".png");
    }

    // ------------------------------------------------------------------ colour helpers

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

    /** Multiplies the brightness of an rgb colour. */
    static int shade(int rgb, float k) {
        int r = Mth.clamp(Math.round(((rgb >> 16) & 255) * k), 0, 255);
        int gr = Mth.clamp(Math.round(((rgb >> 8) & 255) * k), 0, 255);
        int b = Mth.clamp(Math.round((rgb & 255) * k), 0, 255);
        return (r << 16) | (gr << 8) | b;
    }

    // ------------------------------------------------------------------ time and easing

    /** Seconds since the client started, for animation that must not depend on game ticks. */
    static double now() {
        return net.minecraft.util.Util.getMillis() / 1000.0;
    }

    /** 0..1..0 with the given period in seconds. */
    static float pulse(double seconds, float period) {
        return 0.5f + 0.5f * Mth.sin((float) (seconds / period * Math.PI * 2.0));
    }

    static float easeOutCubic(float t) {
        t = Mth.clamp(t, 0f, 1f);
        float u = 1f - t;
        return 1f - u * u * u;
    }

    static float easeOutBack(float t) {
        t = Mth.clamp(t, 0f, 1f);
        float c1 = 1.70158f, c3 = c1 + 1f;
        float u = t - 1f;
        return 1f + c3 * u * u * u + c1 * u * u;
    }

    // ------------------------------------------------------------------ the custom element

    /** One free quad: corners in order top-left, bottom-left, bottom-right, top-right (no culling, any order works). */
    record Quad(RenderPipeline pipeline, TextureSetup textureSetup, Matrix3x2f pose, float[] xyuv, int c0, int c1, int c2, int c3,
                @Nullable ScreenRectangle scissorArea, @Nullable ScreenRectangle bounds) implements GuiElementRenderState {
        @Override
        public void buildVertices(VertexConsumer consumer) {
            consumer.addVertexWith2DPose(pose, xyuv[0], xyuv[1]).setUv(xyuv[2], xyuv[3]).setColor(c0);
            consumer.addVertexWith2DPose(pose, xyuv[4], xyuv[5]).setUv(xyuv[6], xyuv[7]).setColor(c1);
            consumer.addVertexWith2DPose(pose, xyuv[8], xyuv[9]).setUv(xyuv[10], xyuv[11]).setColor(c2);
            consumer.addVertexWith2DPose(pose, xyuv[12], xyuv[13]).setUv(xyuv[14], xyuv[15]).setColor(c3);
        }
    }

    private static TextureSetup setup(Identifier texture) {
        AbstractTexture t = Minecraft.getInstance().getTextureManager().getTexture(texture);
        GpuSampler sampler = RenderSystem.getSamplerCache().getSampler(AddressMode.CLAMP_TO_EDGE, AddressMode.CLAMP_TO_EDGE,
                FilterMode.NEAREST, FilterMode.NEAREST, false);
        return TextureSetup.singleTexture(t.getTextureView(), sampler);
    }

    static void quad(GuiGraphicsExtractor g, RenderPipeline pipeline, Identifier texture, float[] xyuv, int c0, int c1, int c2, int c3) {
        if (((c0 | c1 | c2 | c3) >>> 24) == 0) {
            return;
        }
        Matrix3x2f pose = new Matrix3x2f(g.pose());
        float minX = Float.MAX_VALUE, minY = Float.MAX_VALUE, maxX = -Float.MAX_VALUE, maxY = -Float.MAX_VALUE;
        Vector2f v = new Vector2f();
        for (int i = 0; i < 4; i++) {
            pose.transformPosition(xyuv[i * 4], xyuv[i * 4 + 1], v);
            minX = Math.min(minX, v.x);
            minY = Math.min(minY, v.y);
            maxX = Math.max(maxX, v.x);
            maxY = Math.max(maxY, v.y);
        }
        int bx = Mth.floor(minX), by = Mth.floor(minY);
        ScreenRectangle bounds = new ScreenRectangle(bx, by, Math.max(1, Mth.ceil(maxX) - bx), Math.max(1, Mth.ceil(maxY) - by));
        ScreenRectangle scissor = g.peekScissorStack();
        if (scissor != null) {
            bounds = scissor.intersection(bounds);
            if (bounds == null) {
                return;
            }
        }
        g.submitGuiElementRenderState(new Quad(pipeline, setup(texture), pose, xyuv, c0, c1, c2, c3, scissor, bounds));
    }

    // ------------------------------------------------------------------ textured rectangles

    static void img(GuiGraphicsExtractor g, RenderPipeline pipeline, Identifier texture, float x, float y, float w, float h,
                    float u0, float v0, float u1, float v1, int argb) {
        quad(g, pipeline, texture, new float[] {x, y, u0, v0, x, y + h, u0, v1, x + w, y + h, u1, v1, x + w, y, u1, v0},
                argb, argb, argb, argb);
    }

    static void tex(GuiGraphicsExtractor g, Identifier texture, float x, float y, float w, float h, int argb) {
        img(g, BLEND, texture, x, y, w, h, 0f, 0f, 1f, 1f, argb);
    }

    static void texC(GuiGraphicsExtractor g, Identifier texture, float cx, float cy, float w, float h, int argb) {
        tex(g, texture, cx - w / 2f, cy - h / 2f, w, h, argb);
    }

    static void addC(GuiGraphicsExtractor g, Identifier texture, float cx, float cy, float w, float h, int argb) {
        img(g, ADD, texture, cx - w / 2f, cy - h / 2f, w, h, 0f, 0f, 1f, 1f, argb);
    }

    /** The Reiatsu emblem (first frame of its strip) centred on a point. */
    static void emblem(GuiGraphicsExtractor g, float cx, float cy, float size, int argb) {
        img(g, BLEND, EMBLEM, cx - size / 2f, cy - size / 2f, size, size, 0f, 0f, 1f, EMBLEM_V, argb);
    }

    /** Stepped round additive glow. */
    static void glow(GuiGraphicsExtractor g, float cx, float cy, float radius, int rgb, float alpha) {
        addC(g, GLOW, cx, cy, radius * 2f, radius * 2f, argb(alpha, rgb));
    }

    static void rotated(GuiGraphicsExtractor g, RenderPipeline pipeline, Identifier texture, float cx, float cy, float w, float h,
                        float radians, int argb) {
        Matrix3x2fStack pose = g.pose();
        pose.pushMatrix();
        pose.translate(cx, cy);
        pose.rotate(radians);
        img(g, pipeline, texture, -w / 2f, -h / 2f, w, h, 0f, 0f, 1f, 1f, argb);
        pose.popMatrix();
    }

    static void rect(GuiGraphicsExtractor g, float x, float y, float w, float h, int argb) {
        img(g, BLEND, WHITE, x, y, w, h, 0f, 0f, 1f, 1f, argb);
    }

    static void rectAdd(GuiGraphicsExtractor g, float x, float y, float w, float h, int argb) {
        img(g, ADD, WHITE, x, y, w, h, 0f, 0f, 1f, 1f, argb);
    }

    /** A flat line of the given thickness. */
    static void line(GuiGraphicsExtractor g, RenderPipeline pipeline, float x0, float y0, float x1, float y1, float thickness, int argb) {
        float dx = x1 - x0, dy = y1 - y0;
        float len = Mth.sqrt(dx * dx + dy * dy);
        if (len < 0.01f) {
            return;
        }
        float nx = -dy / len * thickness * 0.5f, ny = dx / len * thickness * 0.5f;
        quad(g, pipeline, WHITE, new float[] {x0 + nx, y0 + ny, 0f, 0f, x0 - nx, y0 - ny, 0f, 1f, x1 - nx, y1 - ny, 1f, 1f,
                x1 + nx, y1 + ny, 1f, 0f}, argb, argb, argb, argb);
    }

    /** A line that fades from transparent at (x0, y0) to {@code argb} at (x1, y1): the travelling spark on open links. */
    static void comet(GuiGraphicsExtractor g, float x0, float y0, float x1, float y1, float thickness, int argb) {
        float dx = x1 - x0, dy = y1 - y0;
        float len = Mth.sqrt(dx * dx + dy * dy);
        if (len < 0.01f) {
            return;
        }
        float nx = -dy / len * thickness * 0.5f, ny = dx / len * thickness * 0.5f;
        int tail = argb & 0xFFFFFF;
        quad(g, ADD, WHITE, new float[] {x0 + nx, y0 + ny, 0f, 0f, x0 - nx, y0 - ny, 0f, 1f, x1 - nx, y1 - ny, 1f, 1f,
                x1 + nx, y1 + ny, 1f, 0f}, tail, tail, argb, argb);
    }

    /** Nine-slice: {@code border} is the corner size on screen, the art's corners are a third of the texture. */
    static void nine(GuiGraphicsExtractor g, Identifier texture, float x, float y, float w, float h, float border, int argb) {
        float b = Math.min(border, Math.min(w, h) / 2f);
        float tb = 1f / 3f;
        float[] xs = {x, x + b, x + w - b, x + w};
        float[] ys = {y, y + b, y + h - b, y + h};
        float[] us = {0f, tb, 1f - tb, 1f};
        for (int j = 0; j < 3; j++) {
            for (int i = 0; i < 3; i++) {
                if (xs[i + 1] - xs[i] <= 0.001f || ys[j + 1] - ys[j] <= 0.001f) {
                    continue;
                }
                img(g, BLEND, texture, xs[i], ys[j], xs[i + 1] - xs[i], ys[j + 1] - ys[j], us[i], us[j], us[i + 1], us[j + 1], argb);
            }
        }
    }

    static void panel(GuiGraphicsExtractor g, Identifier texture, float x, float y, float w, float h) {
        nine(g, texture, x, y, w, h, 8f, 0xFFFFFFFF);
    }

    // ------------------------------------------------------------------ text

    /** Shortens a string with an ellipsis so it fits a width at the given scale. */
    static String fit(Font font, String s, float maxWidth, float scale) {
        if (font.width(s) * scale <= maxWidth) {
            return s;
        }
        String dots = "...";
        int n = s.length();
        while (n > 1 && font.width(s.substring(0, n).stripTrailing() + dots) * scale > maxWidth) {
            n--;
        }
        return s.substring(0, n).stripTrailing() + dots;
    }

    static void text(GuiGraphicsExtractor g, Font font, String s, float x, float y, int argb, float scale, boolean shadow) {
        if ((argb >>> 24) < 8) {
            return;
        }
        Matrix3x2fStack pose = g.pose();
        pose.pushMatrix();
        pose.translate(x, y);
        pose.scale(scale, scale);
        g.text(font, s, 0, 0, argb, shadow);
        pose.popMatrix();
    }

    static void textC(GuiGraphicsExtractor g, Font font, String s, float cx, float y, int argb, float scale, boolean shadow) {
        text(g, font, s, cx - font.width(s) * scale / 2f, y, argb, scale, shadow);
    }

    static void textR(GuiGraphicsExtractor g, Font font, String s, float right, float y, int argb, float scale, boolean shadow) {
        text(g, font, s, right - font.width(s) * scale, y, argb, scale, shadow);
    }

    /** Word-wrapped text; returns the y below the last line. */
    static float wrap(GuiGraphicsExtractor g, Font font, String s, float x, float y, float width, int argb, float scale, float lineGap) {
        var lines = font.split(Component.literal(s), Math.max(8, Math.round(width / scale)));
        float lh = (font.lineHeight + lineGap) * scale;
        Matrix3x2fStack pose = g.pose();
        for (var line : lines) {
            pose.pushMatrix();
            pose.translate(x, y);
            pose.scale(scale, scale);
            g.text(font, line, 0, 0, argb, false);
            pose.popMatrix();
            y += lh;
        }
        return y;
    }

    static int wrapLines(Font font, String s, float width, float scale) {
        return font.split(Component.literal(s), Math.max(8, Math.round(width / scale))).size();
    }

    /** A small boxed label (key cap, count); returns its width. */
    static float keycap(GuiGraphicsExtractor g, Font font, String label, float x, float y, float scale, int textRgb, float alpha) {
        float tw = font.width(label) * scale;
        float h = 9f * scale + 2f;
        float w = Math.max(h, tw + 5f * scale + 1f);
        nine(g, PANEL_TIP, x, y, w, h, Math.min(3f, h / 2f), argb(alpha, 0xFFFFFF));
        text(g, font, label, x + (w - tw) / 2f + 0.2f, y + 1f + scale * 0.5f, argb(alpha, textRgb), scale, false);
        return w;
    }

    static float keycapWidth(Font font, String label, float scale) {
        float h = 9f * scale + 2f;
        return Math.max(h, font.width(label) * scale + 5f * scale + 1f);
    }

    private SkillDraw() {
    }
}
