package com.bleachmod.client.held;

import com.bleachmod.BleachMod;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.RegisterItemModelsEvent;
import net.neoforged.neoforge.client.event.RegisterRenderPipelinesEvent;

/** Held weapon rendering: the {@code bleachmod:glowing_model} item model type and its pipeline. Client only. */
public final class HeldClient {
    public static void init(IEventBus modBus) {
        modBus.addListener((RegisterRenderPipelinesEvent event) -> GlowRender.registerPipelines(event));
        modBus.addListener((RegisterItemModelsEvent event) -> event.register(BleachMod.id("glowing_model"), GlowingItemModel.MAP_CODEC));
    }

    private HeldClient() {
    }
}
