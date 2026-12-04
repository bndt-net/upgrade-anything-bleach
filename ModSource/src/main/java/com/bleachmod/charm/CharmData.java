package com.bleachmod.charm;

import java.util.ArrayList;
import java.util.List;

import com.mojang.serialization.MapCodec;

import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.world.item.ItemStack;

/**
 * A player's three charm slots (Design/Expansion.md section 1). Immutable: every change stores a new value with
 * {@code player.setData(ModAttachments.CHARMS, ...)}, which saves it and syncs it to every client that can see the player.
 *
 * @param slots exactly {@link #SIZE} stacks, empty ones included
 */
public record CharmData(List<ItemStack> slots) {
    public static final int SIZE = 3;
    public static final CharmData EMPTY = new CharmData(List.of(ItemStack.EMPTY, ItemStack.EMPTY, ItemStack.EMPTY));

    /**
     * Lenient on read: a slot whose stack can no longer be read (its item or one of its components was removed with a
     * mod) becomes empty and the other slots are kept, instead of the whole attachment failing and all three being lost.
     */
    public static final MapCodec<CharmData> CODEC = ItemStack.OPTIONAL_CODEC.orElse(ItemStack.EMPTY).listOf()
            .optionalFieldOf("slots", List.of()).xmap(CharmData::of, CharmData::slots);
    public static final StreamCodec<RegistryFriendlyByteBuf, CharmData> STREAM_CODEC =
            ItemStack.OPTIONAL_LIST_STREAM_CODEC.map(CharmData::of, CharmData::slots);

    /** Copies the stacks, padding or cutting the list to {@link #SIZE}. */
    public static CharmData of(List<ItemStack> stacks) {
        List<ItemStack> copy = new ArrayList<>(SIZE);
        for (int i = 0; i < SIZE; i++) {
            ItemStack stack = i < stacks.size() ? stacks.get(i) : ItemStack.EMPTY;
            copy.add(stack == null || stack.isEmpty() ? ItemStack.EMPTY : stack.copy());
        }
        return new CharmData(List.copyOf(copy));
    }

    public ItemStack get(int slot) {
        return slots.get(slot);
    }

    public boolean isEmpty() {
        for (ItemStack stack : slots) {
            if (!stack.isEmpty()) {
                return false;
            }
        }
        return true;
    }
}
