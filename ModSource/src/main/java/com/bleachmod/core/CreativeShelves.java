package com.bleachmod.core;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.EnumMap;
import java.util.HashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.Set;
import java.util.function.Predicate;

import org.jspecify.annotations.Nullable;

import com.bleachmod.BleachMod;

import net.minecraft.core.Holder;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.HolderSet;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.tags.TagKey;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.CreativeModeTabs;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.SpawnEggItem;
import net.minecraft.world.item.equipment.Equippable;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.BuildCreativeModeTabContentsEvent;

/**
 * Which creative tab each item goes in, and where. Lanes keep calling {@link ModTab#add}; nothing here imports a lane.
 *
 * <p>The {@link #RULES} table is read top to bottom and the first matching rule wins. Most rules name a grouping item
 * tag ({@code bleachmod:armor_sets}, {@code bleachmod:hollow_drops} ...) written by {@code ModSource/tools/gen_tags.py};
 * inside a tag rule items keep the tag's order, inside any other rule their registration order. Rules marked misc are
 * the safety net: an item no tag lists still shows up, at the end of the most fitting tab, and is logged once.
 */
@EventBusSubscriber(modid = BleachMod.MODID)
public final class CreativeShelves {
    /** The mod's tabs, in the order they appear after the vanilla tabs. Icons are item ids. */
    public enum Shelf {
        ZANPAKUTO("zanpakuto", "zangetsu"),
        ARMOUR("armour", "captains_haori"),
        PATHS("paths", "quincy_cross"),
        FORGING("forging", "soul_forge_hammer"),
        KITCHEN("kitchen", "cup_of_green_tea"),
        BUILDING("building", "blue_kawara_tiles"),
        ARTIFACTS("artifacts", "hell_butterfly"),
        SPAWN_EGGS("spawn_eggs", "gillian_spawn_egg");

        public final String id;
        final String icon;

        Shelf(String id, String icon) {
            this.id = id;
            this.icon = icon;
        }
    }

    private record Rule(Shelf shelf, String label, @Nullable TagKey<Item> tag, Predicate<Item> test,
            boolean misc) {
    }

    private static final List<Rule> RULES = new ArrayList<>();

    static {
        // ---- tab                    rule (tag = bleachmod:<name>, written by gen_tags.py)
        group(Shelf.ZANPAKUTO, "zanpakuto");          // Combat's tag: Asauchi, then each sword sealed -> Shikai -> Bankai
        group(Shelf.ZANPAKUTO, "weapons");
        group(Shelf.ZANPAKUTO, "mining_tools");
        group(Shelf.ARMOUR, "armor_sets");            // set by set, head to feet
        group(Shelf.ARMOUR, "trinkets");              // charms, badges, Espada sigils
        group(Shelf.PATHS, "quincy_gear");
        group(Shelf.PATHS, "fullbring_gear");
        // The Hollow path's items (Design/Paths.md "Hollow (Arrancar)"), by id until gen_tags.py has a hollow_gear tag.
        rule(Shelf.PATHS, "hollow path items",
                item -> List.of("broken_chain", "bound_mask", "arrancar_zanpakuto").contains(path(item)), false);
        group(Shelf.FORGING, "forging_materials");    // ore, raw, refined, block per material
        group(Shelf.FORGING, "forge_equipment");
        group(Shelf.FORGING, "forge_workpieces");
        group(Shelf.FORGING, "hollow_drops");
        group(Shelf.KITCHEN, "farming");
        group(Shelf.KITCHEN, "foods");
        group(Shelf.KITCHEN, "teas");
        group(Shelf.KITCHEN, "kitchenware");
        group(Shelf.KITCHEN, "medicine");
        group(Shelf.BUILDING, "building_blocks");
        group(Shelf.BUILDING, "furnishings");
        group(Shelf.ARTIFACTS, "travel");
        group(Shelf.ARTIFACTS, "soul_reaper_tools");
        group(Shelf.ARTIFACTS, "currency");
        group(Shelf.ARTIFACTS, "baits");
        group(Shelf.ARTIFACTS, "relics");
        group(Shelf.ARTIFACTS, "trophies");           // the Hollow mask trophy blocks
        group(Shelf.ARTIFACTS, "dungeon_blocks");
        rule(Shelf.SPAWN_EGGS, "spawn eggs", item -> item instanceof SpawnEggItem, false);

        // ---- misc: in no group yet; filed by what the item is, logged at the first build
        rule(Shelf.ARTIFACTS, "mask trophy", item -> item instanceof BlockItem && path(item).endsWith("_mask"), true);
        rule(Shelf.KITCHEN, "food", item -> item.components().has(DataComponents.FOOD), true);
        rule(Shelf.ARMOUR, "worn", CreativeShelves::isWorn, true);
        rule(Shelf.ZANPAKUTO, "weapon or tool",
                item -> item.components().has(DataComponents.WEAPON) || item.components().has(DataComponents.TOOL), true);
        rule(Shelf.PATHS, "quincy or fullbring id", item -> path(item).matches("(ginto|quincy|fullbring).*"), true);
        rule(Shelf.FORGING, "material id",
                item -> path(item).matches(".*(_ore|_ingot|_billet|_blank|_plate(_\\d)?|_shard|_crystal)|raw_.*"), true);
        rule(Shelf.BUILDING, "block", item -> item instanceof BlockItem, true);
        rule(Shelf.ARTIFACTS, "anything else", item -> true, true);
    }

