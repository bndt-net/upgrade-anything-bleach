package com.bleachmod.entity;

import net.minecraft.sounds.SoundEvent;
import net.neoforged.neoforge.registries.DeferredHolder;

/**
 * Technique one-shots ({@code bleachmod:technique.*}) for the VFX and combat lanes to cue: releases, slashes, Getsuga,
 * ice, fire, petals, chains, stings, missiles, Cero, Shunpo and spiritual pressure. All are the mod's own synthesized
 * files ({@code tools/sounds/synth_sounds.py}, defined in {@code sounds.json} by {@code tools/sounds/build_sounds.py}),
 * each with a subtitle. Registered on {@link CreatureSoundEvents}' register; a client effect can also find one by id in
 * {@code BuiltInRegistries.SOUND_EVENT} as {@code bleachmod:technique.<name>}.
 */
public final class TechniqueSoundEvents {
    /** Shikai release: a reverse swell and rising tone blooming into a chime. */
    public static final DeferredHolder<SoundEvent, SoundEvent> SHIKAI = CreatureSoundEvents.event("technique.shikai");
    /** Bankai release: swell, detonation, wall of wind, hanging low drone. */
    public static final DeferredHolder<SoundEvent, SoundEvent> BANKAI = CreatureSoundEvents.event("technique.bankai");
    /** A sword arc cutting air, with a faint steel ring. */
    public static final DeferredHolder<SoundEvent, SoundEvent> SLASH = CreatureSoundEvents.event("technique.slash");
    public static final DeferredHolder<SoundEvent, SoundEvent> GETSUGA_LAUNCH = CreatureSoundEvents.event("technique.getsuga_launch");
    public static final DeferredHolder<SoundEvent, SoundEvent> GETSUGA_IMPACT = CreatureSoundEvents.event("technique.getsuga_impact");
    public static final DeferredHolder<SoundEvent, SoundEvent> ICE_CRACK = CreatureSoundEvents.event("technique.ice_crack");
    public static final DeferredHolder<SoundEvent, SoundEvent> ICE_FREEZE = CreatureSoundEvents.event("technique.ice_freeze");
    public static final DeferredHolder<SoundEvent, SoundEvent> ICE_SHATTER = CreatureSoundEvents.event("technique.ice_shatter");
    public static final DeferredHolder<SoundEvent, SoundEvent> FLAME_ROAR = CreatureSoundEvents.event("technique.flame_roar");
    public static final DeferredHolder<SoundEvent, SoundEvent> FLAME_WHOOSH = CreatureSoundEvents.event("technique.flame_whoosh");
    /** Senbonzakura: a cloud of thousands of tiny blades. */
    public static final DeferredHolder<SoundEvent, SoundEvent> PETAL_SWARM = CreatureSoundEvents.event("technique.petal_swarm");
    public static final DeferredHolder<SoundEvent, SoundEvent> CHAIN_LASH = CreatureSoundEvents.event("technique.chain_lash");
    public static final DeferredHolder<SoundEvent, SoundEvent> LANCE_EXTEND = CreatureSoundEvents.event("technique.lance_extend");
    public static final DeferredHolder<SoundEvent, SoundEvent> STING_HIT = CreatureSoundEvents.event("technique.sting_hit");
    /** Suzumebachi's Homonka completing: one dark bell toll. */
    public static final DeferredHolder<SoundEvent, SoundEvent> HOMONKA_TOLL = CreatureSoundEvents.event("technique.homonka_toll");
    public static final DeferredHolder<SoundEvent, SoundEvent> MISSILE_LAUNCH = CreatureSoundEvents.event("technique.missile_launch");
    public static final DeferredHolder<SoundEvent, SoundEvent> MISSILE_BLAST = CreatureSoundEvents.event("technique.missile_blast");
    public static final DeferredHolder<SoundEvent, SoundEvent> CERO_CHARGE = CreatureSoundEvents.event("technique.cero_charge");
    public static final DeferredHolder<SoundEvent, SoundEvent> CERO_FIRE = CreatureSoundEvents.event("technique.cero_fire");
    public static final DeferredHolder<SoundEvent, SoundEvent> CERO_IMPACT = CreatureSoundEvents.event("technique.cero_impact");
    /** Shunpo / Sonido: a split-second air "fwip". */
    public static final DeferredHolder<SoundEvent, SoundEvent> SHUNPO = CreatureSoundEvents.event("technique.shunpo");
    public static final DeferredHolder<SoundEvent, SoundEvent> PRESSURE_HEARTBEAT = CreatureSoundEvents.event("technique.pressure_heartbeat");
    public static final DeferredHolder<SoundEvent, SoundEvent> PRESSURE_DRONE = CreatureSoundEvents.event("technique.pressure_drone");

    private TechniqueSoundEvents() {
    }

    /** Loads this class so its holders are on the register before it is attached to the mod bus. */
    static void bootstrap() {
    }
}
