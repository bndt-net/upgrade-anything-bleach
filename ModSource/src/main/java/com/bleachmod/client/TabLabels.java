package com.bleachmod.client;

import java.util.HashSet;
import java.util.Set;

import com.bleachmod.BleachMod;
import com.bleachmod.core.ModTab;

import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.item.ItemStack;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.RenderTooltipEvent;

/**
 * One label per item (owner request 2026-12-04). The creative search tab adds the name of every tab an item is in to
 * its tooltip, and the pack then adds the mod's name under it, so this mod's items carried two "Bleach" lines. The tab
 * lines of this mod's own tabs are taken out again here; the mod name stays. Self-registers; physical client only.
 */
@EventBusSubscriber(modid = BleachMod.MODID, value = Dist.CLIENT)
public final class TabLabels {
    @SubscribeEvent
    public static void onGather(RenderTooltipEvent.GatherComponents event) {
        ItemStack stack = event.getItemStack();
        if (stack.isEmpty() || !BleachMod.MODID.equals(BuiltInRegistries.ITEM.getKey(stack.getItem()).getNamespace())) {
            return;
        }
        Set<String> titles = new HashSet<>();
        ModTab.TABS.values().forEach(tab -> titles.add(tab.get().getDisplayName().getString()));
        // Index 0 is the item's own name, which is never a tab title.
        var lines = event.getTooltipElements();
        for (int i = lines.size() - 1; i > 0; i--) {
            if (lines.get(i).left().map(text -> titles.contains(text.getString())).orElse(false)) {
                lines.remove(i);
            }
        }
    }

    private TabLabels() {
    }
}
