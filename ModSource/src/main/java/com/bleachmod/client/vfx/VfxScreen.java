package com.bleachmod.client.vfx;

import com.bleachmod.BleachMod;

import net.minecraft.client.DeltaTracker;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.renderer.RenderPipelines;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;

/**
 * Screen-space VFX, drawn as a GUI layer above the camera overlays.
 * <p><b>The rule: the middle of the view stays readable.</b> Every treatment is pixel art that lives in the outer fifth
 * of the screen on each side (frost creeping in from the corners, ink crackle, petals crossing the borders, flame along
 * the bottom, a coloured iris), drawn from textures whose central 60 % is fully transparent
 * ({@code tools/vfx/draw_screen.py} asserts that for every texture). The only thing that ever touches the centre is the
 * {@link #PULSE}: a faint fill of at most {@link VfxTune#PULSE_MAX_ALPHA} for at most {@link VfxTune#PULSE_TICKS} ticks
 * (a tenth of a second), after which it lives on as an edge glow. Nothing lingers: every treatment has a length and fades.
 * <p>Each big moment asks for its own treatment from its effect graph (a {@code screen} layer), placed on the beat it
 * belongs to. Strength falls off with distance from the source; effects on the local player play at full strength.
 * <p>Options: {@link VfxConfig#screenEffects()} 0 draws nothing, 1 draws everything at about half strength without the
 * pulse, 2 is full. {@link VfxConfig#reducedMotion()} turns the transient treatments off and holds the pressure
 * vignette steady.
 */
public final class VfxScreen {
    // Treatment ids: must match SCREEN_FX in tools/vfx/gen_vfx.py.
    static final int PULSE = 0, IRIS = 1, FROST = 2, INK = 3, PETALS = 4, HEAT = 5, SHIMMER = 6, SPEED = 7, MIST = 8, CRACK = 9,
            RAYS = 10, LIGHTFALL = 11, FANGS = 12, PIXELS = 13;

    /** Treatment names by id (the {@code /bleachvfx screen <name>} debug command) and a colour to show each in. */
    static final String[] NAMES = {"pulse", "iris", "frost", "ink", "petals", "heat", "shimmer", "speed", "mist", "crack", "rays",
            "lightfall", "fangs", "pixels"};
    static final int[] DEMO_COLORS = {VfxTune.WHITE, VfxTune.SHIKAI_BLUE, VfxTune.ICE_WHITE, VfxTune.WHITE, VfxTune.WHITE, VfxTune.FIRE_ORANGE,
            VfxTune.ZANKA_GLOW, VfxTune.SHIKAI_PALE, VfxTune.BENI_CRIMSON, VfxTune.BONE_WHITE, VfxTune.SUZU_GOLD, VfxTune.QUINCY_WHITE,
            VfxTune.BONE_WHITE, VfxTune.FULLBRING_GREEN};

    /** Frames creep in one after another, then hold and fade. */
    private static final int GROW = 0;
    /** Frames cycle "on twos" while the treatment fades. */
    private static final int LOOP = 1;
    /** One frame that closes in from outside the screen. */
    private static final int CLOSE = 2;

    /** Size of one frame of a screen texture (16:9; stretched to the window with nearest filtering, like vanilla overlays). */
    private static final int TEX_W = 256, TEX_H = 144;

    private record Look(Identifier texture, int frames, int mode, boolean tinted, float zoomFrom) {
    }

    private static Look look(String name, int frames, int mode, boolean tinted, float zoomFrom) {
        return new Look(BleachMod.id("textures/particle/screen/" + name + ".png"), frames, mode, tinted, zoomFrom);
    }

    // name, frames (stacked top to bottom in the texture), mode, tinted by the effect's colour, zoom it starts from.
    // tools/vfx/draw_screen.py reads the names and frame counts from these lines.
    private static final Look[] LOOKS = {
            null,
            look("iris", 1, CLOSE, true, 1.45f),
            look("frost", 4, GROW, true, 1.06f),
            look("ink", 4, GROW, false, 1.04f),
            null,
            look("heat", 4, LOOP, true, 1f),
            look("shimmer", 4, LOOP, true, 1f),
            look("speed", 3, LOOP, true, 1.08f),
            look("mist", 4, GROW, true, 1.1f),
            look("crack", 4, GROW, true, 1.03f),
            look("rays", 3, LOOP, true, 1.1f),
            look("lightfall", 3, LOOP, true, 1f),
            look("fangs", 4, GROW, true, 1f),
            look("pixels", 4, LOOP, true, 1f),
    };
    private static final int PETAL_FRAMES = 8;
    private static final Identifier[] PETAL_TEX = new Identifier[PETAL_FRAMES];

