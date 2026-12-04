package com.bleachmod.client.skill;

import com.bleachmod.skill.Skills;

import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.network.chat.Component;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.neoforged.neoforge.client.network.ClientPacketDistributor;

/**
 * Opens the skill tree. {@link #open()} is public with no arguments so another mod (Upgrade Arsenal) can link to it:
 * its path key (K) runs it for a player who holds the Reiatsu path ({@link SkillClient}). CLIENT class.
 */
public final class SkillScreens {
    /** Action-bar line for a player who has not awakened and tries to open the tree. */
    static final String LOCKED_KEY = "skill.bleachmod.locked";

    /** True if the local player may see the tree: their Reiatsu is awake (the synced SoulData says so). */
    static boolean available() {
        LocalPlayer player = Minecraft.getInstance().player;
        return player != null && Skills.available(player);
    }

    /**
     * Opens the tree screen for an awakened player. Anyone else only gets a short action-bar line saying to awaken
     * first. Does nothing without a player in a world, or for a spectator. Every way in (the tree's key, the inventory
     * button, Upgrade Arsenal's K) comes through here; the server checks every purchase and reset again.
     */
    public static void open() {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer player = mc.player;
        if (player == null || player.isSpectator()) {
            return;
        }
        if (!Skills.available(player)) {
            player.sendOverlayMessage(Component.translatable(LOCKED_KEY));
            return;
        }
        mc.gui.setScreen(new SkillTreeScreen());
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
