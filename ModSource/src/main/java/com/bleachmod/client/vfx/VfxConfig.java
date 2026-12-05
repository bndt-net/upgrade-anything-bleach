package com.bleachmod.client.vfx;

import com.bleachmod.BleachMod;

import net.neoforged.fml.ModList;
import net.neoforged.fml.config.ModConfig;
import net.neoforged.neoforge.common.ModConfigSpec;

/**
 * Client config of the VFX lane, file {@code config/bleachmod-vfx-client.toml}. Registered from the client entry
 * point through the mod's container, so the common entry point needs no change.
 */
public final class VfxConfig {
    private static final ModConfigSpec SPEC;
    private static final ModConfigSpec.BooleanValue REDUCED_MOTION;
    private static final ModConfigSpec.BooleanValue FANCY_GLOW;
    private static final ModConfigSpec.BooleanValue BIG_MOMENTS;
    private static final ModConfigSpec.IntValue SCREEN_EFFECTS;
    private static final ModConfigSpec.IntValue BANKAI_WEATHER;
    private static final ModConfigSpec.BooleanValue ATTACK_LIGHTS;

    /** Set by code (for example an accessibility toggle elsewhere) to force reduced motion regardless of the file. */
    public static volatile boolean reducedMotionOverride;

    static {
        ModConfigSpec.Builder b = new ModConfigSpec.Builder();
        REDUCED_MOTION = b.comment("Turns off camera shake, field-of-view kicks and screen flashes from Bleach effects.")
                .translation("bleachmod.configuration.reducedMotion")
                .define("reducedMotion", false);
        FANCY_GLOW = b.comment("Additive glow for energy effects (Cero, Getsuga, auras, beams, trails). Turn off if a shader pack",
                        "draws Bleach effects wrongly: they then use plain translucent blending.")
                .translation("bleachmod.configuration.fancyGlow")
                .define("fancyGlow", true);
        BIG_MOMENTS = b.comment("Full-screen 'big moment' pass for rare large effects (Bankai, Resurreccion, Cero Oscuras ...): world-anchored",
                        "shapes, terrain shock rings and scene dimming. Skipped automatically under a shader pack. Off: particles only.")
                .translation("bleachmod.configuration.bigMoments")
                .define("bigMoments", true);
        SCREEN_EFFECTS = b.comment("Edge-of-screen treatments from Bleach effects (frost creeping in, petals crossing, flame along the bottom,",
                        "the pressure vignette ...). They stay out of the middle of the view. 0 = off, 1 = subtle, 2 = full.")
                .translation("bleachmod.configuration.screenEffects")
                .defineInRange("screenEffects", 2, 0, 2);
        BANKAI_WEATHER = b.comment("The weather some Bankai bring around their wielder (Senbonzakura's drifting petals and pink haze, Hyorinmaru's",
                        "grey sky, snowfall and cold fog, Shirayuki's white freezing fog, Ryujin Jakka's embers, orange sky and dry air,",
                        "Tensa Zangetsu's black Reiatsu and dark red sky). 0 = off, 1 = light (half), 2 = full.")
                .translation("bleachmod.configuration.bankaiWeather")
                .defineInRange("bankaiWeather", 2, 0, 2);
        ATTACK_LIGHTS = b.comment("Attacks light up the world around them in their colour for a moment (a Cero lighting the ground as it flies,",
                        "an impact, a beam, a charge). One full-screen pass for all of them; skipped automatically under a shader pack.")
                .translation("bleachmod.configuration.attackLights")
                .define("attackLights", true);
        SPEC = b.build();
    }

    static void register() {
        ModList.get().getModContainerById(BleachMod.MODID)
                .ifPresent(container -> container.registerConfig(ModConfig.Type.CLIENT, SPEC, "bleachmod-vfx-client.toml"));
    }

    public static boolean reducedMotion() {
        return reducedMotionOverride || (SPEC.isLoaded() && REDUCED_MOTION.getAsBoolean());
    }

    /** Additive glow on (default). Off: glow particles and meshes fall back to the vanilla translucent blend. */
    public static boolean fancyGlow() {
        return !SPEC.isLoaded() || FANCY_GLOW.getAsBoolean();
    }

    /** The full-screen big-moment pass is wanted (default); {@link VfxBigMoment} also checks for shader packs. */
    public static boolean bigMoments() {
        return !SPEC.isLoaded() || BIG_MOMENTS.getAsBoolean();
    }

    /** Edge-of-screen treatments: 0 off, 1 subtle, 2 full (default). */
    public static int screenEffects() {
        return SPEC.isLoaded() ? SCREEN_EFFECTS.getAsInt() : 2;
    }

    /** Ambient Bankai weather ({@link VfxAmbient}): 0 off, 1 light, 2 full (default). */
    public static int bankaiWeather() {
        return SPEC.isLoaded() ? BANKAI_WEATHER.getAsInt() : 2;
    }

    /** Pass 9: attack lights ({@link VfxLight}) are wanted (default); it also checks for shader packs. */
    public static boolean attackLights() {
        return !SPEC.isLoaded() || ATTACK_LIGHTS.getAsBoolean();
    }

    private VfxConfig() {
    }
}
