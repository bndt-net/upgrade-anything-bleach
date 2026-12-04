package com.bleachmod.core;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Supplier;

import com.bleachmod.BleachMod;

import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.ItemLike;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;

/** The mod's creative tab. Lanes add their items with {@link #add} while registering them. */
public final class ModTab {
    public static final DeferredRegister<CreativeModeTab> REGISTER =
            DeferredRegister.create(Registries.CREATIVE_MODE_TAB, BleachMod.MODID);

    private static final List<Supplier<? extends ItemLike>> ITEMS = new ArrayList<>();
    private static Supplier<? extends ItemLike> icon;

    public static final DeferredHolder<CreativeModeTab, CreativeModeTab> TAB = REGISTER.register("main",
            () -> CreativeModeTab.builder()
                    .title(Component.translatable("itemGroup.bleachmod"))
                    .icon(() -> new ItemStack(icon != null ? icon.get() : Items.IRON_SWORD))
                    .displayItems((parameters, output) -> ITEMS.forEach(item -> output.accept(item.get())))
                    .build());

    /** Adds an item to the tab, in call order. Returns the same supplier for chaining. */
    public static <T extends Supplier<? extends ItemLike>> T add(T item) {
        ITEMS.add(item);
        return item;
    }

    /** Sets which item is drawn on the tab itself. */
    public static void setIcon(Supplier<? extends ItemLike> item) {
        icon = item;
    }

    private ModTab() {
    }
}
