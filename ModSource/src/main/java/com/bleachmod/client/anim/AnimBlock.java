package com.bleachmod.client.anim;

import net.minecraft.world.entity.player.Player;

/** When a player's body belongs to something else and no pose is drawn. */
final class AnimBlock {
    private AnimBlock() {
    }

    /** Riding, sleeping, swimming, crawling, gliding, spin-attacking, using an item (the bow), dying or spectating. */
    static boolean blocked(Player player) {
        return player.isPassenger() || player.isSleeping() || player.isSwimming() || player.isVisuallySwimming()
                || player.isVisuallyCrawling() || player.isFallFlying() || player.isAutoSpinAttack() || player.isUsingItem()
                || player.isDeadOrDying() || player.isSpectator();
    }
}
