package com.bleachmod.client.anim;

import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.player.PlayerModel;
import net.minecraft.client.renderer.entity.state.AvatarRenderState;
import net.minecraft.world.entity.HumanoidArm;

/**
 * The player model with the Bleach poses on top: vanilla's {@code setupAnim} runs first (so the walk, the look, the
 * crouch and any other mod's changes to {@link PlayerModel} stay), then the pose the render state carries
 * ({@link AnimClient#SAMPLE}) is put on. While a pose or a melee cut draws the arm, vanilla's attack swing is left out.
 * Swapped in for the player renderers' body and armour models by {@link ModelSwap}; built on the same baked parts.
 */
final class PosedPlayerModel extends PlayerModel {
    PosedPlayerModel(ModelPart root, boolean slim) {
        super(root, slim);
    }

    @Override
    public void setupAnim(AvatarRenderState state) {
        super.setupAnim(state);
        PoseSample sample = state.getRenderData(AnimClient.SAMPLE);
        if (sample != null) {
            PoseApply.apply(this, sample, state.mainArm == HumanoidArm.LEFT);
        }
    }

    @Override
    protected void setupAttackAnimation(AvatarRenderState state) {
        PoseSample sample = state.getRenderData(AnimClient.SAMPLE);
        if (sample != null && sample.ownsSwing()) {
            return;
        }
        super.setupAttackAnimation(state);
    }
}
