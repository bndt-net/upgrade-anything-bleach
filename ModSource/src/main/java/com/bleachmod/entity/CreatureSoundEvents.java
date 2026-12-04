package com.bleachmod.entity;

import com.bleachmod.BleachMod;

import net.minecraft.core.registries.Registries;
import net.minecraft.sounds.SoundEvent;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;

/**
 * The creatures' own sound events. Each is defined in {@code assets/bleachmod/sounds.json} (written by
 * {@code tools/sounds/build_sounds.py}) with its own subtitle: the Hollow voices, Cero and the big moves use the mod's own
 * synthesized files ({@code tools/sounds/synth_sounds.py}), utility sounds re-pitched vanilla files. The technique
 * one-shots for the VFX and combat lanes are {@link TechniqueSoundEvents}, registered on the same register.
 * Which creature or move plays which event is {@link CreatureSounds}. Variable range: a volume above 1 carries further.
 */
public final class CreatureSoundEvents {
    static final DeferredRegister<SoundEvent> SOUNDS = DeferredRegister.create(Registries.SOUND_EVENT, BleachMod.MODID);

    // Ordinary Hollows
    public static final DeferredHolder<SoundEvent, SoundEvent> HOLLOW_WAIL = event("entity.hollow.wail");
    public static final DeferredHolder<SoundEvent, SoundEvent> HOLLOW_HURT = event("entity.hollow.hurt");
    public static final DeferredHolder<SoundEvent, SoundEvent> HOLLOW_DEATH = event("entity.hollow.death");
    public static final DeferredHolder<SoundEvent, SoundEvent> HOLLOW_ROAR = event("entity.hollow.roar");
    public static final DeferredHolder<SoundEvent, SoundEvent> HOLLOW_BITE = event("entity.hollow.bite");
    public static final DeferredHolder<SoundEvent, SoundEvent> HEXAPODUS_CHITTER = event("entity.hexapodus.chitter");
    public static final DeferredHolder<SoundEvent, SoundEvent> ACIDWIRE_HISS = event("entity.acidwire.hiss");
    public static final DeferredHolder<SoundEvent, SoundEvent> SHRIEKER_SHRIEK = event("entity.shrieker.shriek");
    public static final DeferredHolder<SoundEvent, SoundEvent> GRAND_FISHER_LURE = event("entity.grand_fisher.lure");
    // Menos Grande
    public static final DeferredHolder<SoundEvent, SoundEvent> MENOS_MOAN = event("entity.menos.moan");
    public static final DeferredHolder<SoundEvent, SoundEvent> MENOS_HURT = event("entity.menos.hurt");
    public static final DeferredHolder<SoundEvent, SoundEvent> MENOS_DEATH = event("entity.menos.death");
    public static final DeferredHolder<SoundEvent, SoundEvent> MENOS_STEP = event("entity.menos.step");
    public static final DeferredHolder<SoundEvent, SoundEvent> MENOS_ROAR = event("entity.menos.roar");
    public static final DeferredHolder<SoundEvent, SoundEvent> SAND_RUMBLE = event("entity.sand.rumble");
    // Adjuchas, Vasto Lorde
    public static final DeferredHolder<SoundEvent, SoundEvent> ADJUCHAS_GROWL = event("entity.adjuchas.growl");
    public static final DeferredHolder<SoundEvent, SoundEvent> VASTO_BREATH = event("entity.vasto.breath");
    public static final DeferredHolder<SoundEvent, SoundEvent> VASTO_HURT = event("entity.vasto.hurt");
    public static final DeferredHolder<SoundEvent, SoundEvent> VASTO_DEATH = event("entity.vasto.death");
    public static final DeferredHolder<SoundEvent, SoundEvent> VASTO_ROAR = event("entity.vasto.roar");
    public static final DeferredHolder<SoundEvent, SoundEvent> REIATSU_PRESSURE = event("entity.reiatsu.pressure");
    // Cero, Bala
    public static final DeferredHolder<SoundEvent, SoundEvent> CERO_CHARGE = event("entity.cero.charge");
    public static final DeferredHolder<SoundEvent, SoundEvent> CERO_FIRE = event("entity.cero.fire");
    public static final DeferredHolder<SoundEvent, SoundEvent> BALA_FIRE = event("entity.bala.fire");
    // People
    public static final DeferredHolder<SoundEvent, SoundEvent> NPC_HURT = event("entity.npc.hurt");
    public static final DeferredHolder<SoundEvent, SoundEvent> NPC_DEATH = event("entity.npc.death");
    public static final DeferredHolder<SoundEvent, SoundEvent> NPC_BLADE = event("entity.npc.blade");
    public static final DeferredHolder<SoundEvent, SoundEvent> NPC_BLADE_RING = event("entity.npc.blade_ring");
    public static final DeferredHolder<SoundEvent, SoundEvent> NPC_FLASH_STEP = event("entity.npc.flash_step");
    public static final DeferredHolder<SoundEvent, SoundEvent> TRADER_TRADE = event("entity.trader.trade");
    // Releases
    public static final DeferredHolder<SoundEvent, SoundEvent> RELEASE_SENBONZAKURA = event("entity.release.senbonzakura");
    public static final DeferredHolder<SoundEvent, SoundEvent> RELEASE_HYORINMARU = event("entity.release.hyorinmaru");
    public static final DeferredHolder<SoundEvent, SoundEvent> RELEASE_RYUJIN_JAKKA = event("entity.release.ryujin_jakka");
    public static final DeferredHolder<SoundEvent, SoundEvent> RELEASE_SUZUMEBACHI = event("entity.release.suzumebachi");
    public static final DeferredHolder<SoundEvent, SoundEvent> RELEASE_KENPACHI = event("entity.release.kenpachi");
    public static final DeferredHolder<SoundEvent, SoundEvent> RELEASE_RESURRECCION = event("entity.release.resurreccion");
    // Others
    public static final DeferredHolder<SoundEvent, SoundEvent> KOTOTSU_RUMBLE = event("entity.kototsu.rumble");
    public static final DeferredHolder<SoundEvent, SoundEvent> KOTOTSU_ROAR = event("entity.kototsu.roar");
    public static final DeferredHolder<SoundEvent, SoundEvent> BAWABAWA_HURT = event("entity.bawabawa.hurt");
    public static final DeferredHolder<SoundEvent, SoundEvent> BAWABAWA_DEATH = event("entity.bawabawa.death");
    public static final DeferredHolder<SoundEvent, SoundEvent> JIDANBO_STEP = event("entity.jidanbo.step");
    public static final DeferredHolder<SoundEvent, SoundEvent> PLUS_AMBIENT = event("entity.plus.ambient");
    public static final DeferredHolder<SoundEvent, SoundEvent> PLUS_HURT = event("entity.plus.hurt");
    public static final DeferredHolder<SoundEvent, SoundEvent> MOD_SOUL_CHIRP = event("entity.mod_soul.chirp");
    public static final DeferredHolder<SoundEvent, SoundEvent> MOD_SOUL_HURT = event("entity.mod_soul.hurt");
    public static final DeferredHolder<SoundEvent, SoundEvent> MOD_SOUL_DEATH = event("entity.mod_soul.death");

    private CreatureSoundEvents() {
    }

    static DeferredHolder<SoundEvent, SoundEvent> event(String id) {
        return SOUNDS.register(id, () -> SoundEvent.createVariableRangeEvent(BleachMod.id(id)));
    }

    /** Called from {@link EntityInit#init}. */
    static void init(IEventBus modBus) {
        TechniqueSoundEvents.bootstrap();
        SOUNDS.register(modBus);
    }
}
