package com.bleachmod.client.hud;

import com.bleachmod.BleachMod;
import com.bleachmod.combat.Unbound;
import com.bleachmod.net.Ability;
import com.bleachmod.net.AbilityKeyPayload;
import com.bleachmod.net.ChargeReleasePayload;
import com.bleachmod.net.KeySet;
import com.bleachmod.progression.Progression;
import com.mojang.blaze3d.platform.InputConstants;

import net.minecraft.ChatFormatting;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.network.chat.Component;
import net.neoforged.neoforge.client.event.RegisterKeyMappingsEvent;
import net.neoforged.neoforge.client.network.ClientPacketDistributor;
import net.neoforged.neoforge.client.settings.KeyConflictContext;
import net.neoforged.neoforge.client.settings.KeyModifier;

/**
 * The ability keys (Design/Expansion.md section 8, "Keys"): release (Sneak: the Hollow Mask), special, Shunpo /
 * Hirenkyaku / Bringer Light, the fourth move (Kido, Blut Vene, El Directo, Hierro; the key keeps its old id
 * {@code hollow_mask}), and the three toggles every power in the pack has: empowered strikes, guard and spirit
 * sense ({@code combat.Stances}). The charm screen key ({@code client.charm.CharmClient}) and the skill tree key
 * ({@code client.skill.SkillClient}) are made here too and follow the same rule.
 *
 * <p><b>Standalone</b> the nine keys are listed under Options > Controls in their own "Shonen Awakening: Bleach" category and
 * ship UNBOUND (owner ruling 2026-12-03); {@link #hintIfUnbound} tells the player once per login while any is unset.
 *
 * <p><b>In the pack</b> (Upgrade Arsenal with {@code AwakenPaths.keys}) they are not registered at all, so nothing of
 * this mod shows in Options > Controls (owner ruling 2026-12-04): the pack's power keys drive the abilities
 * ({@link #packKey}: the four moves, "use selected move", and its strikes, guard and sight keys), its path key opens
 * the skill tree, and the charm slots and the skill tree have buttons in the
 * inventory. The {@link KeyMapping} objects still exist, unbound and never pressed, so every reader
 * ({@code consumeClick}, {@code isUnbound}, the HUD key caps) behaves as it does for an unset key.
 * {@code -Dbleachmod.keys=own} lists them in the pack as well.
 *
 * <p>There is no separate "second technique" key. A Soul Reaper's four moves have two sets (the sword's second
 * technique, Bakudo, the Visored's mask), and the set is a toggle (owner request 2026-12-05, it used to be Sneak held):
 * a short tap of the Sneak key, or the {@link #SWAP} key, switches it and it stays ({@link KeySet}). The Quincy, the
 * Fullbringer and the Hollow have one set and no toggle (owner ruling 2026-12-05, {@code KeySlots.twoSets}): their
 * stage, form and held item pick what a key does. Holding Sneak to crouch changes nothing, and Sneak still crouches.
 * IN_GAME conflict context so the keys never fire inside screens.
 */
public final class AbilityKeys {
    public static final KeyMapping.Category CATEGORY = new KeyMapping.Category(BleachMod.id("soul_reaper"));

    public static final KeyMapping RELEASE = key("release");
    public static final KeyMapping SPECIAL = key("special");
    public static final KeyMapping SHUNPO = key("shunpo");
    public static final KeyMapping MASK = key("hollow_mask");
    /** Empowered strikes on or off: Reiatsu-clad strikes, Blut Arterie, Bringer strike. */
    public static final KeyMapping STRIKE = key("strike");
    /** Guard on or off: Reiatsu Guard, Bringer Guard; a Quincy's is Blut Vene. */
    public static final KeyMapping GUARD = key("guard");
    /** Reikaku (spirit sense) on or off. */
    public static final KeyMapping SENSE = key("sense");
    /** Switches between the two ability sets (a tap of Sneak does the same). */
    public static final KeyMapping SWAP = key("swap_set");

    /** {@code -Dbleachmod.keys=own}: list this mod's own keys in Options > Controls even where the pack's keys drive it. */
    private static final boolean FORCE_OWN = "own".equalsIgnoreCase(System.getProperty("bleachmod.keys"));

    /** An unbound key in the mod's category; other client classes (charm screen, skill tree) make theirs here too. */
    public static KeyMapping key(String name) {
        return new KeyMapping("key.bleachmod." + name, KeyConflictContext.IN_GAME, KeyModifier.NONE, InputConstants.UNKNOWN, CATEGORY);
    }

    public static void register(RegisterKeyMappingsEvent event) {
        if (listed()) {
            event.registerCategory(CATEGORY);
            event.register(RELEASE);
            event.register(SPECIAL);
            event.register(SHUNPO);
            event.register(MASK);
            event.register(STRIKE);
            event.register(GUARD);
            event.register(SENSE);
            event.register(SWAP);
        }
        linkPackHud();
    }

