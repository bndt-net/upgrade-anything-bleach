package com.bleachmod.vfx;

import java.util.function.Supplier;

import com.bleachmod.BleachMod;

import net.minecraft.core.particles.ParticleType;
import net.minecraft.core.particles.SimpleParticleType;
import net.minecraft.core.registries.Registries;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;

/**
 * The VFX lane's particle types. Each one is a sprite family drawn by {@code tools/vfx/draw_particles.py}
 * (the json in {@code assets/bleachmod/particles/} lists its frames). Behaviour is configured on the client per spawn,
 * so the server never sends these: it sends a {@link VfxPayload} and the client builds the effect.
 */
public final class VfxParticles {
    static final DeferredRegister<ParticleType<?>> REGISTER = DeferredRegister.create(Registries.PARTICLE_TYPE, BleachMod.MODID);

    /** Reiatsu flame tongue, 4 frames by age. Tintable. */
    public static final Supplier<SimpleParticleType> WISP = simple("wisp");
    /** Reishi mote: glow, dot, twinkle (3 frames, picked per spawn). Tintable. */
    public static final Supplier<SimpleParticleType> MOTE = simple("mote");
    /** Slash / Getsuga crescent, 3 frames by age (thick to broken). Tintable. */
    public static final Supplier<SimpleParticleType> CRESCENT = simple("crescent");
    /** Flat shockwave ring: thick (0) or thin (1). Tintable. */
    public static final Supplier<SimpleParticleType> RING = simple("ring");
    /** Hollow-mask shard, 4 shapes. Own colours. */
    public static final Supplier<SimpleParticleType> SHARD = simple("shard");
    /** Ember, 3 frames by age (hot to dim). Tintable. */
    public static final Supplier<SimpleParticleType> EMBER = simple("ember");
    /** Spark streak pointing up (long, short). Tintable. */
    public static final Supplier<SimpleParticleType> SPARK = simple("spark");
    /** Dust puff, 4 frames by age. Tintable. */
    public static final Supplier<SimpleParticleType> DUST = simple("dust");
    /** Light streak: tiling column segment (0) or tapered line (1). Tintable. */
    public static final Supplier<SimpleParticleType> STREAK = simple("streak");
    /** Hell Butterfly, 2-frame flap. Own colours. */
    public static final Supplier<SimpleParticleType> BUTTERFLY = simple("butterfly");
    /** Garganta tear, 3 frames (thin to wide). Own colours. */
    public static final Supplier<SimpleParticleType> RIFT = simple("rift");
    /** Soft round glow. Tintable. */
    public static final Supplier<SimpleParticleType> GLOW = simple("glow");
    /** Senkaimon paper-door light panel. Tintable. */
    public static final Supplier<SimpleParticleType> SHOJI = simple("shoji");
    /** Katana flare. Tintable. */
    public static final Supplier<SimpleParticleType> SWORD = simple("sword");
    /** Shunpo afterimage figure. Tintable. */
    public static final Supplier<SimpleParticleType> SILHOUETTE = simple("silhouette");
    // ---- pass 2 sprite families (tools/vfx/draw_particles.py)
    /** Sakura petal, 4 tumbling poses. Tintable (drawn near white with a pale-pink base). */
    public static final Supplier<SimpleParticleType> PETAL = simple("petal");
    /** Ice crystal / frost flake, 4 shapes. Tintable. */
    public static final Supplier<SimpleParticleType> FLAKE = simple("flake");
    /** Fire tongue flipbook, 6 frames by age, eroding at the end. Tintable (white-hot core drawn brighter). */
    public static final Supplier<SimpleParticleType> FLAME = simple("flame");
    /** Lightning zigzag, 3 shapes. Tintable. */
    public static final Supplier<SimpleParticleType> BOLT = simple("bolt");
    /** Star-shaped impact burst flipbook, 5 frames by age (hot star to eroded spikes). Tintable. */
    public static final Supplier<SimpleParticleType> BURST = simple("burst");
    /** Wing: 0 Quincy light wing, 1 ice-dragon wing (right wings, mirrored by flip), 2 ice tail (root at the top), 3 ice flower. Tintable. */
    public static final Supplier<SimpleParticleType> WING = simple("wing");
    /** Suzumebachi hornet crest (Homonka mark). Tintable. */
    public static final Supplier<SimpleParticleType> CREST = simple("crest");
    /** Name Slip paper burning away, 5 frames by age. Own colours. */
    public static final Supplier<SimpleParticleType> PAPER = simple("paper");
    /** Blut Vene vein web, 2 frames. Tintable. */
    public static final Supplier<SimpleParticleType> VEIN = simple("vein");
    /** Crimson stitch / thread cross, 2 frames. Tintable. */
    public static final Supplier<SimpleParticleType> STITCH = simple("stitch");
    // ---- pass 3
    /** Daiguren Hyorinmaru's right ice wing unfolding, 4 frames (folded .. fully spread; play with an "open" flipbook). Tintable. */
    public static final Supplier<SimpleParticleType> ICEWING = simple("icewing");
    // ---- pass 4
    /** Cherry-blossom petal, slender variant: 8 tumbling poses (face-on, turning, edge-on). Own colours (two pinks, a white glint). */
    public static final Supplier<SimpleParticleType> PETAL2 = simple("petal2");
    /** Standing blades, tip up: 0 giant katana blade, 1 ice spire, 2 hornet stinger, 3 missile, 4 Zangetsu cleaver, 5 needle of light. Tintable. */
    public static final Supplier<SimpleParticleType> BLADE = simple("blade");
    /** Solid pieces: 0 Zabimaru blade segment, 1 bone vertebra, 2 serpent skull, 3 ice dragon head, 4 Quincy cross, 5 armour plate. Tintable. */
    public static final Supplier<SimpleParticleType> SEGMENT = simple("segment");
    // ---- empowered hits
    /** Hit marks, hard-edged: 0 Soul Reaper nick (thin crescent), 1 Quincy five-point cross, 2 Fullbring hexagon ring, 3 Reishi shard (point up). Tintable. */
    public static final Supplier<SimpleParticleType> HITMARK = simple("hitmark");
    // ---- the Hollow path
    /**
     * Hollow marks, hard-edged: 0 claw rake, 1 Bala's four-point star, 2 shoulder plate, 3 forearm blade, 4 half-helm with
     * one horn, 5 chain link, 6 spine ridge, 7-10 the four slices of a standing figure (Sonido). Tintable.
     */
    public static final Supplier<SimpleParticleType> HOLLOWMARK = simple("hollowmark");
    // ---- pass 8: mob and boss attacks
    /**
     * Mob marks, hard-edged: 0 wolf head (facing right, jaws open), 1 a clawed hand (fingers up), 2 a fist, 3 a ring blade
     * (Golondrina), 4 a feather blade (point up), 5 a double crescent axe head, 6 a barbed spear tip (point up), 7 a bat
     * wing (root at the left). Tintable.
     */
    public static final Supplier<SimpleParticleType> MOBMARK = simple("mobmark");
    // ---- pass 12: the Hollow's Acid Spit
    /**
     * Acid, hard-edged and glossy: 0 the gob (head up), 1 a drip (point up), 2 three droplets, 3 a splash star, 4 a ragged
     * corrosive stain, 5 a bubble ring, 6 a spray of drops flung up. Tintable.
     */
    public static final Supplier<SimpleParticleType> ACID = simple("acid");

    private static DeferredHolder<ParticleType<?>, SimpleParticleType> simple(String name) {
        // overrideLimiter = true: these only ever come from deliberate effects with their own budgets.
        return REGISTER.register(name, () -> new SimpleParticleType(true));
    }

    private VfxParticles() {
    }
}
