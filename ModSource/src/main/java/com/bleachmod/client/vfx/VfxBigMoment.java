package com.bleachmod.client.vfx;

import java.util.OptionalDouble;
import java.util.Optional;

import org.joml.Matrix4f;
import org.joml.Vector4f;

import com.bleachmod.BleachMod;
import com.mojang.blaze3d.buffers.Std140Builder;
import com.mojang.blaze3d.pipeline.RenderTarget;
import com.mojang.blaze3d.pipeline.TextureTarget;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.renderpearl.api.GpuFormat;
import com.mojang.renderpearl.api.buffers.GpuBuffer;
import com.mojang.renderpearl.api.buffers.GpuBufferSlice;
import com.mojang.renderpearl.api.commands.RenderPass;
import com.mojang.renderpearl.api.pipeline.BindGroupLayout;
import com.mojang.renderpearl.api.pipeline.ColorTargetState;
import com.mojang.renderpearl.api.pipeline.CompiledRenderPipeline;
import com.mojang.renderpearl.api.pipeline.PrimitiveTopology;
import com.mojang.renderpearl.api.pipeline.RenderPipeline;
import com.mojang.renderpearl.api.pipeline.UniformType;
import com.mojang.renderpearl.api.textures.FilterMode;
import com.bleachmod.vfx.VfxKind;

import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.MappableRingBuffer;
import net.minecraft.client.renderer.RenderPipelines;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.world.phys.Vec3;
import net.neoforged.fml.ModList;
import net.neoforged.neoforge.client.event.RenderLevelStageEvent;

/**
 * The "big moment" pass: one world-anchored full-screen pass for rare, large effects (technique studied from the
 * Orbital Railgun mod, our own shader: {@code assets/bleachmod/shaders/post/big_moment.fsh}). Up to {@link #SLOTS}
 * effects at once; a fifth simply plays its particle layers only (which every big moment also plays on top).
 * <p><b>Where it runs.</b> NeoForge's {@code FrameGraphSetupEvent} fires before vanilla adds its passes, and a pass
 * added there that reads or writes the main target is ordered <i>before</i> vanilla's clear pass (FrameGraphBuilder
 * orders readers of a handle version before its next writer), so it cannot draw over the finished level. The pass
 * therefore runs in {@code RenderLevelStageEvent.AfterLevel} (after {@code LevelRenderer.render}, before the hand): it
 * copies the main colour into its own target, then draws one full-screen triangle into the main colour, sampling the
 * copy and the main depth, with a uniform buffer written every frame (inverse view-projection, camera-relative effect
 * positions, ages, colours, shapes).
 * <p>Skipped silently when off in the config, when Iris or Oculus is loaded, or when the pipeline fails to compile.
 */
