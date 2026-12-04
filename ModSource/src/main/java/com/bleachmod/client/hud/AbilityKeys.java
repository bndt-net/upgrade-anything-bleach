package com.bleachmod.client.hud;

import com.bleachmod.BleachMod;
import com.bleachmod.net.Ability;
import com.bleachmod.net.AbilityKeyPayload;
import com.bleachmod.progression.Progression;
import com.mojang.blaze3d.platform.InputConstants;

import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.neoforged.neoforge.client.event.RegisterKeyMappingsEvent;
import net.neoforged.neoforge.client.network.ClientPacketDistributor;
import net.neoforged.neoforge.client.settings.KeyConflictContext;
import net.neoforged.neoforge.client.settings.KeyModifier;

/**
 * The ability keys, in their own "Bleach: Soul Reaper" category (Design/Expansion.md section 8, "Keys"): Z release,
 * X special, Shift + X second technique, C Hollow Mask / Blut Vene, V Shunpo / Hirenkyaku / Bringer Light. The charm
 * screen (Shift + C) is registered by {@code client.charm.CharmClient}. All rebindable; IN_GAME conflict context so they
 * never fire inside screens. Codes are SDL scancodes (InputConstants.KEY_*). A binding with a modifier wins over the
 * plain one (NeoForge KeyMappingLookup), so Shift + X never also fires X.
 * Vanilla 26.3 clashes: X and C are the Creative "Load / Save Hotbar Activator" keys (only used together with a number key).
 */
public final class AbilityKeys {
    public static final KeyMapping.Category CATEGORY = new KeyMapping.Category(BleachMod.id("soul_reaper"));

    public static final KeyMapping RELEASE = key("release", KeyModifier.NONE, InputConstants.KEY_Z);
    public static final KeyMapping SPECIAL = key("special", KeyModifier.NONE, InputConstants.KEY_X);
    /**
     * Second technique. Sends SPECIAL: the server picks the second technique when the player is sneaking, which Shift
     * (the default modifier and the default sneak key) makes true. Rebinding it without Shift gives the first technique
     * until the Combat lane handles a dedicated ability id.
     */
    public static final KeyMapping SECOND = key("second_technique", KeyModifier.SHIFT, InputConstants.KEY_X);
    public static final KeyMapping SHUNPO = key("shunpo", KeyModifier.NONE, InputConstants.KEY_V);
    public static final KeyMapping MASK = key("hollow_mask", KeyModifier.NONE, InputConstants.KEY_C);

    private static KeyMapping key(String name, KeyModifier modifier, int scancode) {
        return new KeyMapping("key.bleachmod." + name, KeyConflictContext.IN_GAME, modifier, InputConstants.Type.KEYBOARD, scancode, CATEGORY);
    }

    public static void register(RegisterKeyMappingsEvent event) {
        event.registerCategory(CATEGORY);
        event.register(RELEASE);
        event.register(SPECIAL);
        event.register(SECOND);
        event.register(SHUNPO);
        event.register(MASK);
    }

    /** Every client tick: one packet per press. Presses made while a screen is open are dropped. */
    public static void tick() {
        poll(RELEASE, Ability.RELEASE);
        poll(SPECIAL, Ability.SPECIAL);
        poll(SECOND, Ability.SPECIAL);
        poll(SHUNPO, Ability.SHUNPO);
        poll(MASK, Ability.MASK);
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
        // Every ability needs an awakened player (any path: Quincy and Fullbringers use the same keys); the server checks the rest.
        return player != null && mc.getConnection() != null && mc.gui.screen() == null
                && !player.isSpectator() && Progression.get(player).isAwakened();
    }

    private AbilityKeys() {
    }
}
