package com.bleachmod.client.hud;

import org.joml.Matrix4f;
import org.joml.Vector4f;

import com.bleachmod.BleachMod;
import com.bleachmod.client.VfxClient;
import com.bleachmod.core.SpiritPressure;
import com.bleachmod.core.pressure.PressureGapPayload;

import it.unimi.dsi.fastutil.ints.Int2IntMap;
import it.unimi.dsi.fastutil.ints.Int2IntOpenHashMap;
import net.minecraft.client.AttackIndicatorStatus;
import net.minecraft.client.DeltaTracker;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.screens.ChatScreen;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.client.renderer.RenderPipelines;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.client.resources.language.I18n;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Util;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.ClientPlayerNetworkEvent;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RegisterGuiLayersEvent;
import net.neoforged.neoforge.client.event.RenderLevelStageEvent;
import net.neoforged.neoforge.client.gui.VanillaGuiLayers;
import net.neoforged.neoforge.client.network.event.RegisterClientPayloadHandlersEvent;
import net.neoforged.neoforge.common.NeoForge;

/**
 * The outrank indicator and the "crushed" line (Design/Expansion.md section 24). Everything shown comes from the server
 * ({@link PressureMarks}, the pressure attachment); this class only draws. Client only.
 *
 * <ul>
 * <li>Under the crosshair: when the crosshair is on a being that outranks you (else on the strongest one targeting
 * you), the tier glyph and a tier word in the tier colour.</li>
 * <li>Over each marked being within {@link SpiritPressure#INDICATOR_RANGE} and in line of sight: the same glyph,
 * floating above its head (projected from the last level frame's camera, no renderer edits).</li>
 * <li>A thin pulsing red edge while an Overwhelming being is within {@link #VIGNETTE_RANGE} (not while you are already
 * being pressed: the VFX lane's pressure vignette shows that).</li>
 * <li>While pressure weighs on a Spiritual Pressure player: "Crushed by spiritual pressure: tier" under the marker,
 * and the VFX lane's pressure vignette ({@link VfxClient#pressure}) at the felt band.</li>
 * </ul>
 */
public final class PressureHud {
    // ---------------------------------------------------------------- numbers (GUI units, seconds, blocks)
    /** Tier colours, tier 1..4: Stronger pale, Far stronger gold, Crushing orange, Overwhelming red (as HudStyle.FELT). */
    public static final int[] TIER_COLOR = {0xDCEAF6, 0xE8C860, 0xE07A3A, 0xE0303A};
    /** Glyph texture size (tools/textures/pressure_glyphs.py). */
    public static final int GLYPH = 13;
    /** Crosshair marker: top edge this far under the screen centre; the crushed line this far under that. */
    public static final int CROSSHAIR_GAP = 9;
    public static final int LINE_GAP = 3;
    /** Height of the vanilla attack indicator under the crosshair (its sprites are 16 x 4, drawn at the same gap). */
    public static final int ATTACK_INDICATOR_HEIGHT = 4;
    public static final float TEXT_SCALE = 0.75f;
    /** Over-head marker: this far above the top of the hitbox; fades out from FADE_START to the indicator range. */
    public static final double OVERHEAD_LIFT = 0.75;
    public static final double FADE_START = 16.0;
    /** Overwhelming edge: drawn while a tier-4 being is this close; depth (fraction of the short side), alpha, pulse rate. */
    public static final double VIGNETTE_RANGE = 16.0;
    public static final float VIGNETTE_DEPTH = 0.06f;
    public static final float VIGNETTE_ALPHA = 0.22f;
    public static final float VIGNETTE_RATE = 4f;
    public static final int VIGNETTE_STEPS = 8;
    /** Line-of-sight checks for over-head markers run every this many ticks. */
    public static final int SIGHT_TICKS = 5;

    private static final Identifier[] MARK = new Identifier[SpiritPressure.MAX_GAP_TIER];

    static {
        for (int i = 0; i < MARK.length; i++) {
            MARK[i] = BleachMod.id("textures/gui/pressure/mark_" + (i + 1) + ".png");
        }
    }

    /** Last level frame's view-projection (camera-relative) and camera position. */
    private static final Matrix4f VIEW_PROJ = new Matrix4f();
    private static Vec3 camPos = Vec3.ZERO;
    private static boolean haveCamera;
    private static final Vector4f TMP = new Vector4f();

    /** Entity id -> 1 if in line of sight (refreshed every SIGHT_TICKS). */
    private static final Int2IntOpenHashMap SEEN = new Int2IntOpenHashMap();
    private static int sightClock;
    private static boolean overwhelmingNear;

    private PressureHud() {
    }

