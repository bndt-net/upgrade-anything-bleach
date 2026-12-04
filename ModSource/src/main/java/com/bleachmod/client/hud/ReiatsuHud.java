package com.bleachmod.client.hud;

import static com.bleachmod.client.hud.HudStyle.*;

import com.bleachmod.progression.Progression;
import com.bleachmod.progression.SoulData;

import org.joml.Matrix3x2fStack;

import net.minecraft.client.DeltaTracker;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.Hud;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.client.resources.language.I18n;
import net.minecraft.util.Util;

/**
 * The Reiatsu bar: a slim block centred over the hotbar, stacked above the vanilla health / armour / food / air rows
 * (and any mod rows that use NeoForge's {@link Hud#leftHeight} / {@link Hud#rightHeight}), which it then raises so
 * later rows stack above it. Drawn entirely with fills and text: level badge, form label, numbers, bar, XP sliver.
 *
 * Fills that move (the energy, the ghost, the XP sliver) are drawn in real pixels so they glide smoothly at every
 * GUI scale; small text is scaled to a whole number of real pixels per font pixel so it stays crisp.
 */
public final class ReiatsuHud {
    private static boolean primed;
    private static long lastFrame;
    private static float shown;
    private static float ghost;
    private static float lastTarget;
    private static long ghostHoldUntil;
    private static float shikaiMix;
    private static float bankaiMix;
    private static float maskMix;

