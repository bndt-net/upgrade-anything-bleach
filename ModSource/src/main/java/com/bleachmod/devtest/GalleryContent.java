package com.bleachmod.devtest;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.EnumMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;

import com.bleachmod.BleachMod;
import com.bleachmod.core.ModKeys;

import net.minecraft.core.Holder;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.ItemTags;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.SpawnEggItem;
import net.minecraft.world.item.equipment.Equippable;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.levelgen.structure.Structure;

/** Everything in the {@code bleachmod} namespace, read from the registries when a command runs. */
final class GalleryContent {
    enum Group {
        SWORDS("swords"), ARMOUR("armour"), SPAWN_EGGS("spawn_eggs"), BLOCKS("blocks"), OTHER("other");

        final String key;

        Group(String key) {
            this.key = key;
        }
    }

    static boolean ours(Identifier id) {
        return id != null && BleachMod.MODID.equals(id.getNamespace());
    }

    static List<Holder.Reference<Structure>> structures(ServerLevel level) {
        return level.registryAccess().lookupOrThrow(Registries.STRUCTURE).listElements()
                .filter(h -> ours(h.key().identifier()))
                .sorted(Comparator.comparing(h -> h.key().identifier().getPath()))
                .toList();
    }

    /** Living entity types only: projectiles and other non-living types are skipped. */
    static List<EntityType<?>> livingTypes(ServerLevel level) {
        List<EntityType<?>> out = new ArrayList<>();
        for (Identifier id : BuiltInRegistries.ENTITY_TYPE.keySet()) {
            if (!ours(id)) {
                continue;
            }
            EntityType<?> type = BuiltInRegistries.ENTITY_TYPE.getValue(id);
            Entity probe;
            try {
                probe = type.create(level, EntitySpawnReason.COMMAND);
            } catch (RuntimeException e) {
                BleachMod.LOGGER.warn("Gallery could not create {}", id, e);
                continue;
            }
            if (probe instanceof LivingEntity) {
                out.add(type);
            }
            if (probe != null) {
                probe.discard();
            }
        }
        out.sort(Comparator.comparingDouble((EntityType<?> t) -> t.getWidth() * t.getHeight())
                .thenComparing(t -> BuiltInRegistries.ENTITY_TYPE.getKey(t).getPath()));
        return out;
    }

    static List<Item> items() {
        List<Item> out = new ArrayList<>();
        for (Identifier id : BuiltInRegistries.ITEM.keySet()) {
            if (ours(id)) {
                out.add(BuiltInRegistries.ITEM.getValue(id));
            }
        }
        out.sort(Comparator.comparing(GalleryContent::path));
        return out;
    }

    /** Blocks that have an item form (portal blocks and the like are left out). */
    static List<Block> blocksWithItems() {
        List<Block> out = new ArrayList<>();
        for (Identifier id : BuiltInRegistries.BLOCK.keySet()) {
            if (!ours(id)) {
                continue;
            }
            Block block = BuiltInRegistries.BLOCK.getValue(id);
            if (block.asItem() != Items.AIR) {
                out.add(block);
            }
        }
        out.sort(Comparator.comparing(b -> BuiltInRegistries.BLOCK.getKey(b).getPath()));
        return out;
    }

    static String path(Item item) {
        return BuiltInRegistries.ITEM.getKey(item).getPath();
    }

    static Group group(Item item) {
        ItemStack stack = new ItemStack(item);
        if (stack.is(ModKeys.ZANPAKUTO) || stack.is(ItemTags.SWORDS)) {
            return Group.SWORDS;
        }
        if (armourSlot(stack) != null) {
            return Group.ARMOUR;
        }
        if (item instanceof SpawnEggItem) {
            return Group.SPAWN_EGGS;
        }
        if (item instanceof BlockItem) {
            return Group.BLOCKS;
        }
        if (stack.has(DataComponents.WEAPON)) {
            return Group.SWORDS;
        }
        return Group.OTHER;
    }

    static EquipmentSlot armourSlot(ItemStack stack) {
        Equippable eq = stack.get(DataComponents.EQUIPPABLE);
        return eq != null && eq.slot().getType() == EquipmentSlot.Type.HUMANOID_ARMOR ? eq.slot() : null;
    }

    static Map<Group, List<Item>> grouped() {
        Map<Group, List<Item>> out = new EnumMap<>(Group.class);
        for (Item item : items()) {
            out.computeIfAbsent(group(item), g -> new ArrayList<>()).add(item);
        }
        return out;
    }

    /** Armour pieces grouped into sets by their equipment asset (or by item if they have none). */
    static Map<String, List<Item>> armourSets(List<Item> armour) {
        Map<String, List<Item>> sets = new LinkedHashMap<>();
        for (Item item : armour) {
            Equippable eq = new ItemStack(item).get(DataComponents.EQUIPPABLE);
            String key = Optional.ofNullable(eq).flatMap(Equippable::assetId).map(k -> k.identifier().getPath()).orElse(path(item));
            sets.computeIfAbsent(key, k -> new ArrayList<>()).add(item);
        }
        return sets;
    }

    private GalleryContent() {
    }
}
