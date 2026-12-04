package com.bleachmod.goods.client;

import java.util.List;

import com.bleachmod.BleachMod;
import com.bleachmod.goods.GoodsBlocks;

import net.minecraft.client.color.block.BlockTintSources;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import net.neoforged.neoforge.client.event.RegisterColorHandlersEvent;

/**
 * Client wiring of the goods: the Zanpakuto Stand's sword renderer, the drying rack's hanging items and the persimmon
 * leaves' biome colour. Physical client only.
 */
@EventBusSubscriber(modid = BleachMod.MODID, value = Dist.CLIENT)
public final class GoodsClient {
    @SubscribeEvent
    public static void onRegisterRenderers(EntityRenderersEvent.RegisterRenderers event) {
        event.registerBlockEntityRenderer(GoodsBlocks.ZANPAKUTO_STAND_ENTITY.get(), ZanpakutoStandRenderer::new);
        event.registerBlockEntityRenderer(GoodsBlocks.DRYING_RACK_ENTITY.get(), DryingRackRenderer::new);
    }

    /** Persimmon leaves take the biome's foliage colour, as vanilla oak leaves do (tint index 0 of their model). */
    @SubscribeEvent
    public static void onRegisterBlockTints(RegisterColorHandlersEvent.BlockTintSources event) {
        event.register(List.of(BlockTintSources.foliage()), GoodsBlocks.PERSIMMON_LEAVES.get());
    }

    private GoodsClient() {
    }
}
