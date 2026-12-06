package com.bleachmod.core;

import java.util.ArrayList;
import java.util.List;

import com.bleachmod.BleachMod;

import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.world.entity.EquipmentSlotGroup;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.item.component.ItemAttributeModifiers;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.ItemAttributeModifierEvent;

/**
 * Pack-wide armour boost (owner's request, 2026-12-05): every armour piece from a mod (Bleach, Upgrade Arsenal and the
 * rest of the pack) gives {@link #EXTRA_ARMOR} more armour points. Vanilla armour is left as it is. A piece counts when
 * its own modifiers give armour; the bonus goes in the same slot as that armour.
 */
public final class ArmorBonus {
    /** Armour points added to each modded armour piece. */
    public static final double EXTRA_ARMOR = 2.0;
    private static final Identifier ID = BleachMod.id("pack_armor_bonus");

    private ArmorBonus() {}

    static void init() {
        NeoForge.EVENT_BUS.addListener(ArmorBonus::onModifiers);
    }

    private static void onModifiers(ItemAttributeModifierEvent event) {
        if (event.getItemStack().isEmpty()) return;
        Identifier item = BuiltInRegistries.ITEM.getKey(event.getItemStack().getItem());
        if (item == null || "minecraft".equals(item.getNamespace())) return;
        List<EquipmentSlotGroup> slots = new ArrayList<>();
        for (ItemAttributeModifiers.Entry e : event.getModifiers()) {
            if (e.attribute().equals(Attributes.ARMOR) && !e.modifier().id().equals(ID)
                    && e.modifier().operation() == AttributeModifier.Operation.ADD_VALUE && e.modifier().amount() > 0
                    && !slots.contains(e.slot())) {
                slots.add(e.slot());
            }
        }
        if (slots.isEmpty()) return;
        // One modifier per id: the first slot that gives armour carries the bonus (an armour piece has one slot).
        event.replaceModifier(Attributes.ARMOR,
                new AttributeModifier(ID, EXTRA_ARMOR, AttributeModifier.Operation.ADD_VALUE), slots.get(0));
    }
}
