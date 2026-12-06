package com.bleachmod.compat.arsenal;

import java.lang.invoke.MethodHandle;
import java.lang.invoke.MethodHandles;
import java.lang.invoke.MethodType;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;
import java.util.function.BiFunction;

import com.bleachmod.BleachMod;
import com.bleachmod.charm.CharmData;
import com.bleachmod.core.ModAttachments;

import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.TagKey;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.gamerules.GameRules;
import net.neoforged.fml.ModList;

/**
 * Upgrade Arsenal's shared charm slots ({@code com.upgradearsenal.Charms}), linked by reflection so bleachmod never
 * depends on Upgrade Arsenal: with an Upgrade Arsenal that has them, every charm slot is Upgrade Arsenal's and
 * {@code charm.Charms} reads and changes those; without it (or with an older build) {@link #linked()} is false and
 * bleachmod's own three slots work as before. Every method here is safe to call without Upgrade Arsenal.
 *
 * <p>What is linked: the reads ({@code has}, {@code equipped}), the changes ({@code equip}, {@code remove},
 * {@code clear}, {@code open}), the Soul Chain Link and Gigai Charm as one {@code deathRule}, and the worn-charm anchors
 * ({@code anchor}, {@code anchorTag}, registered by the client side). Bleach's charms fit Upgrade Arsenal's slots
 * through its tag, which includes {@code #bleachmod:charms} as an optional entry (no tag file on this side).
 *
 * <p>Migration: anything in a player's old bleachmod charm slots moves into Upgrade Arsenal's slots at login, and
 * whenever something lands there later; whatever does not fit goes to the inventory or at the player's feet. The old
 * slots are emptied before anything is given, so nothing is doubled.
 */
public final class CharmBridge {
    /** Upgrade Arsenal's fates of a slot on death ({@code Charms.DROP / KEEP / DESTROY}). */
    static final int DROP = 0, KEEP = 1, DESTROY = 2;

    private static final String CLASS = "com.upgradearsenal.Charms";
    private static volatile Boolean linked;
    private static MethodHandle hasItem, hasTag, equipped, equip, remove, clear, open, deathRule, anchor, anchorTag;

    /** Players who carried a Gigai Charm in the inventory when they died (set before the Gigai Charm empties it). */
    private static final Map<UUID, Boolean> GIGAI_IN_INVENTORY = new ConcurrentHashMap<>();

    private CharmBridge() {
    }

    /** True when Upgrade Arsenal's charm slots are present (looked up once). */
    public static boolean linked() {
        Boolean l = linked;
        if (l == null) {
            synchronized (CharmBridge.class) {
                if (linked == null) {
                    linked = link();
                }
                l = linked;
            }
        }
        return l;
    }

    private static boolean link() {
        try {
            if (ModList.get() != null && !ModList.get().isLoaded("upgradearsenal")) {
                return false;
            }
            Class<?> c = Class.forName(CLASS, false, CharmBridge.class.getClassLoader());
            MethodHandles.Lookup l = MethodHandles.publicLookup();
            hasItem = l.findStatic(c, "has", MethodType.methodType(boolean.class, Player.class, Item.class));
            hasTag = l.findStatic(c, "has", MethodType.methodType(boolean.class, Player.class, TagKey.class));
            equipped = l.findStatic(c, "equipped", MethodType.methodType(List.class, Player.class));
            equip = l.findStatic(c, "equip", MethodType.methodType(boolean.class, ServerPlayer.class, ItemStack.class));
            remove = l.findStatic(c, "remove", MethodType.methodType(int.class, ServerPlayer.class, Item.class));
            clear = l.findStatic(c, "clear", MethodType.methodType(int.class, ServerPlayer.class));
            open = l.findStatic(c, "open", MethodType.methodType(void.class, ServerPlayer.class));
            deathRule = l.findStatic(c, "deathRule", MethodType.methodType(void.class, BiFunction.class));
            anchor = l.findStatic(c, "anchor", MethodType.methodType(void.class, Identifier.class, String.class, float[].class,
                    String.class, Identifier.class, boolean.class));
            anchorTag = l.findStatic(c, "anchorTag", MethodType.methodType(void.class, TagKey.class, String.class, float[].class,
                    String.class));
            BleachMod.LOGGER.info("Charm slots: Upgrade Arsenal's shared charm slots are used");
            return true;
        } catch (ReflectiveOperationException | LinkageError | IllegalStateException e) {
            BleachMod.LOGGER.info("Charm slots: bleachmod's own ({})", e.getClass().getSimpleName());
            return false;
        }
    }