final class VfxBigMoment {
    static final int SLOTS = 4;
    static final int PILLAR = 1, SPHERE = 2, CRESCENT = 3, PORTAL = 4;
    /**
     * The Bankai pass: one silhouette per named Bankai, each with its own motion timed in the shader from the slot's start
     * (tools/vfx/vfx_pass9.py BANKAI): Tensa Zangetsu's flat ring shockwave, Kageyoshi's two rows of blades, Daiguren's
     * ice wings, Hihio Zabimaru's bone serpent, Zanka's collapsing shell, Kamishini's line to the horizon, Benihime
     * Aratame's seams on the ground (no body), Raikoben's missile, Hakka's frost dome. From {@link #DISC} up the shape
     * faces the follower's look when the effect has no direction of its own.
     */
    static final int DISC = 5, BLADES = 6, WINGS = 7, SERPENT = 8, IMPLODE = 9, SPEAR = 10, SEAMS = 11, MISSILE = 12, FROST = 13;
    /**
     * The Cero pass: shapes that ride their effect instance every frame. {@link #BEAM}: a Cero in flight, one wide beam
     * from where the shot started to a rounded comet head at the shot. {@link #VORTEX}: a Cero charge, a ball with a
     * spinning vortex of arms in the plane facing the aim, grown and drawn in by the charge level; it snaps shut when the
     * charge fires and fades when it is cancelled.
     */
    static final int BEAM = 14, VORTEX = 15;
    /**
     * The Shikai pass (tools/vfx/vfx_pass10.py SHIKAI): one smaller silhouette per Shikai release, timed in the shader
     * from the slot's start: Zangetsu's column with the cleaver at its side, Senbonzakura's petal streams, Hyorinmaru's
     * water dragon freezing, Sode no Shirayuki's moon circle (drawn on the ground) and its wall of light, Zabimaru's
     * segments sweeping round, Ryujin Jakka's blade bursting into flame, Shinso's blade out and back, Benihime's net,
     * Suzumebachi's stinger and crest. (16 is the shader's own grand beam.)
     */
    static final int ZANGETSU = 17, SAKURA = 18, DRAGON = 19, MOON = 20, FANGS = 21, FLAME = 22, EXTEND = 23, NET = 24, STING = 25;
    /**
     * The Shikai attacks (vfx_pass10.py ATTACKS): Getsuga Tensho's crescent, the petal cone, the ice dragon in flight, an
     * ice bloom, Zabimaru's whip, the flame wave, Nake's bolt. {@link #GETSUGA}, {@link #ICE_DRAGON}, {@link #FLAME_WAVE}
     * and {@link #NAKE} ride their effect while it follows a shot or moves ({@link #rides}); played where nothing moves (an
     * impact) they stand where they were placed. {@link #EXTEND} and {@link #WHIP} with no height take the effect's reach.
     */
    static final int GETSUGA = 26, PETAL_CONE = 27, ICE_DRAGON = 28, ICE_BLOOM = 29, WHIP = 30, FLAME_WAVE = 31, NAKE = 32;
    static final int DIM = 1, WHITE_OUT = 2, SPLIT = 4, RINGS = 8;
    /** Pass 6: a chromatic pressure ripple running out from the middle of the screen (releases). */
    static final int RIPPLE = 16;
    /** Pass 6: one or two frames of inverted colour (the black Getsuga and Gran Rey Cero impacts). */
    static final int INVERT = 32;
    /**
     * Pass 9, the railgun look: the scene's colour drains away from the strike ({@link #DESAT}), a refraction shock ring
     * runs out from the source's place on the screen ({@link #SHOCK}), the shape gets a hard white-hot core and a stronger
     * bloom ({@link #CORE}), the surfaces round the source glow in the rim colour and fade slowly ({@link #GLOW}), and the
     * picture flashes the rim colour for a moment ({@link #FLASH}).
     */
    static final int DESAT = 64, SHOCK = 128, CORE = 256, GLOW = 512, FLASH = 1024;
    /** Bankai pass: heat haze round the source after the strike, and a warm tint to its desaturation (Zanka no Tachi). */
    static final int HEAT = 2048;
    /** Cero pass: the full look of a riding shape (Gran Rey Cero: the jagged ribbons on the beam, 12 vortex arms not 8). */
    static final int GRAND = 4096;
    /** Pass 9: what a tier-A attack asks for on top of its shape (a hit: add {@link #WHITE_OUT} or {@link #SPLIT} as fits). */
    static final int RAILGUN = DIM | DESAT | RINGS | SHOCK | CORE | GLOW | FLASH;
    /** Shape 0: no body, only the flags. */
    static final int NO_SHAPE = 0;

    private static final BindGroupLayout LAYOUT = BindGroupLayout.builder()
            .withUniform("InSampler", UniformType.COMBINED_IMAGE_SAMPLER)
            .withUniform("DepthSampler", UniformType.COMBINED_IMAGE_SAMPLER)
            .withUniform("BigMoment", UniformType.UNIFORM_BUFFER)
            .build();
    static final RenderPipeline PIPELINE = RenderPipeline.builder(RenderPipelines.GLOBALS_SNIPPET)
            .withLocation(BleachMod.id("pipeline/big_moment"))
            .withVertexShader("core/screenquad")
            .withFragmentShader(BleachMod.id("post/big_moment"))
            .withBindGroupLayout(LAYOUT)
            .withPrimitiveTopology(PrimitiveTopology.TRIANGLES)
            .withColorTargetState(ColorTargetState.DEFAULT)
            .build();

