package com.bleachmod.client;

import com.bleachmod.BleachMod;
import com.bleachmod.client.hud.AbilityKeys;
import com.bleachmod.client.hud.Cooldowns;
import com.bleachmod.client.hud.ReiatsuHud;
import com.bleachmod.client.hud.SideHud;
import com.bleachmod.client.hud.SoulFx;
import com.bleachmod.client.hud.SoulWatch;
import com.bleachmod.net.CooldownSyncPayload;

import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModList;
import net.neoforged.neoforge.client.event.ClientPlayerNetworkEvent;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RegisterGuiLayersEvent;
import net.neoforged.neoforge.client.event.RegisterKeyMappingsEvent;
import net.neoforged.neoforge.client.gui.ConfigurationScreen;
import net.neoforged.neoforge.client.gui.IConfigScreenFactory;
import net.neoforged.neoforge.client.gui.VanillaGuiLayers;
import net.neoforged.neoforge.client.network.event.RegisterClientPayloadHandlersEvent;
import net.neoforged.neoforge.common.NeoForge;

/** Reiatsu HUD, screen effects and ability key bindings. Client only. */
public final class HudClient {
    public static void init(IEventBus modBus) {
        modBus.addListener((RegisterKeyMappingsEvent event) -> AbilityKeys.register(event));
        // Spiritual pressure: the relation icons and words, the "pressure weighs on you" line and the pressure vignette.
        com.bleachmod.client.hud.PressureHud.init(modBus);
        // Their client settings (config/bleachmod-hud-client.toml), and the mod's config screen (Mods > Config), which
        // shows every Bleach config file, this one and the other lanes' included.
        com.bleachmod.client.hud.HudConfig.init();
        ModList.get().getModContainerById(BleachMod.MODID).ifPresent(container ->
                container.registerExtensionPoint(IConfigScreenFactory.class, ConfigurationScreen::new));
        com.bleachmod.client.hud.GogglesHud.init(modBus); // Reiatsu Goggles: readout beside the crosshair, lens tint
        modBus.addListener((RegisterGuiLayersEvent event) -> {
            // Screen-edge effects sit right after the vanilla camera overlays, under the crosshair and hotbar.
            event.registerAbove(VanillaGuiLayers.CAMERA_OVERLAYS, BleachMod.id("soul_fx"), SoulFx::render);
            // The bar comes after every vanilla status row so Hud.leftHeight / rightHeight are final when it is placed.
            event.registerAbove(VanillaGuiLayers.AIR_LEVEL, BleachMod.id("reiatsu_bar"), ReiatsuHud::render);
            // What is switched on (strikes, guard, Reikaku), under the crosshair; the pack draws them itself where it can.
            event.registerAbove(VanillaGuiLayers.CROSSHAIR, BleachMod.id("stance_tags"), com.bleachmod.client.hud.StanceTags::render);
        });
        NeoForge.EVENT_BUS.addListener((ClientTickEvent.Post event) -> {
            SoulWatch.tick();
            AbilityKeys.tick();
            SideHud.tick();
        });
        if (com.bleachmod.client.hud.KeyShots.DIR != null) { // development only: -Dbleachmod.keyshots=<folder>
            NeoForge.EVENT_BUS.addListener((ClientTickEvent.Post event) -> com.bleachmod.client.hud.KeyShots.tick());
        }
        // Cooldowns for the technique pips: sent by the server to this player only, when one changes.
        modBus.addListener((RegisterClientPayloadHandlersEvent event) ->
                event.register(CooldownSyncPayload.TYPE, (payload, context) -> Cooldowns.receive(payload)));
        NeoForge.EVENT_BUS.addListener((ClientPlayerNetworkEvent.LoggingIn event) -> {
            Cooldowns.clear();
            SideHud.clear();
            AbilityKeys.hintIfUnbound(event.getPlayer());
        });
        NeoForge.EVENT_BUS.addListener((ClientPlayerNetworkEvent.LoggingOut event) -> {
            Cooldowns.clear();
            SideHud.clear();
        });
    }

    private HudClient() {
    }
}
