package com.bleachmod.client.charm;

import com.bleachmod.charm.Charms;
import com.bleachmod.client.hud.AbilityKeys;
import com.bleachmod.net.OpenCharmsPayload;
import com.mojang.blaze3d.platform.InputConstants;

import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.entity.player.AvatarRenderer;
import net.minecraft.world.entity.player.PlayerModelType;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import net.neoforged.neoforge.client.event.ModelEvent;
import net.neoforged.neoforge.client.event.RegisterKeyMappingsEvent;
import net.neoforged.neoforge.client.event.RegisterMenuScreensEvent;
import net.neoforged.neoforge.client.network.ClientPacketDistributor;
import net.neoforged.neoforge.client.renderstate.RegisterRenderStateModifiersEvent;
import net.neoforged.neoforge.client.settings.KeyConflictContext;
import net.neoforged.neoforge.client.settings.KeyModifier;
import net.neoforged.neoforge.common.NeoForge;

/**
 * Client side of the charm slots: the screen and its key (in the mod's key category; unbound by default like every key
 * of this mod, owner ruling 2026-12-03; not listed at all in the pack, {@link AbilityKeys#listed}).
 * Also wires the worn-charm rendering ({@link CharmLayer}): standalone worn models, the render-state modifier and the
 * layer on both player renderers (wide and slim).
 */
public final class CharmClient {
    public static final KeyMapping OPEN = AbilityKeys.key("charms");

    public static void init(IEventBus modBus) {
        modBus.addListener((RegisterKeyMappingsEvent event) -> {
            if (AbilityKeys.listed()) { // not in the pack: the charm slots have their toggle in the inventory
                event.register(OPEN);
            }
        });
        modBus.addListener((RegisterMenuScreensEvent event) -> event.register(Charms.MENU.get(), CharmScreen::new));
        NeoForge.EVENT_BUS.addListener((ClientTickEvent.Post event) -> tick());
        modBus.addListener(CharmLayer::registerModels);
        modBus.addListener((RegisterRenderStateModifiersEvent event) -> event.registerAvatarEntityModifier(CharmLayer.MODIFIER));
        modBus.addListener(CharmClient::addLayers);
        CharmInventory.init();
        CharmShots.init();
    }

    private static void addLayers(EntityRenderersEvent.AddLayers event) {
        for (PlayerModelType skin : event.getSkins()) {
            AvatarRenderer<AbstractClientPlayer> renderer = event.getPlayerRenderer(skin);
            if (renderer != null) {
                renderer.addLayer(new CharmLayer(renderer, skin == PlayerModelType.SLIM));
            }
        }
    }

    private static void tick() {
        Minecraft mc = Minecraft.getInstance();
        while (OPEN.consumeClick()) {
            if (mc.player != null && mc.getConnection() != null && mc.gui.screen() == null && !mc.player.isSpectator()) {
                ClientPacketDistributor.sendToServer(OpenCharmsPayload.INSTANCE);
            }
        }
    }

    private CharmClient() {
    }
}