    /**
     * std140 size of the BigMoment block: mat4 + vec4 + 6 arrays of 4 vec4 (pass 9 added the screen positions, the Cero
     * pass the extras: pitch, charge level, seconds since a riding shape's effect ended, 1 if it fired).
     */
    private static final int UBO_SIZE = 64 + 16 + 6 * SLOTS * 16;

    // slots (single client thread)
    private static final boolean[] LIVE = new boolean[SLOTS];
    private static final double[] X = new double[SLOTS], Y = new double[SLOTS], Z = new double[SLOTS];
    private static final int[] START = new int[SLOTS], SHAPE = new int[SLOTS], BODY = new int[SLOTS], RIM = new int[SLOTS], FLAGS = new int[SLOTS];
    private static final float[] LENGTH = new float[SLOTS], RADIUS = new float[SLOTS], HEIGHT = new float[SLOTS], YAW = new float[SLOTS];
    /** Shikai pass: the pitch of a standing aimed shape (its effect's direction), 0 for every other standing shape. */
    private static final float[] PITCH = new float[SLOTS];
    // riding shapes (BEAM, VORTEX): the instance ridden, the tick it ended (-1 while it runs), whether it fired, its head
    // (the instance's place) last tick and this tick, its direction and charge level
    private static final VfxInstance[] OWNER = new VfxInstance[SLOTS];
    private static final int[] END = new int[SLOTS];
    private static final boolean[] FIRED = new boolean[SLOTS];
    /** The owner rode a shot when the slot was taken: the beam then ends when the shot is gone. */
    private static final boolean[] RODE = new boolean[SLOTS];
    /**
     * The slot's effect belongs to the camera's own player seen from its eyes ({@link VfxOwnView}): the shader keeps the
     * middle of the screen clear and dims the border less; a beam starts ahead of and below the eye. Riding slots refresh it.
     */
    private static final boolean[] OWN = new boolean[SLOTS];
    private static final double[] PX = new double[SLOTS], PY = new double[SLOTS], PZ = new double[SLOTS];
    private static final double[] HX = new double[SLOTS], HY = new double[SLOTS], HZ = new double[SLOTS];
    private static final float[] DX = new float[SLOTS], DY = new float[SLOTS], DZ = new float[SLOTS], LEVEL = new float[SLOTS];
    // this frame's values per slot (a riding shape moves between ticks)
    private static final float[] FX = new float[SLOTS], FY = new float[SLOTS], FZ = new float[SLOTS], FYAW = new float[SLOTS],
            FPITCH = new float[SLOTS], FHEIGHT = new float[SLOTS], FRADIUS = new float[SLOTS];

    private static final Matrix4f INV = new Matrix4f();
    private static final Matrix4f VP = new Matrix4f();
    private static final Vector4f CLIP = new Vector4f();
    private static TextureTarget capture;
    private static MappableRingBuffer ubo;
    private static boolean broken;
    private static Boolean shaderPack;

