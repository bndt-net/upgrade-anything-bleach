package com.bleachmod.combat.client;

import com.bleachmod.BleachMod;
import com.bleachmod.combat.CombatBlocks;

import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;

/** Client wiring of the Shrine of Surrender: the altar's sword and the shrine's animated model. Physical client only. */
@EventBusSubscriber(modid = BleachMod.MODID, value = Dist.CLIENT)
public final class SurrenderClient {
    @SubscribeEvent
    public static void onRegisterRenderers(EntityRenderersEvent.RegisterRenderers event) {
        event.registerBlockEntityRenderer(CombatBlocks.SURRENDER_ALTAR_ENTITY.get(), c -> new SurrenderAltarRenderer<>(c));
    }

    private SurrenderClient() {
    }
}
