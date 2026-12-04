package com.bleachmod.client.skill;

import net.minecraft.client.Minecraft;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.neoforged.neoforge.client.network.ClientPacketDistributor;

/**
 * Opens the skill tree. {@link #open()} is public with no arguments so another mod (Upgrade Arsenal) can link to it.
 * CLIENT class.
 */
public final class SkillScreens {
    /** Opens the tree screen (does nothing without a player in a world). */
    public static void open() {
        Minecraft mc = Minecraft.getInstance();
        if (mc.player != null && !mc.player.isSpectator()) {
            mc.gui.setScreen(new SkillTreeScreen());
        }
    }

    /** Sends a request to the server, if it knows the channel (a server without this mod does not). */
    static void send(CustomPacketPayload payload) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.getConnection() != null && mc.getConnection().hasChannel(payload)) {
            ClientPacketDistributor.sendToServer(payload);
        }
    }

    private SkillScreens() {
    }
}