    /** Called by {@link VfxTimeline#play} for every started instance; claims a slot for the kinds that have a big moment. */
    static void start(VfxInstance e) {
        if (e.kind == null || !enabled()) {
            return;
        }
        int c = e.color >= 0 ? e.color & 0xFFFFFF : e.effectColor;
        boolean dark = ((c >> 16) & 255) + ((c >> 8) & 255) + (c & 255) < 90;
        float s = e.scale;
        // Pass 9: the Bankai releases, the black Getsuga, Gran Rey Cero and Raikoben moved to their effect data (tools/vfx/
        // vfx_pass9.py, one big layer each at its peak, the pass-6 ripple and inverted frame folded into it). What stays
        // here needs the call's colour or scale to decide.
        switch (e.kind) {
            case RELEASE_BANKAI -> add(e, 0, PILLAR, VfxTune.BANKAI_BLACK, dark || c == VfxTune.BANKAI_CRIMSON ? VfxTune.DARK_EDGE : c,
                    2.4f, 1.3f * s, 48f, DIM | SPLIT | RINGS | RIPPLE | DESAT | SHOCK | GLOW);
            case RESURRECCION -> add(e, 0, PILLAR, VfxGraph.mix(c, 0, 0.75f), VfxGraph.mix(c, 0xFFFFFF, 0.25f), 2.8f, 2.2f * s, 60f,
                    DIM | SPLIT | RINGS | RIPPLE | DESAT | SHOCK | GLOW);
            case CERO_IMPACT -> {
                if (dark) {     // Cero Oscuras
                    add(e, 0, SPHERE, VfxTune.CERO_BLACK, VfxGraph.resolve(e, VfxGraph.C), 1.5f, 3.5f * s, 0f,
                            DIM | SPLIT | RINGS | DESAT | SHOCK | GLOW | FLASH);
                } else if (s >= VfxTune.BIG_CERO_SCALE) {
                    // pass 9: a big Cero (a Gillian's, the stage-4 Hollow's) is a tier-A strike in its own colour
                    add(e, 0, SPHERE, VfxGraph.mix(c, 0xFFFFFF, 0.2f), VfxGraph.mix(c, 0xFFFFFF, 0.35f), 1.4f, 1.8f * s, 0f,
                            RAILGUN | SPLIT);
                }
            }
            case RESURRECCION_FORM -> add(e, 1, NO_SHAPE, c, c, VfxTune.RIPPLE_SECONDS, 1f, 0f, RIPPLE);
            case HAKKA_NO_TOGAME -> add(e, 1, SPHERE, VfxTune.ICE_WHITE, VfxTune.ICE_CYAN, 2.2f, 6.5f * s, 0f,
                    WHITE_OUT | RINGS | DESAT | CORE | GLOW | SHOCK);
            case KYOKUJITSUJIN -> add(e, 1, CRESCENT, VfxTune.FIRE_ORANGE, VfxTune.FIRE_WHITE, 1.4f, 6.0f * s, 0f,
                    DIM | RINGS | DESAT | CORE | GLOW | SHOCK | FLASH);
            case CANNON_FIRE -> add(e, 0, PILLAR, VfxTune.PURIFY_GOLD, VfxTune.WHITE, 1.6f, 2.0f * s, 160f, SPLIT | RINGS);
            case SENKAIMON_OPEN -> add(e, 2, PORTAL, VfxTune.PURIFY_WHITE, VfxTune.PURIFY_GOLD, 1.8f, 1.9f * s, 0f, RINGS);
            case GARGANTA_OPEN -> add(e, 0, PORTAL, VfxTune.GARGANTA_BLACK, VfxTune.GARGANTA_TEAL, 2.0f, 2.0f * s, 0f, DIM);
            default -> {
            }
        }
    }

    /** {@code lift}: shape centre this many blocks (times scale) above the origin. */
    private static void add(VfxInstance e, float lift, int shape, int body, int rim, float seconds, float radius, float height, int flags) {
        // the owner is passed so a release on the camera's own player in first person is drawn for its eyes; none of these
        // shapes rides or aims, so nothing else changes
        boolean ok = add(e, e.x, e.y + lift * e.scale, e.z, e.hasDir() ? (float) Math.atan2(-e.dx, e.dz) : 0f, shape, body, rim, seconds,
                radius, height, flags);
        if (!ok && (flags & GLOW) != 0) {
            // no slot (or the pass is off): the afterglow still lights the ground through the attack lights
            VfxLight.add(e.x, e.y + lift * e.scale, e.z, 0f, 0f, 1f, 0f, VfxLight.POINT, radius * 3f + 5f, rim, 1.4f, 0f, 0f, 1,
                    Math.round(seconds * 20f * 0.6f), null, false);
        }
    }

    /**
     * Claims a slot for a shape at a world position (an effect graph's {@code big} layer, on the beat it belongs to).
     * {@code shape} 0 draws no body, only what the flags ask for (terrain shock rings, edge dimming, colour split).
     */
    static boolean add(double x, double y, double z, float yaw, int shape, int body, int rim, float seconds, float radius, float height,
                    int flags) {
        return add(null, x, y, z, yaw, shape, body, rim, seconds, radius, height, flags);
    }

    /**
     * Whether a shape from {@code owner}'s graph rides it every frame: a {@link #BEAM} or {@link #VORTEX} always; a
     * {@link #GETSUGA}, {@link #ICE_DRAGON}, {@link #FLAME_WAVE} or {@link #NAKE} while the effect follows a shot or moves
     * (a projectile trail), not where it stands still (an impact).
     */
    private static boolean rides(VfxInstance owner, int shape) {
        if (owner == null) {
            return false;
        }
        if (shape == BEAM || shape == VORTEX) {
            return true;
        }
        return (shape == GETSUGA || shape == ICE_DRAGON || shape == FLAME_WAVE || shape == NAKE)
                && (owner.follow != null || owner.graph != null && owner.graph.moving);
    }

