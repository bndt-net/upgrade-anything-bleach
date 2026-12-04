package com.bleachmod.client.quest;

import java.util.ArrayList;
import java.util.List;

import org.joml.Matrix4f;
import org.jspecify.annotations.Nullable;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.QuadInstance;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.navigation.ScreenRectangle;
import net.minecraft.client.gui.render.pip.PictureInPictureRenderer;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.block.BlockAndTintGetter;
import net.minecraft.client.renderer.block.BlockStateModelSet;
import net.minecraft.client.renderer.block.dispatch.BlockStateModelPart;
import net.minecraft.client.renderer.chunk.ChunkSectionLayer;
import net.minecraft.client.renderer.rendertype.RenderType;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.client.renderer.state.gui.pip.PictureInPictureRenderState;
import net.minecraft.client.resources.model.geometry.BakedQuad;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.ARGB;
import net.minecraft.util.LightCoordsUtil;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.block.state.BlockState;

/**
 * Draws a {@link BuildScene}'s blocks into a picture for the GUI: each block's own model, shaded by face the way the
 * world shades blocks (top brightest, east and west darkest), and faded by its piece's alpha while it arrives.
 *
 * <p>Blocks are drawn with the moving-block render types (the ones falling blocks and pistons use), whose shading is
 * all in the vertex colour, so the picture looks like the world from any side. A fading block goes to the translucent
 * one whatever its own layer.
 */
public final class BuildSceneRenderer extends PictureInPictureRenderer<BuildSceneRenderer.Shot> {
    /** A block at a place in the scene (block units, may be between cells while it arrives). */
    public record Piece(BlockState state, float x, float y, float z, float alpha) {
    }

    /**
     * One frame of a scene. {@code view} takes scene block coordinates to GUI pixels around the middle of the picture:
     * x right, y down, z into the screen.
     */
    public record Shot(List<Piece> pieces, Matrix4f view, int x0, int y0, int x1, int y1, float scale,
            @Nullable ScreenRectangle scissorArea, @Nullable ScreenRectangle bounds) implements PictureInPictureRenderState {
        public Shot(List<Piece> pieces, Matrix4f view, int x0, int y0, int x1, int y1, @Nullable ScreenRectangle scissorArea) {
            this(pieces, view, x0, y0, x1, y1, 1f, scissorArea, PictureInPictureRenderState.getBounds(x0, y0, x1, y1, scissorArea));
        }
    }

    private static final Direction[] DIRECTIONS = Direction.values();
    private static final long MODEL_SEED = 42L;
    private final RandomSource random = RandomSource.create(MODEL_SEED);

    @Override
    public Class<Shot> getRenderStateClass() {
        return Shot.class;
    }

    @Override
    protected String getTextureLabel() {
        return "bleachmod build scene";
    }

    @Override
    protected float getTranslateY(int height, int guiScale) {
        return height / 2f;
    }

    @Override
    protected void renderToTexture(Shot shot, PoseStack poseStack, SubmitNodeCollector collector) {
        poseStack.pushPose();
        poseStack.mulPose(shot.view());
        BlockStateModelSet models = Minecraft.getInstance().getModelManager().getBlockStateModelSet();
        List<BlockStateModelPart> parts = new ArrayList<>();
        for (Piece piece : shot.pieces()) {
            if (piece.alpha() <= 0.01f) {
                continue;
            }
            parts.clear();
            this.random.setSeed(MODEL_SEED);
            models.get(piece.state()).collectParts(BlockAndTintGetter.EMPTY, BlockPos.ZERO, piece.state(), this.random, parts);
            List<BakedQuad> solid = new ArrayList<>();
            List<BakedQuad> cutout = new ArrayList<>();
            List<BakedQuad> translucent = new ArrayList<>();
            boolean fading = piece.alpha() < 0.995f;
            for (BlockStateModelPart part : parts) {
                for (Direction direction : DIRECTIONS) {
                    sort(part.getQuads(direction), fading, solid, cutout, translucent);
                }
                sort(part.getQuads(null), fading, solid, cutout, translucent);
            }
            poseStack.pushPose();
            poseStack.translate(piece.x(), piece.y(), piece.z());
            float alpha = fading ? piece.alpha() : 1f;
            submit(collector, poseStack, RenderTypes.solidMovingBlock(), solid, alpha);
            submit(collector, poseStack, RenderTypes.cutoutMovingBlock(), cutout, alpha);
            submit(collector, poseStack, RenderTypes.translucentMovingBlock(), translucent, alpha);
            poseStack.popPose();
        }
        poseStack.popPose();
    }

    private static void sort(List<BakedQuad> quads, boolean fading, List<BakedQuad> solid, List<BakedQuad> cutout, List<BakedQuad> translucent) {
        for (BakedQuad quad : quads) {
            ChunkSectionLayer layer = fading ? ChunkSectionLayer.TRANSLUCENT : quad.materialInfo().layer();
            (layer == ChunkSectionLayer.SOLID ? solid : layer == ChunkSectionLayer.CUTOUT ? cutout : translucent).add(quad);
        }
    }

    private static void submit(SubmitNodeCollector collector, PoseStack poseStack, RenderType type, List<BakedQuad> quads, float alpha) {
        if (quads.isEmpty()) {
            return;
        }
        collector.submitCustomGeometry(poseStack, type, (pose, buffer) -> {
            QuadInstance instance = new QuadInstance();
            instance.setLightCoords(LightCoordsUtil.FULL_BRIGHT);
            for (BakedQuad quad : quads) {
                float shade = quad.materialInfo().lightEmission() > 0 ? 1f : shade(quad.direction());
                instance.setColor(ARGB.colorFromFloat(alpha, shade, shade, shade));
                buffer.putBakedQuad(pose, quad, instance);
            }
        });
    }

    /** The world's own face shading. */
    private static float shade(Direction direction) {
        return switch (direction) {
            case UP -> 1f;
            case DOWN -> 0.5f;
            case NORTH, SOUTH -> 0.8f;
            case EAST, WEST -> 0.6f;
        };
    }
}
