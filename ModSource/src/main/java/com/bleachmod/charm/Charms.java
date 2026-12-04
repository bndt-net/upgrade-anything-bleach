package com.bleachmod.charm;

import java.util.ArrayList;
import java.util.List;
import java.util.Optional;

import com.bleachmod.BleachMod;
import com.bleachmod.core.ModAttachments;
import com.bleachmod.core.ModKeys;

import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.TagKey;
import net.minecraft.world.SimpleMenuProvider;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.flag.FeatureFlags;
import net.minecraft.world.inventory.MenuType;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.gamerules.GameRules;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.entity.living.LivingDropsEvent;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;

/**
 * Charm slots (Design/Expansion.md section 1): three slots per player, saved in the {@code bleachmod:charms} attachment,
 * synced to every client that can see the player (drawn on the body), dropped on death unless keepInventory. Shared hooks for other lanes: {@link #has(Player, Item)},
 * {@link #has(Player, TagKey)}, {@link #equipped(Player)}. Work on both sides (the owner's client has the slots).
 */
public final class Charms {
    public static final DeferredRegister<MenuType<?>> MENUS = DeferredRegister.create(Registries.MENU, BleachMod.MODID);
    public static final DeferredHolder<MenuType<?>, MenuType<CharmMenu>> MENU = MENUS.register("charms",
            () -> new MenuType<>(CharmMenu::new, FeatureFlags.VANILLA_SET));

    /** Soul Chain Link: keeps one random other charm on a death that drops them, then breaks. Looked up by id. */
    private static final Identifier SOUL_CHAIN_LINK = BleachMod.id("soul_chain_link");

    public static void init(IEventBus modBus) {
        MENUS.register(modBus);
        NeoForge.EVENT_BUS.addListener(Charms::onDrops);
    }

    // ------------------------------------------------------------------ hooks

    /** True if one of the player's charm slots holds this item. */
    public static boolean has(Player player, Item item) {
        for (ItemStack stack : equipped(player)) {
            if (stack.is(item)) {
                return true;
            }
        }
        return false;
    }

    /** True if one of the player's charm slots holds an item in this tag. */
    public static boolean has(Player player, TagKey<Item> tag) {
        for (ItemStack stack : equipped(player)) {
            if (stack.is(tag)) {
                return true;
            }
        }
        return false;
    }

    /** The non-empty stacks in the player's charm slots. Read-only: do not modify them. */
    public static List<ItemStack> equipped(Player player) {
        CharmData data = player.getData(ModAttachments.CHARMS);
        List<ItemStack> out = new ArrayList<>(CharmData.SIZE);
        for (ItemStack stack : data.slots()) {
            if (!stack.isEmpty()) {
                out.add(stack);
            }
        }
        return out;
    }

    /** True if the stack may go in a charm slot at all (in {@code #bleachmod:charms}). */
    public static boolean fits(ItemStack stack) {
        return !stack.isEmpty() && stack.is(ModKeys.CHARMS);
    }

    // ------------------------------------------------------------------ server actions

    /** Opens the charm screen for the player. Server only. */
    public static void open(ServerPlayer player) {
        if (!player.isAlive() || player.isSpectator()) {
            return;
        }
        player.openMenu(new SimpleMenuProvider((id, inventory, p) -> new CharmMenu(id, inventory, new CharmMenu.Backed(p)),
                Component.translatable("container.bleachmod.charms")));
    }

    /** Empties the player's charm slots (the charms are destroyed). Returns how many were removed. */
    public static int clear(ServerPlayer player) {
        int count = equipped(player).size();
        if (player.containerMenu instanceof CharmMenu) {
            player.closeContainer();
        }
        player.setData(ModAttachments.CHARMS, CharmData.EMPTY);
        return count;
    }

    /** On a death that drops the inventory, the charms drop too (a Soul Chain Link saves one and breaks). */
    private static void onDrops(LivingDropsEvent event) {
        if (!(event.getEntity() instanceof ServerPlayer player) || !(player.level() instanceof ServerLevel level)
                || level.getGameRules().get(GameRules.KEEP_INVENTORY)) {
            return;
        }
        CharmData data = player.getData(ModAttachments.CHARMS);
        if (data.isEmpty()) {
            return;
        }
        List<ItemStack> kept = new ArrayList<>(List.of(ItemStack.EMPTY, ItemStack.EMPTY, ItemStack.EMPTY));
        Optional<Item> link = BuiltInRegistries.ITEM.getOptional(SOUL_CHAIN_LINK);
        int linkSlot = -1;
        for (int i = 0; i < CharmData.SIZE && link.isPresent(); i++) {
            if (data.get(i).is(link.get())) {
                linkSlot = i;
                break;
            }
        }
        if (linkSlot >= 0) {
            List<Integer> others = new ArrayList<>();
            for (int i = 0; i < CharmData.SIZE; i++) {
                if (i != linkSlot && !data.get(i).isEmpty()) {
                    others.add(i);
                }
            }
            if (!others.isEmpty()) {
                int keep = others.get(player.getRandom().nextInt(others.size()));
                kept.set(keep, data.get(keep).copy());
            }
            player.sendSystemMessage(Component.translatable("message.bleachmod.charm_link_broke"));
        }
        for (int i = 0; i < CharmData.SIZE; i++) {
            ItemStack stack = data.get(i);
            if (i == linkSlot || stack.isEmpty() || !kept.get(i).isEmpty()) {
                continue;
            }
            ItemEntity drop = player.createItemStackToDrop(stack.copy(), true, false);
            if (drop != null) {
                event.getDrops().add(drop);
            }
        }
        player.setData(ModAttachments.CHARMS, CharmData.of(kept));
    }

    private Charms() {
    }
}