    /** The shapes drawn along their effect's direction, pitched with it (the rest stand upright). */
    private static boolean aimed(int shape) {
        return shape == EXTEND || shape == STING || shape == PETAL_CONE || shape == WHIP || shape == GETSUGA
                || shape == ICE_DRAGON || shape == FLAME_WAVE || shape == NAKE;
    }

    /**
     * As {@link #add(double, double, double, float, int, int, int, float, float, float, int)} from an effect graph's
     * {@code big} layer: a riding shape ({@link #rides}) follows {@code owner} for as long as it runs (its length in
     * seconds is then ignored). A riding shape without {@link #GRAND} takes a slot only while
     * {@link VfxTune#BIG_MINOR_FREE} are free. An {@link #EXTEND} or {@link #WHIP} with no height takes the owner's reach.
     */
    static boolean add(VfxInstance owner, double x, double y, double z, float yaw, int shape, int body, int rim, float seconds,
                       float radius, float height, int flags) {
        if (!enabled()) {
            return false;
        }
        boolean ride = rides(owner, shape);
        if (ride && (flags & GRAND) == 0 && SLOTS - active() < VfxTune.BIG_MINOR_FREE) {
            return false;
        }
        if ((shape == EXTEND || shape == WHIP) && height <= 0f && owner != null) {
            height = owner.beamLength();
        }
        for (int i = 0; i < SLOTS; i++) {
            if (!LIVE[i]) {
                LIVE[i] = true;
                OWNER[i] = ride ? owner : null;
                END[i] = -1;
                FIRED[i] = false;
                RODE[i] = ride && owner.follow != null;
                OWN[i] = owner != null && owner.own;
                if (ride) {
                    // a beam's tail stays where the shot started; the head (and a vortex) rides the instance
                    x = shape == BEAM ? owner.x0 : owner.x;
                    y = shape == BEAM ? owner.y0 : owner.y;
                    z = shape == BEAM ? owner.z0 : owner.z;
                    seconds = 600f;
                    PX[i] = HX[i] = owner.x;
                    PY[i] = HY[i] = owner.y;
                    PZ[i] = HZ[i] = owner.z;
                    DX[i] = owner.dx;
                    DY[i] = owner.dy;
                    DZ[i] = owner.dz;
                    LEVEL[i] = owner.chargeLevel();
                }
                X[i] = x;
                Y[i] = y;
                Z[i] = z;
                START[i] = VfxMesh.clock();
                SHAPE[i] = shape;
                BODY[i] = body;
                RIM[i] = rim;
                FLAGS[i] = flags;
                LENGTH[i] = Math.max(0.1f, seconds);
                RADIUS[i] = radius;
                HEIGHT[i] = height;
                YAW[i] = yaw;
                PITCH[i] = !ride && owner != null && aimed(shape) && owner.hasDir()
                        ? (float) Math.asin(Math.max(-1f, Math.min(1f, owner.dy))) : 0f;
                return true;
            }
        }
        // all slots busy: this one plays its particle layers only
        return false;
    }

    /** Frees finished slots and moves the riding ones; once a tick. */
    static void tick() {
        int now = VfxMesh.clock();
        for (int i = 0; i < SLOTS; i++) {
            if (!LIVE[i]) {
                continue;
            }
            VfxInstance o = OWNER[i];
            if (o == null) {
                if ((now - START[i]) / 20f > LENGTH[i]) {
                    LIVE[i] = false;
                }
                continue;
            }
            if (END[i] < 0) {
                // a charge fires once its release beat has played; a charge, a beam or a riding Shikai shape whose effect
                // (or shot) is gone ends
                boolean fired = SHAPE[i] == VORTEX && o.graph.charge > 0 && o.age > o.graph.charge;
                boolean gone = o.dead || !VfxTimeline.running(o) || (SHAPE[i] != VORTEX && RODE[i] && o.follow == null);
                if (fired || gone) {
                    END[i] = now;
                    FIRED[i] = fired;
                } else {
                    PX[i] = HX[i];
                    PY[i] = HY[i];
                    PZ[i] = HZ[i];
                    HX[i] = o.x;
                    HY[i] = o.y;
                    HZ[i] = o.z;
                    if (o.hasDir()) {
                        DX[i] = o.dx;
                        DY[i] = o.dy;
                        DZ[i] = o.dz;
                    }
                    LEVEL[i] = o.chargeLevel();
                    OWN[i] = o.own;
                }
            }
            if (END[i] >= 0 && now - END[i] > VfxTune.BIG_RIDE_FADE_TICKS) {
                LIVE[i] = false;
                OWNER[i] = null;
            }
        }
    }

