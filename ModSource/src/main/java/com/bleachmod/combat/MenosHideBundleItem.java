package com.bleachmod.combat;

import java.util.ArrayList;
import java.util.List;

import com.bleachmod.BleachMod;

import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.Registries;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.TagKey;
import net.minecraft.util.Mth;
import net.minecraft.util.Prediction;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.SlotAccess;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.ClickAction;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.component.ItemContainerContents;
import net.minecraft.world.level.Level;

/**
 * Menos Hide Bundle (Design/Expansion.md section 17): holds 8 stacks of Hollow materials
 * ({@code #bleachmod:hollow_materials}) and nothing else. The vanilla bundle's contents are fixed at one stack's
 * weight, so this keeps its own list in the container component and works like a bundle: right-click items onto it
 * to put them in, right-click it on an empty slot (or with an empty cursor) to take the last stack out. Using it
 * while sneaking empties it at the user's feet. The container component draws the contents in the tooltip.
 */
public class MenosHideBundleItem extends Item {
    /** What it holds. Tag file: data/bleachmod/tags/item/hollow_materials.json. */
    public static final TagKey<Item> HOLLOW_MATERIALS = TagKey.create(Registries.ITEM, BleachMod.id("hollow_materials"));
    private static final int BAR_PIXELS = 13;
    private static final int BAR_COLOR = 0xD8D0C0;

    public MenosHideBundleItem(Properties properties) {
        super(properties);
    }

    private static List<ItemStack> contents(ItemStack bundle) {
        List<ItemStack> list = new ArrayList<>();
        bundle.getOrDefault(DataComponents.CONTAINER, ItemContainerContents.EMPTY).nonEmptyItemCopyStream().forEach(list::add);
        return list;
    }

    private static void store(ItemStack bundle, List<ItemStack> list) {
        bundle.set(DataComponents.CONTAINER, ItemContainerContents.fromItems(list));
    }

    private static boolean accepts(ItemStack stack) {
        return !stack.isEmpty() && stack.is(HOLLOW_MATERIALS) && !(stack.getItem() instanceof MenosHideBundleItem);
    }

    /** How many of {@code other} would fit. */
    private static int room(ItemStack bundle, ItemStack other) {
        if (!accepts(other)) {
            return 0;
        }
        List<ItemStack> list = contents(bundle);
        int room = 0;
        for (ItemStack held : list) {
            if (ItemStack.isSameItemSameComponents(held, other)) {
                room += held.getMaxStackSize() - held.getCount();
            }
        }
        room += (CombatStats.HIDE_BUNDLE_STACKS - list.size()) * other.getMaxStackSize();
        return Math.min(room, other.getCount());
    }

    /** Moves as much of {@code other} in as fits (shrinking it). Returns the number moved. */
    private static int insert(ItemStack bundle, ItemStack other) {
        int moved = room(bundle, other);
        if (moved <= 0) {
            return 0;
        }
        List<ItemStack> list = contents(bundle);
        int left = moved;
        for (ItemStack held : list) {
            if (left > 0 && ItemStack.isSameItemSameComponents(held, other)) {
                int add = Math.min(left, held.getMaxStackSize() - held.getCount());
                held.grow(add);
                left -= add;
            }
        }
        while (left > 0 && list.size() < CombatStats.HIDE_BUNDLE_STACKS) {
            int add = Math.min(left, other.getMaxStackSize());
            list.add(other.copyWithCount(add));
            left -= add;
        }
        store(bundle, list);
        other.shrink(moved);
        return moved;
    }

    private static ItemStack removeLast(ItemStack bundle) {
        List<ItemStack> list = contents(bundle);
        if (list.isEmpty()) {
            return ItemStack.EMPTY;
        }
        ItemStack out = list.removeLast();
        store(bundle, list);
        return out;
    }

    @Override
    public boolean overrideStackedOnOther(ItemStack self, Slot slot, ClickAction action, Player player) {
        if (action != ClickAction.SECONDARY || self.getCount() != 1) {
            return false;
        }
        ItemStack other = slot.getItem();
        if (other.isEmpty()) {
            ItemStack out = removeLast(self);
            if (!out.isEmpty()) {
                ItemStack rest = slot.safeInsert(out);
                if (!rest.isEmpty()) {
                    insert(self, rest);
                }
                player.playSound(SoundEvents.BUNDLE_REMOVE_ONE, 0.8f, 0.8f + player.level().getRandom().nextFloat() * 0.4f);
            }
            return true;
        }
        int fits = room(self, other);
        if (fits > 0) {
            ItemStack taken = slot.safeTake(other.getCount(), fits, player);
            insert(self, taken);
            if (!taken.isEmpty()) {
                slot.safeInsert(taken);
            }
            player.playSound(SoundEvents.BUNDLE_INSERT, 0.8f, 0.8f + player.level().getRandom().nextFloat() * 0.4f);
        }
        return true;
    }

    @Override
    public boolean overrideOtherStackedOnMe(ItemStack self, ItemStack other, Slot slot, ClickAction action, Player player, SlotAccess carried) {
        if (action != ClickAction.SECONDARY || self.getCount() != 1 || !slot.allowModification(player)) {
            return false;
        }
        if (other.isEmpty()) {
            ItemStack out = removeLast(self);
            if (!out.isEmpty()) {
                carried.set(out);
                player.playSound(SoundEvents.BUNDLE_REMOVE_ONE, 0.8f, 0.8f + player.level().getRandom().nextFloat() * 0.4f);
            }
            return true;
        }
        if (!accepts(other)) {
            return false;
        }
        if (insert(self, other) > 0) {
            player.playSound(SoundEvents.BUNDLE_INSERT, 0.8f, 0.8f + player.level().getRandom().nextFloat() * 0.4f);
        }
        return true;
    }

    @Override
    public InteractionResult use(Level level, Player player, InteractionHand hand) {
        if (!player.isShiftKeyDown()) {
            return InteractionResult.PASS;
        }
        ItemStack bundle = player.getItemInHand(hand);
        List<ItemStack> list = contents(bundle);
        if (list.isEmpty()) {
            return InteractionResult.FAIL;
        }
        if (!level.isClientSide()) {
            for (ItemStack stack : list) {
                player.drop(stack, true, Prediction.SERVER_ONLY);
            }
            store(bundle, List.of());
        }
        player.playSound(SoundEvents.BUNDLE_DROP_CONTENTS, 0.8f, 0.8f + level.getRandom().nextFloat() * 0.4f);
        return InteractionResult.SUCCESS;
    }

    @Override
    public boolean isBarVisible(ItemStack stack) {
        return stack.has(DataComponents.CONTAINER) && !contents(stack).isEmpty();
    }

    @Override
    public int getBarWidth(ItemStack stack) {
        return Mth.clamp(Math.round(BAR_PIXELS * (float) contents(stack).size() / CombatStats.HIDE_BUNDLE_STACKS), 0, BAR_PIXELS);
    }

    @Override
    public int getBarColor(ItemStack stack) {
        return BAR_COLOR;
    }
}
