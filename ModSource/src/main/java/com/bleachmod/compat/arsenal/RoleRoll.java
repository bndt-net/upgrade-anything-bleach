package com.bleachmod.compat.arsenal;

import java.lang.reflect.Method;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Set;
import java.util.UUID;
import java.util.function.Consumer;

import com.bleachmod.BleachMod;
import com.bleachmod.charm.Charms;
import com.bleachmod.combat.CombatComponents;
import com.bleachmod.combat.CombatItems;
import com.bleachmod.combat.ReishiBowItem;
import com.bleachmod.core.ModKeys;
import com.bleachmod.progression.Progression;
import com.bleachmod.progression.SoulData;

import net.minecraft.ChatFormatting;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.Prediction;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.ItemStack;

/**
 * The pack's Reiatsu role, rolled like Upgrade Arsenal rolls a technique: picking the Reiatsu card on the Awaken screen
 * rolls Soul Reaper, Fullbringer, Quincy or Hollow by weight, saves it, hands over the role's starter and plays Upgrade Arsenal's
 * reveal: the same card reel the pack shows for its own rolls, with the four role emblems (an Upgrade Arsenal without that
 * overload shows the older title flicker instead). The Fate Die rerolls it: never the same role, the old role's items and
 * skills go, spirit level stays, the new role starts at stage 1. Pack only (this package loads Upgrade Arsenal); the
 * standalone mod still earns a discipline by binding an Asauchi, a Quincy Cross or a memento.
 *
 * <p>Uses Upgrade Arsenal's newer hooks ({@code AwakenPaths.reroll}, {@code AwakenPaths.reveal}) by reflection, so an
 * older patched jar still runs: the role is then still rolled, shown in chat only, and the Fate Die does not reroll it.
 */
final class RoleRoll {
    /**
     * One rollable role.
     *   id       lang suffix: chat line {@code message.bleachmod.paths.role.<id>} (tools/lang/paths.json)
     *   path     the SoulData.PATH_ constant it puts the player on (through Progression.choosePath)
     *   name     the name in the reveal reel and title (Upgrade Arsenal's reels are plain English too)
     *   color    0xRRGGBB of the reveal and the chat line
     *   weight   share of rolls: weight / sum of all weights
     *   starter  what the player is handed at once so the role can be used straight away
     *   clear    what of the role's items a Fate Die takes away before the next role is given
     */
    record Role(String id, int path, String name, int color, int weight, Consumer<ServerPlayer> starter,
                Consumer<ServerPlayer> clear) {
    }

    /**
     * THE ROLE TABLE: the only place the roles, their odds and their starters live.
     *
     * <p>Adding a role is one row here plus its chat line {@code message.bleachmod.paths.role.<id>} in
     * tools/lang/paths.json. The path itself must exist first (a {@code SoulData.PATH_} constant that
     * {@code Progression.choosePath} accepts); nothing else in this class changes. Weights need not sum to 100.
     * Weights: Design/Progression.md, "The role is rolled" (four roles: 35 / 25 / 20 / 20).
     */
    static final List<Role> ROLES = List.of(
            new Role("soul_reaper", SoulData.PATH_SOUL_REAPER, "Soul Reaper", 0x4FA8FF, 35, RoleRoll::asauchi, RoleRoll::clearSwords),
            new Role("fullbringer", SoulData.PATH_FULLBRINGER, "Fullbringer", 0x6BE36B, 25, RoleRoll::focus, RoleRoll::clearFocus),
            new Role("quincy", SoulData.PATH_QUINCY, "Quincy", 0xCFE8FF, 20, RoleRoll::cross, RoleRoll::clearCross),
            // Cero red (Design/Paths.md: the Hollow's stance colour; the Visored's mask Cero in combat.Abilities).
            new Role("hollow", SoulData.PATH_HOLLOW, "Hollow", 0xFF2A2A, 20, RoleRoll::boundMask, RoleRoll::clearHollow));

    /** The Hollow's items, registered by the Combat lane and looked up by id at use time (never imported). */
    private static final Identifier BOUND_MASK = BleachMod.id("bound_mask");
    private static final Identifier SEALED_BLADE = BleachMod.id("arrancar_zanpakuto");
    /** The missing-Bound-Mask warning is logged once per run. */
    private static boolean warnedNoMask;

    private static final String KEY = PathBridge.KEY + "role.";
    /** Upgrade Arsenal's Fate Die: one comes with the first roll, as with its own awakenings. */
    private static final Identifier FATE_DIE = Identifier.fromNamespaceAndPath("upgradearsenal", "fate_die");