    static void clear() {
        for (int i = 0; i < SLOTS; i++) {
            LIVE[i] = false;
            OWNER[i] = null;
            OWN[i] = false;
        }
    }

    static int active() {
        int n = 0;
        for (boolean b : LIVE) {
            n += b ? 1 : 0;
        }
        return n;
    }

    static boolean enabled() {
        if (broken || !VfxConfig.bigMoments()) {
            return false;
        }
        if (shaderPack == null) {
            ModList mods = ModList.get();
            shaderPack = mods != null && (mods.isLoaded("iris") || mods.isLoaded("oculus"));
        }
        return !shaderPack;
    }

    /** RenderLevelStageEvent.AfterLevel: draws the pass over the finished level when any slot is live. */
    static void onAfterLevel(RenderLevelStageEvent.AfterLevel event) {
        if (active() == 0 || !enabled()) {
            return;
        }
        try {
            draw(event);
        } catch (RuntimeException ex) {
            broken = true;
            clear();
            BleachMod.LOGGER.warn("Bleach VFX: big-moment pass disabled for this session ({})", ex.toString());
        }
    }

    private static void draw(RenderLevelStageEvent.AfterLevel event) {
        CompiledRenderPipeline compiled = RenderSystem.getCompiledPipelineNullable(PIPELINE);
        if (compiled == null) {
            broken = true;
            BleachMod.LOGGER.warn("Bleach VFX: big-moment pipeline did not compile; particles only");
            return;
        }
        RenderTarget main = Minecraft.getInstance().gameRenderer.mainRenderTarget();
        if (main.getColorTexture() == null || main.getDepthTextureView() == null) {
            return;
        }
        if (capture == null) {
            capture = new TextureTarget("bleachmod big moment", main.width, main.height, GpuFormat.RGBA8_UNORM, null);
        } else if (capture.width != main.width || capture.height != main.height) {
            capture.resize(main.width, main.height);
        }
        if (ubo == null) {
            ubo = new MappableRingBuffer(() -> "bleachmod big moment", GpuBuffer.USAGE_UNIFORM | GpuBuffer.USAGE_MAP_WRITE, UBO_SIZE);
        }
        capture.copyColorFrom(main);

        CameraRenderState cam = event.getLevelRenderState().cameraRenderState;
        VP.set(cam.projectionMatrix).mul(event.getModelViewMatrix());
        INV.set(VP).invert();
        Vec3 cp = cam.pos;
        float partial = VfxMesh.partial();
        int now = VfxMesh.clock();
        int count = 0;
        frameValues(cp, partial);
        try (GpuBufferSlice.MappedView view = ubo.currentBuffer().map(false, true)) {
            Std140Builder b = Std140Builder.intoBuffer(view.data());
            b.putMat4f(INV);
            // count is written first, so collect the live slots in order below.
            // The last value switches off everything this pass does to the screen itself (border dimming, white-out,
            // colour split): under reduced motion, and when screen effects are turned off. The world shapes stay.
            b.putVec4(active(), RenderSystem.getDevice().getDeviceInfo().isZZeroToOne() ? 1f : 0f, (now + partial) / 20f,
                    VfxConfig.reducedMotion() || VfxConfig.screenEffects() == 0 ? 1f : 0f);
            for (int i = 0; i < SLOTS; i++) {
                if (LIVE[i]) {
                    b.putVec4(FX[i], FY[i], FZ[i], (now - START[i] + partial) / 20f);
                    count++;
                }
            }
            for (int i = count; i < SLOTS; i++) {
                b.putVec4(0f, 0f, 0f, 0f);
            }
            putSlots(b, 0);
            putSlots(b, 1);
            putSlots(b, 2);
            // pass 9: each source's place on the screen (for the shock ring) and its distance
            int n = 0;
            for (int i = 0; i < SLOTS; i++) {
                if (!LIVE[i]) {
                    continue;
                }
                n++;
                float rx = FX[i], ry = FY[i], rz = FZ[i];
                VP.transform(CLIP.set(rx, ry, rz, 1f));
                float dist = (float) Math.sqrt(rx * rx + ry * ry + rz * rz);
                if (CLIP.w > 0.05f) {
                    b.putVec4(CLIP.x / CLIP.w * 0.5f + 0.5f, CLIP.y / CLIP.w * 0.5f + 0.5f, 1f, dist);
                } else {
                    b.putVec4(0f, 0f, 0f, dist);
                }
            }
            for (; n < SLOTS; n++) {
                b.putVec4(0f, 0f, 0f, 0f);
            }
            putSlots(b, 3);
        }
        try (RenderPass pass = RenderSystem.getDevice().createCommandEncoder().createRenderPass(() -> "bleachmod big moment",
                main.getColorTextureView(), Optional.empty(), null, OptionalDouble.empty())) {
            pass.setPipeline(compiled);
            RenderSystem.bindDefaultUniforms(pass);
            pass.setUniform("BigMoment", ubo.currentBuffer());
            pass.setUniform("InSampler", capture.getColorTextureView(), RenderSystem.getSamplerCache().getClampToEdge(FilterMode.LINEAR));
            pass.setUniform("DepthSampler", main.getDepthTextureView(), RenderSystem.getSamplerCache().getClampToEdge(FilterMode.NEAREST));
            pass.draw(3, 1, 0, 0);
        }
        ubo.rotate();
    }