    /** Vanilla tabs that also list some of the mod's items, the way vanilla-style mods do. Misc items are left out. */
    private static final Map<ResourceKey<CreativeModeTab>, List<String>> VANILLA = Map.of(
            CreativeModeTabs.SPAWN_EGGS, List.of("@spawn_eggs"),
            CreativeModeTabs.FOOD_AND_DRINKS, List.of("@food"),
            CreativeModeTabs.NATURAL_BLOCKS, List.of("c:ores", "minecraft:logs", "minecraft:leaves", "minecraft:saplings"),
            CreativeModeTabs.BUILDING_BLOCKS, List.of("bleachmod:building_blocks", "c:storage_blocks"),
            CreativeModeTabs.INGREDIENTS, List.of("c:raw_materials", "c:ingots", "c:gems", "c:dusts"),
            CreativeModeTabs.TOOLS_AND_UTILITIES, List.of("bleachmod:mining_tools"),
            CreativeModeTabs.COMBAT, List.of("bleachmod:weapons", "bleachmod:armor_sets"));

    private static @Nullable Layout cached;
    private static boolean logged;

    /** The items of one of the mod's tabs, in display order. */
    static List<Item> contents(Shelf shelf, HolderLookup.Provider holders) {
        return layout(holders).byShelf.get(shelf);
    }

    @SubscribeEvent
    static void onBuildContents(BuildCreativeModeTabContentsEvent event) {
        List<String> sources = VANILLA.get(event.getTabKey());
        if (sources == null) {
            return;
        }
        HolderLookup.Provider holders = event.getParameters().holders();
        Layout layout = layout(holders);
        Set<Item> added = new LinkedHashSet<>();
        for (String source : sources) {
            Predicate<Item> test = switch (source) {
                case "@spawn_eggs" -> item -> item instanceof SpawnEggItem;
                case "@food" -> item -> item.components().has(DataComponents.FOOD);
                default -> tagMembers(holders, TagKey.create(Registries.ITEM, Identifier.parse(source)))::containsKey;
            };
            for (Item item : layout.registered) {
                if (!layout.misc.contains(item) && test.test(item)) {
                    added.add(item);
                }
            }
        }
        added.forEach(item -> event.accept(new ItemStack(item), CreativeModeTab.TabVisibility.PARENT_TAB_ONLY));
    }

    // ------------------------------------------------------------------ layout