    /**
     * True when this mod's own keys belong in Options > Controls: always standalone, never where the pack's keys drive
     * the mod (unless {@code -Dbleachmod.keys=own}). The charm and skill tree keys ask this before registering theirs.
     * Safe to call from any key-registration listener, in any order: the first call links the pack's keys.
     */
    public static boolean listed() {
        return !packKeys() || FORCE_OWN;
    }

    /** True where Upgrade Arsenal hands its ability keys to this mod (the pack). Links them on the first call. */
    public static synchronized boolean packKeys() {
        if (!linkTried) {
            linkTried = true;
            linkPackKeys();
        }
        return packKeys;
    }

    /**
     * Beside the pack's keys, the pack's HUD: with the patched Upgrade Arsenal ({@code AwakenPaths.hud}) a Reiatsu
     * holder's bar and four moves are drawn in that mod's HUD cluster, like every other power, and this mod's own bar
     * and pips step aside ({@link PackHud}). Called by name like {@link #linkPackKeys}; silent without the hook.
     */
    private static void linkPackHud() {
        PackHud.link();
    }

    /**
     * In the pack every awakened power shares one set of binds: Upgrade Arsenal's ability keys (Z V B N and M by
     * default). With the patched Upgrade Arsenal ({@code AwakenPaths.keys}, bleach-addons) a player whose power is
     * Reiatsu gets those keys handed to {@link #packKey}. Called by name, so nothing of Upgrade Arsenal is loaded when
     * it is absent, and an older build without the hook is left alone (this mod's own keys are then listed as they
     * are standalone).
     */
    private static void linkPackKeys() {
        try {
            Class.forName("com.upgradearsenal.AwakenPaths")
                    .getMethod("keys", String.class, java.util.function.IntConsumer.class)
                    .invoke(null, "reiatsu", (java.util.function.IntConsumer) AbilityKeys::packKey);
            packKeys = true;
            BleachMod.LOGGER.info("Upgrade Arsenal ability keys: Reiatsu answers to the pack's binds{}",
                    FORCE_OWN ? "; this mod's own keys stay listed (-Dbleachmod.keys=own)" : "; this mod's own keys are not listed in Controls");
        } catch (ReflectiveOperationException | LinkageError e) {
            packKeys = false;
        }
    }

    private static boolean linkTried;
    /** True once Upgrade Arsenal hands its ability keys to this mod for Reiatsu holders. */
    private static boolean packKeys;
    /** Upgrade Arsenal's key for each of ours, by its mapping name (no class of that mod is needed to read it). */
    private static final String[][] PACK_KEY_NAMES = {
            {"release", "key.upgradearsenal.move_1"}, {"special", "key.upgradearsenal.move_2"},
            {"shunpo", "key.upgradearsenal.move_3"}, {"hollow_mask", "key.upgradearsenal.move_4"}};

    /**
     * One press of a pack power key by a Reiatsu holder: move 1 release, move 2 special (Sneak: second technique),
     * move 3 Shunpo / Hirenkyaku / Bringer Light, move 4 the role's fourth move ({@code combat.KeySlots}). "Use selected move" arrives as the
     * selected move's number (next / previous and the wheel pick it; it starts on the special), or as -1 from an
     * Upgrade Arsenal without that, which is the special. -2 the sight key (Reikaku), -3 the strikes key, -4 the guard
     * key. Returns true when the press was sent to the server.
     */
    public static boolean packKey(int slot) {
        Ability ability = switch (slot) {
            case 0 -> Ability.RELEASE;
            case 1, -1 -> Ability.SPECIAL;
            case 2 -> Ability.SHUNPO;
            case 3 -> Ability.MASK;
            case -2 -> Ability.SENSE;
            case -3 -> Ability.STRIKE;
            case -4 -> Ability.GUARD;
            default -> null;
        };
        boolean send = ability != null && canSend();
        BleachMod.LOGGER.debug("Pack ability key {}: {}{}", slot, ability, send ? "" : " (not sent)");
        if (send) {
            ClientPacketDistributor.sendToServer(new AbilityKeyPayload(ability, KeySet.local()));
            // a move key, or "use selected move" (which also arrives as the selected move's number)
            String cast = "key.upgradearsenal.cast_selected";
            if (slot >= 0 && slot <= 3) {
                watchRelease(ability, mappingsNamed("key.upgradearsenal.move_" + (slot + 1), cast));
            } else if (slot == -1) {
                watchRelease(ability, mappingsNamed(cast));
            }
        }
        return send;
    }