    /**
     * This frame's camera-relative place, yaw, pitch, height and radius of every live slot. A riding shape is drawn
     * between its last two ticks: a beam from its tail to the shot (at most {@link VfxTune#CERO_BEAM_MAX} long, along
     * it), a vortex at the charge, facing its aim, smaller in its shooter's own first-person view.
     */
    private static void frameValues(Vec3 cp, float partial) {
        for (int i = 0; i < SLOTS; i++) {
            if (!LIVE[i]) {
                continue;
            }
            double x = X[i], y = Y[i], z = Z[i];
            float yaw = YAW[i], pitch = PITCH[i], height = HEIGHT[i], radius = RADIUS[i];
            VfxInstance o = OWNER[i];
            if (o != null) {
                double hx = PX[i] + (HX[i] - PX[i]) * partial, hy = PY[i] + (HY[i] - PY[i]) * partial, hz = PZ[i] + (HZ[i] - PZ[i]) * partial;
                float dx = DX[i], dy = DY[i], dz = DZ[i];
                if (SHAPE[i] == BEAM) {
                    double vx = hx - x, vy = hy - y, vz = hz - z;
                    double len = Math.sqrt(vx * vx + vy * vy + vz * vz);
                    if (len > 0.05) {
                        dx = (float) (vx / len);
                        dy = (float) (vy / len);
                        dz = (float) (vz / len);
                    }
                    if (OWN[i] && len > 0.05) {
                        // the shooter's own view: the beam leaves from where the charge was held (ahead of the eye and
                        // under the crosshair, square to the aim) and runs up into the head on the crosshair, thinner and
                        // never wider than a small share of the head's distance: the orb at the mouth visibly becomes the
                        // shot going where the player aims, instead of a beam wrapping the camera
                        double gap = Math.min(VfxTune.OWN_BEAM_GAP, len);
                        double ux = -dx * dy, uy = 1.0 - dy * dy, uz = -dz * dy;
                        double ul = Math.sqrt(ux * ux + uy * uy + uz * uz);
                        double drop = ul > 1.0e-4 ? VfxTune.OWN_BEAM_DROP / ul : 0.0;
                        x += dx * gap - ux * drop;
                        y += dy * gap - uy * drop;
                        z += dz * gap - uz * drop;
                        vx = hx - x;
                        vy = hy - y;
                        vz = hz - z;
                        len = Math.max(0.01, Math.sqrt(vx * vx + vy * vy + vz * vz));
                        dx = (float) (vx / len);
                        dy = (float) (vy / len);
                        dz = (float) (vz / len);
                        double ex = hx - cp.x, ey = hy - cp.y, ez = hz - cp.z;
                        float headDist = (float) Math.sqrt(ex * ex + ey * ey + ez * ez);
                        radius = Math.min(radius * VfxTune.OWN_BEAM_RADIUS, headDist * VfxTune.OWN_BEAM_FIT);
                        // and never wider at its near end than a small share of that end's distance (the tail sits 1.8
                        // blocks off; without this cap it read as a pale disc over the bottom of the screen)
                        double tx = x - cp.x, ty = y - cp.y, tz = z - cp.z;
                        radius = Math.min(radius, (float) Math.sqrt(tx * tx + ty * ty + tz * tz) * VfxTune.OWN_BEAM_TAIL_FIT);
                    }
                    if (len > VfxTune.CERO_BEAM_MAX) {
                        x = hx - dx * VfxTune.CERO_BEAM_MAX;
                        y = hy - dy * VfxTune.CERO_BEAM_MAX;
                        z = hz - dz * VfxTune.CERO_BEAM_MAX;
                        len = VfxTune.CERO_BEAM_MAX;
                    }
                    height = (float) len;
                } else {
                    x = hx;
                    y = hy;
                    z = hz;
                    if (SHAPE[i] == VORTEX && OWN[i]) {
                        radius *= VfxTune.OWN_VORTEX;          // held at the mouth, under the crosshair (VfxOwnView)
                    } else if (o.firstPerson && SHAPE[i] == VORTEX) {
                        radius *= VfxTune.CHARGE_VORTEX_FP;
                    }
                }
                float d = (float) Math.sqrt(dx * dx + dy * dy + dz * dz);
                if (d > 1.0e-4f) {
                    yaw = (float) Math.atan2(-dx, dz);
                    pitch = (float) Math.asin(Math.max(-1f, Math.min(1f, dy / d)));
                }
            }
            FX[i] = (float) (x - cp.x);
            FY[i] = (float) (y - cp.y);
            FZ[i] = (float) (z - cp.z);
            FYAW[i] = yaw;
            FPITCH[i] = pitch;
            FHEIGHT[i] = height;
            FRADIUS[i] = radius;
        }
    }

