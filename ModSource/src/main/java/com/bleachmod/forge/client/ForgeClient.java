package com.bleachmod.forge.client;

import com.bleachmod.BleachMod;
import com.bleachmod.forge.ForgeBlocks;

import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;

/**
 * Client wiring of the forge: the piece drawn on the Soul Forge and the Forge Anvil, and the built Great Forge's animated
 * model on the Heart. Physical client only.
 */
@EventBusSubscriber(modid = BleachMod.MODID, value = Dist.CLIENT)
public final class ForgeClient {
    @SubscribeEvent
    public static void onRegisterRenderers(EntityRenderersEvent.RegisterRenderers event) {
        event.registerBlockEntityRenderer(ForgeBlocks.SOUL_FORGE_ENTITY.get(), PieceRenderer::new);
        event.registerBlockEntityRenderer(ForgeBlocks.FORGE_ANVIL_ENTITY.get(), PieceRenderer::new);
        event.registerBlockEntityRenderer(ForgeBlocks.FORGE_HEART_ENTITY.get(), c -> new ForgeHeartRenderer<>(c));
    }

    private ForgeClient() {
    }
}