    /**
     * The key that sent the last move press, watched until it is let go: the server holds some moves while their key is
     * down (a Cero held to charge, {@code combat.Delayed.hold}) and fires them on {@link ChargeReleasePayload}. Every
     * move press is watched; the server ignores a release for a move that is not charging.
     */
    private static Ability watched;
    private static KeyMapping[] watchedKeys = new KeyMapping[0];

    /** Only the four moves can hold a charge; the toggles never do. No mapping found: the server's cap fires it. */
    private static void watchRelease(Ability ability, KeyMapping... keys) {
        boolean move = ability == Ability.RELEASE || ability == Ability.SPECIAL || ability == Ability.SHUNPO || ability == Ability.MASK;
        watched = move && keys.length > 0 ? ability : null;
        watchedKeys = watched == null ? new KeyMapping[0] : keys;
    }

    /** Each client tick: once none of the watched keys is down, tells the server the charge's key was let go. */
    private static void checkRelease() {
        if (watched == null) {
            return;
        }
        for (KeyMapping key : watchedKeys) {
            if (key.isDown()) {
                return;
            }
        }
        if (Minecraft.getInstance().getConnection() != null) {
            ClientPacketDistributor.sendToServer(new ChargeReleasePayload(watched));
        }
        watched = null;
        watchedKeys = new KeyMapping[0];
    }

    private static KeyMapping[] mappingsNamed(String... names) {
        java.util.List<KeyMapping> found = new java.util.ArrayList<>();
        for (KeyMapping other : Minecraft.getInstance().options.keyMappings) {
            for (String name : names) {
                if (other.getName().equals(name)) {
                    found.add(other);
                }
            }
        }
        return found.toArray(new KeyMapping[0]);
    }

    /** The pack key standing in for {@code mapping} while it is unbound, or null (no pack keys, or not one of ours). */
    private static KeyMapping packKeyFor(KeyMapping mapping) {
        if (!packKeys) {
            return null;
        }
        for (String[] pair : PACK_KEY_NAMES) {
            if (mapping.getName().equals("key.bleachmod." + pair[0])) {
                for (KeyMapping other : Minecraft.getInstance().options.keyMappings) {
                    if (other.getName().equals(pair[1])) {
                        return other.isUnbound() ? null : other;
                    }
                }
            }
        }
        return null;
    }

    /** Every client tick: one packet per press. Presses made while a screen is open are dropped. */
    public static void tick() {
        checkRelease(); // before this tick's presses, so a new press is watched from the next tick on
        pollSet();
        poll(RELEASE, Ability.RELEASE);
        poll(SPECIAL, Ability.SPECIAL);
        poll(SHUNPO, Ability.SHUNPO);
        poll(MASK, Ability.MASK);
        poll(STRIKE, Ability.STRIKE);
        poll(GUARD, Ability.GUARD);
        poll(SENSE, Ability.SENSE);
        if (packKeys && !packGlueFailed) {
            // The only reference to the pack glue: the JVM loads PackKeys (and Upgrade Arsenal's client classes) here,
            // and only where AwakenPaths.keys exists. A build of Upgrade Arsenal that does not fit it only loses the glue.
            try {
                com.bleachmod.compat.arsenal.PackKeys.tick(AbilityKeys::packKey);
            } catch (LinkageError | RuntimeException e) {
                packGlueFailed = true;
                BleachMod.LOGGER.warn("Pack key glue disabled (this Upgrade Arsenal version does not fit it): {}", e.toString());
            }
        }
        if (!linksLogged) {
            linksLogged = true;
            logPackLinks();
        }
    }

    /** A Sneak press let go within this many ticks is a tap: it switches the ability set. Longer is just crouching. */
    private static final int SNEAK_TAP_TICKS = 5;
    private static int clock;
    private static boolean sneakWasDown;
    private static int sneakDownAt;

    /**
     * The ability set toggle: the {@link #SWAP} key, or a short tap of the Sneak key (the pack lists none of this mod's
     * keys, and Sneak was the modifier before). Sneak itself is left alone: it is only read, never consumed. With the
     * "toggle crouch" option a tap is a quick on and off.
     */
    private static void pollSet() {
        clock++;
        boolean ready = canSend();
        while (SWAP.consumeClick()) {
            if (ready) {
                swapSet();
            }
        }
        boolean down = ready && Minecraft.getInstance().options.keyShift.isDown();
        if (down && !sneakWasDown) {
            sneakDownAt = clock;
        } else if (!down && sneakWasDown && ready && clock - sneakDownAt <= SNEAK_TAP_TICKS) {
            swapSet();
        }
        sneakWasDown = down;
    }

    private static void swapSet() {
        LocalPlayer player = Minecraft.getInstance().player;
        if (player == null || !com.bleachmod.combat.KeySlots.twoSets(player)) {
            // Only a Soul Reaper's keys have a second set; the other paths have one, and a tap of Sneak is only a crouch.
            KeySet.setLocal(false);
            return;
        }
        KeySet.setLocal(!KeySet.local());
        player.sendOverlayMessage(Component.translatable(KeySet.local() ? "hud.bleachmod.set.second" : "hud.bleachmod.set.first"));
    }

