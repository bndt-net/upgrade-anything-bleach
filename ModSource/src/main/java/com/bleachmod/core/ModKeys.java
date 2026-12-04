package com.bleachmod.core;

import com.bleachmod.BleachMod;

import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.tags.TagKey;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.Level;

/**
 * Ids that more than one lane needs, so lanes can refer to each other's content without importing each other's classes.
 * The lane that owns the content writes the matching tag file or dimension file.
 */
public final class ModKeys {
    /** Every Hollow. Tag file: data/bleachmod/tags/entity_type/hollows.json (Entity lane). */
    public static final TagKey<EntityType<?>> HOLLOWS = entityTag("hollows");
    /** Wandering souls that Konso can be performed on. Tag file by the Entity lane. */
    public static final TagKey<EntityType<?>> PLUS_SOULS = entityTag("plus_souls");
    /** Any sword form: Asauchi, sealed, Shikai, Bankai. Tag file: data/bleachmod/tags/item/zanpakuto.json (Combat lane). */
    public static final TagKey<Item> ZANPAKUTO = TagKey.create(Registries.ITEM, BleachMod.id("zanpakuto"));
    /** Items that fit a charm slot. Tag file: data/bleachmod/tags/item/charms.json (each lane adds its own charms). */
    public static final TagKey<Item> CHARMS = TagKey.create(Registries.ITEM, BleachMod.id("charms"));

    public static final ResourceKey<Level> SOUL_SOCIETY = ResourceKey.create(Registries.DIMENSION, BleachMod.id("soul_society"));
    public static final ResourceKey<Level> HUECO_MUNDO = ResourceKey.create(Registries.DIMENSION, BleachMod.id("hueco_mundo"));

    private static final TagKey<EntityType<?>>[] HOLLOW_TIERS = tiers();

    /** Hollows of one class: 1 Hollow, 2 Gillian, 3 Adjuchas, 4 Vasto Lorde. Tag files hollow_tier_1..4 by the Entity lane. */
    public static TagKey<EntityType<?>> hollowTier(int tier) {
        return HOLLOW_TIERS[Math.clamp(tier, 1, 4) - 1];
    }

    /** The class (1..4) of a Hollow entity type, or 0 if it is not a Hollow. */
    public static int tierOf(EntityType<?> type) {
        for (int tier = 4; tier >= 1; tier--) {
            if (type.builtInRegistryHolder().is(hollowTier(tier))) {
                return tier;
            }
        }
        return 0;
    }

    /** The class (1..4) of a Hollow, or 0 if the entity is not a Hollow. */
    public static int tierOf(Entity entity) {
        return tierOf(entity.getType());
    }

    @SuppressWarnings("unchecked")
    private static TagKey<EntityType<?>>[] tiers() {
        TagKey<EntityType<?>>[] tags = new TagKey[4];
        for (int i = 0; i < 4; i++) {
            tags[i] = entityTag("hollow_tier_" + (i + 1));
        }
        return tags;
    }

    private static TagKey<EntityType<?>> entityTag(String path) {
        return TagKey.create(Registries.ENTITY_TYPE, BleachMod.id(path));
    }

    private ModKeys() {
    }
}
