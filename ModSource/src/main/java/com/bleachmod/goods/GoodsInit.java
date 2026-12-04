package com.bleachmod.goods;

import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.common.NeoForge;

/**
 * Goods: food, rice, utility items and decoration (Design/Expansion.md section 8). Client rendering (the Zanpakuto
 * Stand) registers itself in {@code goods.client.GoodsClient}.
 */
public final class GoodsInit {
    public static void init(IEventBus modBus) {
        GoodsBlocks.init();
        GoodsItems.init();
        GoodsBlocks.BLOCKS.register(modBus);
        GoodsBlocks.BLOCK_ENTITIES.register(modBus);
        GoodsItems.ITEMS.register(modBus);
        GoodsItems.COMPONENTS.register(modBus);
        GoodsAttachments.REGISTER.register(modBus);

        NeoForge.EVENT_BUS.addListener(GoodsEvents::onPlayerTick);
        NeoForge.EVENT_BUS.addListener(GoodsEvents::onItemAttributes);
        NeoForge.EVENT_BUS.addListener(GoodsEvents::onTooltip);
        NeoForge.EVENT_BUS.addListener(GoodsEvents::onSpawnPlacement);
        NeoForge.EVENT_BUS.addListener(GoodsEvents::onBlockDrops);
        NeoForge.EVENT_BUS.addListener(GoodsEvents::onAttack);
        NeoForge.EVENT_BUS.addListener(GoodsEvents::onLogout);
        NeoForge.EVENT_BUS.addListener(GoodsEvents::onServerStopped);
        NeoForge.EVENT_BUS.addListener(GoodsEvents::onItemCrafted);
        // Lowest: a listener that cancels the death runs first. Low: after NeoForge copies attachments on respawn.
        NeoForge.EVENT_BUS.addListener(EventPriority.LOWEST, GoodsEvents::onDeath);
        NeoForge.EVENT_BUS.addListener(EventPriority.LOW, GoodsEvents::onClone);
    }

    private GoodsInit() {
    }
}
