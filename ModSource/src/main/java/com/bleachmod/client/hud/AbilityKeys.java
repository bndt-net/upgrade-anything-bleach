package com.bleachmod.client.hud;

import com.bleachmod.BleachMod;
import com.bleachmod.combat.Unbound;
import com.bleachmod.net.Ability;
import com.bleachmod.net.AbilityKeyPayload;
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
 * The ability keys, in their own "Bleach: Soul Reaper" category (Design/Expansion.md section 8, "Keys"): release,
 * special, Hollow Mask / Blut Vene, Shunpo / Hirenkyaku / Bringer Light. The charm screen key is registered by
 * {@code client.charm.CharmClient}.
 *
 * <p>Owner ruling 2026-12-03: every key ships UNBOUND. The pack this mod lives in (Upgrade Anything) already uses most
 * of the keyboard, so the player picks the keys; {@link #hintIfUnbound} tells them once per login while any is unset.
 * There is no separate "second technique" key: the server reads Sneak + special as the second technique.
 * IN_GAME conflict context so the keys never fire inside screens.
 */
public final class AbilityKeys {
    public static final KeyMapping.Category CATEGORY = new KeyMapping.Category(BleachMod.id("soul_reaper"));

    public static final KeyMapping RELEASE = key("release");
    public static final KeyMapping SPECIAL = key("special");
    public static final KeyMapping SHUNPO = key("shunpo");
    public static final KeyMapping MASK = key("hollow_mask");

    /** An unbound key in the mod's category; other client classes (charm screen) make theirs here too. */
    public static KeyMapping key(String name) {
        return new KeyMapping("key.bleachmod." + name, KeyConflictContext.IN_GAME, KeyModifier.NONE, InputConstants.UNKNOWN, CATEGORY);
    }

    public static void register(RegisterKeyMappingsEvent event) {
        event.registerCategory(CATEGORY);
        event.register(RELEASE);
        event.register(SPECIAL);
        event.register(SHUNPO);
        event.register(MASK);
        linkPackKeys();
        linkPackHud();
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
     * it is absent, and an older build without the hook is left alone. This mod's own keys keep working beside them.
     */
    private static void linkPackKeys() {
        try {
            Class.forName("com.upgradearsenal.AwakenPaths")
                    .getMethod("keys", String.class, java.util.function.IntConsumer.class)
                    .invoke(null, "reiatsu", (java.util.function.IntConsumer) AbilityKeys::packKey);
            packKeys = true;
            BleachMod.LOGGER.info("Upgrade Arsenal ability keys: Reiatsu answers to the pack's binds");
        } catch (ReflectiveOperationException | LinkageError e) {
            packKeys = false;
        }
    }

    /** True once Upgrade Arsenal hands its ability keys to this mod for Reiatsu holders. */
    private static boolean packKeys;
    /** Upgrade Arsenal's key for each of ours, by its mapping name (no class of that mod is needed to read it). */
    private static final String[][] PACK_KEY_NAMES = {
            {"release", "key.upgradearsenal.move_1"}, {"special", "key.upgradearsenal.move_2"},
            {"shunpo", "key.upgradearsenal.move_3"}, {"hollow_mask", "key.upgradearsenal.move_4"}};

    /**
     * One press of a pack ability key by a Reiatsu holder: move 1 release, move 2 special (Sneak: second technique),
     * move 3 Shunpo / Hirenkyaku / Bringer Light, move 4 Hollow Mask / Blut Vene; "cast selected" (-1) is the special.
     */
    public static void packKey(int slot) {
        Ability ability = switch (slot) {
            case 0 -> Ability.RELEASE;
            case 1, -1 -> Ability.SPECIAL;
            case 2 -> Ability.SHUNPO;
            case 3 -> Ability.MASK;
            default -> null;
        };
        if (ability != null && canSend()) {
            ClientPacketDistributor.sendToServer(new AbilityKeyPayload(ability));
        }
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
        poll(RELEASE, Ability.RELEASE);
        poll(SPECIAL, Ability.SPECIAL);
        poll(SHUNPO, Ability.SHUNPO);
        poll(MASK, Ability.MASK);
    }

    /** On joining a world: one chat line while any of the four ability keys has no key. */
    public static void hintIfUnbound(LocalPlayer player) {
        if (packKeys) {
            return; // the pack's ability keys already drive them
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

    private static void poll(KeyMapping mapping, Ability ability) {
        while (mapping.consumeClick()) {
            if (canSend()) {
                ClientPacketDistributor.sendToServer(new AbilityKeyPayload(ability));
            }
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
