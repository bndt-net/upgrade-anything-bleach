package com.bleachmod.client.vfx;

import java.util.Optional;
import java.util.OptionalDouble;

import org.joml.Matrix4f;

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

import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.MappableRingBuffer;
import net.minecraft.client.renderer.RenderPipelines;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.world.phys.Vec3;
import net.neoforged.fml.ModList;
import net.neoforged.neoforge.client.event.RenderLevelStageEvent;

/**
 * Pass 9, tier B: attack lights. Every attack that hits or fires lights the world around it for a moment in its own
 * colour (a tinted call, such as a mob's Cero, in its tint). One full-screen pass for all of them together, over the
 * finished level (shader {@code assets/bleachmod/shaders/post/attack_light.fsh}), wired exactly like
 * {@link VfxBowLight} and {@link VfxBigMoment}: {@code RenderLevelStageEvent.AfterLevel}, a copy of the main colour,
 * the main depth, a uniform buffer written every frame. Nothing is drawn (no copy, no pass) when no light is live.
 * <p>Lights come from an effect graph's {@code light} layer ({@link VfxGraph#MLIGHT}) and have a shape: a point (which
 * can ride a projectile and light the ground under it as it flies), a cone along the effect's heading, a ring that runs
 * out over the ground (area moves), or a line along the reach (beams and thrusts). Each ramps up over {@code grow} ticks
 * (the length of a charge) and fades over {@code life}. Up to {@link #POOL} are kept; the {@link #SLOTS} that matter
 * most to the camera are drawn each frame.
 * <p>Off with the {@code attackLights} option, under Iris or Oculus, or when the pipeline fails to compile; reduced
 * motion lowers the light and the halo.
 */
final class VfxLight {
    static final int SLOTS = 8;
    static final int POOL = 32;
    static final int POINT = 0, CONE = 1, RING = 2, LINE = 3;

    private static final BindGroupLayout LAYOUT = BindGroupLayout.builder()
            .withUniform("InSampler", UniformType.COMBINED_IMAGE_SAMPLER)
            .withUniform("DepthSampler", UniformType.COMBINED_IMAGE_SAMPLER)
            .withUniform("AttackLight", UniformType.UNIFORM_BUFFER)
            .build();
    static final RenderPipeline PIPELINE = RenderPipeline.builder(RenderPipelines.GLOBALS_SNIPPET)
            .withLocation(BleachMod.id("pipeline/attack_light"))
            .withVertexShader("core/screenquad")
            .withFragmentShader(BleachMod.id("post/attack_light"))
            .withBindGroupLayout(LAYOUT)
            .withPrimitiveTopology(PrimitiveTopology.TRIANGLES)
            .withColorTargetState(ColorTargetState.DEFAULT)
            .build();

    /** std140 size of the AttackLight block: mat4 + vec4 + 4 arrays of {@link #SLOTS} vec4. */
    private static final int UBO_SIZE = 64 + 16 + 4 * SLOTS * 16;

    /** One light in the pool (single client thread). */
    private static final class Light {
        boolean live;
        double px, py, pz, x, y, z;
        float dx, dy, dz, length;
        int shape, color;
        float radius, power, halo, span;
        /** Clock tick it started; ramp ticks; fade ticks. */
        int start, grow, life;
        /** Rides this instance's origin while it runs ({@link #offX} .. from it); held at full while a held one runs. */
        VfxInstance owner;
        double offX, offY, offZ;
        boolean hold;
    }

    private static final Light[] LIGHTS = new Light[POOL];
    private static final Light[] PICK = new Light[SLOTS];
    private static final float[] PICK_KEY = new float[SLOTS];

    static {
        for (int i = 0; i < POOL; i++) {
            LIGHTS[i] = new Light();
        }
    }

    private static final Matrix4f INV = new Matrix4f();
    private static TextureTarget capture;
    private static MappableRingBuffer ubo;
    private static boolean broken;
    private static Boolean shaderPack;

    /** Lights may be added and drawn this session (option on, no shader pack, pipeline not failed). */
    static boolean enabled() {
        if (broken || !VfxConfig.attackLights()) {
            return false;
        }
        if (shaderPack == null) {
            ModList mods = ModList.get();
            shaderPack = mods != null && (mods.isLoaded("iris") || mods.isLoaded("oculus"));
        }
        return !shaderPack;
    }

