package com.bleachmod.compat.arsenal;

import com.bleachmod.combat.WorldDamage;
import com.upgradearsenal.Protect;
import com.upgradearsenal.Terrain;

/**
 * Makes Cero craters ({@link WorldDamage}) obey Upgrade Arsenal 1.5.0's own terrain rules: its server switch
 * {@code blockDamage} (read through {@code Terrain.enabled()}, which also honours the pack's self-test pause) and
 * {@code Protect.canChange} (boss regions, dungeon sites and their keys).
 *
 * <p>Load this class only when {@code com.upgradearsenal.Protect} exists: Upgrade Arsenal 1.4.1 has {@code Config} and
 * {@code Terrain} but no {@code Protect}. Nothing in the mod refers to this class; {@code ArsenalBridge} calls
 * {@link #init()} behind a {@code Class.forName} guard.
 */
public final class DestructionBridge {
    private DestructionBridge() {
    }

    /** Sets the crater hooks. Safe to call more than once. */
    public static void init() {
        WorldDamage.blockDamageAllowed = Terrain::enabled;
        WorldDamage.canChange = Protect::canChange;
    }
}