    /** True once Upgrade Arsenal took our Fate Die hook (AwakenPaths.reroll): only then is a die handed out. */
    static boolean rerollable;
    /** AwakenPaths.reveal, or null on an Upgrade Arsenal without it. */
    private static Method reveal;
    /**
     * AwakenPaths.reveal with one icon per name: the client also opens Upgrade Arsenal's slot-machine reel screen. Null on
     * an older Upgrade Arsenal, which only flickers the names as titles ({@link #reveal}).
     */
    private static Method revealIcons;
    private static Method spinning;

    /**
     * A role's emblem on the reel: 48x48 pixel art, tools/roles/role_emblems.py. The reveal and the chat line already
     * carry the role's {@link Role#id}; the emblem follows it by convention.
     */
    static String icon(Role role) {
        return BleachMod.MODID + ":textures/gui/roles/" + role.id() + ".png";
    }

    private RoleRoll() {
    }

    /** Players whose first roll waits for a reveal that was still spinning ({@link #tick}). Server thread only. */
    private static final Set<UUID> WAITING = new HashSet<>();

    /**
     * Called once from PathBridge.init: looks up the optional reveal hooks. True when found (PathBridge logs the
     * result); without them the role is told in chat without the spin.
     */
    static boolean init() {
        try {
            reveal = com.upgradearsenal.AwakenPaths.class.getMethod("reveal", ServerPlayer.class, List.class, Component.class,
                    Component.class, int.class, Runnable.class);
            spinning = com.upgradearsenal.AwakenPaths.class.getMethod("spinning", ServerPlayer.class);
        } catch (ReflectiveOperationException | LinkageError e) {
            reveal = null;
            spinning = null;
            revealIcons = null;
            return false;
        }
        try {
            revealIcons = com.upgradearsenal.AwakenPaths.class.getMethod("reveal", ServerPlayer.class, List.class, List.class,
                    Component.class, Component.class, int.class, Runnable.class);
        } catch (ReflectiveOperationException | LinkageError e) {
            revealIcons = null; // an Upgrade Arsenal with the title spin but not the reel screen
        }
        return true;
    }

    /** Every server tick of a player: a first roll that waited for a spin is made once the spin is over. */
    static void tick(ServerPlayer player) {
        if (WAITING.isEmpty() || !WAITING.contains(player.getUUID()) || isSpinning(player)) {
            return;
        }
        WAITING.remove(player.getUUID());
        var data = Progression.get(player);
        // Still the Reiatsu holder with no role (nothing rolled or reset it meanwhile).
        if (PathBridge.ID.equals(com.upgradearsenal.AwakenPaths.current(player)) && (!data.isAwakened() || data.isUndecided())) {
            first(player);
        }
    }

    /** A player left: a waiting roll is dropped (PathBridge's login check rolls it at the next login). */
    static void forget(UUID player) {
        WAITING.remove(player);
    }

    // ------------------------------------------------------------------ rolling

    /**
     * The first roll: a player who picked the Reiatsu card (Upgrade Arsenal has stored the path) or who holds it with no
     * role yet. Wakes their Reiatsu if it sleeps, rolls a role, saves it, hands over its starter and a Fate Die, then
     * plays the reveal. Server only.
     */
    static void first(ServerPlayer player) {
        if (isSpinning(player)) {
            WAITING.add(player.getUUID()); // rolled as soon as the other reveal ends ({@link #tick})
            return;
        }
        Role role = pick(player.getRandom(), null);
        if (!take(player, role)) {
            return; // refused (said why); the player keeps an awakened soul with no role, as the card did before
        }
        if (rerollable) {
            BuiltInRegistries.ITEM.getOptional(FATE_DIE).ifPresent(die -> give(player, new ItemStack(die)));
        }
        show(player, role, true);
    }