    // ------------------------------------------------------------------ reads and changes

    public static boolean has(Player player, Item item) {
        try {
            return (boolean) hasItem.invokeExact(player, item);
        } catch (Throwable t) {
            throw rethrow(t);
        }
    }

    public static boolean has(Player player, TagKey<Item> tag) {
        try {
            return (boolean) hasTag.invokeExact(player, (TagKey) tag);
        } catch (Throwable t) {
            throw rethrow(t);
        }
    }

    @SuppressWarnings("unchecked")
    public static List<ItemStack> equipped(Player player) {
        try {
            return (List<ItemStack>) (List<?>) equipped.invokeExact(player);
        } catch (Throwable t) {
            throw rethrow(t);
        }
    }

    /** Puts one of the stack in a free Upgrade Arsenal charm slot (shrinking it). False when it does not fit. */
    public static boolean equip(ServerPlayer player, ItemStack stack) {
        try {
            return (boolean) equip.invokeExact(player, stack);
        } catch (Throwable t) {
            throw rethrow(t);
        }
    }

    public static int remove(ServerPlayer player, Item item) {
        try {
            return (int) remove.invokeExact(player, item);
        } catch (Throwable t) {
            throw rethrow(t);
        }
    }

    public static int clear(ServerPlayer player) {
        try {
            return (int) clear.invokeExact(player);
        } catch (Throwable t) {
            throw rethrow(t);
        }
    }

    public static void open(ServerPlayer player) {
        try {
            open.invokeExact(player);
        } catch (Throwable t) {
            throw rethrow(t);
        }
    }

    /**
     * Gives one item its place on the body in Upgrade Arsenal's charm layer: part name, the 12 numbers of
     * {@code client.charm.CharmAnchors.Anchor} (x, y, z, yaw, pitch, roll, scale, stepX, stepY, stepZ, slimDx,
     * slimScaleX), its group, its worn model (or null) and whether it is drawn on both limbs.
     */
    public static void anchor(Identifier item, String part, float[] numbers, String group, Identifier wornModel, boolean paired) {
        try {
            anchor.invokeExact(item, part, numbers, group, wornModel, paired);
        } catch (Throwable t) {
            throw rethrow(t);
        }
    }

    /** Gives every item of a tag a place on the body (item anchors win). */
    public static void anchorTag(TagKey<Item> tag, String part, float[] numbers, String group) {
        try {
            anchorTag.invokeExact((TagKey) tag, part, numbers, group);
        } catch (Throwable t) {
            throw rethrow(t);
        }
    }

    private static RuntimeException rethrow(Throwable t) {
        if (t instanceof RuntimeException r) {
            return r;
        }
        if (t instanceof Error e) {
            throw e;
        }
        return new IllegalStateException(t);
    }

    // ------------------------------------------------------------------ death

    /**
     * Registers the Soul Chain Link and the Gigai Charm with Upgrade Arsenal's death rules, once. Soul Chain Link: on a
     * death that drops the charms, it breaks and keeps one random other charm. Gigai Charm: when it saved the inventory
     * ({@code goods.GoodsEvents}), every charm slot is kept as well; a Gigai Charm worn in a charm slot is the one used
     * up unless one in the inventory already was.
     */
    public static void registerDeathRule(Identifier soulChainLink, Identifier gigaiCharm) {
        if (!linked()) {
            return;
        }
        BiFunction<ServerPlayer, List<ItemStack>, int[]> rule = (player, slots) -> fates(player, slots, soulChainLink, gigaiCharm);
        try {
            deathRule.invokeExact(rule);
        } catch (Throwable t) {
            throw rethrow(t);
        }
    }

