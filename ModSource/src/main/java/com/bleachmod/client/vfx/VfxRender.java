package com.bleachmod.client.vfx;

import com.bleachmod.BleachMod;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.renderpearl.api.pipeline.BlendFunction;
import com.mojang.renderpearl.api.pipeline.ColorTargetState;
import com.mojang.renderpearl.api.pipeline.CompareOp;
import com.mojang.renderpearl.api.pipeline.DepthStencilState;
import com.mojang.renderpearl.api.pipeline.RenderPipeline;
import com.mojang.renderpearl.api.textures.FilterMode;

import net.minecraft.client.particle.SingleQuadParticle;
import net.minecraft.client.renderer.RenderPipelines;
import net.minecraft.client.renderer.oit.OitPipelineSet;
import net.minecraft.client.renderer.rendertype.RenderSetup;
import net.minecraft.client.renderer.rendertype.RenderType;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.resources.Identifier;
import net.neoforged.neoforge.client.event.RegisterRenderPipelinesEvent;

/**
 * The VFX lane's own render pipelines (26.3 RenderPipeline model; see Research/ResearchLibrary.md, VFX section).
 * <ul>
 * <li>Additive particles: a {@link SingleQuadParticle.Layer} on the vanilla particle atlas whose pipeline is the vanilla
 * particle shader with blend (SRC_ALPHA, ONE) and no depth write, plus an OIT set with {@code OIT_ADDITIVE} (the same
 * define vanilla's energy swirl uses) for when order-independent transparency is on.</li>
 * <li>Meshes (ribbons, beams, rings, arcs, decals): two {@link RenderType}s on the mesh sheet with a repeating sampler,
 * one additive and one alpha-blended, both two-sided, drawn through {@code SubmitCustomGeometryEvent}.</li>
 * </ul>
 * Everything uses vanilla shaders ({@code core/particle}); nothing here compiles GLSL of its own.
 */
public final class VfxRender {
    /** The mesh texture sheet, drawn by tools/vfx/draw_particles.py ({@code write_mesh_sheet}). */
    public static final Identifier MESH_SHEET = BleachMod.id("textures/particle/mesh/vfx_sheet.png");

    private static final DepthStencilState TEST_NO_WRITE = new DepthStencilState(CompareOp.GREATER_THAN_OR_EQUAL, false);

    public static final RenderPipeline ADDITIVE_PARTICLE = RenderPipeline.builder(RenderPipelines.PARTICLE_SNIPPET)
            .withLocation(BleachMod.id("pipeline/additive_particle"))
            .withColorTargetState(new ColorTargetState(BlendFunction.LIGHTNING))
            .withDepthStencilState(TEST_NO_WRITE)
            .build();
    public static final OitPipelineSet OIT_ADDITIVE_PARTICLE = OitPipelineSet.builder(BleachMod.id("additive_particle"),
            RenderPipeline.builder(RenderPipelines.OIT_PARTICLE_SNIPPET).withShaderDefine("OIT_ADDITIVE")).build();

    public static final RenderPipeline MESH_ADDITIVE = RenderPipeline.builder(RenderPipelines.PARTICLE_SNIPPET)
            .withLocation(BleachMod.id("pipeline/vfx_mesh_additive"))
            .withColorTargetState(new ColorTargetState(BlendFunction.LIGHTNING))
            .withDepthStencilState(TEST_NO_WRITE)
            .withCull(false)
            .build();
    public static final OitPipelineSet OIT_MESH_ADDITIVE = OitPipelineSet.builder(BleachMod.id("vfx_mesh_additive"),
            RenderPipeline.builder(RenderPipelines.OIT_PARTICLE_SNIPPET).withShaderDefine("OIT_ADDITIVE").withCull(false)).build();

    public static final RenderPipeline MESH_ALPHA = RenderPipeline.builder(RenderPipelines.PARTICLE_SNIPPET)
            .withLocation(BleachMod.id("pipeline/vfx_mesh_alpha"))
            .withColorTargetState(new ColorTargetState(BlendFunction.TRANSLUCENT))
            .withDepthStencilState(TEST_NO_WRITE)
            .withCull(false)
            .build();
    public static final OitPipelineSet OIT_MESH_ALPHA = OitPipelineSet.builder(BleachMod.id("vfx_mesh_alpha"),
            RenderPipeline.builder(RenderPipelines.OIT_PARTICLE_SNIPPET).withCull(false)).build();

