package com.bleachmod.client.bossbar;

import org.joml.Matrix3x2fStack;

import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.renderer.RenderPipelines;
import net.minecraft.resources.Identifier;

/**
 * Draws one boss bar from a {@link BarView}: style in, pixels out. Nothing in here knows which mod or boss it draws,
 * so the class (with {@link BarSkin}, {@link BarStyle}, {@link BarView}) can be copied into another mod as is.
 *
 * <p>The bar is a long, plain, heavy one: a wide track in a thin bevelled frame, the name above, the rank or phase
 * label under it. The health is a flat fill in four bands (a light top row, the fill colour, a middle tone, a dark
 * foot), and a paler chunk of "recent damage" stays behind it for a moment and then drains ({@link BarView#ghost()}).
 *
 * <p>Every boss has one atlas texture: {@link #ATLAS_ROWS} rows, each a full {@link #FRAME_W} x {@link #FRAME_H}
 * picture of the frame drawn by {@code tools/textures/bossbars.py}. Rows: {@link #ROW_BACK} (shadow and the track's
 * bed; under the fill), {@link #ROW_FRONT} (the frame: rails, end pieces, crest), {@link #ROW_GLOW} (lit inlay, drawn
 * with a pulsing alpha), the same three again from {@link #ROW_RELEASED} for phase 2 and later, {@link #ROW_PATTERN}
 * and {@link #ROW_PATTERN_RELEASED} (a texture laid over the fill, periodic every {@link #PATTERN_PERIOD} pixels so it
 * can scroll; the released one changes the fill itself: charred, iced, veined), {@link #DAMAGE_STAGES} damage rows
 * from {@link #ROW_DAMAGE} (then as many for the released frame) and {@link #ANIM_FRAMES} animation frames from
 * {@link #ROW_ANIM} (then as many from {@link #ROW_ANIM_RELEASED}). Animation is only ever picking a row, sliding a
 * texture window or changing an alpha: no per-pixel work at draw time.
 *
 * <p>Layout, relative to the {@code y} the vanilla overlay gives a bar (all GUI units): the frame from
 * {@link #FRAME_DY}, centred on the screen (so it stays within {@code FRAME_W / 2} of the centre); its track
 * ({@link #TRACK_W} x {@link #TRACK_H}) at {@link #TRACK_X}, {@link #TRACK_Y} inside it, centred too; the name,
 * outlined, centred over the track from {@link #NAME_DY}; the title line (or phase label) from {@link #TITLE_DY}, phase
 * pips at its right, the context badge ({@link #BADGE_X}, {@link #BADGE_Y}) at its left; both lines outlined. Both
 * text lines sit inside the frame: over the track's width the art keeps the name rows (frame rows 0 to 9) and the
 * title rows (36 on) empty, rows 10 and 35 dark only, so the frame never covers the text; its small end pieces sit
 * past the track's ends. The frame is exactly {@link #INCREMENT} tall, so stacked bars touch but never overlap.
 *
 * <p>The texture generator reads these constants from this file and mirrors {@link #draw} for its preview.
 */
public final class BossBarRenderer {
    // ---------------------------------------------------------------- geometry (GUI units; the preview script parses these)
    public static final int FRAME_W = 256;
    public static final int FRAME_H = 46;
    public static final int TRACK_X = 18;
    public static final int TRACK_Y = 20;
    public static final int TRACK_W = 220;
    public static final int TRACK_H = 8;
    public static final int FRAME_DY = -11;
    public static final int NAME_DY = -10;
    public static final int TITLE_DY = 25;
    /** Rows a bar takes; given to the vanilla overlay so stacked bars (ours or not) never overlap. Equals FRAME_H. */
    public static final int INCREMENT = 46;
    public static final int BADGE = 10;
    public static final int BADGE_X = 18;
    public static final int BADGE_Y = 35;
    public static final int PIP = 5;
    public static final int PIP_GAP = 2;
    /** Segment ticks over the track: one every 1 / TICKS of it (0 for none). */
    public static final int TICKS = 4;
    /** Width of the sheen's bright core, pixels. */
    public static final int SHEEN_W = 3;
    /** Share of white mixed into the fill's top row. */
    public static final float SHEEN = 0.35f;
    /** Where the fill's middle band sits between its top and bottom colours. */
    public static final float FILL_MID = 0.5f;
    /** Share of black over the foot of the recent-damage chunk (its bottom quarter). */
    public static final float GHOST_SHADE = 0.25f;
    /** Share of each sheen period the sweep takes; the rest of the period the fill rests. */
    public static final float SHEEN_SWEEP = 0.4f;
    /** Released glow breathes this much faster. */
    public static final float RELEASED_PULSE = 0.6f;