    /** Wiring, called once from {@code client.HudClient.init}. */
    public static void init(IEventBus modBus) {
        modBus.addListener((RegisterGuiLayersEvent event) ->
                event.registerAbove(VanillaGuiLayers.CROSSHAIR, BleachMod.id("pressure_indicator"), PressureHud::render));
        modBus.addListener((RegisterClientPayloadHandlersEvent event) ->
                event.register(PressureGapPayload.TYPE, (payload, context) -> PressureMarks.receive(payload)));
        NeoForge.EVENT_BUS.addListener((ClientTickEvent.Post event) -> tick());
        NeoForge.EVENT_BUS.addListener((RenderLevelStageEvent.AfterLevel event) -> {
            CameraRenderState cam = event.getLevelRenderState().cameraRenderState;
            VIEW_PROJ.set(cam.projectionMatrix).mul(event.getModelViewMatrix());
            camPos = cam.pos;
            haveCamera = true;
        });
        NeoForge.EVENT_BUS.addListener((ClientPlayerNetworkEvent.LoggingIn event) -> clear());
        NeoForge.EVENT_BUS.addListener((ClientPlayerNetworkEvent.LoggingOut event) -> clear());
    }

    private static void clear() {
        PressureMarks.clear();
        SEEN.clear();
        overwhelmingNear = false;
        haveCamera = false;
    }

    // ---------------------------------------------------------------- tick

    private static void tick() {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer player = mc.player;
        if (player == null || mc.level == null) {
            return;
        }
        // The screen side of pressure: the VFX lane's vignette at the felt band, only for those it weighs on.
        VfxClient.pressure(SpiritPressure.feelsPressure(player) ? SpiritPressure.pressedLevel(player) : 0);
        if (++sightClock < SIGHT_TICKS) {
            return;
        }
        sightClock = 0;
        SEEN.clear();
        boolean near = false;
        for (Int2IntMap.Entry e : PressureMarks.all().int2IntEntrySet()) {
            Entity entity = mc.level.getEntity(e.getIntKey());
            if (!(entity instanceof LivingEntity living) || !living.isAlive()) {
                continue;
            }
            if (player.hasLineOfSight(living)) {
                SEEN.put(entity.getId(), 1);
            }
            int tier = e.getIntValue() & PressureGapPayload.TIER_MASK;
            if (tier >= SpiritPressure.MAX_GAP_TIER && player.distanceToSqr(living) <= VIGNETTE_RANGE * VIGNETTE_RANGE) {
                near = true;
            }
        }
        overwhelmingNear = near;
    }

    // ---------------------------------------------------------------- drawing

    public static void render(GuiGraphicsExtractor g, DeltaTracker delta) {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer player = mc.player;
        // hidden with the rest of the HUD (F1), and never over an open screen (the chat leaves the HUD showing)
        if (player == null || mc.level == null || mc.gui.hud.isHidden()
                || mc.gui.screen() != null && !(mc.gui.screen() instanceof ChatScreen)) {
            return;
        }
        float partial = delta.getGameTimeDeltaPartialTick(false);
        int w = g.guiWidth();
        int h = g.guiHeight();
        int felt = SpiritPressure.feelsPressure(player) ? SpiritPressure.pressedLevel(player) : 0;

        if (overwhelmingNear && felt <= 0) {
            edge(g, w, h, TIER_COLOR[SpiritPressure.MAX_GAP_TIER - 1]);
        }
        if (haveCamera && !PressureMarks.all().isEmpty()) {
            overhead(g, mc, player, w, h, partial);
        }

        Font font = mc.font;
        int y = markerTop(mc, player, h);
        Entity focus = focus(mc);
        if (focus != null) {
            int tier = PressureMarks.tier(focus.getId());
            int color = TIER_COLOR[tier - 1];
            String word = I18n.get("hud.bleachmod.pressure.tier." + tier);
            float tw = font.width(word) * TEXT_SCALE;
            int total = GLYPH + 2 + Math.round(tw);
            int x = w / 2 - total / 2;
            g.blit(RenderPipelines.GUI_TEXTURED, MARK[tier - 1], x, y, 0f, 0f, GLYPH, GLYPH, GLYPH, GLYPH, HudStyle.argb(1f, color));
            ReiatsuHud.text(g, font, word, x + GLYPH + 2, y + (GLYPH - font.lineHeight * TEXT_SCALE) / 2f + 1, HudStyle.argb(1f, color), TEXT_SCALE);
            y += GLYPH + LINE_GAP;
        }
        if (felt > 0) {
            int tier = Math.clamp(PressureMarks.feltTier() > 0 ? PressureMarks.feltTier() : felt + 1, 1, SpiritPressure.MAX_GAP_TIER);
            int color = TIER_COLOR[tier - 1];
            String line = I18n.get("hud.bleachmod.pressure.crushed", I18n.get("hud.bleachmod.pressure.tier." + tier));
            float tw = font.width(line) * TEXT_SCALE;
            float breath = felt >= SpiritPressure.MAX_BAND ? 0.75f + 0.25f * (float) Math.sin(Util.getMillis() / 1000.0 * 6.0) : 1f;
            ReiatsuHud.text(g, font, line, w / 2f - tw / 2f, y, HudStyle.argb(breath, color), TEXT_SCALE);
        }
    }