    public static void render(GuiGraphicsExtractor g, DeltaTracker delta) {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer player = mc.player;
        if (player == null || mc.gui.hud.isHidden() || player.isSpectator()) {
            primed = false;
            return;
        }
        SoulData data = Progression.get(player);
        if (!data.isAwakened()) {
            primed = false;
            return;
        }
        Font font = mc.font;
        Hud hud = mc.gui.hud;
        int gw = g.guiWidth();
        int gh = g.guiHeight();
        int gs = Math.max(1, mc.getWindow().getGuiScale());
        float s = Math.max(1, Math.round(gs * 0.6f)) / (float) gs;   // small text: whole real pixels per font pixel
        int textRow = (int) Math.ceil(8 * s) + 2;
        int blockH = textRow + TEXT_GAP + BAR_H + XP_GAP + XP_H;

        int stackH = Math.max(hud.leftHeight, hud.rightHeight);
        int bottom = Math.min(gh - stackH + 9, gh - MIN_BOTTOM_GAP) + OFFSET_Y;
        int top = bottom - blockH;
        int x0 = gw / 2 - WIDTH / 2 + OFFSET_X;

        // In the pack, Upgrade Arsenal's HUD cluster may draw the Reiatsu bar and the four moves (PackHud): then only
        // the pressure icons are drawn here, in the same place, and nothing is reserved above the hotbar.
        boolean pack = PackHud.showing();
        // Pressure and technique icons sit beside the bar.
        SideHud.render(g, font, player, data, x0, x0 + WIDTH, top, s, !pack);
        if (pack) {
            primed = false;
            return;
        }
        // Every awakened player has the Reiatsu pool, so the bar is theirs: Soul Reapers, Quincy, Fullbringers and those
        // with no discipline yet.
        float max = Math.max(1f, Progression.maxReiatsu(player, data));
        float target = Math.clamp(data.reiatsu(), 0f, max);
        animate(data, target);

        int accent = accent();
        float frac = shown / max;
        double time = Util.getMillis() / 1000.0;

        // ---- text row: level badge, form label, numbers
        String lv = "Lv";
        String num = Integer.toString(data.level());
        float lvW = font.width(lv) * s;
        float numW = font.width(num) * s;
        int badgeW = (int) Math.ceil(lvW + numW + s * 2) + 4;
        chamfer(g, x0, top, x0 + badgeW, top + textRow, BADGE_BG_ARGB);
        g.fill(x0 + 1, top + textRow - 1, x0 + badgeW - 1, top + textRow, argb(0.85f, accent));
        text(g, font, lv, x0 + 2, top + 1, argb(1f, TEXT_DIM), s);
        text(g, font, num, x0 + 2 + lvW + s * 2, top + 1, argb(1f, BADGE_TEXT), s);

        float labelA = labelAlpha(SoulWatch.sinceFormChange());
        if (labelA > 0.03f) {
            // a Hollow's forms are its stage (Hollow .. Arrancar) and Resurrección, not a sword's release
            String label = I18n.get(!data.isHollow() ? formKey(data.release())
                    : data.release() == 2 ? "hud.bleachmod.form.resurreccion" : Progression.stageKey(data));
            if (data.masked()) {
                label += "  " + I18n.get("hud.bleachmod.form.masked");
            }
            float slide = (1f - labelA) * -3f;
            text(g, font, label, x0 + badgeW + 3 + slide, top + 1, argb(labelA, HudStyle.lerpRgb(accent, 0xFFFFFF, 0.25f)), s);
        }

        String cur = Integer.toString(Math.round(shown));
        String rest = " / " + Math.round(max);
        float restW = font.width(rest) * s;
        float curW = font.width(cur) * s;
        int numCol = frac < LOW_FRACTION ? HudStyle.lerpRgb(TEXT, LOW, 0.6f) : TEXT;
        text(g, font, rest, x0 + WIDTH - restW, top + 1, argb(1f, TEXT_DIM), s);
        text(g, font, cur, x0 + WIDTH - restW - curW, top + 1, argb(1f, numCol), s);

        // ---- the bar
        int by = top + textRow + TEXT_GAP;
        int frame = FRAME_ARGB;
        if (frac < LOW_FRACTION) {
            float breath = 0.5f + 0.5f * (float) Math.sin(time * 6.0);
            frame = argb(0.88f, HudStyle.lerpRgb(0x050608, LOW, 0.35f + 0.45f * breath));
        }
        chamfer(g, x0, by, x0 + WIDTH, by + BAR_H, frame);
        g.fill(x0 + 1, by + 1, x0 + WIDTH - 1, by + BAR_H - 1, TRACK_ARGB);

        Matrix3x2fStack pose = g.pose();
        pose.pushMatrix();
        pose.scale(1f / gs, 1f / gs);       // real pixels from here on
        int ix = (x0 + 1) * gs;
        int iy = (by + 1) * gs;
        int iw = (WIDTH - 2) * gs;
        int ih = (BAR_H - 2) * gs;
        int line = Math.max(1, gs / 2);
        int fw = Math.round(iw * Math.clamp(frac, 0f, 1f));
        int ghw = Math.round(iw * Math.clamp(ghost / max, 0f, 1f));
        if (ghw > fw) {
            g.fill(ix + fw, iy, ix + ghw, iy + ih, GHOST_ARGB);
        }
        if (fw > 0) {
            g.fillGradient(ix, iy, ix + fw, iy + ih, argb(1f, fillTop()), argb(1f, fillBottom()));
            // top edge: soft white sheen, red rim in Bankai
            int edge = HudStyle.lerpRgb(0xFFFFFF, BANKAI_EDGE, bankaiMix);
            g.fill(ix, iy, ix + fw, iy + line, argb(0.35f + 0.5f * bankaiMix, edge));
            // mask: red lower rim
            if (maskMix > 0.01f) {
                g.fill(ix, iy + ih - line, ix + fw, iy + ih, argb(0.9f * maskMix, MASK_RED));
            }
            // bright leading edge
            int lead = Math.max(1, gs / 2);
            g.fill(ix + fw - lead, iy, ix + fw, iy + ih, argb(0.75f, HudStyle.lerpRgb(0xFFFFFF, BANKAI_EDGE, bankaiMix * 0.7f)));
        }
        for (float k = TICK_STEP; k < 0.999f; k += TICK_STEP) {
            int tx = ix + Math.round(iw * k);
            g.fill(tx, iy, tx + 1, iy + ih, TICK_ARGB);
        }

        // ---- XP sliver
        int xy = (by + BAR_H + XP_GAP) * gs;
        int xh = XP_H * gs;
        int need = Progression.xpToNext(data.level());
        float xpFrac = data.level() >= Progression.MAX_LEVEL ? 1f : Math.clamp(data.xp() / (float) Math.max(1, need), 0f, 1f);
        g.fill(ix, xy, ix + iw, xy + xh, XP_TRACK_ARGB);
        int xw = Math.round(iw * xpFrac);
        if (xw > 0) {
            g.fill(ix, xy, ix + xw, xy + xh, argb(0.95f, XP_FILL));
        }
        pose.popMatrix();

        // Rows drawn after this one stack above the bar.
        int used = gh - top + 10;
        hud.leftHeight = Math.max(hud.leftHeight, used);
        hud.rightHeight = Math.max(hud.rightHeight, used);
    }

