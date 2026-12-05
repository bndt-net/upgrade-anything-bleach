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

    /** std140 size of the BigMoment block: mat4 + vec4 + 5 arrays of 4 vec4 (pass 9 added the screen positions). */
    private static final int UBO_SIZE = 64 + 16 + 5 * SLOTS * 16;

    // slots (single client thread)
    private static final boolean[] LIVE = new boolean[SLOTS];
    private static final double[] X = new double[SLOTS], Y = new double[SLOTS], Z = new double[SLOTS];
    private static final int[] START = new int[SLOTS], SHAPE = new int[SLOTS], BODY = new int[SLOTS], RIM = new int[SLOTS], FLAGS = new int[SLOTS];
    private static final float[] LENGTH = new float[SLOTS], RADIUS = new float[SLOTS], HEIGHT = new float[SLOTS], YAW = new float[SLOTS];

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
        boolean ok = add(e.x, e.y + lift * e.scale, e.z, e.hasDir() ? (float) Math.atan2(-e.dx, e.dz) : 0f, shape, body, rim, seconds, radius, height,
                flags);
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
        if (!enabled()) {
            return false;
        }
        for (int i = 0; i < SLOTS; i++) {
            if (!LIVE[i]) {
                LIVE[i] = true;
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
                return true;
            }
        }
        // all slots busy: this one plays its particle layers only
        return false;
    }

    /** Frees finished slots; once a tick. */
    static void tick() {
        int now = VfxMesh.clock();
        for (int i = 0; i < SLOTS; i++) {
            if (LIVE[i] && (now - START[i]) / 20f > LENGTH[i]) {
                LIVE[i] = false;
            }
        }
    }

    static void clear() {
        for (int i = 0; i < SLOTS; i++) {
            LIVE[i] = false;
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
                    b.putVec4((float) (X[i] - cp.x), (float) (Y[i] - cp.y), (float) (Z[i] - cp.z), (now - START[i] + partial) / 20f);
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
                float rx = (float) (X[i] - cp.x), ry = (float) (Y[i] - cp.y), rz = (float) (Z[i] - cp.z);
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

    /** Writes one per-slot array (0 body, 1 rim, 2 shape) for the live slots, padded to {@link #SLOTS}. */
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
                default -> b.putVec4(RADIUS[i], HEIGHT[i], YAW[i], FLAGS[i]);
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
