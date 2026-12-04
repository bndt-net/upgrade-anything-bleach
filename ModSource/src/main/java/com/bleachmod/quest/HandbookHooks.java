package com.bleachmod.quest;

import java.util.function.BiPredicate;

import net.minecraft.world.entity.player.Player;

/**
 * Hooks the handbook (Index, "Hollows and other beings") reads; other lanes set them in their init so the quest lane
 * never imports their classes. Common code: the client reads them for its own player only.
 */
public final class HandbookHooks {
    /**
     * Set by the entity lane: whether this player may see the page of the being with this {@code bleachmod} entity id
     * path. Beings the lane does not track are always visible. Default: everything visible.
     */
    public static BiPredicate<Player, String> met = (player, id) -> true;

    private HandbookHooks() {
    }
}