    /**
     * Upgrade Arsenal's Fate Die for a Reiatsu holder (AwakenPaths.reroll): a new role, never the same. The old role's
     * items go ({@link Role#clear}), then {@link Progression#forsake} clears the rest as leaving the path does (bound
     * swords, Bleach skill points refunded, stage, rank, release and mask), spirit level and XP stay, and the new role
     * starts at stage 1 with a full pool and its starter. True when rerolled (the die is used up). Server only.
     */
    static boolean reroll(ServerPlayer player) {
        if (isSpinning(player)) {
            return false;
        }
        Role old = byPath(Progression.path(player));
        Role next = pick(player.getRandom(), old);
        if (next == null) {
            return false;
        }
        if (old != null) {
            old.clear().accept(player);
        }
        // The path stays Reiatsu throughout: Upgrade Arsenal is neither told it ended nor told it began again.
        boolean[] taken = {false};
        PathBridge.quietly(player, () -> {
            Progression.forsake(player);
            player.sendSystemMessage(Component.translatable(KEY + "rerolled").withStyle(ChatFormatting.LIGHT_PURPLE));
            taken[0] = take(player, next);
            if (!taken[0]) {
                Progression.awaken(player); // never leave the die spent on a sleeping soul
            }
        });
        if (taken[0]) {
            show(player, next, false);
        }
        return true;
    }

    /** A role by weight; never {@code not} (null = any). Null only when no other role exists. */
    static Role pick(RandomSource random, Role not) {
        int total = 0;
        for (Role r : ROLES) {
            if (r != not) {
                total += Math.max(0, r.weight());
            }
        }
        if (total <= 0) {
            return null;
        }
        int roll = random.nextInt(total);
        for (Role r : ROLES) {
            if (r == not) {
                continue;
            }
            roll -= Math.max(0, r.weight());
            if (roll < 0) {
                return r;
            }
        }
        return null;
    }

    /** Share of all rolls in percent (the first roll's odds; a reroll excludes the old role). */
    static float share(Role role) {
        int total = 0;
        for (Role r : ROLES) {
            total += Math.max(0, r.weight());
        }
        return total <= 0 ? 0f : 100f * Math.max(0, role.weight()) / total;
    }

    static Role byPath(int path) {
        for (Role r : ROLES) {
            if (r.path() == path) {
                return r;
            }
        }
        return null;
    }

    /**
     * Saves the role: the sleeping Reiatsu wakes with no discipline ({@link Progression#awaken}: chat line, aura), then
     * the role becomes the discipline ({@link Progression#choosePath}: no second announcement, so the reveal is not
     * spoiled), then the starter is handed over. False if refused.
     */
    private static boolean take(ServerPlayer player, Role role) {
        Progression.awaken(player); // false for a player already awake with no discipline: fine
        if (!Progression.choosePath(player, role.path())) {
            return false;
        }
        role.starter().accept(player);
        return true;
    }

    /** The reveal (saved already), then the chat lines. Chat only on an Upgrade Arsenal without the reveal. */
    private static void show(ServerPlayer player, Role role, boolean first) {
        String pct = String.format(Locale.ROOT, "%.0f", share(role));
        Runnable after = () -> {
            player.sendSystemMessage(Component.translatable(KEY + "result", role.name(), pct).withColor(role.color()));
            player.sendSystemMessage(Component.translatable(KEY + role.id()).withStyle(ChatFormatting.GRAY));
            if (first && rerollable) {
                player.sendSystemMessage(Component.translatable(KEY + "reroll_hint").withStyle(ChatFormatting.GRAY));
            }
        };
        if (reveal == null) {
            after.run();
            return;
        }
        List<String> names = new ArrayList<>();
        List<String> icons = new ArrayList<>();
        for (Role r : ROLES) {
            names.add(r.name());
            icons.add(icon(r));
        }
        Component result = Component.literal(role.name()).withColor(role.color()).withStyle(ChatFormatting.BOLD);
        Component subtitle = Component.translatable(KEY + "share", pct).withStyle(ChatFormatting.GRAY);
        try {
            if (revealIcons != null) {
                // the pack's reel screen (landing on the role's name among names) and the title spin
                revealIcons.invoke(null, player, names, icons, result, subtitle, role.color(), after);
            } else {
                reveal.invoke(null, player, names, result, subtitle, role.color(), after);
            }
        } catch (ReflectiveOperationException | RuntimeException e) {
            BleachMod.LOGGER.error("Upgrade Arsenal's reveal failed for the Reiatsu role", e);
            after.run();
        }
    }

    private static boolean isSpinning(ServerPlayer player) {
        if (spinning == null) {
            return false;
        }
        try {
            return (boolean) spinning.invoke(null, player);
        } catch (ReflectiveOperationException | RuntimeException e) {
            return false;
        }
    }

    // ------------------------------------------------------------------ starters (mirror the found items' binding)

    /** Soul Reaper: an Asauchi bound to the player, Imprint 0 (as AsauchiItem binds a found one). */
    private static void asauchi(ServerPlayer player) {
        ItemStack sword = new ItemStack(CombatItems.ASAUCHI.get());
        sword.set(CombatComponents.OWNER.get(), player.getUUID());
        sword.set(CombatComponents.IMPRINT.get(), 0);
        give(player, sword);
    }

