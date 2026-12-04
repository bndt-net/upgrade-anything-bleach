package com.bleachmod.client.anim;

import org.jspecify.annotations.Nullable;

import com.bleachmod.combat.SealedBladeItem;
import com.bleachmod.combat.ZanpakutoItem;
import com.bleachmod.progression.Progression;
import com.bleachmod.progression.SoulData;

import it.unimi.dsi.fastutil.ints.Int2ObjectOpenHashMap;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;

/**
 * The melee cuts of a released Zanpakuto, the Sealed Blade and Hollow claws: each new swing takes the next of three
 * cuts (diagonal down, horizontal backhand, rising), so a string of swings flows. The arm ({@link PosedPlayerModel})
 * and the swing ribbon ({@code client.vfx.VfxSwing}) both ask here, so they always agree on the cut and its arc.
 */
public final class SwingCuts {
    /** The cuts in order: their pose table rows. */
    private static final String[] ROWS = {"swing_down", "swing_flat", "swing_rise"};
    /** Each cut's arc for the ribbon: the side it starts on (+1 right, -1 left) and the tilt of its plane (degrees). */
    private static final float[] FROM = {1f, -1f, -1f};
    private static final float[] TILT = {35f, 5f, 35f};
    /** Swing progress at which the wind-up frame, the peak and the follow-through are reached. */
    static final float AT_WIND = 0.1f, AT_PEAK = 0.45f, AT_FOLLOW = 0.8f;
    /** Swing progress over which the cut blends in, and from which it blends back out. */
    private static final float BLEND_IN = 0.12f, BLEND_OUT = 0.72f;
    /** Forget players past this many. */
    private static final int MAX_SEEN = 256;

    private record Seen(LivingEntity.@Nullable SwingDescription swing, int count) {
    }

    private static final Int2ObjectOpenHashMap<Seen> SEEN = new Int2ObjectOpenHashMap<>();

    private SwingCuts() {
    }

    /** Whether {@code player}'s main-hand swing is drawn as a cut: a released own Zanpakuto, the Sealed Blade, or a Hollow's bare claws. */
    public static boolean cuts(Player player) {
        ItemStack held = player.getMainHandItem();
        SoulData data = Progression.get(player);
        if (held.getItem() instanceof ZanpakutoItem) {
            return data.release() > 0;
        }
        return held.getItem() instanceof SealedBladeItem || held.isEmpty() && data.isHollow();
    }

    /** Which cut (0 down, 1 flat, 2 rising) {@code player}'s current swing is; counts a new swing the first time it is seen. */
    public static int cut(Player player) {
        LivingEntity.SwingDescription now = player.getCurrentSwing();
        Seen seen = SEEN.get(player.getId());
        if (now != null && (seen == null || seen.swing() != now)) {
            if (SEEN.size() > MAX_SEEN) {
                SEEN.clear();
            }
            seen = new Seen(now, seen == null ? 0 : seen.count() + 1);
            SEEN.put(player.getId(), seen);
        }
        return seen == null ? 0 : Math.floorMod(seen.count(), ROWS.length);
    }

    /** The side cut {@code cut}'s blade tip starts on: +1 the right, -1 the left. */
    public static float arcFrom(int cut) {
        return FROM[Math.floorMod(cut, FROM.length)];
    }

    /** The tilt of cut {@code cut}'s plane above the horizontal, degrees. */
    public static float arcTilt(int cut) {
        return TILT[Math.floorMod(cut, TILT.length)];
    }

    /**
     * How far along its arc the blade tip is (0 start, 1 end) at swing progress {@code progress}: still at the start
     * through the wind-up, across the front at the peak, at the end by the follow-through, as the arm moves.
     */
    public static float arcAt(float progress) {
        float u = (progress - AT_WIND) / (AT_FOLLOW - AT_WIND);
        return PoseTracks.smooth(u);
    }

    /** The cut's pose for this frame, or null when the swing is not one of these cuts. */
    static @Nullable PoseSample sample(Player player, LivingEntity.@Nullable SwingDescription swing, float progress) {
        if (swing == null || swing.hand() != InteractionHand.MAIN_HAND || progress <= 0f || progress >= 1f || !cuts(player)) {
            return null;
        }
        PoseTable.Row row = PoseTable.get(ROWS[cut(player)]);
        if (row == null) {
            return null;
        }
        float[] v = new float[PoseTable.SIZE];
        float[] a, b;
        float e;
        if (progress < AT_WIND) {
            a = row.windUp();
            b = row.windUp();
            e = 0f;
        } else if (progress < AT_PEAK) {
            a = row.windUp();
            b = row.peak();
            e = PoseTracks.backOut((progress - AT_WIND) / (AT_PEAK - AT_WIND));
        } else {
            a = row.peak();
            b = row.through();
            e = PoseTracks.smooth((progress - AT_PEAK) / (AT_FOLLOW - AT_PEAK));
        }
        for (int i = 0; i < PoseTable.SIZE; i++) {
            v[i] = a[i] + (b[i] - a[i]) * e;
        }
        float weight = progress < BLEND_IN ? PoseTracks.smooth(progress / BLEND_IN)
                : progress > BLEND_OUT ? 1f - PoseTracks.smooth((progress - BLEND_OUT) / (1f - BLEND_OUT)) : 1f;
        return new PoseSample(v, weight, true);
    }

    static void clear() {
        SEEN.clear();
    }
}
