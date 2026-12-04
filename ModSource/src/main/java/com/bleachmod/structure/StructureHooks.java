package com.bleachmod.structure;

import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.ItemStack;

/**
 * Hooks other lanes set so this lane never imports their classes. Set them once during common setup.
 *
 * <p>The Proving Pit (Design/Expansion.md 21.2): the {@code pit_gong} only picks a tier and asks {@link #pitStarter}
 * to start it; the starter owns every rule (tier unlocks, the Kan cost and its payment, the waves, the barrier, rewards).
 */
public final class StructureHooks {
    private StructureHooks() {
    }

    /** Starts a Proving Pit fight. Null: the gong answers "The Pit is silent." */
    public static volatile PitStarter pitStarter;

    @FunctionalInterface
    public interface PitStarter {
        /**
         * Called on the server when a player uses the gong at {@code gongPos} with Kan in hand, for tier 1-5. Pays the
         * tier's cost and starts the fight, or refuses. Returns the overlay message to show the player (null for none).
         */
        Component start(ServerPlayer player, BlockPos gongPos, int tier);

        /** Highest tier (1-5) this player may start now; sneak-using the gong cycles through 1..this. */
        default int highestTier(ServerPlayer player) {
            return PitGongBlock.TIERS;
        }

        /** True if this stack is a Kan offering that rings the gong (any denomination). Called on both sides. */
        default boolean isOffering(ItemStack stack) {
            return PitGongBlock.isKanCoin(stack);
        }
    }
}
