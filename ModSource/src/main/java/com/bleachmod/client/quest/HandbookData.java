package com.bleachmod.client.quest;

import java.io.Reader;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

import com.bleachmod.BleachMod;
import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;

import net.minecraft.client.Minecraft;
import net.minecraft.resources.Identifier;

/**
 * Generated handbook data read from the mod's own assets (never another mod's):
 * <ul>
 * <li>{@code handbook/lore.json} (tools/books/build_books.py): the history books and journals, their group and page
 * count; the texts are lang keys {@code lore.bleachmod.<id>.title | author | page<n>}.</li>
 * <li>{@code handbook/index.json} (tools/handbook/build_handbook_index.py): how each item is obtained (recipe, chest,
 * drop, harvest) and each entity's drops.</li>
 * </ul>
 * Read once per book opening; a missing or broken file gives empty data, never a crash.
 */
final class HandbookData {
    record Book(String id, String group, int pages) {
        String key(String part) {
            return "lore.bleachmod." + this.id + "." + part;
        }
    }

    final List<String> groups = new ArrayList<>();
    final List<Book> books = new ArrayList<>();
    final Map<String, List<String>> obtain = new HashMap<>();
    final Map<String, List<String>> drops = new HashMap<>();

    static HandbookData load() {
        HandbookData d = new HandbookData();
        // The files can be replaced by a resource pack: a wrong shape gives empty data, never a crash in the screen.
        try {
            JsonObject lore = read("handbook/lore.json");
            if (lore != null) {
                for (JsonElement g : array(lore, "groups")) {
                    d.groups.add(g.getAsString());
                }
                for (JsonElement e : array(lore, "books")) {
                    JsonObject b = e.getAsJsonObject();
                    d.books.add(new Book(b.get("id").getAsString(), b.get("group").getAsString(), b.get("pages").getAsInt()));
                }
            }
        } catch (RuntimeException e) {
            BleachMod.LOGGER.warn("Handbook lore data has an unexpected shape", e);
            d.groups.clear();
            d.books.clear();
        }
        try {
            JsonObject index = read("handbook/index.json");
            if (index != null) {
                readLists(index, "obtain", d.obtain);
                readLists(index, "drops", d.drops);
            }
        } catch (RuntimeException e) {
            BleachMod.LOGGER.warn("Handbook index data has an unexpected shape", e);
            d.obtain.clear();
            d.drops.clear();
        }
        return d;
    }

    private static void readLists(JsonObject root, String name, Map<String, List<String>> out) {
        if (root.get(name) instanceof JsonObject obj) {
            for (Map.Entry<String, JsonElement> e : obj.entrySet()) {
                List<String> list = new ArrayList<>();
                if (e.getValue() instanceof JsonArray arr) {
                    arr.forEach(v -> list.add(v.getAsString()));
                }
                out.put(e.getKey(), List.copyOf(list));
            }
        }
    }

    private static JsonArray array(JsonObject obj, String name) {
        return obj.get(name) instanceof JsonArray arr ? arr : new JsonArray();
    }

    private static JsonObject read(String path) {
        Identifier id = BleachMod.id(path);
        try (Reader reader = Minecraft.getInstance().getResourceManager().openAsReader(id)) {
            return JsonParser.parseReader(reader).getAsJsonObject();
        } catch (Exception e) {
            BleachMod.LOGGER.warn("Handbook data {} could not be read", id, e);
            return null;
        }
    }
}
