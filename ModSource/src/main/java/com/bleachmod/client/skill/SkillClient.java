package com.bleachmod.client.skill;

import com.bleachmod.client.hud.AbilityKeys;

import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RegisterKeyMappingsEvent;
import net.neoforged.neoforge.client.event.ScreenEvent;
import net.neoforged.neoforge.common.NeoForge;

/**
 * Client wiring of the skill tree: its key (unbound, in the mod's key category), the inventory "Skills" button.
 * Call {@code SkillClient.init(modBus)} from the client init. CLIENT class.
 */
public final class SkillClient {
    public static final KeyMapping OPEN = AbilityKeys.key("skill_tree");

    public static void init(IEventBus modBus) {
        modBus.addListener((RegisterKeyMappingsEvent event) -> event.register(OPEN));
        NeoForge.EVENT_BUS.addListener((ClientTickEvent.Post event) -> tick());
        NeoForge.EVENT_BUS.addListener(SkillButton::onInit);
    }

    private static void tick() {
        Minecraft mc = Minecraft.getInstance();
        while (OPEN.consumeClick()) {
            if (mc.gui.screen() == null) {
                SkillScreens.open();
            }
        }
    }

    private SkillClient() {
    }
}
