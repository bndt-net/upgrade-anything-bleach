package com.bleachmod.client.look;

import com.bleachmod.BleachMod;

import net.neoforged.fml.ModList;
import net.neoforged.fml.config.ModConfig;
import net.neoforged.neoforge.common.ModConfigSpec;

/**
 * Client option of the stage look, file {@code config/bleachmod-look-client.toml}. Registered by {@link LookClient}
 * through the mod's container before the client configs are loaded, so no shared init file changes.
 */
public final class LookConfig {
    private static final ModConfigSpec SPEC;
    private static final ModConfigSpec.BooleanValue STAGE_LOOK;

    static {
        ModConfigSpec.Builder b = new ModConfigSpec.Builder();
        STAGE_LOOK = b.comment("Shows a player's path stage on their model as solid pieces (for a Hollow: the mask, the",
                        "Adjuchas horns, claws and tail, the Arrancar's remnant and sheathed blade, the released form).",
                        "Drawing only, on your own screen; turn it off to see plain player models.")
                .translation("bleachmod.configuration.stageLook")
                .define("stageLook", true);
        SPEC = b.build();
    }

    static void register() {
        ModList.get().getModContainerById(BleachMod.MODID)
                .ifPresent(container -> container.registerConfig(ModConfig.Type.CLIENT, SPEC, "bleachmod-look-client.toml"));
    }

    /** True (the default) when stage looks are drawn. */
    public static boolean enabled() {
        return !SPEC.isLoaded() || STAGE_LOOK.getAsBoolean();
    }

    private LookConfig() {
    }
}
