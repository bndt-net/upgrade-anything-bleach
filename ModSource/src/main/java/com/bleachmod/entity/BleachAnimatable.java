package com.bleachmod.entity;

import java.util.List;

import com.geckolib.animatable.GeoEntity;

/**
 * Every GeckoLib mob of this mod: Hollows, the Plus, the Gotei 13 and Las Noches NPCs, the Kototsu.
 * The client renderer reads {@link #modelKey()}; the /test showcase (com.bleachmod.devtest) uses the showcase methods.
 */
public interface BleachAnimatable extends GeoEntity {
    /** Asset id currently drawn (entity id, or {@code <id>_released} for a released Espada). */
    String modelKey();

    /**
     * Showcase mode (server side): freezes behaviour for good and loops {@code animation} on every client.
     * Null or "" returns to the plain idle loop while staying frozen. Espada also take "phase.sealed",
     * "phase.released" (and Ulquiorra "phase.segunda") to switch model.
     */
    void showcase(String animation);

    /** Animation names this mob's model is expected to provide, in display order (plus any "phase.*" commands). */
    List<String> showcaseAnimations();
}
