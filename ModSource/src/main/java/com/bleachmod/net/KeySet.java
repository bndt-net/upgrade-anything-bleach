package com.bleachmod.net;

import java.util.Set;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;

import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.player.Player;

/**
 * Which of the two ability sets a Soul Reaper's move keys fire: the first, or the second (the Hollow Mask, the sword's
 * second technique, Bakudo). Only the Soul Reaper's keys read it ({@code combat.KeySlots.twoSets}, owner ruling
 * 2026-12-05); the Quincy, the Fullbringer and the Hollow have one set. It is a toggle (owner request 2026-12-05: "I
 * shouldn't have to hold Shift"): the client flips it ({@code client.hud.AbilityKeys}) and sends it with every key press
 * ({@link AbilityKeyPayload}); the server keeps the last one it was told and routes the press by it. It only picks
 * between two moves the player could fire anyway, so nothing here is trusted beyond that.
 */
public final class KeySet {
    /** Server: players whose last key press came from the second set. */
    private static final Set<UUID> SECOND = ConcurrentHashMap.newKeySet();
    /** Client: this client's own toggle. */
    private static volatile boolean local;

    /** True if the player's keys are on the second set. Safe on either side (on a client: the local player's toggle). */
    public static boolean second(Player player) {
        return player.level().isClientSide() ? local : SECOND.contains(player.getUUID());
    }

    static void set(ServerPlayer player, boolean second) {
        if (second) {
            SECOND.add(player.getUUID());
        } else {
            SECOND.remove(player.getUUID());
        }
    }

    /** Server: the player left. */
    public static void forget(Player player) {
        SECOND.remove(player.getUUID());
    }

    /** Client only: this client's toggle. */
    public static boolean local() {
        return local;
    }

    /** Client only. */
    public static void setLocal(boolean second) {
        local = second;
    }

    private KeySet() {
    }
}
