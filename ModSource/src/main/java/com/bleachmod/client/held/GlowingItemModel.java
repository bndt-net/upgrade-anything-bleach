package com.bleachmod.client.held;

import com.mojang.math.Transformation;
import com.mojang.serialization.Codec;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import java.util.HashSet;
import java.util.List;
import java.util.Optional;
import java.util.Set;
import net.minecraft.client.color.item.ItemTintSource;
import net.minecraft.client.color.item.ItemTintSources;
import net.minecraft.client.renderer.block.dispatch.BlockModelRotation;
import net.minecraft.client.renderer.item.CuboidItemModelWrapper;
import net.minecraft.client.renderer.item.ItemModel;
import net.minecraft.client.renderer.item.ModelRenderProperties;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.client.resources.model.ModelBaker;
import net.minecraft.client.resources.model.ResolvableModel;
import net.minecraft.client.resources.model.ResolvedModel;
import net.minecraft.client.resources.model.geometry.BakedQuad;
import net.minecraft.client.resources.model.geometry.QuadCollection;
import net.minecraft.client.resources.model.sprite.Material;
import net.minecraft.client.resources.model.sprite.TextureSlots;
import net.minecraft.core.Direction;
import net.minecraft.resources.Identifier;
import org.joml.Matrix4fc;

/**
 * Item model type {@code bleachmod:glowing_model}: an ordinary {@code minecraft:model}, baked the same way, except that
 * the faces drawn with the named texture variables ({@code #fire}, {@code #fx} by default) are drawn through
 * {@link GlowRender} instead of {@code item_cutout}, so they are full-bright from every side.
 * <p>
 * It works from the model as generated: no split model, no marker. A model without those texture variables bakes
 * exactly like {@code minecraft:model}. Faces whose vanilla render type is translucent (partly transparent texture)
 * are left as they are, since the glow type is cutout only.
 * <pre>{"type": "bleachmod:glowing_model", "model": "bleachmod:item/ryujin_jakka_held"}</pre>
 * Optional fields: {@code glow_textures} (list of texture variable names), {@code transformation}, {@code tints}.
 */
public record GlowingItemModel(Identifier model, List<String> glowTextures, Optional<Transformation> transformation,
                               List<ItemTintSource> tints) implements ItemModel.Unbaked {
    public static final List<String> DEFAULT_GLOW_TEXTURES = List.of("fire", "fx");

    public static final MapCodec<GlowingItemModel> MAP_CODEC = RecordCodecBuilder.mapCodec(i -> i.group(
                    Identifier.CODEC.fieldOf("model").forGetter(GlowingItemModel::model),
                    Codec.STRING.listOf().optionalFieldOf("glow_textures", DEFAULT_GLOW_TEXTURES).forGetter(GlowingItemModel::glowTextures),
                    Transformation.EXTENDED_CODEC.optionalFieldOf("transformation").forGetter(GlowingItemModel::transformation),
                    ItemTintSources.CODEC.listOf().optionalFieldOf("tints", List.of()).forGetter(GlowingItemModel::tints))
            .apply(i, GlowingItemModel::new));

    @Override
    public MapCodec<GlowingItemModel> type() {
        return MAP_CODEC;
    }

    @Override
    public void resolveDependencies(ResolvableModel.Resolver resolver) {
        resolver.markDependency(this.model);
    }

    @Override
    public ItemModel bake(ItemModel.BakingContext context, Matrix4fc transformation) {
        // Same steps as CuboidItemModelWrapper.Unbaked.bake, then the glow faces get the glow render type.
        ModelBaker baker = context.blockModelBaker();
        ResolvedModel resolvedModel = baker.getModel(this.model);
        TextureSlots textureSlots = resolvedModel.getTopTextureSlots();
        QuadCollection quads = resolvedModel.bakeTopGeometry(textureSlots, baker, BlockModelRotation.IDENTITY);
        ModelRenderProperties properties = ModelRenderProperties.fromResolvedModel(baker, resolvedModel, textureSlots);
        Matrix4fc modelTransform = Transformation.compose(transformation, this.transformation);
        return new CuboidItemModelWrapper(this.tints, withGlow(quads, glowSprites(textureSlots)), properties, modelTransform);
    }

    /** The sprite ids the glow texture variables point at in this model. */
    private Set<Identifier> glowSprites(TextureSlots slots) {
        Set<Identifier> ids = new HashSet<>();
        for (String name : this.glowTextures) {
            if (name == null || name.isEmpty()) {
                continue;
            }
            Material material = slots.getMaterial(name);
            if (material != null) {
                ids.add(material.sprite());
            }
        }
        return ids;
    }

    private static QuadCollection withGlow(QuadCollection quads, Set<Identifier> glowSprites) {
        if (glowSprites.isEmpty()) {
            return quads;
        }
        QuadCollection.Builder out = new QuadCollection.Builder();
        boolean changed = false;
        for (BakedQuad quad : quads.getQuads(null)) {
            BakedQuad glow = glow(quad, glowSprites);
            changed |= glow != quad;
            out.addUnculledFace(glow);
        }
        for (Direction direction : Direction.values()) {
            for (BakedQuad quad : quads.getQuads(direction)) {
                BakedQuad glow = glow(quad, glowSprites);
                changed |= glow != quad;
                out.addCulledFace(direction, glow);
            }
        }
        return changed ? out.build() : quads;
    }

    /** The quad with the glow render type if it is drawn with a glow sprite; otherwise the quad itself. */
    private static BakedQuad glow(BakedQuad quad, Set<Identifier> glowSprites) {
        BakedQuad.MaterialInfo info = quad.materialInfo();
        if (!glowSprites.contains(info.sprite().contents().name()) || info.itemRenderType().hasBlending()) {
            return quad;
        }
        Identifier atlas = info.sprite().atlasLocation();
        if (!atlas.equals(TextureAtlas.LOCATION_ITEMS) && !atlas.equals(TextureAtlas.LOCATION_BLOCKS)) {
            return quad;
        }
        BakedQuad.MaterialInfo glowInfo = new BakedQuad.MaterialInfo(info.sprite(), info.layer(), GlowRender.cutout(atlas),
                info.itemGlintRenderType(), info.itemGlintSpecialRenderType(), info.tintIndex(), info.shadeDirectionOverride(),
                info.lightEmission(), info.ambientOcclusion());
        return new BakedQuad(quad.position0(), quad.position1(), quad.position2(), quad.position3(),
                quad.packedUV0(), quad.packedUV1(), quad.packedUV2(), quad.packedUV3(),
                quad.direction(), glowInfo, quad.bakedNormals(), quad.bakedColors());
    }
}
