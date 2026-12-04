package com.bleachmod.goods.client;

import org.jspecify.annotations.Nullable;

import com.bleachmod.goods.ZanpakutoStandBlock;
import com.bleachmod.goods.ZanpakutoStandBlockEntity;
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
import net.minecraft.core.Direction;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

/**
 * Draws the sword on a Zanpakuto Stand with the sword's own item model, lying level along the rack (floor: on top of
 * the two uprights; wall: on the two pegs, flat against the wall). Models are drawn for a stand facing north.
 */
public class ZanpakutoStandRenderer implements BlockEntityRenderer<ZanpakutoStandBlockEntity, ZanpakutoStandRenderer.State> {
    /** The sword sprites run hilt bottom-left to tip top-right: turned this much they lie level. */
    private static final float LEVEL_ANGLE = -45f;
    private static final float SCALE = 0.8f;

    private final ItemModelResolver itemModelResolver;

    public ZanpakutoStandRenderer(BlockEntityRendererProvider.Context context) {
        this.itemModelResolver = context.itemModelResolver();
    }

    public static class State extends BlockEntityRenderState {
        public final ItemStackRenderState item = new ItemStackRenderState();
        public Direction facing = Direction.NORTH;
        public boolean wall;
    }

    @Override
    public State createRenderState() {
        return new State();
    }

    @Override
    public void extractRenderState(ZanpakutoStandBlockEntity stand, State state, float partialTicks, Vec3 cameraPosition,
            ModelFeatureRenderer.@Nullable CrumblingOverlay breakProgress) {
        BlockEntityRenderer.super.extractRenderState(stand, state, partialTicks, cameraPosition, breakProgress);
        BlockState block = stand.getBlockState();
        if (block.hasProperty(ZanpakutoStandBlock.FACING)) {
            state.facing = block.getValue(ZanpakutoStandBlock.FACING);
            state.wall = block.getValue(ZanpakutoStandBlock.WALL);
        }
        this.itemModelResolver.updateForTopItem(state.item, stand.sword(), ItemDisplayContext.FIXED, stand.getLevel(), null,
                (int) stand.getBlockPos().asLong());
    }

    @Override
    public void submit(State state, PoseStack poseStack, SubmitNodeCollector collector, CameraRenderState camera) {
        if (state.item.isEmpty()) {
            return;
        }
        poseStack.pushPose();
        poseStack.translate(0.5f, 0f, 0.5f);
        // Blockstate y-rotation for this facing (north 0, east 90, south 180, west 270), turned the renderer's way.
        poseStack.rotateDegrees(Axis.YP, 180f - state.facing.toYRot());
        if (state.wall) {
            poseStack.translate(0f, 7.6f / 16f, 5.5f / 16f);
        } else {
            poseStack.translate(0f, 10.6f / 16f, 0f);
        }
        poseStack.rotateDegrees(Axis.ZP, LEVEL_ANGLE);
        poseStack.scale(SCALE, SCALE, SCALE);
        state.item.submit(poseStack, collector, state.lightCoords, OverlayTexture.NO_OVERLAY, 0);
        poseStack.popPose();
    }
}