    /**
     * Where the crosshair marker starts: under the vanilla attack indicator (when it is drawn at the crosshair), and
     * under the rows of tags that start at the same place, this mod's stance tags ({@link StanceTags}) and, in the
     * pack, Upgrade Arsenal's own ("CE EMPOWERED HITS", "REINFORCED", "PVP"; {@link PackHud#packTagRows}).
     */
    private static int markerTop(Minecraft mc, LocalPlayer player, int h) {
        int below = 0;
        if (mc.options.attackIndicator().get() == AttackIndicatorStatus.CROSSHAIR) {
            below = ATTACK_INDICATOR_HEIGHT + LINE_GAP;
        }
        int rows = StanceTags.rows(player) + PackHud.packTagRows();
        if (rows > 0) {
            below = Math.max(below, Math.round(rows * StanceTags.LINE) + LINE_GAP);
        }
        return h / 2 + CROSSHAIR_GAP + below;
    }

    /** The crosshair's being if it outranks you, else the strongest marked being that targets you, else null. */
    private static Entity focus(Minecraft mc) {
        Entity picked = mc.crosshairPickEntity;
        if (picked != null && PressureMarks.tier(picked.getId()) > 0) {
            return picked;
        }
        Entity best = null;
        int bestTier = 0;
        for (Int2IntMap.Entry e : PressureMarks.all().int2IntEntrySet()) {
            int code = e.getIntValue();
            int tier = code & PressureGapPayload.TIER_MASK;
            if ((code & PressureGapPayload.TARGETS_YOU) == 0 || tier <= bestTier) {
                continue;
            }
            Entity entity = mc.level.getEntity(e.getIntKey());
            if (entity != null && entity.isAlive()) {
                best = entity;
                bestTier = tier;
            }
        }
        return best;
    }

    private static void overhead(GuiGraphicsExtractor g, Minecraft mc, LocalPlayer player, int w, int h, float partial) {
        double range = SpiritPressure.INDICATOR_RANGE;
        for (Int2IntMap.Entry e : PressureMarks.all().int2IntEntrySet()) {
            int id = e.getIntKey();
            if (!SEEN.containsKey(id)) {
                continue;
            }
            Entity entity = mc.level.getEntity(id);
            if (entity == null || !entity.isAlive() || entity == mc.getCameraEntity()) {
                continue;
            }
            int tier = e.getIntValue() & PressureGapPayload.TIER_MASK;
            if (tier <= 0) {
                continue;
            }
            Vec3 pos = entity.getPosition(partial);
            double dist = Math.sqrt(player.distanceToSqr(entity));
            if (dist > range) {
                continue;
            }
            TMP.set((float) (pos.x - camPos.x), (float) (pos.y + entity.getBbHeight() + OVERHEAD_LIFT - camPos.y),
                    (float) (pos.z - camPos.z), 1f);
            VIEW_PROJ.transform(TMP);
            if (TMP.w <= 0.05f) {
                continue; // behind the camera
            }
            float nx = TMP.x / TMP.w, ny = TMP.y / TMP.w;
            if (Math.abs(nx) > 1.05f || Math.abs(ny) > 1.05f) {
                continue;
            }
            int sx = Math.round((nx * 0.5f + 0.5f) * w) - GLYPH / 2;
            int sy = Math.round((0.5f - ny * 0.5f) * h) - GLYPH / 2;
            float alpha = dist <= FADE_START ? 1f : (float) (1.0 - (dist - FADE_START) / (range - FADE_START));
            g.blit(RenderPipelines.GUI_TEXTURED, MARK[tier - 1], sx, sy, 0f, 0f, GLYPH, GLYPH, GLYPH, GLYPH,
                    HudStyle.argb(0.35f + 0.65f * alpha, TIER_COLOR[tier - 1]));
        }
    }

    /** A thin pulsing edge, strongest at the screen border. */
    private static void edge(GuiGraphicsExtractor g, int w, int h, int rgb) {
        float pulse = 0.6f + 0.4f * (float) Math.sin(Util.getMillis() / 1000.0 * VIGNETTE_RATE);
        int depth = Math.max(VIGNETTE_STEPS, Math.round(Math.min(w, h) * VIGNETTE_DEPTH));
        int step = Math.max(1, depth / VIGNETTE_STEPS);
        for (int i = 0; i < VIGNETTE_STEPS; i++) {
            float k = 1f - i / (float) VIGNETTE_STEPS;
            int argb = HudStyle.argb(VIGNETTE_ALPHA * pulse * k * k, rgb);
            int o = i * step;
            g.fill(o, o, w - o, o + step, argb);                       // top
            g.fill(o, h - o - step, w - o, h - o, argb);               // bottom
            g.fill(o, o + step, o + step, h - o - step, argb);         // left
            g.fill(w - o - step, o + step, w - o, h - o - step, argb); // right
        }
    }

    /** The colour of a gap tier (1..4), for other HUD code. */
    public static int color(int tier) {
        return TIER_COLOR[Math.clamp(tier, 1, SpiritPressure.MAX_GAP_TIER) - 1];
    }
}
