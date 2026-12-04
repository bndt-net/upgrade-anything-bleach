package com.bleachmod.client.vfx;

import com.bleachmod.client.anim.SwingCuts;
import com.bleachmod.progression.Progression;

import it.unimi.dsi.fastutil.ints.Int2ObjectMap;
import it.unimi.dsi.fastutil.ints.Int2ObjectOpenHashMap;
import it.unimi.dsi.fastutil.objects.ObjectIterator;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.HumanoidArm;
import net.minecraft.world.phys.Vec3;

/**
 * The swing ribbon: while a player in Shikai or Bankai swings a Zanpakuto (a held stack with a {@code bleachmod:spirit}
 * component), the blade tip is traced as a tapering ribbon in the spirit's colour with a white core and a dark rim.
 * <p>The real hand position is not available to client logic, so the tip is modelled: it travels a tilted half circle
 * in front of the chest along the arc of the swing's cut ({@code client.anim.SwingCuts}: diagonal down, flat backhand,
 * rising, in turn; the arm is posed through the same cuts), driven by the vanilla swing progress
 * ({@code LivingEntity.getSwingAnimation(partial)}), sampled twice a tick; the ribbon smooths the samples with a
 * Catmull-Rom spline and tapers width and alpha toward the tail.
 */
final class VfxSwing {
    private static final class Swing {
        VfxMesh.Ribbon ribbon;
        int stamp;
        float lastProgress;
    }

    private static final Int2ObjectOpenHashMap<Swing> SWINGS = new Int2ObjectOpenHashMap<>();
    private static int clock;

    static void tick(Minecraft mc) {
        ClientLevel level = mc.level;
        if (level == null) {
            clear();
            return;
        }
        clock++;
        Vec3 cam = mc.gameRenderer.mainCamera().position();
        double max = VfxTune.SWING_DISTANCE * VfxTune.SWING_DISTANCE;
        for (AbstractClientPlayer player : level.players()) {
            if (!player.isSwinging() || player.isSpectator() || player.distanceToSqr(cam) > max
                    || Progression.get(player).release() <= 0) {
                continue;
            }
            String spirit = VfxWatch.spirit(player.getMainHandItem());
            if (spirit == null) {
                continue;
            }
            if (mc.player != null && player != mc.player && player.isInvisibleTo(mc.player)) {
                continue;
            }
            Swing s = SWINGS.get(player.getId());
            if (s == null) {
                s = new Swing();
                SWINGS.put(player.getId(), s);
            }
            s.stamp = clock;
            float p0 = player.getSwingAnimation(0f);
            if (s.ribbon == null || !s.ribbon.live || s.ribbon.owner != s || p0 < s.lastProgress) {
                // a new swing: a fresh ribbon (the old one, if any, fades on its own)
                if (s.ribbon != null && s.ribbon.owner == s) {
                    s.ribbon.release();
                }
                int c = VfxTune.spiritColor(spirit);
                if (c < 0) {
                    c = VfxTune.SHIKAI_BLUE;
                }
                s.ribbon = VfxMesh.ribbon(VfxTune.SWING_WIDTH, VfxTune.SWING_POINT_LIFE, c, VfxTune.WHITE, VfxGraph.mix(c, 0, 0.7f),
                        VfxTune.SWING_ALPHA, VfxMesh.BAND_EDGE);
                if (s.ribbon == null) {
                    continue;
                }
                s.ribbon.owner = s;
                s.ribbon.scroll = 0f;
            }
            s.lastProgress = p0;
            int cut = SwingCuts.cut(player);
            sample(s.ribbon, player, p0, cut);
            sample(s.ribbon, player, player.getSwingAnimation(0.5f), cut);
        }
        ObjectIterator<Int2ObjectMap.Entry<Swing>> it = SWINGS.int2ObjectEntrySet().fastIterator();
        while (it.hasNext()) {
            Swing s = it.next().getValue();
            if (s.stamp != clock) {
                if (s.ribbon != null && s.ribbon.owner == s) {
                    s.ribbon.release();
                }
                it.remove();
            }
        }
    }

    /**
     * Pushes the modelled blade tip at swing progress {@code progress} (0..1) of cut {@code cut} ({@link SwingCuts}):
     * the arc starts on the cut's side and crosses the front when the arm reaches its peak, so ribbon and arm agree.
     */
    private static void sample(VfxMesh.Ribbon ribbon, AbstractClientPlayer player, float progress, int cut) {
        float yaw = player.getYRot() * Mth.DEG_TO_RAD;
        float pitch = Mth.clamp(player.getXRot(), -45f, 45f) * Mth.DEG_TO_RAD;
        // forward F (with some pitch), right R (horizontal), up U
        float fx = -Mth.sin(yaw) * Mth.cos(pitch), fy = -Mth.sin(pitch), fz = Mth.cos(yaw) * Mth.cos(pitch);
        float rx = -Mth.cos(yaw), rz = -Mth.sin(yaw);
        // plane axis A: right tilted up by the cut's tilt; the tip goes from (side) * A through F to -(side) * A
        float tilt = SwingCuts.arcTilt(cut) * Mth.DEG_TO_RAD;
        float from = SwingCuts.arcFrom(cut);
        float hand = player.getMainArm() == HumanoidArm.LEFT ? -1f : 1f; // a left hand mirrors left and right only
        float tc = Mth.cos(tilt), ts = Mth.sin(tilt);
        float ax = rx * tc * hand * from, ay = ts * from, az = rz * tc * hand * from;
        float a = SwingCuts.arcAt(progress) * Mth.PI;
        float c = Mth.cos(a), s = Mth.sin(a);
        float reach = VfxTune.SWING_REACH;
        double x = player.getX() + fx * 0.25 + (ax * c + fx * s) * reach;
        double y = player.getEyeY() - 0.45 + fy * 0.25 + (ay * c + fy * s) * reach;
        double z = player.getZ() + fz * 0.25 + (az * c + fz * s) * reach;
        ribbon.push(x, y, z, VfxMesh.clock());
    }

    static void clear() {
        SWINGS.clear();
    }

    static int count() {
        return SWINGS.size();
    }

    private VfxSwing() {
    }
}
