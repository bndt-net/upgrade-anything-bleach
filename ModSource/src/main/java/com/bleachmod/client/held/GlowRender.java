package com.bleachmod.client.held;

import com.bleachmod.BleachMod;
import com.mojang.renderpearl.api.pipeline.ColorTargetState;
import com.mojang.renderpearl.api.pipeline.RenderPipeline;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import net.minecraft.client.renderer.RenderPipelines;
import net.minecraft.client.renderer.rendertype.RenderSetup;
import net.minecraft.client.renderer.rendertype.RenderType;
import net.minecraft.resources.Identifier;
import net.neoforged.neoforge.client.event.RegisterRenderPipelinesEvent;

/**
 * The render type for the glowing parts of held swords (flames, petals, energy edges).
 * <p>
 * Every vanilla item pipeline uses the {@code core/item} shader, which always applies directional (cardinal) shading,
 * so a flame sheet turned away from the light draws at about half brightness even with {@code light_emission: 15}.
 * This pipeline is the vanilla eyes setup ({@code core/entity} with EMISSIVE, NO_OVERLAY and NO_CARDINAL_LIGHTING, the
 * same vertex format as items) made opaque and alpha-cutout like {@code item_cutout}: the texture's own colour at full
 * brightness, depth written, back faces culled, fog still applied.
 */
public final class GlowRender {
    public static final RenderPipeline HELD_GLOW_CUTOUT = RenderPipeline.builder(
                    RenderPipelines.ENTITY_NO_LIGHTMAP_SNIPPET, RenderPipelines.EYES_SNIPPET)
            .withLocation(BleachMod.id("pipeline/held_glow_cutout"))
            .withShaderDefine("ALPHA_CUTOUT", 0.1F)
            .withColorTargetState(ColorTargetState.DEFAULT)
            .build();

    /** One render type per atlas (items or blocks), made on first use. Model baking may run on worker threads. */
    private static final Map<Identifier, RenderType> BY_ATLAS = new ConcurrentHashMap<>();

    static void registerPipelines(RegisterRenderPipelinesEvent event) {
        event.registerPipeline(HELD_GLOW_CUTOUT);
    }

    /** The glowing cutout render type sampling {@code atlas}. */
    static RenderType cutout(Identifier atlas) {
        return BY_ATLAS.computeIfAbsent(atlas, a -> RenderType.create("bleachmod_held_glow_cutout",
                RenderSetup.builder(HELD_GLOW_CUTOUT)
                        .withTexture("Sampler0", a)
                        .affectsCrumbling()
                        .setOutline(RenderSetup.OutlineProperty.AFFECTS_OUTLINE)
                        .createRenderSetup()));
    }

    private GlowRender() {
    }
}
