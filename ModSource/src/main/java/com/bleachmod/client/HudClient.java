package com.bleachmod.client;

import com.bleachmod.BleachMod;
import com.bleachmod.client.hud.AbilityKeys;
import com.bleachmod.client.hud.ReiatsuHud;
import com.bleachmod.client.hud.SoulFx;
import com.bleachmod.client.hud.SoulWatch;

import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RegisterGuiLayersEvent;
import net.neoforged.neoforge.client.event.RegisterKeyMappingsEvent;
import net.neoforged.neoforge.client.gui.VanillaGuiLayers;
import net.neoforged.neoforge.common.NeoForge;

/** Reiatsu HUD, screen effects and ability key bindings. Client only. */
public final class HudClient {
    public static void init(IEventBus modBus) {
        modBus.addListener((RegisterKeyMappingsEvent event) -> AbilityKeys.register(event));
        modBus.addListener((RegisterGuiLayersEvent event) -> {
            // Screen-edge effects sit right after the vanilla camera overlays, under the crosshair and hotbar.
            event.registerAbove(VanillaGuiLayers.CAMERA_OVERLAYS, BleachMod.id("soul_fx"), SoulFx::render);
            // The bar comes after every vanilla status row so Hud.leftHeight / rightHeight are final when it is placed.
            event.registerAbove(VanillaGuiLayers.AIR_LEVEL, BleachMod.id("reiatsu_bar"), ReiatsuHud::render);
        });
        NeoForge.EVENT_BUS.addListener((ClientTickEvent.Post event) -> {
            SoulWatch.tick();
            AbilityKeys.tick();
        });
    }

    private HudClient() {
    }
}
