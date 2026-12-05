package com.bleachmod.client.hud;

import com.bleachmod.BleachMod;
import com.bleachmod.combat.Goggles;
import com.bleachmod.combat.GogglesReadPayload;

import net.minecraft.client.DeltaTracker;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.client.resources.language.I18n;
import net.minecraft.world.entity.Entity;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.ClientPlayerNetworkEvent;
import net.neoforged.neoforge.client.event.RegisterGuiLayersEvent;
import net.neoforged.neoforge.client.gui.VanillaGuiLayers;
import net.neoforged.neoforge.client.network.event.RegisterClientPayloadHandlersEvent;
import net.neoforged.neoforge.common.NeoForge;

/**
 * The Reiatsu Goggles on screen (Design/MobAttacks.md section 6), client only, display only:
 * <ul>
 *   <li>Readout: a small panel to the right of the crosshair with the looked-at being's name, its pressure as a number
 *       and a word, a bar, and a "hidden" line. Everything but the name comes from the server
 *       ({@link GogglesReadPayload}); the name is the being's own display name on this client. The space under the
 *       crosshair belongs to the stance tags, the pack's tag rows and the pressure marker ({@link StanceTags},
 *       {@link PackHud}, {@link PressureHud}), so the panel stays beside it, never below.</li>
 *   <li>Lens: a faint teal tint at the screen edges in first person while the local player wears the goggles.</li>
 * </ul>
 * Both hide with the HUD (F1), over an open screen, and in Spectator.
 */
public final class GogglesHud {
    /** Panel: gap from the crosshair's centre, inner padding, text scale and line step. */
    private static final int OFFSET_X = 12;
    private static final int PAD = 3;
    private static final float SCALE = 0.75f;
    private static final float LINE = 7f;
    /** The bar's width and height, and the rating that fills it (display only; Espada sit near three quarters). */
    private static final int BAR_W = 56;
    private static final int BAR_H = 2;
    private static final float BAR_FULL = 80f;
    /** Colours: panel back, teal frame, name, bar track, "hidden" line, and each word (none, Faint .. Overwhelming). */
    private static final int BACK = 0x05141A;
    private static final float BACK_ALPHA = 0.62f;
    private static final int TEAL = 0x3FE0CF;
    private static final int NAME = 0xE8F4F4;
    private static final int TRACK = 0x1E3A40;
    private static final int HIDDEN = 0xD8E4E8;
    private static final int NO_WORD = 0x8A9AA4;
    private static final int[] WORD_COLOR = {0xA8C8D0, 0x5FE0D0, 0xE8C860, 0xE07A3A, 0xE0303A};
    /** Lens tint: colour, strongest alpha at the border, depth as a share of the shorter screen side, and steps. */
    private static final int LENS = 0x2FC8B8;
    private static final float LENS_ALPHA = 0.16f;
    private static final float LENS_DEPTH = 0.07f;
    private static final int LENS_STEPS = 8;
    /** The darker rounded corners of the lens rims: size as a share of the shorter side, and alpha. */
    private static final float RIM_CORNER = 0.10f;
    private static final float RIM_ALPHA = 0.22f;
    private static final int RIM = 0x04201E;

    private static volatile GogglesReadPayload reading = GogglesReadPayload.NONE;

    private GogglesHud() {
    }

    /** Wiring, called once from {@code client.HudClient.init}. */
    public static void init(IEventBus modBus) {
        modBus.addListener((RegisterClientPayloadHandlersEvent event) ->
                event.register(GogglesReadPayload.TYPE, (payload, context) -> reading = payload));
        modBus.addListener((RegisterGuiLayersEvent event) -> {
            // the tint sits with the screen-edge effects, under the crosshair and the hotbar
            event.registerAbove(VanillaGuiLayers.CAMERA_OVERLAYS, BleachMod.id("goggles_lens"), GogglesHud::renderLens);
            event.registerAbove(VanillaGuiLayers.CROSSHAIR, BleachMod.id("goggles_readout"), GogglesHud::renderReadout);
        });
        NeoForge.EVENT_BUS.addListener((ClientPlayerNetworkEvent.LoggingIn event) -> reading = GogglesReadPayload.NONE);
        NeoForge.EVENT_BUS.addListener((ClientPlayerNetworkEvent.LoggingOut event) -> reading = GogglesReadPayload.NONE);
    }

    private static boolean shown(Minecraft mc, LocalPlayer player) {
        return player != null && mc.level != null && !mc.gui.hud.isHidden() && mc.gui.screen() == null && !player.isSpectator();
    }

    // ---------------------------------------------------------------- readout

