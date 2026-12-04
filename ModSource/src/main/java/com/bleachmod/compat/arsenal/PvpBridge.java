package com.bleachmod.compat.arsenal;

import com.bleachmod.core.SpiritPressure;
import com.upgradearsenal.Pvp;

/**
 * Makes the mod's PvP side effects that deal no damage (spiritual pressure Slowness, Gritz holds) follow Upgrade
 * Arsenal's opt-in rule: both players must have turned PvP on ({@code Pvp.both}). Damage needs nothing here,
 * since Upgrade Arsenal already cancels a hit between players who have not both opted in.
 *
 * <p>Loads {@code com.upgradearsenal.Pvp} (present in 1.4.1 and later): call {@link #init()} only after checking that the class
 * exists ({@code Class.forName("com.upgradearsenal.Pvp", false, ...)}), and reference this class from nowhere else.
 */
public final class PvpBridge {
    private PvpBridge() {
    }

    public static void init() {
        SpiritPressure.pvpAllowed = Pvp::both;
    }
}