    static {
        for (int i = 0; i < PETAL_FRAMES; i++) {
            PETAL_TEX[i] = BleachMod.id("textures/particle/petal_" + i + ".png");
        }
    }

    // ------------------------------------------------------------------------------------------------ state

    private static final int SLOTS = 6;
    private static final int[] KIND = new int[SLOTS], COLOR = new int[SLOTS], AGE = new int[SLOTS], LIFE = new int[SLOTS];
    private static final float[] STRENGTH = new float[SLOTS];

    private static int pulseColor;
    private static float pulseAlpha;
    private static int pulseAge;
    private static int pulseLife;

    private static int pressure;
    private static int pressureAge;
    private static int pulseLevel;
    private static int pulseUntil;
    private static int clock;

    // ------------------------------------------------------------------------------------------------ starting

    static boolean cameraWithin(double x, double y, double z, float radius) {
        Vec3 cam = Minecraft.getInstance().gameRenderer.mainCamera().position();
        return cam.distanceToSqr(x, y, z) < (double) radius * radius;
    }

    /**
     * A treatment for the local camera if it is within {@code radius} of (x, y, z), weaker farther away; {@code local}
     * (the effect is on the local player) plays it at full strength.
     */
    static void near(double x, double y, double z, float radius, boolean local, int kind, int color, float strength, int ticks) {
        float k = 1f;
        if (!local) {
            Vec3 cam = Minecraft.getInstance().gameRenderer.mainCamera().position();
            double d = Math.sqrt(cam.distanceToSqr(x, y, z));
            if (d >= radius) {
                return;
            }
            k = 0.35f + 0.65f * (float) (1.0 - d / radius);
        }
        start(kind, color, strength * k, ticks);
    }

    /** Starts a treatment on the local screen. */
    static void start(int kind, int color, float strength, int ticks) {
        int level = VfxConfig.screenEffects();
        if (level == 0 || VfxConfig.reducedMotion() || strength <= 0.02f || kind < 0 || kind >= LOOKS.length) {
            return;
        }
        if (level == 1) {
            strength *= VfxTune.SCREEN_SUBTLE;
        }
        if (kind == PULSE) {
            float left = pulseAge < pulseLife ? pulseAlpha : 0f;
            if (level == 2 && strength >= left) {
                pulseColor = color & 0xFFFFFF;
                pulseAlpha = Math.min(strength, VfxTune.PULSE_MAX_ALPHA);
                pulseAge = 0;
                pulseLife = VfxTune.PULSE_TICKS;
            }
            // what is left of a flash after its tenth of a second is light at the edges
            start(IRIS, color, Math.min(1f, strength * 2.2f), Math.max(4, ticks));
            return;
        }
        int slot = -1;
        float weakest = Float.MAX_VALUE;
        for (int i = 0; i < SLOTS; i++) {
            boolean live = AGE[i] < LIFE[i];
            if (live && KIND[i] == kind) {
                // the same treatment again: restart it only if the new one is at least as strong as what is left
                if (strength < STRENGTH[i] * (1f - (float) AGE[i] / LIFE[i])) {
                    return;
                }
                slot = i;
                break;
            }
            float left = live ? STRENGTH[i] * (1f - (float) AGE[i] / LIFE[i]) : -1f;
            if (left < weakest) {
                weakest = left;
                slot = i;
            }
        }
        KIND[slot] = kind;
        COLOR[slot] = color & 0xFFFFFF;
        STRENGTH[slot] = Math.min(1f, strength);
        AGE[slot] = 0;
        LIFE[slot] = Math.max(2, ticks);
    }

    /** Older effect graphs ask for a "flash": now the short pulse, then an edge glow for the rest of its length. */
    static void flashNear(double x, double y, double z, float radius, int color, float alpha, int ticks) {
        near(x, y, z, radius, false, PULSE, color, alpha * 0.6f, ticks + 4);
    }

    static void flash(int color, float alpha, int ticks) {
        start(PULSE, color, alpha * 0.6f, ticks + 4);
    }

    /** Reiatsu pressure on the local player: 0 off, 1 to 3 heavier. */
    static void pressure(int level) {
        int l = Mth.clamp(level, 0, 3);
        if (l > 0 && pressure == 0) {
            pressureAge = 0;
        }
        pressure = l;
    }