    /** Fullbringer: the Fullbring Focus a memento becomes (MementoItem), without the Hollow Fragments. */
    private static void focus(ServerPlayer player) {
        give(player, new ItemStack(CombatItems.FULLBRING_FOCUS.get()));
    }

    /** Quincy: a Quincy Cross. A found Cross carries no owner: using it is what makes a Quincy, and choosePath did that. */
    private static void cross(ServerPlayer player) {
        give(player, new ItemStack(CombatItems.QUINCY_CROSS.get()));
    }

    /**
     * Hollow: a Bound Mask (the Encroachment is skipped). Looked up by id: while the Combat lane has not registered it
     * the role stays rolled with no starter, and one warning is logged.
     */
    private static void boundMask(ServerPlayer player) {
        var mask = BuiltInRegistries.ITEM.getOptional(BOUND_MASK);
        if (mask.isPresent()) {
            give(player, new ItemStack(mask.get()));
        } else if (!warnedNoMask) {
            warnedNoMask = true;
            BleachMod.LOGGER.warn("Reiatsu role: Hollow rolled but item {} is not registered; no starter handed over", BOUND_MASK);
        }
    }

    /** Into the inventory, or at the player's feet when it is full (as Upgrade Arsenal's Starter.give). */
    private static void give(ServerPlayer player, ItemStack stack) {
        if (!player.getInventory().add(stack) && !stack.isEmpty()) {
            player.drop(stack, false, Prediction.SERVER_ONLY);
        }
    }

    // ------------------------------------------------------------------ what a Fate Die takes away

    /** Every Asauchi or Zanpakuto bound to the player (forsake would leave them as blank bound Asauchi). */
    private static void clearSwords(ServerPlayer player) {
        Inventory inventory = player.getInventory();
        for (int slot = 0; slot < inventory.getContainerSize(); slot++) {
            ItemStack stack = inventory.getItem(slot);
            if ((stack.is(CombatItems.ASAUCHI.get()) || stack.is(ModKeys.ZANPAKUTO))
                    && player.getUUID().equals(stack.get(CombatComponents.OWNER.get()))) {
                inventory.setItem(slot, ItemStack.EMPTY);
            }
        }
    }

    /** Every Fullbring Focus in the inventory and the charm slots. */
    private static void clearFocus(ServerPlayer player) {
        remove(player, CombatItems.FULLBRING_FOCUS.get().asItem());
    }

    /** Every Quincy Cross in the inventory and the charm slots, and every drawn Reishi bow. */
    private static void clearCross(ServerPlayer player) {
        remove(player, CombatItems.QUINCY_CROSS.get().asItem());
        Inventory inventory = player.getInventory();
        for (int slot = 0; slot < inventory.getContainerSize(); slot++) {
            if (inventory.getItem(slot).getItem() instanceof ReishiBowItem) {
                inventory.setItem(slot, ItemStack.EMPTY);
            }
        }
    }

    /**
     * Every Bound Mask and Sealed Blade in the inventory and the charm slots (by id; nothing to do while unregistered).
     * The Devoured points are the Combat lane's: they reset through {@code Progression.onForsake}.
     */
    private static void clearHollow(ServerPlayer player) {
        BuiltInRegistries.ITEM.getOptional(BOUND_MASK).ifPresent(item -> remove(player, item));
        BuiltInRegistries.ITEM.getOptional(SEALED_BLADE).ifPresent(item -> remove(player, item));
    }

    /**
     * Upgrade Arsenal ends the Reiatsu path (its {@code /arsenal reset} or a switch item): the current role's items go
     * exactly as a Fate Die takes them ({@link Role#clear}, charm slots included), so a leftover Cross, Focus or Mask
     * cannot take the same role again without a roll. Called before {@code Progression.forsake}. Not used by
     * {@code /bleach reset} or the standalone mod.
     */
    static void clearCurrent(ServerPlayer player) {
        Role role = byPath(Progression.path(player));
        if (role != null) {
            role.clear().accept(player);
        }
    }

    private static void remove(ServerPlayer player, net.minecraft.world.item.Item item) {
        Inventory inventory = player.getInventory();
        for (int slot = 0; slot < inventory.getContainerSize(); slot++) {
            if (inventory.getItem(slot).is(item)) {
                inventory.setItem(slot, ItemStack.EMPTY);
            }
        }
        Charms.remove(player, item);
    }
}