    // ---------------------------------------------------------------- atlas rows
    public static final int ROW_BACK = 0;
    public static final int ROW_FRONT = 1;
    public static final int ROW_GLOW = 2;
    public static final int ROW_RELEASED = 3;
    public static final int ROW_PATTERN = 6;
    public static final int ROW_PATTERN_RELEASED = 7;
    public static final int ROW_DAMAGE = 8;
    public static final int DAMAGE_STAGES = 3;
    public static final int ROW_ANIM = 14;
    public static final int ANIM_FRAMES = 16;
    public static final int ROW_ANIM_RELEASED = 30;
    public static final int ATLAS_ROWS = 46;
    public static final int PATTERN_PERIOD = 32;
    public static final int ATLAS_W = FRAME_W;
    public static final int ATLAS_H = FRAME_H * ATLAS_ROWS;
    /** Health shares under which damage stages 1, 2 and 3 show. */
    private static final float[] DAMAGE_AT = {0.75f, 0.5f, 0.25f};

    private BossBarRenderer() {
    }

    /** Draws the bar whose frame is centred on {@code centreX}, for the vanilla bar slot at {@code y}. */
    public static void draw(GuiGraphicsExtractor g, Font font, int centreX, int y, BarView v) {
        BarStyle st = v.style();
        BarSkin sk = st.skin();
        Identifier atlas = st.atlas();
        int fx = centreX - FRAME_W / 2;
        int fy = y + FRAME_DY;
        int tx = fx + TRACK_X, ty = fy + TRACK_Y;
        int textX = tx + TRACK_W / 2;
        boolean rel = v.released();
        int rowOff = rel ? ROW_RELEASED : 0;
        float t = v.seconds();

        row(g, atlas, fx, fy, ROW_BACK + rowOff, -1);

        // The recent-damage chunk and the fill (flat bands, no gradient), then the fill pattern, the sheen and the
        // leading edge.
        float progress = Math.clamp(v.progress(), 0f, 1f);
        int fillW = Math.round(progress * TRACK_W);
        if (progress > 0f && fillW == 0) fillW = 1;
        int ghostW = Math.round(Math.clamp(Math.max(v.ghost(), progress), 0f, 1f) * TRACK_W);
        if (ghostW > fillW) {
            g.fill(tx + fillW, ty, tx + ghostW, ty + TRACK_H, st.ghostArgb() != 0 ? st.ghostArgb() : sk.ghostArgb());
            g.fill(tx + fillW, ty + TRACK_H - TRACK_H / 4, tx + ghostW, ty + TRACK_H, argb(GHOST_SHADE, 0x000000));
        }
        if (fillW > 0) {
            for (int r = 0; r < TRACK_H; r++) {
                g.fill(tx, ty + r, tx + fillW, ty + r + 1, 0xFF000000 | bandRgb(st, r));
            }
            float speed = rel ? sk.patternScrollReleased() : sk.patternScroll();
            int off = Math.floorMod((int) Math.floor(t * speed), PATTERN_PERIOD);
            int patternRow = rel ? ROW_PATTERN_RELEASED : ROW_PATTERN;
            g.blit(RenderPipelines.GUI_TEXTURED, atlas, tx, ty, off, patternRow * FRAME_H + TRACK_Y, fillW, TRACK_H, ATLAS_W, ATLAS_H);
            sheen(g, sk, t, tx, ty, fillW);
            if (fillW < TRACK_W) {
                g.fill(tx + fillW - 1, ty, tx + fillW, ty + TRACK_H, 0xFF000000 | lerpRgb(st.fillTop(), 0xFFFFFF, 0.7f));
            }
        }
        for (int i = 1; i < TICKS; i++) {
            int x = tx + i * TRACK_W / TICKS;
            g.fill(x, ty, x + 1, ty + TRACK_H, sk.tickArgb());
        }
        if (v.flash() > 0f) g.fill(tx, ty, tx + TRACK_W, ty + TRACK_H, argb(v.flash() * 0.85f, 0xFFFFFF));

        // The frame over the fill, its damage, the motif animation and the glow.
        row(g, atlas, fx, fy, ROW_FRONT + rowOff, -1);
        if (sk.damage()) {
            int stage = -1;
            for (int i = 0; i < DAMAGE_AT.length; i++) {
                if (progress <= DAMAGE_AT[i]) stage = i;
            }
            if (stage >= 0) row(g, atlas, fx, fy, ROW_DAMAGE + (rel ? DAMAGE_STAGES : 0) + stage, -1);
        }
        float fps = rel ? sk.animFpsReleased() : sk.animFps();
        row(g, atlas, fx, fy, (rel ? ROW_ANIM_RELEASED : ROW_ANIM) + Math.floorMod((int) Math.floor(t * fps), ANIM_FRAMES), -1);
        float period = sk.glowPeriod() * (rel ? RELEASED_PULSE : 1f);
        float breath = (float) (0.5 + 0.5 * Math.sin(t * Math.PI * 2 / Math.max(0.1f, period)));
        float lo = rel ? (sk.glowMin() + sk.glowMax()) / 2f : sk.glowMin();
        row(g, atlas, fx, fy, ROW_GLOW + rowOff, argb(lo + (sk.glowMax() - lo) * breath, 0xFFFFFF));

        for (float m : v.marks()) {
            if (m <= 0f || m >= 1f) continue;
            int x = tx + Math.round(m * TRACK_W);
            g.fill(x, ty - 1, x + 1, ty + TRACK_H + 1, sk.notchArgb());
        }
        if (v.badge() != null) {
            g.blit(RenderPipelines.GUI_TEXTURED, v.badge(), fx + BADGE_X, fy + BADGE_Y, 0f, 0f, BADGE, BADGE, BADGE, BADGE);
        }

        // Name above, outlined; shrunk to the track if too long.
        outlined(g, font, v.name(), textX, y + NAME_DY, sk.nameRgb(), sk.outlineRgb(), TRACK_W - 4);

        // Phase pips at the right of the title line.
        int pipsW = 0;
        if (v.phases() > 1) {
            pipsW = v.phases() * (PIP + PIP_GAP) - PIP_GAP;
            int px = tx + TRACK_W - pipsW, py = y + TITLE_DY + 1;
            for (int i = 0; i < v.phases(); i++) {
                boolean lit = i < v.phase();
                int fillArgb = lit ? 0xFF000000 | st.accent() : sk.pipOffArgb();
                diamond(g, px + i * (PIP + PIP_GAP), py, 0xFF000000 | sk.outlineRgb(), fillArgb);
            }
        }
        int titleRgb = v.titleIsPhase() ? lerpRgb(st.accent(), 0xFFFFFF, 0.25f + 0.5f * v.flash()) : sk.titleRgb();
        int room = TRACK_W - 2 * (Math.max(pipsW, v.badge() != null ? BADGE : 0) + 4);
        outlined(g, font, v.title(), textX, y + TITLE_DY, titleRgb, sk.outlineRgb(), room);
    }