    /** Writes one per-slot array (0 body, 1 rim, 2 shape, 3 extras) for the live slots, padded to {@link #SLOTS}. */
    private static void putSlots(Std140Builder b, int which) {
        int n = 0;
        for (int i = 0; i < SLOTS; i++) {
            if (!LIVE[i]) {
                continue;
            }
            n++;
            switch (which) {
                case 0 -> b.putVec4(r(BODY[i]), g(BODY[i]), bl(BODY[i]), SHAPE[i]);
                case 1 -> b.putVec4(r(RIM[i]), g(RIM[i]), bl(RIM[i]), LENGTH[i]);
                case 2 -> b.putVec4(FRADIUS[i], FHEIGHT[i], FYAW[i], FLAGS[i]);
                // w: 1 if a charge fired, + 2 while the slot rides its effect (the shader fades it on END, not on its length),
                // + 4 when it is seen from its own player's eyes (VfxOwnView)
                default -> b.putVec4(FPITCH[i], LEVEL[i], END[i] < 0 ? -1f : (VfxMesh.clock() - END[i] + VfxMesh.partial()) / 20f,
                        (FIRED[i] ? 1f : 0f) + (OWNER[i] != null ? 2f : 0f) + (OWN[i] ? 4f : 0f));
            }
        }
        for (; n < SLOTS; n++) {
            b.putVec4(0f, 0f, 0f, 0f);
        }
    }

    private static float r(int c) {
        return ((c >> 16) & 255) / 255f;
    }

    private static float g(int c) {
        return ((c >> 8) & 255) / 255f;
    }

    private static float bl(int c) {
        return (c & 255) / 255f;
    }

    private VfxBigMoment() {
    }
}