    /**
     * Adds a light. {@code (dx, dy, dz)} is a unit heading (cones, lines), {@code length} the line's length; {@code span}
     * a cone's half-angle in degrees. {@code owner}: the light rides that instance's origin while it runs; with
     * {@code hold} it stays at full strength until the instance ends (a projectile's trail), then fades.
     */
    static void add(double x, double y, double z, float dx, float dy, float dz, float length, int shape, float radius, int color,
                    float power, float halo, float span, int grow, int life, VfxInstance owner, boolean hold) {
        if (!enabled() || power <= 0f || radius <= 0.05f) {
            return;
        }
        Light l = null;
        float weakest = Float.MAX_VALUE;
        Light weak = null;
        int now = VfxMesh.clock();
        for (Light c : LIGHTS) {
            if (!c.live) {
                l = c;
                break;
            }
            float left = strength(c, now, 0f) * c.radius;
            if (left < weakest) {
                weakest = left;
                weak = c;
            }
        }
        if (l == null) {
            l = weak;      // the pool is full: the weakest light left gives way
        }
        if (l == null) {
            return;
        }
        boolean reduced = VfxConfig.reducedMotion();
        l.live = true;
        l.px = l.x = x;
        l.py = l.y = y;
        l.pz = l.z = z;
        l.dx = dx;
        l.dy = dy;
        l.dz = dz;
        l.length = length;
        l.shape = shape;
        l.radius = radius;
        l.color = color & 0xFFFFFF;
        l.power = power * (reduced ? VfxTune.LIGHT_REDUCED : 1f);
        l.halo = halo * (reduced ? 0.5f : 1f);
        l.span = Math.max(5f, Math.min(80f, span));
        l.start = now;
        l.grow = Math.max(1, grow);
        l.life = Math.max(1, life);
        l.owner = owner;
        l.hold = hold && owner != null;
        if (owner != null) {
            l.offX = x - owner.x;
            l.offY = y - owner.y;
            l.offZ = z - owner.z;
        }
    }

    /** 0..1: a quick ramp (squared, so a charge builds) over {@code grow}, then a fade (squared, crisp) over {@code life}. */
    private static float strength(Light l, int now, float partial) {
        float age = now - l.start + partial;
        if (age < l.grow) {
            float a = Math.max(0f, age / l.grow);
            return a * a;
        }
        float f = 1f - (age - l.grow) / l.life;
        return f <= 0f ? 0f : f * f;
    }

    /** Once a tick: moves riding lights with their instance, holds held ones, frees finished ones. */
    static void tick() {
        int now = VfxMesh.clock();
        for (Light l : LIGHTS) {
            if (!l.live) {
                continue;
            }
            l.px = l.x;
            l.py = l.y;
            l.pz = l.z;
            if (l.owner != null) {
                VfxInstance o = l.owner;
                if (VfxTimeline.running(o)) {
                    l.x = o.x + l.offX;
                    l.y = o.y + l.offY;
                    l.z = o.z + l.offZ;
                    if (o.hasDir() && (l.shape == CONE || l.shape == LINE)) {
                        l.dx = o.dx;
                        l.dy = o.dy;
                        l.dz = o.dz;
                    }
                    if (l.hold || o.hold) {             // read each tick: a trail is marked held just after it starts
                        l.start = now - l.grow;      // full while its projectile flies
                    }
                } else {
                    l.owner = null;                  // the shot is gone: fade from where it was
                }
            }
            if (now - l.start > l.grow + l.life) {
                l.live = false;
                l.owner = null;
            }
        }
    }

    static void clear() {
        for (Light l : LIGHTS) {
            l.live = false;
            l.owner = null;
        }
    }

    static int active() {
        int n = 0;
        for (Light l : LIGHTS) {
            n += l.live ? 1 : 0;
        }
        return n;
    }

    /** RenderLevelStageEvent.AfterLevel: one pass for all live lights, nothing when none is live. */
    static void onAfterLevel(RenderLevelStageEvent.AfterLevel event) {
        if (active() == 0 || !enabled()) {
            return;
        }
        try {
            draw(event);
        } catch (RuntimeException ex) {
            broken = true;
            clear();
            BleachMod.LOGGER.warn("Bleach VFX: attack light pass disabled for this session ({})", ex.toString());
        }
    }

    /** Picks the {@link #SLOTS} lights that matter most here (nearest, larger and brighter first); returns how many. */
    private static int pick(Vec3 cp, float partial, int now) {
        int n = 0;
        double cull = VfxTune.CULL_DISTANCE + 16;
        for (Light l : LIGHTS) {
            if (!l.live) {
                continue;
            }
            float s = strength(l, now, partial);
            if (s <= 0.003f) {
                continue;
            }
            double x = l.px + (l.x - l.px) * partial, y = l.py + (l.y - l.py) * partial, z = l.pz + (l.z - l.pz) * partial;
            double d = Math.sqrt((x - cp.x) * (x - cp.x) + (y - cp.y) * (y - cp.y) + (z - cp.z) * (z - cp.z));
            if (l.shape == LINE) {
                d = Math.max(0, d - l.length * 0.5);
            }
            if (d > cull + l.radius) {
                continue;
            }
            float key = (float) Math.max(0, d - l.radius) - 4f * s * l.power;
            if (n < SLOTS) {
                PICK[n] = l;
                PICK_KEY[n] = key;
                n++;
            } else {
                int worst = 0;
                for (int i = 1; i < SLOTS; i++) {
                    if (PICK_KEY[i] > PICK_KEY[worst]) {
                        worst = i;
                    }
                }
                if (key < PICK_KEY[worst]) {
                    PICK[worst] = l;
                    PICK_KEY[worst] = key;
                }
            }
        }
        return n;
    }

