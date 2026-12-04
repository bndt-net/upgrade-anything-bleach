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
import net.neoforged.neoforge.client.event.RegisterRenderPipelinesEvent;
import net.neoforged.neoforge.client.event.RenderLevelStageEvent;

/**
 * The Quincy bow's charge light: one full-screen pass over the finished level while a Reishi bow nearby is drawn or has
 * just fired (shader {@code assets/bleachmod/shaders/post/bow_charge.fsh}). It lights the surfaces around each archer
 * blue-white, puts a halo on the bow, and grades the local archer's picture (lift and cool). Wired like
 * {@link VfxBigMoment} (same reasons: {@code RenderLevelStageEvent.AfterLevel}, a copy of the main colour, the main
 * depth, a uniform buffer written every frame).
 * <p>Runs only when the big-moment pass may ({@link VfxConfig#bigMoments()} on, no Iris or Oculus) and the pipeline
 * compiled; otherwise {@link VfxBowCharge} draws its particle light pool and screen tint instead.
 */
public final class VfxBowLight {
    static final int SLOTS = 4;

    private static final BindGroupLayout LAYOUT = BindGroupLayout.builder()
            .withUniform("InSampler", UniformType.COMBINED_IMAGE_SAMPLER)
            .withUniform("DepthSampler", UniformType.COMBINED_IMAGE_SAMPLER)
            .withUniform("BowLight", UniformType.UNIFORM_BUFFER)
            .build();
    static final RenderPipeline PIPELINE = RenderPipeline.builder(RenderPipelines.GLOBALS_SNIPPET)
            .withLocation(BleachMod.id("pipeline/bow_charge"))
            .withVertexShader("core/screenquad")
            .withFragmentShader(BleachMod.id("post/bow_charge"))
            .withBindGroupLayout(LAYOUT)
            .withPrimitiveTopology(PrimitiveTopology.TRIANGLES)
            .withColorTargetState(ColorTargetState.DEFAULT)
            .build();

    /** std140 size of the BowLight block: mat4 + vec4 + 3 arrays of 4 vec4. */
    private static final int UBO_SIZE = 64 + 16 + 3 * SLOTS * 16;

    // the frame's lights, filled by VfxBowCharge.lights (camera-relative positions)
    static final float[] X = new float[SLOTS], Y = new float[SLOTS], Z = new float[SLOTS];
    static final float[] RADIUS = new float[SLOTS], POWER = new float[SLOTS], HALO = new float[SLOTS], HALO_POWER = new float[SLOTS];
    static final int[] COLOR = new int[SLOTS];

    private static final Matrix4f INV = new Matrix4f();
    private static TextureTarget capture;
    private static MappableRingBuffer ubo;
    private static boolean broken;
    private static Boolean shaderPack;

    public static void registerPipelines(RegisterRenderPipelinesEvent event) {
        // optional: a compile failure must not stop the game loading; the charge falls back to particles
        event.registerOptionalPipeline(PIPELINE);
    }

    /** The pass may run this session (config, no shader pack, not failed). */
    static boolean available() {
        if (broken || !VfxConfig.bigMoments()) {
            return false;
        }
        if (shaderPack == null) {
            ModList mods = ModList.get();
            shaderPack = mods != null && (mods.isLoaded("iris") || mods.isLoaded("oculus"));
        }
        return !shaderPack;
    }

    /** RenderLevelStageEvent.AfterLevel: draws the pass when any archer gives light this frame. */
    public static void onAfterLevel(RenderLevelStageEvent.AfterLevel event) {
        if (!available() || !VfxBowCharge.anyLight()) {
            return;
        }
        try {
            draw(event);
        } catch (RuntimeException ex) {
            broken = true;
            BleachMod.LOGGER.warn("Bleach VFX: bow charge light disabled for this session ({})", ex.toString());
        }
    }

    private static void draw(RenderLevelStageEvent.AfterLevel event) {
        CompiledRenderPipeline compiled = RenderSystem.getCompiledPipelineNullable(PIPELINE);
        if (compiled == null) {
            broken = true;
            BleachMod.LOGGER.warn("Bleach VFX: bow charge pipeline did not compile; particles only");
            return;
        }
        RenderTarget main = Minecraft.getInstance().gameRenderer.mainRenderTarget();
        if (main.getColorTexture() == null || main.getDepthTextureView() == null) {
            return;
        }
        CameraRenderState cam = event.getLevelRenderState().cameraRenderState;
        Vec3 cp = cam.pos;
        int count = VfxBowCharge.lights(cp.x, cp.y, cp.z, VfxMesh.partial());
        float grade = VfxBowCharge.localGrade();
        if (count == 0 && grade <= 0.002f) {
            return;
        }
        if (capture == null) {
            capture = new TextureTarget("bleachmod bow charge", main.width, main.height, GpuFormat.RGBA8_UNORM, null);
        } else if (capture.width != main.width || capture.height != main.height) {
            capture.resize(main.width, main.height);
        }
        if (ubo == null) {
            ubo = new MappableRingBuffer(() -> "bleachmod bow charge", GpuBuffer.USAGE_UNIFORM | GpuBuffer.USAGE_MAP_WRITE, UBO_SIZE);
        }
        capture.copyColorFrom(main);
        INV.set(cam.projectionMatrix).mul(event.getModelViewMatrix()).invert();
        float time = (VfxMesh.clock() + VfxMesh.partial()) / 20f;
        try (GpuBufferSlice.MappedView view = ubo.currentBuffer().map(false, true)) {
            Std140Builder b = Std140Builder.intoBuffer(view.data());
            b.putMat4f(INV);
            b.putVec4(count, RenderSystem.getDevice().getDeviceInfo().isZZeroToOne() ? 1f : 0f, time, grade);
            for (int i = 0; i < SLOTS; i++) {
                b.putVec4(X[i], Y[i], Z[i], RADIUS[i]);
            }
            for (int i = 0; i < SLOTS; i++) {
                int c = COLOR[i];
                b.putVec4(((c >> 16) & 255) / 255f, ((c >> 8) & 255) / 255f, (c & 255) / 255f, POWER[i]);
            }
            for (int i = 0; i < SLOTS; i++) {
                b.putVec4(HALO[i], HALO_POWER[i], 0f, 0f);
            }
        }
        try (RenderPass pass = RenderSystem.getDevice().createCommandEncoder().createRenderPass(() -> "bleachmod bow charge",
                main.getColorTextureView(), Optional.empty(), null, OptionalDouble.empty())) {
            pass.setPipeline(compiled);
            RenderSystem.bindDefaultUniforms(pass);
            pass.setUniform("BowLight", ubo.currentBuffer());
            pass.setUniform("InSampler", capture.getColorTextureView(), RenderSystem.getSamplerCache().getClampToEdge(FilterMode.LINEAR));
            pass.setUniform("DepthSampler", main.getDepthTextureView(), RenderSystem.getSamplerCache().getClampToEdge(FilterMode.NEAREST));
            pass.draw(3, 1, 0, 0);
        }
        ubo.rotate();
    }

    private VfxBowLight() {
    }
}
