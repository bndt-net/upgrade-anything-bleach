package com.bleachmod.client.hud;

import org.joml.Matrix3x2fStack;
import org.joml.Matrix4f;
import org.joml.Vector4f;

import com.bleachmod.BleachMod;
import com.bleachmod.client.VfxClient;
import com.bleachmod.core.SpiritPressure;
import com.bleachmod.core.pressure.PressureGapPayload;
import com.bleachmod.progression.Progression;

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
 * How a being's spiritual pressure stands against yours (Design/Expansion.md section 24). Everything shown comes from
 * the server ({@link PressureMarks}, the pressure attachment); this class only draws. Client only.
 *
 * <p>One icon, the <b>relation icon</b>, says it everywhere: a reiatsu flame ({@link #ICON_STYLE}) whose colour carries
 * the strength and which grows taller and wilder with it (owner, 2026-12-05: no arrows or other symbols). Relations,
 * from yours: 0 Weaker (blue-grey ember), 1 Even (white teardrop), 2 Stronger (yellow, one lick), 3 Far stronger
 * (orange, two tongues), 4 Crushing (red-orange, three tongues and sparks), 5 Overwhelming (deep red, wide, white-hot
 * core, sparks, pulsing). Relations 2..5 are the server's gap tiers 1..4.
 *
 * <ul>
 * <li>Under the crosshair: when the crosshair is on a being that outranks you (else on the strongest one targeting
 * you), its icon and the relation in words ("Far stronger than you").</li>
 * <li>Over each other marked being within {@link SpiritPressure#INDICATOR_RANGE} and in line of sight: the icon alone,
 * small, smaller and fainter with distance, drawn on whole screen pixels so it stays crisp (projected from the last
 * level frame's camera, no renderer edits).</li>
 * <li>A thin pulsing red edge while an Overwhelming being is within {@link #VIGNETTE_RANGE} (not while you are already
 * being pressed: the VFX lane's pressure vignette shows that).</li>
 * <li>While pressure weighs on a Spiritual Pressure player: "Spiritual pressure weighs on you" under the marker, and
 * the VFX lane's pressure vignette ({@link VfxClient#pressure}) at the felt band.</li>
 * </ul>
 * Only an awakened player sees the marks and the edge. Each being gets one indicator: the goggles readout panel
 * ({@link GogglesHud#panelEntity}, which uses the same colours and words) if it has one, else the crosshair marker if it is
 * under the crosshair, else its over-head icon.
 */
public final class PressureHud {
    // ---------------------------------------------------------------- relations
    public static final int WEAKER = 0;
    public static final int EVEN = 1;
    public static final int OVERWHELMING = 5;
    public static final int RELATIONS = 6;
    /** Word colours per relation (the icons' body colours, a touch lighter where the text would sink). */
    public static final int[] REL_COLOR = {0x9CC0DE, 0xE8EEF4, 0xF2D25A, 0xF0A040, 0xF06A3C, 0xF03A44};

    // ---------------------------------------------------------------- numbers (GUI units, seconds, blocks)
    /** Icon texture size (tools/textures/pressure_glyphs.py). */
    public static final int ICON = 16;
    /** Crosshair marker: top edge this far under the screen centre; the pressed line this far under that. */
    public static final int CROSSHAIR_GAP = 9;
    public static final int LINE_GAP = 3;
    /** Height of the vanilla attack indicator under the crosshair (its sprites are 16 x 4, drawn at the same gap). */
    public static final int ATTACK_INDICATOR_HEIGHT = 4;
    public static final float TEXT_SCALE = 0.75f;
    /** Over-head icon: its bottom this far above the top of the hitbox. */
    public static final double OVERHEAD_LIFT = 0.45;
    /**
     * Over-head icon size, as a share of a full-size icon: the "icon size" setting ({@link HudConfig#overheadSize},
     * default NEAR_SHARE) up to NEAR blocks, shrinking in the ratio FAR_SHARE / NEAR_SHARE at the farthest. Rounded to
     * whole screen pixels per texture pixel, so it never blurs.
     */
    public static final double NEAR = 8.0;
    public static final float NEAR_SHARE = 0.75f;
    public static final float FAR_SHARE = 0.4f;
    /** Over-head icons fade out from FADE_START to the indicator range, down to FADE_MIN. */
    public static final double FADE_START = 16.0;
    public static final float FADE_MIN = 0.3f;
    /** Overwhelming: alpha pulse, low point and rate per second. */
    public static final float PULSE_LOW = 0.7f;
    public static final float PULSE_RATE = 5f;
    /** Overwhelming edge: drawn while a tier-4 being is this close; depth (fraction of the short side), alpha, pulse rate. */
    public static final double VIGNETTE_RANGE = 16.0;
    public static final float VIGNETTE_DEPTH = 0.06f;
    public static final float VIGNETTE_ALPHA = 0.22f;
    public static final float VIGNETTE_RATE = 4f;
    public static final int VIGNETTE_STEPS = 8;
    /** Line-of-sight checks for over-head icons run every this many ticks. */
    public static final int SIGHT_TICKS = 5;

    /**
     * The icon shape: "flame" (the reiatsu flame, in use: it grows with the tier on a fixed base, and each tier has its
     * own small mark), or the rejected "burst", "ring" and "seal". All are drawn by tools/textures/pressure_glyphs.py in
     * the same colours; changing this one constant switches the shape.
     */
    public static final String ICON_STYLE = "flame";
    private static final Identifier[] ICONS = new Identifier[RELATIONS];

    static {
        for (int i = 0; i < RELATIONS; i++) {
            ICONS[i] = BleachMod.id("textures/gui/pressure/" + ICON_STYLE + "_" + i + ".png");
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

    // ---------------------------------------------------------------- relations (shared with GogglesHud)

    /** The relation (2..5) of a server gap tier (1..4). */
    public static int ofTier(int tier) {
        return Math.clamp(tier, 1, SpiritPressure.MAX_GAP_TIER) + 1;
    }

    /**
     * The relation of a being rated {@code theirs} to you, rated {@code mine}: 2..5 if it outranks you (the server's gap
     * tiers), Weaker if your pressure weighs on it (gap band 1 or more), else Even.
     */
    public static int relation(int theirs, int mine) {
        int tier = SpiritPressure.gapTier(theirs, mine);
        if (tier > 0) {
            return ofTier(tier);
        }
        return SpiritPressure.band(mine, theirs) > 0 ? WEAKER : EVEN;
    }

    /** "Far stronger than you" and the like. */
    public static String word(int rel) {
        return I18n.get("hud.bleachmod.pressure.relation." + rel);
    }

    /** Overwhelming breathes; everything else is steady. */
    public static float pulse(int rel) {
        if (rel != OVERWHELMING) {
            return 1f;
        }
        return PULSE_LOW + (1f - PULSE_LOW) * (0.5f + 0.5f * (float) Math.sin(Util.getMillis() / 1000.0 * PULSE_RATE));
    }

    /** The word colour of a relation, as ARGB, pulsing for Overwhelming. */
    public static int textArgb(int rel, float alpha) {
        return HudStyle.argb(alpha * pulse(rel), REL_COLOR[Math.clamp(rel, 0, RELATIONS - 1)]);
    }

    private static Identifier texture(int rel) {
        return ICONS[Math.clamp(rel, 0, RELATIONS - 1)];
    }

    /** The relation icon at full size ({@link #ICON} GUI units), top left at (x, y). */
    public static void drawIcon(GuiGraphicsExtractor g, int rel, int x, int y, float alpha) {
        g.blit(RenderPipelines.GUI_TEXTURED, texture(rel), x, y, 0f, 0f, ICON, ICON, ICON, ICON,
                HudStyle.argb(alpha * pulse(rel), 0xFFFFFF));
    }

    /**
     * The relation icon drawn {@code texel} screen pixels per texture pixel, its bottom centre at GUI point (cx, bottom),
     * snapped to whole screen pixels so the pixel art stays sharp at any GUI scale.
     */
    private static void drawIconPixels(GuiGraphicsExtractor g, int rel, float cx, float bottom, int texel, int guiScale,
            float alpha) {
        float px = Math.round(cx * guiScale - ICON * texel / 2f);
        float py = Math.round(bottom * guiScale - ICON * texel);
        Matrix3x2fStack pose = g.pose();
        pose.pushMatrix();
        pose.translate(px / guiScale, py / guiScale);
        pose.scale(texel / (float) guiScale, texel / (float) guiScale);
        g.blit(RenderPipelines.GUI_TEXTURED, texture(rel), 0, 0, 0f, 0f, ICON, ICON, ICON, ICON,
                HudStyle.argb(alpha * pulse(rel), 0xFFFFFF));
        pose.popMatrix();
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
        // The marks are a sense of the Reiatsu awakening (owner rule 2026-12-05): a player who has not awakened sees no
        // marker, no relation word and no Overwhelming edge, goggles or not. SoulData is synced by the server.
        boolean senses = Progression.get(player).isAwakened();

        // One indicator per being. A goggles readout panel covers the looked-at being (and owns the crosshair area, so
        // no relation word is drawn under it for anything else); otherwise the crosshair marker covers the being under
        // the crosshair. Over-head icons are left for the beings that have neither.
        // Each piece can be switched off in the client settings (HudConfig); a being whose crosshair marker is off keeps
        // its over-head icon.
        Entity panel = senses ? GogglesHud.panelEntity() : null;
        Entity focus = senses && panel == null && HudConfig.crosshairMarker() ? focus(mc) : null;
        int skipA = panel != null ? panel.getId() : Integer.MIN_VALUE;
        int skipB = focus != null && focus == mc.crosshairPickEntity ? focus.getId() : Integer.MIN_VALUE;

        if (senses && overwhelmingNear && felt <= 0 && HudConfig.overwhelmingEdge()) {
            edge(g, w, h, REL_COLOR[OVERWHELMING]);
        }
        if (senses && haveCamera && !PressureMarks.all().isEmpty() && HudConfig.overheadIcons()) {
            overhead(g, mc, player, w, h, partial, skipA, skipB);
        }

        Font font = mc.font;
        int y = markerTop(mc, player, h);
        if (focus != null) {
            int rel = ofTier(PressureMarks.tier(focus.getId()));
            line(g, font, rel, HudConfig.markerWords() ? word(rel) : "", w, y, true);
            y += ICON + LINE_GAP;
        }
        if (felt > 0 && HudConfig.pressedLine()) {
            // What it does to you, plainly. The marker above (if any) already says how strong; with no marker the line
            // carries the icon of whatever is pressing on you, so it is never a bare sentence.
            int rel = ofTier(PressureMarks.feltTier() > 0 ? PressureMarks.feltTier() : felt + 1);
            line(g, font, rel, I18n.get("hud.bleachmod.pressure.pressed"), w, y, focus == null);
        }
    }

    /** One centred row under the crosshair: the relation icon (if asked) and a phrase in the relation's colour. */
    private static void line(GuiGraphicsExtractor g, Font font, int rel, String text, int w, int y, boolean withIcon) {
        float tw = font.width(text) * TEXT_SCALE;
        int iconW = withIcon ? ICON + (text.isEmpty() ? 0 : 2) : 0;
        int total = iconW + Math.round(tw);
        int x = w / 2 - total / 2;
        if (withIcon) {
            drawIcon(g, rel, x, y, 1f);
        }
        float ty = withIcon ? y + (ICON - font.lineHeight * TEXT_SCALE) / 2f + 1 : y;
        ReiatsuHud.text(g, font, text, x + iconW, ty, textArgb(rel, 1f), TEXT_SCALE);
    }

    /**
     * Where the crosshair marker starts: under the vanilla attack indicator (when it is drawn at the crosshair), and
     * under the rows of tags that start at the same place, this mod's stance tags ({@link StanceTags}) and, in the
     * pack, Upgrade Arsenal's own ("REINFORCED", "PVP"; {@link PackHud#packTagRows}).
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

    /** One icon per marked being in sight, except {@code skipA} and {@code skipB}, which already have an indicator. */
    private static void overhead(GuiGraphicsExtractor g, Minecraft mc, LocalPlayer player, int w, int h, float partial,
            int skipA, int skipB) {
        double range = Math.min(SpiritPressure.INDICATOR_RANGE, HudConfig.overheadRange());
        double fadeStart = Math.min(FADE_START, range * FADE_START / SpiritPressure.INDICATOR_RANGE);
        double near = Math.min(NEAR, fadeStart);
        float nearShare = HudConfig.overheadSize();
        float farShare = nearShare * FAR_SHARE / NEAR_SHARE;
        int guiScale = Math.max(1, mc.getWindow().getGuiScale());
        for (Int2IntMap.Entry e : PressureMarks.all().int2IntEntrySet()) {
            int id = e.getIntKey();
            if (id == skipA || id == skipB || !SEEN.containsKey(id)) {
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
            float sx = (nx * 0.5f + 0.5f) * w;
            float sy = (0.5f - ny * 0.5f) * h;
            float far = range > near ? (float) Math.clamp((dist - near) / (range - near), 0.0, 1.0) : 0f;
            float share = nearShare + (farShare - nearShare) * far;
            int texel = Math.clamp(Math.round(guiScale * share), 1, guiScale);
            float alpha = dist <= fadeStart || range <= fadeStart ? 1f
                    : (float) (1.0 - (1.0 - FADE_MIN) * (dist - fadeStart) / (range - fadeStart));
            drawIconPixels(g, ofTier(tier), sx, sy, texel, guiScale, alpha);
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

    /** The word colour of a gap tier (1..4), for other HUD code. */
    public static int color(int tier) {
        return REL_COLOR[ofTier(tier)];
    }
}
