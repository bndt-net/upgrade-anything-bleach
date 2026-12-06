package com.bleachmod.structure;

import com.bleachmod.BleachMod;
import com.bleachmod.core.ModTab;

import net.minecraft.world.item.Rarity;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;

/**
 * The locator talismans of the three one-per-world sites ({@link SiteTalismanItem}). Crafted from the materials of the
 * dimension each works in (recipes in data/bleachmod/recipe): Seireitei and the Royal Palace from Soul Society's black
 * pine and soil, Las Noches from Hueco Mundo's quartz trees and sand.
 */
public final class Talismans {
    static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(BleachMod.MODID);

    public static final DeferredItem<SiteTalismanItem> SEIREITEI = talisman("seireitei_talisman", SiteTalismanItem.Target.SEIREITEI);
    public static final DeferredItem<SiteTalismanItem> ROYAL_PALACE = talisman("royal_palace_talisman", SiteTalismanItem.Target.ROYAL_PALACE);
    public static final DeferredItem<SiteTalismanItem> LAS_NOCHES = talisman("las_noches_talisman", SiteTalismanItem.Target.LAS_NOCHES);

    private static DeferredItem<SiteTalismanItem> talisman(String name, SiteTalismanItem.Target target) {
        return ModTab.add(ITEMS.registerItem(name, p -> new SiteTalismanItem(target, p), p -> p.stacksTo(1).rarity(Rarity.UNCOMMON)));
    }

    static void init(IEventBus modBus) {
        ITEMS.register(modBus);
    }

    private Talismans() {
    }
}
