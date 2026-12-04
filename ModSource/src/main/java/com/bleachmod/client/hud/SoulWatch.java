package com.bleachmod.client.hud;

import com.bleachmod.progression.Progression;
import com.bleachmod.progression.SoulData;

import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.util.Util;

/**
 * Watches the local player's synced {@link SoulData} once per client tick and remembers when the form changed.
 * Pure presentation state: nothing here affects gameplay.
 */
public final class SoulWatch {
    /** Last player instance seen; a new one (login, respawn, dimension change) resets the baseline without effects. */
    private static LocalPlayer seen;
    private static int release;
    private static boolean masked;
    /** On a path with forms the HUD names (Soul Reaper, Hollow); becoming one shows the form label. */
    private static boolean soulReaper;

    /** Real-time millis of the last form change, or a long time ago. */
    private static long formChangedAt = Long.MIN_VALUE / 2;
    /** Real-time millis and colour (RGB) of the last vignette pulse. */
    private static long pulseAt = Long.MIN_VALUE / 2;
    private static int pulseRgb = HudStyle.FILL_SEALED_BOTTOM;

    public static void tick() {
        LocalPlayer player = Minecraft.getInstance().player;
        if (player == null) {
            seen = null;
            return;
        }
        SoulData data = Progression.get(player);
        if (player != seen) {
            seen = player;
            release = data.release();
            masked = data.masked();
            soulReaper = hasForms(data);
            return;
        }
        long now = Util.getMillis();
        if (hasForms(data) && !soulReaper) {
            formChangedAt = now;
        }
        soulReaper = hasForms(data);
        if (data.release() != release || data.masked() != masked) {
            boolean maskOn = data.masked() && !masked;
            release = data.release();
            masked = data.masked();
            formChangedAt = now;
            pulseAt = now;
            pulseRgb = maskOn ? HudStyle.PULSE_MASK : HudStyle.pulseFor(release);
        }
    }

    private static boolean hasForms(SoulData data) {
        return data.isSoulReaper() || data.isHollow();
    }

    /** Seconds since the form (release, mask or a Hollow's Resurrección) last changed. */
    public static float sinceFormChange() {
        return (Util.getMillis() - formChangedAt) / 1000f;
    }

    /** Seconds since the last vignette pulse started. */
    public static float sincePulse() {
        return (Util.getMillis() - pulseAt) / 1000f;
    }

    public static int pulseRgb() {
        return pulseRgb;
    }

    private SoulWatch() {
    }
}
