package com.bleachmod.client.anim;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;

import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.HumanoidArm;
import net.neoforged.neoforge.client.event.RenderHandEvent;

/**
 * First person: the body is not drawn, so the pose shows as the main hand (with what it holds) moving: raised for an
 * overhead charge, pulled in for a palm, driven forward on the release ({@code fp*} columns of {@link PoseTable}).
 * {@link RenderHandEvent} hands both hands one pose stack without a push between them, so the shift is put on for the
 * main hand and taken off again when the off hand comes. Melee cuts keep vanilla's first-person swing.
 */
final class FirstPersonPose {
    /** Where vanilla holds the main hand in first person (blocks from the eye). */
    private static final float HAND_X = 0.56f, HAND_Y = -0.52f, HAND_Z = -0.72f;
    private static final PoseStack SAVED = new PoseStack();
    private static boolean shifted;

    private FirstPersonPose() {
    }

    static void onHand(RenderHandEvent event) {
        PoseStack stack = event.getPoseStack();
        if (event.getHand() != InteractionHand.MAIN_HAND) {
            if (shifted) {
                stack.last().set(SAVED.last());
                shifted = false;
            }
            return;
        }
        shifted = false;
        LocalPlayer player = Minecraft.getInstance().player;
        if (player == null || !AnimConfig.enabled() || AnimBlock.blocked(player)) {
            return;
        }
        PoseSample s = PoseTracks.sample(player.getId(), player.tickCount + event.getPartialTick());
        if (s == null || s.weight() <= 0.001f) {
            return;
        }
        float w = s.weight();
        float[] v = s.v();
        float side = player.getMainArm() == HumanoidArm.RIGHT ? 1f : -1f;
        SAVED.last().set(stack.last());
        shifted = true;
        stack.translate(side * v[PoseTable.FPX] * w, v[PoseTable.FPY] * w, v[PoseTable.FPZ] * w);
        if (v[PoseTable.FPR] != 0f) {
            // tip about the hand, not the eye (vanilla's resting hand: applyItemArmTransform)
            stack.translate(side * HAND_X, HAND_Y, HAND_Z);
            stack.rotateDegrees(Axis.XP, v[PoseTable.FPR] * w);
            stack.translate(-side * HAND_X, -HAND_Y, -HAND_Z);
        }
    }
}
