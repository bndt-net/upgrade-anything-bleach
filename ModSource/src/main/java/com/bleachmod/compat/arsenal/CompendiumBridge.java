package com.bleachmod.compat.arsenal;

import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;

import com.bleachmod.BleachMod;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.upgradearsenal.GuideAddons;

/**
 * Bleachmod's pages in Upgrade Arsenal's Grand Compendium: one Bleach chapter among the pack's anime chapters, and the
 * rest (armor, tools, ores and forge, Hollows, bosses, places) in the book's own chapters after its pages; the data names
 * each page's home chapter by id. Hands {@code assets/bleachmod/guide/sources.json} and
 * {@code topics.json} (written by {@code tools/compat/build_compendium.py}) to {@link GuideAddons}, which only exists in an
 * Upgrade Arsenal with the bleach-addons patch ({@code Pack/upgradearsenal/}). {@link ArsenalBridge} calls {@link #init}
 * only after {@code Class.forName("com.upgradearsenal.GuideAddons")} succeeds, so with a stock Upgrade Arsenal this class
 * is never loaded and the book simply has no Bleach pages. Both sides; once.
 */
public final class CompendiumBridge {
    static final String FOLDER = "/assets/" + BleachMod.MODID + "/guide/";

    private static boolean started;

    private CompendiumBridge() {
    }

    public static synchronized void init() {
        if (started) {
            return;
        }
        started = true;
        JsonObject sources = read("sources");
        JsonObject topics = read("topics");
        if (sources == null || topics == null) {
            return;
        }
        GuideAddons.register(BleachMod.MODID, sources, topics);
        BleachMod.LOGGER.info("Upgrade Arsenal bridge: Bleach pages added to the Grand Compendium");
    }

    private static JsonObject read(String name) {
        try (InputStream in = CompendiumBridge.class.getResourceAsStream(FOLDER + name + ".json")) {
            if (in == null) {
                BleachMod.LOGGER.warn("Compendium data {}.json is missing; no Bleach pages in the Grand Compendium", name);
                return null;
            }
            return JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
        } catch (Exception e) {
            BleachMod.LOGGER.warn("Compendium data {}.json could not be read", name, e);
            return null;
        }
    }
}
