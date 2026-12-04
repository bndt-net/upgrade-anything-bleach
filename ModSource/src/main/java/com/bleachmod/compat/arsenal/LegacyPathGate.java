package com.bleachmod.compat.arsenal;

import com.bleachmod.BleachMod;
import com.bleachmod.progression.Progression;
import com.upgradearsenal.PlayerData;

import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;

/**
 * One path per player with a stock Upgrade Arsenal (1.4.1, 1.5.0-preview: no {@code AwakenPaths}): a player who holds
 * one of its paths ({@code PlayerData.path} not empty: cursed energy, a pact or Nen) cannot awaken spiritual pressure.
 * One direction only and no switching; the stock Awaken screen knows nothing of spiritual pressure. Creative players are
 * never asked (Progression skips the gate). Use {@link PathBridge} instead when {@code AwakenPaths} exists.
 *
 * <p>Loads {@code com.upgradearsenal.PlayerData} (public {@code path} and {@code get(Player)} in 1.4.1 and 1.5.0):
 * call {@link #init()} only after checking that the class exists, and reference this class from nowhere else.
 */
public final class LegacyPathGate {
    private LegacyPathGate() {
    }

    public static void init() {
        Progression.awakenGate = (player, tried) -> gate(player);
        BleachMod.LOGGER.info("Upgrade Arsenal without AwakenPaths: its paths close spiritual pressure (no switching)");
    }

    static Component gate(ServerPlayer player) {
        String path = PlayerData.get(player).path;
        if (path == null || path.isEmpty()) {
            return null;
        }
        String key = path.equals("energy") || path.equals("pact") || path.equals("nen") ? path : "other";
        return Component.translatable(PathBridge.KEY + "legacy", Component.translatable(PathBridge.KEY + "name." + key))
                .withStyle(ChatFormatting.RED);
    }
}
