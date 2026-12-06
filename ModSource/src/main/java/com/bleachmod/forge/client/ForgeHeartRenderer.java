package com.bleachmod.forge.client;

import org.jspecify.annotations.Nullable;

import com.bleachmod.BleachMod;
import com.bleachmod.forge.ForgeHeartBlock;
import com.bleachmod.forge.ForgeHeartBlockEntity;
import com.geckolib.constant.dataticket.DataTicket;
import com.geckolib.model.DefaultedBlockGeoModel;
import com.geckolib.renderer.GeoBlockRenderer;
import com.geckolib.renderer.base.GeoRenderState;
import com.geckolib.renderer.base.RenderPassInfo;
import com.geckolib.renderer.layer.builtin.AutoGlowingGeoLayer;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;

import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.blockentity.BlockEntityRendererProvider;
import net.minecraft.client.renderer.blockentity.state.BlockEntityRenderState;
import net.minecraft.client.renderer.feature.ModelFeatureRenderer;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.core.BlockPos;
import net.minecraft.util.LightCoordsUtil;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/**
 * The built Great Forge as one animated model (drop hammer, cog winch, soul core, floor seal...), drawn over its blocks
 * while the Heart is kindled and turned to the rotation the forge was built in. The model's origin is the middle of the
 * bottom of the Heart, which sits in the floor, so its light is read a little above the floor instead.
 */
public class ForgeHeartRenderer<R extends BlockEntityRenderState & GeoRenderState> extends GeoBlockRenderer<ForgeHeartBlockEntity, R> {
    /** How high above the Heart the model's light is read (the forge's working space, never inside a block). */
    private static final int LIGHT_ABOVE = 2;
    /** The rotation the forge is built in (0..3), or -1 while it is not kindled: nothing is drawn then. */
    private static final DataTicket<Integer> ROTATION = DataTicket.create("bleachmod_great_forge_rotation", Integer.class);

    public ForgeHeartRenderer(BlockEntityRendererProvider.Context context) {
        super(context, new DefaultedBlockGeoModel<>(BleachMod.id("great_forge")));
        withRenderLayer(new AutoGlowingGeoLayer<>(this));
    }

    @Override
    public void extractRenderState(ForgeHeartBlockEntity heart, R state, float partialTick, Vec3 cameraPos,
            ModelFeatureRenderer.@Nullable CrumblingOverlay damage) {
        super.extractRenderState(heart, state, partialTick, cameraPos, damage);
        state.addGeckolibData(ROTATION, heart.getBlockState().getValue(ForgeHeartBlock.KINDLED) ? heart.builtRotation() : -1);
        if (heart.getLevel() != null) {
            state.lightCoords = LightCoordsUtil.getLightCoords(heart.getLevel(), heart.getBlockPos().above(LIGHT_ABOVE));
        }
    }

    /** Turns the model, drawn with the hearth to the north, the way {@code GreatForge.at} turns the parts. */
    @Override
    public void adjustRenderPose(RenderPassInfo<R> renderPassInfo) {
        int rotation = renderPassInfo.renderState().getOrDefaultGeckolibData(ROTATION, -1);
        if (rotation > 0) {
            renderPassInfo.poseStack().rotateDegrees(Axis.YN, 90f * rotation);
        }
    }

    @Override
    public void submit(R state, PoseStack poseStack, SubmitNodeCollector collector, CameraRenderState camera) {
        if (state.getOrDefaultGeckolibData(ROTATION, -1) >= 0) {
            super.submit(state, poseStack, collector, camera);
        }
    }

    /** The whole 7 x 7 forge and its crown, so it is not culled when the Heart itself is out of sight. */
    @Override
    public AABB getRenderBoundingBox(ForgeHeartBlockEntity heart) {
        BlockPos p = heart.getBlockPos();
        return new AABB(p.getX() - 4, p.getY(), p.getZ() - 4, p.getX() + 5, p.getY() + 7, p.getZ() + 5);
    }

    @Override
    public boolean shouldRenderOffScreen() {
        return true;
    }
}