    private static void draw(RenderLevelStageEvent.AfterLevel event) {
        CompiledRenderPipeline compiled = RenderSystem.getCompiledPipelineNullable(PIPELINE);
        if (compiled == null) {
            broken = true;
            BleachMod.LOGGER.warn("Bleach VFX: attack light pipeline did not compile; particles only");
            return;
        }
        RenderTarget main = Minecraft.getInstance().gameRenderer.mainRenderTarget();
        if (main.getColorTexture() == null || main.getDepthTextureView() == null) {
            return;
        }
        CameraRenderState cam = event.getLevelRenderState().cameraRenderState;
        Vec3 cp = cam.pos;
        float partial = VfxMesh.partial();
        int now = VfxMesh.clock();
        int count = pick(cp, partial, now);
        if (count == 0) {
            return;
        }
        if (capture == null) {
            capture = new TextureTarget("bleachmod attack light", main.width, main.height, GpuFormat.RGBA8_UNORM, null);
        } else if (capture.width != main.width || capture.height != main.height) {
            capture.resize(main.width, main.height);
        }
        if (ubo == null) {
            ubo = new MappableRingBuffer(() -> "bleachmod attack light", GpuBuffer.USAGE_UNIFORM | GpuBuffer.USAGE_MAP_WRITE, UBO_SIZE);
        }
        capture.copyColorFrom(main);
        INV.set(cam.projectionMatrix).mul(event.getModelViewMatrix()).invert();
        try (GpuBufferSlice.MappedView view = ubo.currentBuffer().map(false, true)) {
            Std140Builder b = Std140Builder.intoBuffer(view.data());
            b.putMat4f(INV);
            b.putVec4(count, RenderSystem.getDevice().getDeviceInfo().isZZeroToOne() ? 1f : 0f, (now + partial) / 20f, 0f);
            // PosRadius: camera-relative position, radius
            for (int i = 0; i < SLOTS; i++) {
                if (i < count) {
                    Light l = PICK[i];
                    b.putVec4((float) (l.px + (l.x - l.px) * partial - cp.x), (float) (l.py + (l.y - l.py) * partial - cp.y),
                            (float) (l.pz + (l.z - l.pz) * partial - cp.z), l.radius);
                } else {
                    b.putVec4(0f, 0f, 0f, 0f);
                }
            }
            // ColorPower: colour, power times the envelope
            for (int i = 0; i < SLOTS; i++) {
                if (i < count) {
                    Light l = PICK[i];
                    int c = l.color;
                    b.putVec4(((c >> 16) & 255) / 255f, ((c >> 8) & 255) / 255f, (c & 255) / 255f, l.power * strength(l, now, partial));
                } else {
                    b.putVec4(0f, 0f, 0f, 0f);
                }
            }
            // DirShape: heading (unit), shape
            for (int i = 0; i < SLOTS; i++) {
                if (i < count) {
                    Light l = PICK[i];
                    b.putVec4(l.dx, l.dy, l.dz, l.shape);
                } else {
                    b.putVec4(0f, 0f, 1f, 0f);
                }
            }
            // Extra: x halo size, y ring progress 0..1, z cos of the cone's half-angle, w line length
            for (int i = 0; i < SLOTS; i++) {
                if (i < count) {
                    Light l = PICK[i];
                    float age = now - l.start + partial;
                    float ring = Math.min(1f, Math.max(0f, age / (l.grow + l.life * 0.6f)));
                    b.putVec4(l.halo, 1f - (1f - ring) * (1f - ring), (float) Math.cos(Math.toRadians(l.span)), l.length);
                } else {
                    b.putVec4(0f, 0f, 1f, 0f);
                }
            }
        }
        try (RenderPass pass = RenderSystem.getDevice().createCommandEncoder().createRenderPass(() -> "bleachmod attack light",
                main.getColorTextureView(), Optional.empty(), null, OptionalDouble.empty())) {
            pass.setPipeline(compiled);
            RenderSystem.bindDefaultUniforms(pass);
            pass.setUniform("AttackLight", ubo.currentBuffer());
            pass.setUniform("InSampler", capture.getColorTextureView(), RenderSystem.getSamplerCache().getClampToEdge(FilterMode.LINEAR));
            pass.setUniform("DepthSampler", main.getDepthTextureView(), RenderSystem.getSamplerCache().getClampToEdge(FilterMode.NEAREST));
            pass.draw(3, 1, 0, 0);
        }
        ubo.rotate();
    }

    private VfxLight() {
    }
}
