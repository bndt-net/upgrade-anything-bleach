package com.bleachmod.forge;

import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.common.NeoForge;

/**
 * The forging loop and the Great Forge (Design/Expansion.md sections 10 and 12.1-12.2). Client rendering registers
 * itself in {@code forge.client.ForgeClient}. Hooked up with one line in {@code BleachMod}: {@code ForgeInit.init(modBus);}
 */
public final class ForgeInit {
    public static void init(IEventBus modBus) {
        ForgeComponents.init();
        ForgeBlocks.init();
        ForgeItems.init();
        ForgeComponents.REGISTER.register(modBus);
        ForgeBlocks.BLOCKS.register(modBus);
        ForgeBlocks.BLOCK_ENTITIES.register(modBus);
        ForgeItems.ITEMS.register(modBus);
        com.bleachmod.quest.MultiblockGuide.register(GreatForge::guide); // handbook Structures tab

        NeoForge.EVENT_BUS.addListener(ForgeEvents::onLeftClickBlock);
        NeoForge.EVENT_BUS.addListener(ForgeEvents::onItemAttributes);
        NeoForge.EVENT_BUS.addListener(ForgeEvents::onBreakSpeed);
        NeoForge.EVENT_BUS.addListener(ForgeEvents::onTooltip);
    }

    private ForgeInit() {
    }
}
