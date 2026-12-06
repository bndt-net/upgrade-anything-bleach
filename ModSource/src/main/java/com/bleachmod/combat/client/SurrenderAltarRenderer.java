package com.bleachmod.combat.client;

import org.jspecify.annotations.Nullable;

import com.bleachmod.BleachMod;
import com.bleachmod.combat.SurrenderAltarBlock;
import com.bleachmod.combat.SurrenderAltarBlockEntity;
import com.geckolib.constant.dataticket.DataTicket;
import com.geckolib.model.DefaultedBlockGeoModel;
import com.geckolib.renderer.GeoBlockRenderer;
import com.geckolib.renderer.base.BoneSnapshots;
import com.geckolib.renderer.base.GeoRenderState;
import com.geckolib.renderer.base.RenderPassInfo;
import com.geckolib.renderer.layer.builtin.AutoGlowingGeoLayer;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;

import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.blockentity.BlockEntityRendererProvider;
import net.minecraft.client.renderer.blockentity.state.BlockEntityRenderState;
import net.minecraft.client.renderer.feature.ModelFeatureRenderer;
import net.minecraft.client.renderer.item.ItemModelResolver;
import net.minecraft.client.renderer.item.ItemStackRenderState;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.LightCoordsUtil;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/**
 * The Altar of Surrender: the sword laid on its rest (its own item model, level along the altar, its flat side to the
 * mat), and, while the shrine is consecrated, the shrine's animated model (torii beam and sigil, shimenawa, circling
 * talismans, the light round the mat) turned to the way the altar faces. The chain of the bond is drawn only while the
 * ritual runs.
 */
public class SurrenderAltarRenderer<R extends BlockEntityRenderState & GeoRenderState> extends GeoBlockRenderer<SurrenderAltarBlockEntity, R> {
    /** The sword sprites run hilt bottom-left to tip top-right: turned this much they lie level (as on the Zanpakuto Stand). */
    private static final float LEVEL_ANGLE = -45f;
    private static final float SWORD_SCALE = 0.75f;
    /** How high above the altar the overlay's light is read (inside the shrine, above the altar). */
    private static final int LIGHT_ABOVE = 1;
    /** The shrine's rotation (0..3), or -1 while it is not consecrated: no overlay then. */
    private static final DataTicket<Integer> ROTATION = DataTicket.create("bleachmod_surrender_shrine_rotation", Integer.class);
    private static final DataTicket<Boolean> RITUAL = DataTicket.create("bleachmod_surrender_ritual", Boolean.class);
    private static final DataTicket<ItemStackRenderState> SWORD = DataTicket.create("bleachmod_surrender_sword", ItemStackRenderState.class);
    private static final DataTicket<Direction> FACING = DataTicket.create("bleachmod_surrender_facing", Direction.class);
    private static final DataTicket<Integer> BLOCK_LIGHT = DataTicket.create("bleachmod_surrender_block_light", Integer.class);

    private final ItemModelResolver itemModelResolver;

    public SurrenderAltarRenderer(BlockEntityRendererProvider.Context context) {
        super(context, new DefaultedBlockGeoModel<>(BleachMod.id("surrender_shrine")));
        this.itemModelResolver = context.itemModelResolver();
        withRenderLayer(new AutoGlowingGeoLayer<>(this));
    }

    @Override
    public void extractRenderState(SurrenderAltarBlockEntity altar, R state, float partialTick, Vec3 cameraPos,
            ModelFeatureRenderer.@Nullable CrumblingOverlay damage) {
        super.extractRenderState(altar, state, partialTick, cameraPos, damage);
        boolean consecrated = altar.getBlockState().getValue(SurrenderAltarBlock.CONSECRATED);
        state.addGeckolibData(ROTATION, consecrated ? altar.rotation() : -1);
        state.addGeckolibData(RITUAL, altar.ritualRunning());
        state.addGeckolibData(FACING, altar.getBlockState().getValue(SurrenderAltarBlock.FACING));
        state.addGeckolibData(BLOCK_LIGHT, state.lightCoords);
        ItemStackRenderState sword = new ItemStackRenderState();
        this.itemModelResolver.updateForTopItem(sword, altar.sword(), ItemDisplayContext.FIXED, altar.getLevel(), null,
                (int) altar.getBlockPos().asLong());
        state.addGeckolibData(SWORD, sword);
        if (altar.getLevel() != null) {
            state.lightCoords = LightCoordsUtil.getLightCoords(altar.getLevel(), altar.getBlockPos().above(LIGHT_ABOVE));
        }
    }

    /** Turns the model, drawn for an altar facing south, the way {@code SurrenderShrine.at} turns the parts. */
    @Override
    public void adjustRenderPose(RenderPassInfo<R> renderPassInfo) {
        int rotation = renderPassInfo.renderState().getOrDefaultGeckolibData(ROTATION, -1);
        if (rotation > 0) {
            renderPassInfo.poseStack().rotateDegrees(Axis.YN, 90f * rotation);
        }
    }

    @Override
    public void adjustModelBonesForRender(RenderPassInfo<R> renderPassInfo, BoneSnapshots snapshots) {
        if (!renderPassInfo.renderState().getOrDefaultGeckolibData(RITUAL, false)) {
            snapshots.get("chain").ifPresent(bone -> bone.skipRender(true));
        }
    }

    @Override
    public void submit(R state, PoseStack poseStack, SubmitNodeCollector collector, CameraRenderState camera) {
        ItemStackRenderState sword = state.getGeckolibData(SWORD);
        if (sword != null && !sword.isEmpty()) {
            Direction facing = state.getOrDefaultGeckolibData(FACING, Direction.NORTH);
            poseStack.pushPose();
            poseStack.translate(0.5f, 0f, 0.5f);
            // Blockstate y-rotation for this facing (north 0, east 90, south 180, west 270), turned the renderer's way.
            poseStack.rotateDegrees(Axis.YP, 180f - facing.toYRot());
            poseStack.translate(0f, (float) SurrenderAltarBlockEntity.SWORD_HEIGHT, 0f);
            poseStack.rotateDegrees(Axis.ZP, LEVEL_ANGLE);
            poseStack.scale(SWORD_SCALE, SWORD_SCALE, SWORD_SCALE);
            sword.submit(poseStack, collector, state.getOrDefaultGeckolibData(BLOCK_LIGHT, state.lightCoords), OverlayTexture.NO_OVERLAY, 0);
            poseStack.popPose();
        }
        if (state.getOrDefaultGeckolibData(ROTATION, -1) >= 0) {
            super.submit(state, poseStack, collector, camera);
        }
    }

    /** The whole 5 x 5 shrine and its ropes, so it is not culled when the altar itself is out of sight. */
    @Override
    public AABB getRenderBoundingBox(SurrenderAltarBlockEntity altar) {
        BlockPos p = altar.getBlockPos();
        return new AABB(p.getX() - 4, p.getY() - 1, p.getZ() - 4, p.getX() + 5, p.getY() + 3, p.getZ() + 5);
    }

    @Override
    public boolean shouldRenderOffScreen() {
        return true;
    }
}
