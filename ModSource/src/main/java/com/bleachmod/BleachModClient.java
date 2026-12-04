package com.bleachmod;

import com.bleachmod.client.ClientInit;
import com.bleachmod.client.charm.CharmClient;

import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModContainer;
import net.neoforged.fml.common.Mod;

/** Client-only entry point. Never reference this class from common code. */
@Mod(value = BleachMod.MODID, dist = Dist.CLIENT)
public class BleachModClient {
    public BleachModClient(IEventBus modBus, ModContainer container) {
        ClientInit.init(modBus);
        CharmClient.init(modBus);
    }
}
