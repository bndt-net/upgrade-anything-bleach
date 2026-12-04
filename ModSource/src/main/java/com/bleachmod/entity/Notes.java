package com.bleachmod.entity;

import java.util.List;

import com.bleachmod.BleachMod;

import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderSet;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.component.ItemLore;
import net.minecraft.world.level.levelgen.structure.Structure;
import org.jspecify.annotations.Nullable;

/** Hand-written notes (a named paper with lore lines) and the structure lookup the traders use to write them. */
final class Notes {
    /** How far (in chunks) the traders look for a structure. */
    static final int SEARCH_CHUNKS = 64;

    private Notes() {
    }

    /** A paper named {@code title} with {@code lines} as its text. */
    static ItemStack note(Component title, Component... lines) {
        ItemStack paper = new ItemStack(Items.PAPER);
        paper.set(DataComponents.CUSTOM_NAME, title.copy().withStyle(ChatFormatting.GOLD));
        paper.set(DataComponents.LORE, new ItemLore(List.of(lines)));
        return paper;
    }

    /** The nearest generated {@code bleachmod:<structure>} to {@code from} in this level, or null (none, or not registered). */
    static @Nullable BlockPos locate(ServerLevel level, String structure, BlockPos from) {
        var lookup = level.registryAccess().lookupOrThrow(Registries.STRUCTURE);
        var holder = lookup.get(ResourceKey.create(Registries.STRUCTURE, BleachMod.id(structure)));
        if (holder.isEmpty()) return null;
        HolderSet<Structure> set = HolderSet.direct(holder.get());
        return level.findNearestMapStructure(set, from, SEARCH_CHUNKS, false);
    }
}
