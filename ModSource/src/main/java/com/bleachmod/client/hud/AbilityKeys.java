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
            return null;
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