    private static void renderReadout(GuiGraphicsExtractor g, DeltaTracker delta) {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer player = mc.player;
        GogglesReadPayload read = reading;
        if (read.entity() == GogglesReadPayload.NOTHING || !shown(mc, player) || !Goggles.worn(player)) {
            return;
        }
        Entity entity = mc.level.getEntity(read.entity());
        if (entity == null || !entity.isAlive()) {
            return;
        }
        Font font = mc.font;
        // Trimmed to the space right of the crosshair, so a long name tag never runs off a small window.
        int maxNameW = Math.max(40, Math.round((g.guiWidth() / 2 - OFFSET_X - PAD * 2 - 8) / SCALE));
        String name = font.plainSubstrByWidth(entity.getDisplayName().getString(), maxNameW);
        int word = read.word();
        String wordText = word < 0 ? I18n.get("hud.bleachmod.goggles.none")
                : I18n.get("hud.bleachmod.goggles.word." + word);
        int wordColor = word < 0 ? NO_WORD : WORD_COLOR[Math.min(word, WORD_COLOR.length - 1)];
        String number = Integer.toString(read.rating());
        String hidden = read.hidden() ? I18n.get("hud.bleachmod.goggles.hidden") : null;

        float numberW = font.width(number) * SCALE;
        float gap = 4f;
        float textW = Math.max(font.width(name) * SCALE, numberW + gap + font.width(wordText) * SCALE);
        if (hidden != null) {
            textW = Math.max(textW, font.width(hidden) * SCALE);
        }
        int innerW = Math.max(BAR_W, Math.round(textW));
        int lines = hidden != null ? 3 : 2;
        int innerH = Math.round(lines * LINE) + 2 + BAR_H;
        int w = innerW + PAD * 2 + 1;
        int h = innerH + PAD * 2;
        int x0 = g.guiWidth() / 2 + OFFSET_X;
        // Bottom edge just under the crosshair centre: the panel grows upward, clear of the stance and pack tag rows below.
        int y0 = g.guiHeight() / 2 + 4 - h;

        g.fill(x0, y0, x0 + w, y0 + h, HudStyle.argb(BACK_ALPHA, BACK));
        g.fill(x0, y0, x0 + 1, y0 + h, HudStyle.argb(0.9f, TEAL)); // the lens-rim edge
        float tx = x0 + 1 + PAD;
        float ty = y0 + PAD;
        ReiatsuHud.text(g, font, name, tx, ty, HudStyle.argb(1f, NAME), SCALE);
        ty += LINE;
        ReiatsuHud.text(g, font, number, tx, ty, HudStyle.argb(1f, TEAL), SCALE);
        ReiatsuHud.text(g, font, wordText, tx + numberW + gap, ty, HudStyle.argb(1f, wordColor), SCALE);
        ty += LINE + 1;
        int bx = Math.round(tx);
        int by = Math.round(ty);
        int fillW = Math.round(BAR_W * Math.clamp(read.rating() / BAR_FULL, 0f, 1f));
        g.fill(bx, by, bx + BAR_W, by + BAR_H, HudStyle.argb(1f, TRACK));
        if (fillW > 0) {
            g.fill(bx, by, bx + fillW, by + BAR_H, HudStyle.argb(1f, read.hidden() ? HIDDEN : wordColor));
        }
        if (hidden != null) {
            ReiatsuHud.text(g, font, hidden, tx, by + BAR_H + 2, HudStyle.argb(0.95f, HIDDEN), SCALE);
        }
    }

    // ---------------------------------------------------------------- lens tint

    private static void renderLens(GuiGraphicsExtractor g, DeltaTracker delta) {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer player = mc.player;
        if (!shown(mc, player) || !mc.options.getCameraType().isFirstPerson() || !Goggles.worn(player)) {
            return;
        }
        int w = g.guiWidth();
        int h = g.guiHeight();
        int side = Math.min(w, h);
        int depth = Math.max(LENS_STEPS, Math.round(side * LENS_DEPTH));
        int step = Math.max(1, depth / LENS_STEPS);
        for (int i = 0; i < LENS_STEPS; i++) {
            float k = 1f - i / (float) LENS_STEPS;
            int argb = HudStyle.argb(LENS_ALPHA * k * k, LENS);
            int o = i * step;
            g.fill(o, o, w - o, o + step, argb);                       // top
            g.fill(o, h - o - step, w - o, h - o, argb);               // bottom
            g.fill(o, o + step, o + step, h - o - step, argb);         // left
            g.fill(w - o - step, o + step, w - o, h - o - step, argb); // right
        }
        // the rims: stepped dark corners, so the edge reads as the round frame of a lens and not a flat border
        int corner = Math.round(side * RIM_CORNER);
        int rows = 6;
        int rowH = Math.max(1, corner / rows);
        for (int r = 0; r < rows; r++) {
            int len = Math.round(corner * (1f - r / (float) rows) * (1f - r / (float) rows));
            int argb = HudStyle.argb(RIM_ALPHA, RIM);
            int yTop = r * rowH;
            int yBottom = h - (r + 1) * rowH;
            g.fill(0, yTop, len, yTop + rowH, argb);
            g.fill(w - len, yTop, w, yTop + rowH, argb);
            g.fill(0, yBottom, len, yBottom + rowH, argb);
            g.fill(w - len, yBottom, w, yBottom + rowH, argb);
        }
    }
}
