package com.bleachmod.client.hud;

import com.bleachmod.BleachMod;

import net.neoforged.fml.ModList;
import net.neoforged.fml.config.ModConfig;
import net.neoforged.neoforge.common.ModConfigSpec;

/**
 * Client options of the spiritual pressure readout (Design/Expansion.md section 24), file
 * {@code config/bleachmod-hud-client.toml}, also on the mod's config screen (Mods > Shonen Awakening: Bleach > Config).
 * Drawing only, on your own screen: the server still works out every mark, and pressure still weighs on you with
 * everything here off. Registered from {@code client.HudClient.init} through the mod's container.
 */
public final class HudConfig {
    private static final ModConfigSpec SPEC;
    private static final ModConfigSpec.BooleanValue OVERHEAD_ICONS;
    private static final ModConfigSpec.IntValue OVERHEAD_SIZE;
    private static final ModConfigSpec.IntValue OVERHEAD_RANGE;
    private static final ModConfigSpec.BooleanValue CROSSHAIR_MARKER;
    private static final ModConfigSpec.BooleanValue MARKER_WORDS;
    private static final ModConfigSpec.BooleanValue PRESSED_LINE;
    private static final ModConfigSpec.BooleanValue OVERWHELMING_EDGE;

    static {
        ModConfigSpec.Builder b = new ModConfigSpec.Builder();
        OVERHEAD_ICONS = b.comment("A small icon over each being stronger than you that you can see; its colour says how much stronger",
                        "(yellow Stronger, orange Far stronger, red-orange Crushing, deep red and pulsing Overwhelming).")
                .translation("bleachmod.configuration.pressureOverheadIcons")
                .define("pressureOverheadIcons", true);
        OVERHEAD_SIZE = b.comment("Size of the over-head icons up close, in percent of the full icon. They shrink with distance from there.")
                .translation("bleachmod.configuration.pressureIconSize")
                .defineInRange("pressureIconSize", 75, 25, 100);
        OVERHEAD_RANGE = b.comment("Over-head icons are shown up to this many blocks away (the server marks beings up to 24 blocks away).")
                .translation("bleachmod.configuration.pressureIconRange")
                .defineInRange("pressureIconRange", 24, 4, 24);
        CROSSHAIR_MARKER = b.comment("Under the crosshair: the icon of the stronger being you look at (or of the strongest one hunting you).")
                .translation("bleachmod.configuration.pressureMarker")
                .define("pressureMarker", true);
        MARKER_WORDS = b.comment("The words beside that icon (\"Far stronger than you\"). Off: the icon alone.")
                .translation("bleachmod.configuration.pressureMarkerWords")
                .define("pressureMarkerWords", true);
        PRESSED_LINE = b.comment("The \"Spiritual pressure weighs on you\" line while a stronger being's pressure is slowing you.")
                .translation("bleachmod.configuration.pressurePressedLine")
                .define("pressurePressedLine", true);
        OVERWHELMING_EDGE = b.comment("A thin pulsing red screen edge while an Overwhelming being is within 16 blocks.")
                .translation("bleachmod.configuration.pressureOverwhelmingEdge")
                .define("pressureOverwhelmingEdge", true);
        SPEC = b.build();
    }

    public static void init() {
        ModList.get().getModContainerById(BleachMod.MODID)
                .ifPresent(container -> container.registerConfig(ModConfig.Type.CLIENT, SPEC, "bleachmod-hud-client.toml"));
    }

    public static boolean overheadIcons() {
        return !SPEC.isLoaded() || OVERHEAD_ICONS.getAsBoolean();
    }

    /** Over-head icon size up close, 0.25 .. 1 of the full icon (default 0.75). */
    public static float overheadSize() {
        return (SPEC.isLoaded() ? OVERHEAD_SIZE.getAsInt() : 75) / 100f;
    }

    /** Farthest over-head icon, in blocks (default 24). */
    public static double overheadRange() {
        return SPEC.isLoaded() ? OVERHEAD_RANGE.getAsInt() : 24;
    }

    public static boolean crosshairMarker() {
        return !SPEC.isLoaded() || CROSSHAIR_MARKER.getAsBoolean();
    }

    public static boolean markerWords() {
        return !SPEC.isLoaded() || MARKER_WORDS.getAsBoolean();
    }

    public static boolean pressedLine() {
        return !SPEC.isLoaded() || PRESSED_LINE.getAsBoolean();
    }

    public static boolean overwhelmingEdge() {
        return !SPEC.isLoaded() || OVERWHELMING_EDGE.getAsBoolean();
    }

    private HudConfig() {
    }
}
