package com.bleachmod.core;

import java.util.ArrayList;
import java.util.EnumMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.function.Supplier;

import org.jspecify.annotations.Nullable;

import com.bleachmod.BleachMod;
import com.bleachmod.core.CreativeShelves.Shelf;

import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.CreativeModeTabs;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.ItemLike;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;

/**
 * The mod's creative tabs. Lanes add their items with {@link #add} while registering them; which tab each item goes in,
 * and where, is decided by {@link CreativeShelves}. Items never passed to {@link #add} (projectile display items) are in
 * no tab.
 */
public final class ModTab {
    public static final DeferredRegister<CreativeModeTab> REGISTER =
            DeferredRegister.create(Registries.CREATIVE_MODE_TAB, BleachMod.MODID);

    private static final List<Supplier<? extends ItemLike>> ITEMS = new ArrayList<>();
    private static @Nullable Supplier<? extends ItemLike> icon;

    /** One tab per {@link Shelf}, chained after the vanilla Spawn Eggs tab in the shelf order. */
    public static final Map<Shelf, DeferredHolder<CreativeModeTab, CreativeModeTab>> TABS = registerTabs();

    /** Adds an item to the mod's tabs (the tab and position come from {@link CreativeShelves}). Returns the same supplier. */
    public static <T extends Supplier<? extends ItemLike>> T add(T item) {
        ITEMS.add(item);
        return item;
    }

    /** Sets which item is drawn on the first tab (Zanpakuto); the other tabs take their icon from {@link Shelf}. */
    public static void setIcon(Supplier<? extends ItemLike> item) {
        icon = item;
    }

    /** Every item passed to {@link #add}, once each, in call order. */
    static List<Item> registeredItems() {
        Set<Item> out = new LinkedHashSet<>();
        ITEMS.forEach(supplier -> out.add(supplier.get().asItem()));
        return List.copyOf(out);
    }

    static int registeredCount() {
        return ITEMS.size();
    }

    private static Map<Shelf, DeferredHolder<CreativeModeTab, CreativeModeTab>> registerTabs() {
        Map<Shelf, DeferredHolder<CreativeModeTab, CreativeModeTab>> tabs = new EnumMap<>(Shelf.class);
        Identifier previous = CreativeModeTabs.SPAWN_EGGS.identifier();
        for (Shelf shelf : Shelf.values()) {
            Identifier after = previous;
            tabs.put(shelf, REGISTER.register(shelf.id, () -> CreativeModeTab.builder()
                    .title(Component.translatable("itemGroup.bleachmod." + shelf.id))
                    .icon(() -> iconOf(shelf))
                    // withTabsBefore(x): x comes before this tab. (withTabsAfter would put this tab before x and
                    // make a cycle with NeoForge's own "Spawn Eggs -> first modded tab" edge.)
                    .withTabsBefore(after)
                    .displayItems((parameters, output) -> CreativeShelves.contents(shelf, parameters.holders()).forEach(output::accept))
                    .build()));
            previous = BleachMod.id(shelf.id);
        }
        return tabs;
    }

    private static ItemStack iconOf(Shelf shelf) {
        if (shelf == Shelf.ZANPAKUTO && icon != null) {
            return new ItemStack(icon.get());
        }
        Item item = BuiltInRegistries.ITEM.getValue(BleachMod.id(shelf.icon));
        return new ItemStack(item == null || item == Items.AIR ? Items.IRON_SWORD : item);
    }

    private ModTab() {
    }
}
