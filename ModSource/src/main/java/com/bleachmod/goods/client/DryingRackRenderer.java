package com.bleachmod.goods.client;

import org.jspecify.annotations.Nullable;

import com.bleachmod.goods.DryingRackBlock;
import com.bleachmod.goods.DryingRackBlockEntity;
import com.bleachmod.goods.GoodsStats;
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
 * Draws what hangs on a drying rack: up to four items in a row under the cross bar, each with its own item model, a
 * little turned so the row does not look stamped. The model is drawn for a rack facing north.
 */
public class DryingRackRenderer implements BlockEntityRenderer<DryingRackBlockEntity, DryingRackRenderer.State> {
    /** Hook positions along the bar (x, in 1/16 block), the hanging height and the item scale. */
    private static final float[] HOOK_X = {3.5f, 6.5f, 9.5f, 12.5f};
    private static final float HANG_Y = 9.5f / 16f;
    private static final float SCALE = 0.42f;

    private final ItemModelResolver itemModelResolver;

    public DryingRackRenderer(BlockEntityRendererProvider.Context context) {
        this.itemModelResolver = context.itemModelResolver();
    }

    public static class State extends BlockEntityRenderState {
        public final ItemStackRenderState[] items = new ItemStackRenderState[GoodsStats.RACK_SLOTS];
        public Direction facing = Direction.NORTH;

        public State() {
            for (int i = 0; i < this.items.length; i++) {
                this.items[i] = new ItemStackRenderState();
            }
        }
    }

    @Override
    public State createRenderState() {
        return new State();
    }

    @Override
    public void extractRenderState(DryingRackBlockEntity rack, State state, float partialTicks, Vec3 cameraPosition,
            ModelFeatureRenderer.@Nullable CrumblingOverlay breakProgress) {
        BlockEntityRenderer.super.extractRenderState(rack, state, partialTicks, cameraPosition, breakProgress);
        BlockState block = rack.getBlockState();
        if (block.hasProperty(DryingRackBlock.FACING)) {
            state.facing = block.getValue(DryingRackBlock.FACING);
        }
        int seed = (int) rack.getBlockPos().asLong();
        for (int i = 0; i < state.items.length; i++) {
            this.itemModelResolver.updateForTopItem(state.items[i], rack.item(i), ItemDisplayContext.FIXED, rack.getLevel(), null, seed + i);
        }
    }

    @Override
    public void submit(State state, PoseStack poseStack, SubmitNodeCollector collector, CameraRenderState camera) {
        for (int i = 0; i < state.items.length; i++) {
            ItemStackRenderState item = state.items[i];
            if (item.isEmpty()) {
                continue;
            }
            poseStack.pushPose();
            poseStack.translate(0.5f, 0f, 0.5f);
            poseStack.rotateDegrees(Axis.YP, 180f - state.facing.toYRot());
            poseStack.translate(HOOK_X[i] / 16f - 0.5f, HANG_Y, 0f);
            poseStack.rotateDegrees(Axis.ZP, (i % 2 == 0 ? 6f : -6f));
            poseStack.scale(SCALE, SCALE, SCALE);
            item.submit(poseStack, collector, state.lightCoords, OverlayTexture.NO_OVERLAY, 0);
            poseStack.popPose();
        }
    }
}
