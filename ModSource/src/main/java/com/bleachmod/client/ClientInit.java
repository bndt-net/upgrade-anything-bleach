package com.bleachmod.client;

import net.neoforged.bus.api.IEventBus;

/** Client entry point: hands off to each lane's client class. Only loaded on the physical client. */
public final class ClientInit {
    public static void init(IEventBus modBus) {
        HudClient.init(modBus);
        CombatClient.init(modBus);
        EntityClient.init(modBus);
        WorldClient.init(modBus);
        QuestClient.init(modBus);
        VfxClient.init(modBus);
        com.bleachmod.client.skill.SkillClient.init(modBus);
        com.bleachmod.client.held.HeldClient.init(modBus);
    }

    private ClientInit() {
    }
}