    /**
     * The fill's colour on track row {@code r}: a light top row, then the top colour, a middle tone and the bottom
     * colour in flat bands (three, three and two eighths of the height), the way vanilla shades its own bars.
     */
    public static int bandRgb(BarStyle st, int r) {
        if (r == 0) return lerpRgb(st.fillTop(), 0xFFFFFF, SHEEN);
        if (r * 8 < TRACK_H * 3) return st.fillTop();
        if (r * 8 < TRACK_H * 6) return lerpRgb(st.fillTop(), st.fillBottom(), FILL_MID);
        return st.fillBottom();
    }

    /** One full-frame atlas row at the frame's place. */
    private static void row(GuiGraphicsExtractor g, Identifier atlas, int fx, int fy, int row, int colour) {
        g.blit(RenderPipelines.GUI_TEXTURED, atlas, fx, fy, 0f, row * FRAME_H, FRAME_W, FRAME_H, ATLAS_W, ATLAS_H, colour);
    }

    /** A slanted bright band that sweeps along the fill once per {@link BarSkin#sheenPeriod()}, clipped to the fill. */
    private static void sheen(GuiGraphicsExtractor g, BarSkin sk, float t, int tx, int ty, int fillW) {
        if (sk.sheenPeriod() <= 0f || fillW < 3) return;
        float p = (t % sk.sheenPeriod()) / sk.sheenPeriod() / SHEEN_SWEEP;
        if (p >= 1f) return;
        int bx = tx - SHEEN_W - 2 + Math.round(p * (TRACK_W + TRACK_H + SHEEN_W + 4));
        int core = argb(sk.sheenAlpha(), 0xFFFFFF), soft = argb(sk.sheenAlpha() * 0.4f, 0xFFFFFF);
        int x1 = tx + fillW;
        for (int r = 0; r < TRACK_H; r++) {
            int x0 = bx + (TRACK_H - 1 - r);
            clipped(g, x0 - 2, x0, ty + r, tx, x1, soft);
            clipped(g, x0, x0 + SHEEN_W, ty + r, tx, x1, core);
            clipped(g, x0 + SHEEN_W, x0 + SHEEN_W + 1, ty + r, tx, x1, soft);
        }
    }

