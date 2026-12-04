package com.bleachmod.client.anim;

import org.joml.Matrix3f;
import org.joml.Vector3f;

import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.util.Mth;

/**
 * Puts a {@link PoseSample} on a humanoid model after vanilla has posed it for the frame (walk, look, crouch): the arms
 * are blended from the walk's swing to the pose, the head pitch and the legs get the pose added, then the upper body
 * (torso, head, both arms) is turned about the hips. Every piece drawn on those parts (held items, armour, the stage
 * look, charms) follows, because it is placed from the same parts afterwards.
 */
final class PoseApply {
    /** Share of vanilla's crouch tilt of the torso the posed arms keep (vanilla adds 0.4 to the arms for 0.5). */
    private static final float CROUCH_ARMS = 0.8f;
    /** The head's look is followed by aiming arms up to this far (radians), so a Cero cannot point through the body. */
    private static final float AIM_PITCH = 1.1f, AIM_YAW = 0.9f;
    /** Hips, in the torso's own pixels below its pivot. */
    private static final float HIP = 12f;

    private PoseApply() {
    }

    /** {@code mirror}: the player is left-handed, so the table's right side drives the model's left. */
    static void apply(HumanoidModel<?> m, PoseSample s, boolean mirror) {
        float w = Mth.clamp(s.weight(), 0f, 1f);
        if (w <= 0.001f) {
            return;
        }
        float[] v = s.v();
        float sign = mirror ? -1f : 1f;
        float aim = v[PoseTable.AIM];
        float aimX = Mth.clamp(m.head.xRot, -AIM_PITCH, AIM_PITCH) * aim;
        float aimY = Mth.clamp(m.head.yRot, -AIM_YAW, AIM_YAW) * aim;
        float crouch = m.body.xRot * CROUCH_ARMS;
        ModelPart mainArm = mirror ? m.leftArm : m.rightArm;
        ModelPart offArm = mirror ? m.rightArm : m.leftArm;
        arm(mainArm, v[PoseTable.RAX], v[PoseTable.RAY] * sign, v[PoseTable.RAZ] * sign, aimX + crouch, aimY, w);
        arm(offArm, v[PoseTable.LAX], v[PoseTable.LAY] * sign, v[PoseTable.LAZ] * sign, aimX + crouch, aimY, w);
        m.head.xRot += v[PoseTable.HEAD] * Mth.DEG_TO_RAD * w;
        (mirror ? m.leftLeg : m.rightLeg).xRot += v[PoseTable.RL] * Mth.DEG_TO_RAD * w;
        (mirror ? m.rightLeg : m.leftLeg).xRot += v[PoseTable.LL] * Mth.DEG_TO_RAD * w;
        float pitch = v[PoseTable.PITCH] * Mth.DEG_TO_RAD * w;
        float twist = v[PoseTable.TWIST] * Mth.DEG_TO_RAD * w * sign;
        float roll = v[PoseTable.ROLL] * Mth.DEG_TO_RAD * w * sign;
        if (Math.abs(pitch) + Math.abs(twist) + Math.abs(roll) > 1.0e-4f) {
            upper(m, pitch, twist, roll);
        }
    }

    private static void arm(ModelPart arm, float x, float y, float z, float addX, float addY, float w) {
        arm.xRot = Mth.lerp(w, arm.xRot, x * Mth.DEG_TO_RAD + addX);
        arm.yRot = Mth.lerp(w, arm.yRot, y * Mth.DEG_TO_RAD + addY);
        arm.zRot = Mth.lerp(w, arm.zRot, z * Mth.DEG_TO_RAD);
    }

    /** Turns torso, head and arms about the hips by pitch (x), then twist (y), then roll (z). */
    private static void upper(HumanoidModel<?> m, float pitch, float twist, float roll) {
        Matrix3f r = new Matrix3f().rotationZYX(roll, twist, pitch);
        Vector3f hip = new Matrix3f().rotationZYX(m.body.zRot, m.body.yRot, m.body.xRot)
                .transform(new Vector3f(0f, HIP, 0f)).add(m.body.x, m.body.y, m.body.z);
        Matrix3f part = new Matrix3f();
        Vector3f tmp = new Vector3f();
        for (ModelPart p : new ModelPart[]{m.body, m.head, m.rightArm, m.leftArm}) {
            tmp.set(p.x, p.y, p.z).sub(hip);
            r.transform(tmp).add(hip);
            p.x = tmp.x;
            p.y = tmp.y;
            p.z = tmp.z;
            part.rotationZYX(p.zRot, p.yRot, p.xRot);
            new Matrix3f(r).mul(part).getEulerAnglesZYX(tmp);
            p.xRot = tmp.x;
            p.yRot = tmp.y;
            p.zRot = tmp.z;
        }
    }
}
