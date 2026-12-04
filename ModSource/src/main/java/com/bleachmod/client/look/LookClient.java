package com.bleachmod.client.look;

import com.bleachmod.BleachMod;

import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.entity.player.AvatarRenderer;
import net.minecraft.world.entity.player.PlayerModelType;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import net.neoforged.neoforge.client.event.ModelEvent;
import net.neoforged.neoforge.client.renderstate.RegisterRenderStateModifiersEvent;
import net.neoforged.neoforge.registries.NewRegistryEvent;

/**
 * Wires the stage look ({@link LookLayer}) on the physical client: its client option, the standalone piece models, the
 * render-state modifier and the layer on both player renderers (wide and slim). Self-registers, so no shared init file
 * changes.
 */
@EventBusSubscriber(modid = BleachMod.MODID, value = Dist.CLIENT)
public final class LookClient {
    /** Fired once before the client configs are loaded: the option's file is registered here. */
    @SubscribeEvent
    public static void onNewRegistry(NewRegistryEvent event) {
        LookConfig.register();
    }

    @SubscribeEvent
    public static void onModels(ModelEvent.RegisterStandalone event) {
        LookLayer.registerModels(event);
    }

    @SubscribeEvent
    public static void onModifiers(RegisterRenderStateModifiersEvent event) {
        event.registerAvatarEntityModifier(LookLayer.MODIFIER);
    }

    @SubscribeEvent
    public static void onLayers(EntityRenderersEvent.AddLayers event) {
        for (PlayerModelType skin : event.getSkins()) {
            AvatarRenderer<AbstractClientPlayer> renderer = event.getPlayerRenderer(skin);
            if (renderer != null) {
                renderer.addLayer(new LookLayer(renderer, skin == PlayerModelType.SLIM));
            }
        }
    }

    private LookClient() {
    }
}