    private static void animate(SoulData data, float target) {
        long now = Util.getMillis();
        float dt = primed ? Math.clamp((now - lastFrame) / 1000f, 0f, 0.25f) : 0f;
        lastFrame = now;
        float shikaiGoal = data.release() == 1 ? 1f : 0f;
        float bankaiGoal = data.release() == 2 ? 1f : 0f;
        float maskGoal = data.masked() ? 1f : 0f;
        if (!primed) {
            primed = true;
            shown = ghost = lastTarget = target;
            shikaiMix = shikaiGoal;
            bankaiMix = bankaiGoal;
            maskMix = maskGoal;
            return;
        }
        if (target < lastTarget - 0.01f && ghost <= shown + 0.01f) {
            ghostHoldUntil = now + (long) (GHOST_DELAY * 1000f);
        }
        lastTarget = target;
        shown = approach(shown, target, VALUE_RATE, dt, 0.02f);
        if (shown >= ghost) {
            ghost = shown;
        } else if (now >= ghostHoldUntil) {
            ghost = approach(ghost, shown, GHOST_RATE, dt, 0.05f);
        }
        shikaiMix = approach(shikaiMix, shikaiGoal, COLOR_RATE, dt, 0.002f);
        bankaiMix = approach(bankaiMix, bankaiGoal, COLOR_RATE, dt, 0.002f);
        maskMix = approach(maskMix, maskGoal, COLOR_RATE, dt, 0.002f);
    }

    private static float approach(float from, float to, float rate, float dt, float snap) {
        float next = from + (to - from) * (1f - (float) Math.exp(-rate * dt));
        return Math.abs(to - next) < snap ? to : next;
    }

    private static int fillTop() {
        int c = HudStyle.lerpRgb(FILL_SEALED_TOP, FILL_SHIKAI_TOP, shikaiMix);
        c = HudStyle.lerpRgb(c, FILL_BANKAI_TOP, bankaiMix);
        return HudStyle.lerpRgb(c, MASK_WHITE, maskBlend());
    }

    private static int fillBottom() {
        int c = HudStyle.lerpRgb(FILL_SEALED_BOTTOM, FILL_SHIKAI_BOTTOM, shikaiMix);
        c = HudStyle.lerpRgb(c, FILL_BANKAI_BOTTOM, bankaiMix);
        return HudStyle.lerpRgb(c, HudStyle.lerpRgb(MASK_WHITE, 0x8A8480, 0.4f), maskBlend());
    }

    /** Bone-white blend while masked; weaker over Bankai so the black-red still reads. */
    private static float maskBlend() {
        return MASK_BLEND * maskMix * (1f - 0.6f * bankaiMix);
    }

    /** The form's colour for the badge rim and label. */
    private static int accent() {
        int c = HudStyle.lerpRgb(FILL_SEALED_BOTTOM, FILL_SHIKAI_BOTTOM, shikaiMix);
        c = HudStyle.lerpRgb(c, BANKAI_EDGE, bankaiMix);
        return HudStyle.lerpRgb(c, MASK_WHITE, 0.6f * maskMix);
    }

    private static float labelAlpha(float t) {
        if (t < 0f) {
            return 0f;
        }
        if (t < LABEL_IN) {
            return t / LABEL_IN;
        }
        if (t < LABEL_IN + LABEL_HOLD) {
            return 1f;
        }
        return Math.clamp(1f - (t - LABEL_IN - LABEL_HOLD) / LABEL_OUT, 0f, 1f);
    }

    private static String formKey(int release) {
        return switch (release) {
            case 1 -> "hud.bleachmod.form.shikai";
            case 2 -> "hud.bleachmod.form.bankai";
            default -> "hud.bleachmod.form.sealed";
        };
    }

    /** A filled rectangle with its four corner pixels left out. */
    static void chamfer(GuiGraphicsExtractor g, int x0, int y0, int x1, int y1, int argb) {
        g.fill(x0 + 1, y0, x1 - 1, y0 + 1, argb);
        g.fill(x0, y0 + 1, x1, y1 - 1, argb);
        g.fill(x0 + 1, y1 - 1, x1 - 1, y1, argb);
    }

    static void text(GuiGraphicsExtractor g, Font font, String str, float x, float y, int argb, float scale) {
        Matrix3x2fStack pose = g.pose();
        pose.pushMatrix();
        pose.translate(x, y);
        pose.scale(scale, scale);
        g.text(font, str, 0, 0, argb, true);
        pose.popMatrix();
    }

    private ReiatsuHud() {
    }
}
