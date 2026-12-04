package com.bleachmod.forge.client;

import org.jspecify.annotations.Nullable;

import com.bleachmod.forge.StationBlockEntity;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;

import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.blockentity.BlockEntityRenderer;
import net.minecraft.client.renderer.blockentity.BlockEntityRendererProvider;
import net.minecraft.client.renderer.blockentity.state.BlockEntityRenderState;
import net.minecraft.client.renderer.feature.ModelFeatureRenderer;
import net.minecraft.client.renderer.item.ItemModelResolver;
import net.minecraft.client.renderer.item.ItemStackRenderState;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.util.LightCoordsUtil;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.phys.Vec3;

/**
 * Draws the workpiece lying flat on a Soul Forge or Forge Anvil with its own item model. A glowing piece is drawn full
 * bright (its item also shimmers, see {@code WorkpieceItem#isFoil}).
 */
public class PieceRenderer<T extends StationBlockEntity> implements BlockEntityRenderer<T, PieceRenderer.State> {
    private static final float SCALE = 0.5f;

    private final ItemModelResolver itemModelResolver;

    public PieceRenderer(BlockEntityRendererProvider.Context context) {
        this.itemModelResolver = context.itemModelResolver();
    }

    public static class State extends BlockEntityRenderState {
        public final ItemStackRenderState item = new ItemStackRenderState();
        public boolean glowing;
        public float height;
    }

    @Override
    public State createRenderState() {
        return new State();
    }

    @Override
    public void extractRenderState(T station, State state, float partialTicks, Vec3 cameraPosition,
            ModelFeatureRenderer.@Nullable CrumblingOverlay breakProgress) {
        BlockEntityRenderer.super.extractRenderState(station, state, partialTicks, cameraPosition, breakProgress);
        state.glowing = station.pieceGlowing();
        state.height = station.pieceHeight();
        this.itemModelResolver.updateForTopItem(state.item, station.piece(), ItemDisplayContext.FIXED, station.getLevel(), null,
                (int) station.getBlockPos().asLong());
    }

    @Override
    public void submit(State state, PoseStack poseStack, SubmitNodeCollector collector, CameraRenderState camera) {
        if (state.item.isEmpty()) {
            return;
        }
        poseStack.pushPose();
        poseStack.translate(0.5f, state.height + 0.02f, 0.5f);
        poseStack.rotateDegrees(Axis.XP, 90f);
        poseStack.scale(SCALE, SCALE, SCALE);
        int light = state.glowing ? LightCoordsUtil.FULL_BRIGHT : state.lightCoords;
        state.item.submit(poseStack, collector, light, OverlayTexture.NO_OVERLAY, 0);
        poseStack.popPose();
    }
}