    private record Layout(HolderLookup.Provider holders, List<Item> registered, Map<Shelf, List<Item>> byShelf, Set<Item> misc) {
    }

    private record Placed(Item item, int rule, int position) {
    }

    private static synchronized Layout layout(HolderLookup.Provider holders) {
        Layout current = cached;
        if (current != null && current.holders == holders && current.registered.size() == ModTab.registeredCount()) {
            return current;
        }
        List<Item> registered = ModTab.registeredItems();
        List<Map<Item, Integer>> tagOrder = new ArrayList<>();
        boolean anyTag = false;
        for (Rule rule : RULES) {
            Map<Item, Integer> members = rule.tag == null ? Map.of() : tagMembers(holders, rule.tag);
            anyTag |= !members.isEmpty();
            tagOrder.add(members);
        }
        Map<Shelf, List<Placed>> placed = new EnumMap<>(Shelf.class);
        Set<Item> misc = new LinkedHashSet<>();
        List<String> miscLog = new ArrayList<>();
        for (int i = 0; i < registered.size(); i++) {
            Item item = registered.get(i);
            for (int r = 0; r < RULES.size(); r++) {
                Rule rule = RULES.get(r);
                Integer position = rule.tag != null ? tagOrder.get(r).get(item) : rule.test.test(item) ? Integer.valueOf(i) : null;
                if (position == null) {
                    continue;
                }
                placed.computeIfAbsent(rule.shelf, s -> new ArrayList<>()).add(new Placed(item, r, position));
                if (rule.misc) {
                    misc.add(item);
                    miscLog.add(path(item) + " -> " + rule.shelf.id + " (" + rule.label + ")");
                }
                break;
            }
        }
        Map<Shelf, List<Item>> byShelf = new EnumMap<>(Shelf.class);
        for (Shelf shelf : Shelf.values()) {
            List<Placed> list = placed.getOrDefault(shelf, new ArrayList<>());
            list.sort(Comparator.comparingInt(Placed::rule).thenComparingInt(Placed::position));
            byShelf.put(shelf, list.stream().map(Placed::item).toList());
        }
        // Log once, and only when the grouping tags are loaded (a build before tags arrive would file everything as misc).
        if (anyTag && !logged) {
            logged = true;
            if (!miscLog.isEmpty()) {
                BleachMod.LOGGER.warn("[bleachmod] {} creative items are in no grouping tag (add them in tools/gen_tags.py): {}",
                        miscLog.size(), String.join(", ", miscLog));
            }
        }
        Layout layout = new Layout(holders, registered, byShelf, misc);
        cached = layout;
        return layout;
    }

    /** Members of an item tag with their position in it, from the lookup the tab is built with; empty if not loaded. */
    private static Map<Item, Integer> tagMembers(HolderLookup.Provider holders, TagKey<Item> tag) {
        Optional<HolderSet.Named<Item>> set = holders.lookupOrThrow(Registries.ITEM).get(tag);
        if (set.isEmpty()) {
            return Map.of();
        }
        Map<Item, Integer> out = new HashMap<>();
        int index = 0;
        for (Holder<Item> holder : set.get()) {
            out.putIfAbsent(holder.value(), index++);
        }
        return out;
    }

    private static boolean isWorn(Item item) {
        Equippable equippable = item.components().get(DataComponents.EQUIPPABLE);
        return equippable != null && equippable.slot().getType() == EquipmentSlot.Type.HUMANOID_ARMOR;
    }

    private static String path(Item item) {
        return BuiltInRegistries.ITEM.getKey(item).getPath();
    }

    private static void group(Shelf shelf, String tag) {
        RULES.add(new Rule(shelf, "#bleachmod:" + tag, TagKey.create(Registries.ITEM, BleachMod.id(tag)), item -> false, false));
    }

    private static void rule(Shelf shelf, String label, Predicate<Item> test, boolean misc) {
        RULES.add(new Rule(shelf, label, null, test, misc));
    }

    private CreativeShelves() {
    }
}