    private static void clipped(GuiGraphicsExtractor g, int x0, int x1, int y, int minX, int maxX, int argb) {
        x0 = Math.max(x0, minX);
        x1 = Math.min(x1, maxX);
        if (x1 > x0) g.fill(x0, y, x1, y + 1, argb);
    }

    // ---------------------------------------------------------------- text

    /** Centred text with a one-pixel outline on all eight sides, scaled down to fit {@code maxW}. */
    public static void outlined(GuiGraphicsExtractor g, Font font, String s, int centreX, int top, int rgb, int outlineRgb, int maxW) {
        if (s == null || s.isEmpty()) return;
        int w = font.width(s);
        float scale = w > maxW ? maxW / (float) w : 1f;
        Matrix3x2fStack pose = g.pose();
        pose.pushMatrix();
        pose.translate(centreX - w * scale / 2f, top + (1f - scale) * 4f);
        pose.scale(scale, scale);
        int o = 0xFF000000 | outlineRgb;
        for (int dx = -1; dx <= 1; dx++) {
            for (int dy = -1; dy <= 1; dy++) {
                if (dx != 0 || dy != 0) g.text(font, s, dx, dy, o, false);
            }
        }
        g.text(font, s, 0, 0, 0xFF000000 | rgb, false);
        pose.popMatrix();
    }

    /** Centred text with the vanilla drop shadow, scaled down to fit {@code maxW}. */
    public static void shadowed(GuiGraphicsExtractor g, Font font, String s, int centreX, int top, int rgb, int maxW) {
        if (s == null || s.isEmpty()) return;
        int w = font.width(s);
        float scale = w > maxW ? Math.max(0.5f, maxW / (float) w) : 1f;
        Matrix3x2fStack pose = g.pose();
        pose.pushMatrix();
        pose.translate(centreX - w * scale / 2f, top + (1f - scale) * 4f);
        pose.scale(scale, scale);
        g.text(font, s, 0, 0, 0xFF000000 | rgb, true);
        pose.popMatrix();
    }

    // ---------------------------------------------------------------- shapes and colours

    /** A {@link #PIP}-pixel diamond: outline then fill. */
    private static void diamond(GuiGraphicsExtractor g, int x, int y, int outline, int fill) {
        // ..O.. / .OFO. / OFFFO / .OFO. / ..O..
        g.fill(x + 2, y, x + 3, y + 1, outline);
        g.fill(x + 1, y + 1, x + 4, y + 2, outline);
        g.fill(x, y + 2, x + 5, y + 3, outline);
        g.fill(x + 1, y + 3, x + 4, y + 4, outline);
        g.fill(x + 2, y + 4, x + 3, y + 5, outline);
        g.fill(x + 2, y + 1, x + 3, y + 2, fill);
        g.fill(x + 1, y + 2, x + 4, y + 3, fill);
        g.fill(x + 2, y + 3, x + 3, y + 4, fill);
    }

    public static int argb(float alpha, int rgb) {
        int a = Math.round(Math.clamp(alpha, 0f, 1f) * 255f);
        return a << 24 | rgb & 0xFFFFFF;
    }

    public static int lerpRgb(int a, int b, float t) {
        t = Math.clamp(t, 0f, 1f);
        int r = Math.round(((a >> 16) & 0xFF) + (((b >> 16) & 0xFF) - ((a >> 16) & 0xFF)) * t);
        int gr = Math.round(((a >> 8) & 0xFF) + (((b >> 8) & 0xFF) - ((a >> 8) & 0xFF)) * t);
        int bl = Math.round((a & 0xFF) + ((b & 0xFF) - (a & 0xFF)) * t);
        return r << 16 | gr << 8 | bl;
    }
}
