package com.bleachmod.goods;

import com.bleachmod.BleachMod;

import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.util.random.WeightedList;
import net.minecraft.world.level.block.grower.TreeGrower;
import net.minecraft.world.level.levelgen.feature.Feature;

/**
 * The persimmon sapling's tree: a small oak-log tree with {@code persimmon_leaves}, defined in
 * {@code data/bleachmod/worldgen/feature/persimmon_tree.json} (26.3 names configured features {@code worldgen/feature}).
 */
public final class PersimmonTree {
    public static final ResourceKey<Feature> FEATURE = ResourceKey.create(Registries.FEATURE, BleachMod.id("persimmon_tree"));
    public static final TreeGrower GROWER = new TreeGrower("bleachmod_persimmon", WeightedList.of(FEATURE), WeightedList.of(),
            WeightedList.of(), FEATURE);

    private PersimmonTree() {
    }
}