    /** Translucent but glowing: the layer {@link BleachParticle} uses for {@code glow} particles when fancyGlow is on. */
    public static final SingleQuadParticle.Layer GLOW_LAYER = new SingleQuadParticle.Layer(true, TextureAtlas.LOCATION_PARTICLES,
            ADDITIVE_PARTICLE, OIT_ADDITIVE_PARTICLE);

    public static final RenderType MESH_ADD = RenderType.create("bleachmod_vfx_mesh_add",
            RenderSetup.builder(MESH_ADDITIVE).withTexture("Sampler0", MESH_SHEET, () -> RenderSystem.getSamplerCache().getRepeat(FilterMode.LINEAR))
                    .useLightmap().setOitPipelines(OIT_MESH_ADDITIVE).createRenderSetup());
    public static final RenderType MESH_BLEND = RenderType.create("bleachmod_vfx_mesh_alpha",
            RenderSetup.builder(MESH_ALPHA).withTexture("Sampler0", MESH_SHEET, () -> RenderSystem.getSamplerCache().getRepeat(FilterMode.LINEAR))
                    .useLightmap().setOitPipelines(OIT_MESH_ALPHA).createRenderSetup());
    /**
     * The spiritual-pressure aura shell ({@link VfxPressure}): its flipbook sheet, drawn by tools/vfx/draw_particles.py
     * ({@code write_aura_sheet}), sampled NEAREST so the hard pixel edges stay hard; additive, or alpha-blended when
     * fancyGlow is off. Same pipelines as the meshes.
     */
    public static final Identifier AURA_SHEET = BleachMod.id("textures/particle/mesh/aura_shell.png");
    public static final RenderType AURA_ADD = RenderType.create("bleachmod_vfx_aura_add",
            RenderSetup.builder(MESH_ADDITIVE).withTexture("Sampler0", AURA_SHEET, () -> RenderSystem.getSamplerCache().getClampToEdge(FilterMode.NEAREST))
                    .useLightmap().setOitPipelines(OIT_MESH_ADDITIVE).createRenderSetup());
    public static final RenderType AURA_BLEND = RenderType.create("bleachmod_vfx_aura_alpha",
            RenderSetup.builder(MESH_ALPHA).withTexture("Sampler0", AURA_SHEET, () -> RenderSystem.getSamplerCache().getClampToEdge(FilterMode.NEAREST))
                    .useLightmap().setOitPipelines(OIT_MESH_ALPHA).createRenderSetup());
    /** Fallback when fancyGlow is off: the mesh's additive parts are drawn alpha-blended instead. */

    static void register(RegisterRenderPipelinesEvent event) {
        event.registerPipeline(ADDITIVE_PARTICLE);
        event.registerOitPipelineSet(OIT_ADDITIVE_PARTICLE);
        event.registerPipeline(MESH_ADDITIVE);
        event.registerOitPipelineSet(OIT_MESH_ADDITIVE);
        event.registerPipeline(MESH_ALPHA);
        event.registerOitPipelineSet(OIT_MESH_ALPHA);
        // Optional: a compile failure must not stop the game loading; VfxBigMoment sees null and turns itself off.
        event.registerOptionalPipeline(VfxBigMoment.PIPELINE);
        // Pass 9: the attack lights, optional the same way (VfxLight turns itself off)
        event.registerOptionalPipeline(VfxLight.PIPELINE);
    }

    /** The layer a glowing particle uses right now. */
    static SingleQuadParticle.Layer glowLayer() {
        return VfxConfig.fancyGlow() ? GLOW_LAYER : SingleQuadParticle.Layer.TRANSLUCENT;
    }

    /** The render type for a mesh's glowing parts right now. */
    static RenderType meshGlow() {
        return VfxConfig.fancyGlow() ? MESH_ADD : MESH_BLEND;
    }

    /** The render type for the pressure aura shell right now. */
    static RenderType auraGlow() {
        return VfxConfig.fancyGlow() ? AURA_ADD : AURA_BLEND;
    }

    private VfxRender() {
    }
}