    /** A short pressure pulse (server-called PRESSURE_CRUSH) if the local camera is within {@code radius}. */
    static void pressurePulseNear(double x, double y, double z, float radius, int level, int ticks) {
        // Only a player on the Spiritual Pressure path feels pressure; others still see the particles.
        var p = Minecraft.getInstance().player;
        if (p == null || !com.bleachmod.core.SpiritPressure.feelsPressure(p)) {
            return;
        }
        if (cameraWithin(x, y, z, radius)) {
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
        if (pulseAge < pulseLife) {
            pulseAge++;
        }
        for (int i = 0; i < SLOTS; i++) {
            if (AGE[i] < LIFE[i]) {
                AGE[i]++;
            }
        }
        if (pressure > 0 || pulseUntil > clock) {
            pressureAge++;
        }
    }

    static void clear() {
        pulseLife = 0;
        pulseAge = 0;
        pressure = 0;
        pulseUntil = 0;
        for (int i = 0; i < SLOTS; i++) {
            AGE[i] = LIFE[i] = 0;
        }
    }

    // ------------------------------------------------------------------------------------------------ drawing

    public static void render(GuiGraphicsExtractor g, DeltaTracker delta) {
        int option = VfxConfig.screenEffects();
        if (option == 0) {
            return;
        }
        float partial = delta.getGameTimeDeltaPartialTick(false);
        int w = g.guiWidth();
        int h = g.guiHeight();
        boolean reduced = VfxConfig.reducedMotion();
        int level = Math.max(pressure, pulseUntil > clock ? pulseLevel : 0);
        if (level > 0) {
            float fadeOut = pressure > 0 ? 1f : Math.min(1f, (pulseUntil - clock - partial) / 6f);
            float base = (0.5f + 0.14f * level) * fadeOut * (option == 1 ? VfxTune.SCREEN_SUBTLE : 1f);
            float beat = reduced ? 0f : 0.5f + 0.5f * Mth.sin((clock + partial) * (0.35f + 0.1f * level));
            float rise = Math.min(1f, (pressureAge + partial) / 8f);
            // heavier pressure closes the iris further, but never past the protected middle (zoom 1 is its tightest)
            float zoom = 1.3f - 0.1f * level - 0.03f * beat;
            blit(g, LOOKS[IRIS], 0, zoom, w, h, argb(VfxTune.PRESSURE_VIGNETTE, (base + 0.12f * beat) * rise));
        }
        if (reduced) {
            return;
        }
        for (int i = 0; i < SLOTS; i++) {
            if (AGE[i] >= LIFE[i]) {
                continue;
            }
            float age = AGE[i] + partial;
            float t = Math.min(1f, age / LIFE[i]);
            if (KIND[i] == PETALS) {
                petals(g, w, h, age, t, STRENGTH[i], i);
                continue;
            }
            Look look = LOOKS[KIND[i]];
            if (look == null) {
                continue;
            }
            int frame;
            float alpha, zoom;
            switch (look.mode) {
                case GROW -> {
                    frame = Math.min(look.frames - 1, (int) (t / 0.32f * look.frames));
                    alpha = Math.min(1f, age / 1.5f) * (t < 0.6f ? 1f : 1f - VfxTune.ease(VfxTune.SMOOTH, (t - 0.6f) / 0.4f));
                    zoom = Mth.lerp(VfxTune.ease(VfxTune.OUT_CUBIC, t / 0.4f), look.zoomFrom, 1f);
                }
                case LOOP -> {
                    frame = (AGE[i] / 2) % look.frames;
                    alpha = Math.min(1f, age / 2f) * (float) Math.pow(1f - t, 1.4);
                    zoom = Mth.lerp(VfxTune.ease(VfxTune.OUT_CUBIC, t), look.zoomFrom, 1f);
                }
                default -> {
                    frame = 0;
                    alpha = Math.min(1f, age / 2f) * (t < 0.45f ? 1f : 1f - VfxTune.ease(VfxTune.SMOOTH, (t - 0.45f) / 0.55f));
                    zoom = Mth.lerp(VfxTune.ease(VfxTune.OUT_CUBIC, t * 2.5f), look.zoomFrom, 1f);
                }
            }
            alpha *= STRENGTH[i];
            if (alpha > 0.01f) {
                blit(g, look, frame, zoom, w, h, argb(look.tinted ? COLOR[i] : 0xFFFFFF, alpha));
            }
        }
        if (pulseAge < pulseLife) {
            float a = pulseAlpha * (1f - (pulseAge + partial) / pulseLife * 0.5f);
            if (a > 0.004f) {
                g.fill(0, 0, w, h, argb(pulseColor, a));
            }
        }
    }

    /**
     * One frame of a treatment's texture over the whole window, for {@link VfxMoment} (the wind-up darkening, the edge
     * flash and the aftermath grade of a big moment are the iris drawn in their colour). Edge-only like every treatment.
     */
    static void overlay(GuiGraphicsExtractor g, int kind, int frame, float zoom, int argb) {
        Look look = kind > 0 && kind < LOOKS.length ? LOOKS[kind] : null;
        if (look != null && (argb >>> 24) > 2) {
            blit(g, look, Math.min(frame, look.frames - 1), zoom, g.guiWidth(), g.guiHeight(), argb);
        }
    }

    /** One frame of a screen texture stretched over the window, scaled about the centre by {@code zoom} (>= 1). */
    private static void blit(GuiGraphicsExtractor g, Look look, int frame, float zoom, int w, int h, int color) {
        int zw = Math.round(w * Math.max(1f, zoom)), zh = Math.round(h * Math.max(1f, zoom));
        g.blit(RenderPipelines.GUI_TEXTURED, look.texture, (w - zw) / 2, (h - zh) / 2, 0f, frame * TEX_H, zw, zh, TEX_W, TEX_H, TEX_W,
                TEX_H * look.frames, color);
    }

    /** How deep (as a fraction of the screen) petals may wander in from an edge. */
    private static final float PETAL_BAND = 0.18f;
    private static final int PETAL_COUNT = 18;

    /**
     * Cherry petals streaming across the borders of the view: two flocks, one along the top going one way and one along
     * the bottom going the other, a few up each side. Each petal tumbles through the sprite's poses.
     */
    private static void petals(GuiGraphicsExtractor g, int w, int h, float age, float t, float strength, int seed) {
        float env = Math.min(1f, age / 3f) * (t < 0.6f ? 1f : 1f - VfxTune.ease(VfxTune.SMOOTH, (t - 0.6f) / 0.4f)) * strength;
        if (env <= 0.02f) {
            return;
        }
        int unit = Math.max(8, h / 22);
        for (int i = 0; i < PETAL_COUNT; i++) {
            float r1 = hash(i * 3 + seed * 17), r2 = hash(i * 3 + 1 + seed * 17), r3 = hash(i * 3 + 2 + seed * 17);
            float travel = (r1 + age * (0.018f + 0.02f * r2)) % 1.3f - 0.15f;
            float sway = Mth.sin(age * 0.18f + r3 * 6.28f) * 0.035f;
            float depth = (0.02f + r3 * (PETAL_BAND - 0.06f)) + sway * 0.5f;
            depth = Mth.clamp(depth, 0f, PETAL_BAND - 0.04f);
            int size = Math.round(unit * (0.7f + 0.9f * r2));
            float x, y;
            switch (i % 6) {
                case 0, 1 -> {                 // along the top, left to right, sinking a little
                    x = travel * w;
                    y = depth * h;
                }
                case 2, 3 -> {                 // along the bottom, right to left
                    x = (1f - travel) * w;
                    y = (1f - depth) * h - size;
                }
                case 4 -> {                    // down the left side
                    x = depth * 0.7f * w;
                    y = travel * h;
                }
                default -> {                   // up the right side
                    x = (1f - depth * 0.7f) * w - size;
                    y = (1f - travel) * h;
                }
            }
            int frame = ((int) (age / 3f) + i * 3) % PETAL_FRAMES;
            g.blit(RenderPipelines.GUI_TEXTURED, PETAL_TEX[frame], Math.round(x), Math.round(y), 0f, 0f, size, size, 16, 16, 16, 16,
                    argb(0xFFFFFF, env * (0.75f + 0.25f * r1)));
        }
    }

    private static float hash(int n) {
        int x = n * 374761393 + 668265263;
        x = (x ^ (x >>> 13)) * 1274126177;
        return ((x ^ (x >>> 16)) & 0xFFFF) / 65535f;
    }

    private static int argb(int rgb, float a) {
        return ((int) (Math.clamp(a, 0f, 1f) * 255f) << 24) | (rgb & 0xFFFFFF);
    }

    private VfxScreen() {
    }
}
