package com.bleachmod.goods.client;

import com.bleachmod.BleachMod;
import com.bleachmod.goods.GoodsBlocks;

import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;

/** Client wiring of the goods: the Zanpakuto Stand's sword renderer and the drying rack's hanging items. Physical client only. */
@EventBusSubscriber(modid = BleachMod.MODID, value = Dist.CLIENT)
public final class GoodsClient {
    @SubscribeEvent
    public static void onRegisterRenderers(EntityRenderersEvent.RegisterRenderers event) {
        event.registerBlockEntityRenderer(GoodsBlocks.ZANPAKUTO_STAND_ENTITY.get(), ZanpakutoStandRenderer::new);
        event.registerBlockEntityRenderer(GoodsBlocks.DRYING_RACK_ENTITY.get(), DryingRackRenderer::new);
    }

    private GoodsClient() {
    }
}
