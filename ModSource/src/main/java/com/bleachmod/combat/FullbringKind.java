package com.bleachmod.combat;

import net.minecraft.world.entity.player.Player;

/**
 * The three Fullbrings (Design/Paths.md, "Fullbringer", reworked 2026-12-05). Every Fullbringer has the same basics out
 * of a form; in Clad, Completed and True Fullbring the V and N keys and a passive are the Fullbring's own. Which one a
 * player holds is saved in {@link CombatAttachments#FULLBRING_KIND}; until it is chosen it follows the player's id, so
 * players differ from the start. Numbers live in {@link PathStats}.
 */
public enum FullbringKind {
    /** The blade (Ginjo, Ichigo): the crescent wave, Scaffold Rush, more melee damage; it takes Reiatsu from what it cuts. */
    SCAFFOLD("scaffold", "minecraft:iron_sword"),
    /** The arm (Chad): El Directo and La Muerte; more armour, hard to move. */
    GIANT("giant", "minecraft:netherite_ingot"),
    /** The boots (Jackie Tristan): Dirty Kick and the stomp; the best Bringer Light, faster on foot. */
    BOOTS("boots", "minecraft:leather_boots");

    private static final FullbringKind[] VALUES = values();

    private final String id;
    private final String icon;

    FullbringKind(String id, String icon) {
        this.id = id;
        this.icon = icon;
    }

    /** Lang key of the Fullbring's name, e.g. {@code fullbring.bleachmod.scaffold}. */
    public String nameKey() {
        return "fullbring.bleachmod." + id;
    }

    /** An item id that stands for it on the HUD. */
    public String icon() {
        return icon;
    }

    /** The stored number (1..3); 0 means not chosen. */
    int number() {
        return ordinal() + 1;
    }

    FullbringKind next() {
        return VALUES[(ordinal() + 1) % VALUES.length];
    }

    /** The player's Fullbring: the chosen one, else the one their id gives. Safe on either side (the choice is synced). */
    public static FullbringKind of(Player player) {
        int stored = player.getData(CombatAttachments.FULLBRING_KIND);
        if (stored >= 1 && stored <= VALUES.length) {
            return VALUES[stored - 1];
        }
        return VALUES[Math.floorMod(player.getUUID().hashCode(), VALUES.length)];
    }
}
