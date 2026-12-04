package com.bleachmod.client.anim;

import com.bleachmod.BleachMod;

import net.neoforged.fml.ModList;
import net.neoforged.fml.config.ModConfig;
import net.neoforged.neoforge.common.ModConfigSpec;

/**
 * Client option of the pose animations, file {@code config/bleachmod-anim-client.toml}, next to the look and effect
 * options. Registered by {@link AnimClient} before the client configs are loaded.
 */
public final class AnimConfig {
    private static final ModConfigSpec SPEC;
    private static final ModConfigSpec.BooleanValue POSES;

    static {
        ModConfigSpec.Builder b = new ModConfigSpec.Builder();
        POSES = b.comment("Moves players' bodies when they use a Bleach power: the wind-up of a Cero or a Getsuga, the",
                        "Kido hand signs, punches, the Hollow's roar and claws, flash steps, releases, and varied sword cuts.",
                        "Drawing only, on your own screen; turn it off for vanilla arm swings.")
                .translation("bleachmod.configuration.poseAnimations")
                .define("poseAnimations", true);
        SPEC = b.build();
    }

    static void register() {
        ModList.get().getModContainerById(BleachMod.MODID)
                .ifPresent(container -> container.registerConfig(ModConfig.Type.CLIENT, SPEC, "bleachmod-anim-client.toml"));
    }

    /** True (the default) when pose animations are drawn. */
    public static boolean enabled() {
        return !SPEC.isLoaded() || POSES.getAsBoolean();
    }

    private AnimConfig() {
    }
}