    /** Remembers, before the Gigai Charm empties the inventory, whether one was carried there (keepInventory off only). */
    public static void beforeDeath(ServerPlayer player, Identifier gigaiCharm) {
        Optional<Item> gigai = BuiltInRegistries.ITEM.getOptional(gigaiCharm);
        if (!linked() || gigai.isEmpty() || !(player.level() instanceof ServerLevel level)
                || level.getGameRules().get(GameRules.KEEP_INVENTORY)) {
            return;
        }
        GIGAI_IN_INVENTORY.put(player.getUUID(), player.getInventory().contains(s -> s.is(gigai.get())));
    }

    /** The fate of each Upgrade Arsenal charm slot on this death (see {@link #registerDeathRule}). Null: no opinion. */
    static int[] fates(ServerPlayer player, List<ItemStack> slots, Identifier soulChainLink, Identifier gigaiCharm) {
        Boolean gigaiInInventory = GIGAI_IN_INVENTORY.remove(player.getUUID());
        Optional<Item> gigai = BuiltInRegistries.ITEM.getOptional(gigaiCharm);
        int gigaiSlot = -1;
        for (int i = 0; i < slots.size() && gigai.isPresent() && gigaiSlot < 0; i++) {
            if (slots.get(i).is(gigai.get())) {
                gigaiSlot = i;
            }
        }
        boolean gigaiUsed = gigaiSlot >= 0 || Boolean.TRUE.equals(gigaiInInventory);
        int[] fate = new int[slots.size()];
        if (gigaiUsed) {
            // the Gigai Charm kept the inventory: the charm slots stay too, minus the charm that was spent
            for (int i = 0; i < fate.length; i++) {
                fate[i] = KEEP;
            }
            if (gigaiSlot >= 0 && !Boolean.TRUE.equals(gigaiInInventory)) {
                fate[gigaiSlot] = DESTROY;
            }
            return fate;
        }
        Optional<Item> link = BuiltInRegistries.ITEM.getOptional(soulChainLink);
        int linkSlot = -1;
        for (int i = 0; i < slots.size() && link.isPresent() && linkSlot < 0; i++) {
            if (slots.get(i).is(link.get())) {
                linkSlot = i;
            }
        }
        if (linkSlot < 0) {
            return null;
        }
        fate[linkSlot] = DESTROY;
        List<Integer> others = new ArrayList<>();
        for (int i = 0; i < slots.size(); i++) {
            if (i != linkSlot && !slots.get(i).isEmpty()) {
                others.add(i);
            }
        }
        if (!others.isEmpty()) {
            fate[others.get(player.getRandom().nextInt(others.size()))] = KEEP;
        }
        player.sendSystemMessage(Component.translatable("message.bleachmod.charm_link_broke"));
        return fate;
    }

    // ------------------------------------------------------------------ migration

    /**
     * Moves whatever is in the player's old bleachmod charm slots into Upgrade Arsenal's (login, and later whenever
     * something lands there, such as a Gigai Charm giving back the slots it kept). The old slots are emptied first; a
     * charm that does not fit (slots full, or the same charm already worn) goes to the inventory or at the player's
     * feet. Returns how many charms were moved. Server only; does nothing without Upgrade Arsenal.
     */
    public static int migrate(ServerPlayer player) {
        if (!linked() || !player.hasData(ModAttachments.CHARMS)) {
            return 0;
        }
        CharmData old = player.getData(ModAttachments.CHARMS);
        if (old.isEmpty()) {
            return 0;
        }
        List<ItemStack> moving = new ArrayList<>();
        for (ItemStack stack : old.slots()) {
            if (!stack.isEmpty()) {
                moving.add(stack.copy());
            }
        }
        player.setData(ModAttachments.CHARMS, CharmData.EMPTY);
        for (ItemStack stack : moving) {
            if (!equip(player, stack) && !stack.isEmpty()) {
                if (!player.getInventory().add(stack) && !stack.isEmpty() && player.level() instanceof ServerLevel level) {
                    player.spawnAtLocation(level, stack);
                }
            }
        }
        return moving.size();
    }
}