    private static boolean packGlueFailed;
    private static boolean linksLogged;

    /**
     * Once, on the first client tick (after every client hook has been tried): one line naming which of Upgrade
     * Arsenal's client hooks this build linked, so a mismatched pair of jars shows in the log. {@code spare} and
     * {@code opener} are linked by PackKeys and the skill lane; here they are looked up by name only.
     */
    private static void logPackLinks() {
        if (!net.neoforged.fml.ModList.get().isLoaded("upgradearsenal")) {
            return;
        }
        BleachMod.LOGGER.info("Upgrade Arsenal client hooks: keys {}, spare {}, {}, opener {}",
                packKeys ? "yes" : "NO", packKeys && hasPackHook("spare", java.util.function.IntPredicate.class) ? "yes" : "NO",
                PackHud.links(), hasPackHook("opener", String.class, Runnable.class) ? "yes" : "NO");
    }

    private static boolean hasPackHook(String method, Class<?>... types) {
        try {
            Class.forName("com.upgradearsenal.AwakenPaths").getMethod(method, types);
            return true;
        } catch (ReflectiveOperationException | LinkageError e) {
            return false;
        }
    }

    /** On joining a world: one chat line while any of the four ability keys is listed and has no key (never in the pack). */
    public static void hintIfUnbound(LocalPlayer player) {
        KeySet.setLocal(false); // a new world starts on the first ability set
        if (!listed()) {
            return; // the pack's ability keys drive them; this mod's own are not listed
        }
        if (RELEASE.isUnbound() || SPECIAL.isUnbound() || SHUNPO.isUnbound() || MASK.isUnbound()) {
            player.sendSystemMessage(Component.translatable("message.bleachmod.keys_unbound").withStyle(ChatFormatting.AQUA));
        }
    }

    /**
     * A key's name squeezed to at most 3 characters for the HUD pips ("R", "F4", "LS" for Left Shift, "MB4"), or null
     * while the key is unbound. Read-only.
     */
    public static String shortLabel(KeyMapping mapping) {
        if (mapping.isUnbound()) {
            KeyMapping pack = packKeyFor(mapping);
            if (pack == null) {
                return null;
            }
            mapping = pack; // unbound here, but the pack's key casts it
        }
        String name = mapping.getTranslatedKeyMessage().getString().trim();
        if (name.length() <= 3) {
            return name.toUpperCase(java.util.Locale.ROOT);
        }
        String[] words = name.split("[\\s_-]+");
        if (words.length == 1) {
            return name.substring(0, 1).toUpperCase(java.util.Locale.ROOT) + name.substring(1, 3).toLowerCase(java.util.Locale.ROOT);
        }
        StringBuilder out = new StringBuilder();
        for (String word : words) {
            if (!word.isEmpty() && out.length() < 3) {
                // keep numbers whole ("Button 4" -> "B4"), else the initial
                out.append(Character.isDigit(word.charAt(0)) ? word : word.substring(0, 1).toUpperCase(java.util.Locale.ROOT));
            }
        }
        return out.length() > 3 ? out.substring(0, 3) : out.toString();
    }

    /** Ability keys that were down at the end of the last poll: their clicks now are the OS's auto-repeat, not presses. */
    private static final java.util.Set<KeyMapping> HELD = new java.util.HashSet<>();

    /**
     * One press per physical key-down. Holding a key makes the OS repeat it and Minecraft counts every repeat as a
     * click, which restarted a held Cero's charge, recast wind-ups and flipped toggles (owner report 2026-12-05).
     */
    private static void poll(KeyMapping mapping, Ability ability) {
        boolean wasDown = HELD.contains(mapping);
        boolean pressed = false;
        while (mapping.consumeClick()) {
            pressed = true;
        }
        if (pressed && !wasDown && canSend()) {
            ClientPacketDistributor.sendToServer(new AbilityKeyPayload(ability, KeySet.local()));
            watchRelease(ability, mapping);
        }
        if (mapping.isDown()) {
            HELD.add(mapping);
        } else {
            HELD.remove(mapping);
        }
    }

    private static boolean canSend() {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer player = mc.player;
        // Every ability needs an awakened player (any path: Quincy and Fullbringers use the same keys), or Creative, where
        // any Zanpakuto answers to anyone (combat.Unbound); the server checks the rest.
        return player != null && mc.getConnection() != null && mc.gui.screen() == null
                && !player.isSpectator() && (Progression.get(player).isAwakened() || Unbound.active(player));
    }

    private AbilityKeys() {
    }
}
