package com.bleachmod.quest;

/**
 * What can advance a quest. See Design/Quests.md for who fires each one and what its target means.
 * A target ending in {@code *} matches by prefix ({@code first_*}, {@code exile_*}).
 */
public enum QuestEvent {
    KILL_HOLLOW,
    KILL_TIER,
    STAGE,
    LEVEL,
    ENTER_DIMENSION,
    IMPRINT_COMPLETE,
    KONSO,
    JINZEN_SECOND,
    ABILITY,
    OPEN_GATE,

    // The rest are states the quest lane checks itself once a second (QuestChecks); no other lane fires them.

    /** Latent Reiatsu reached (amount = latent Reiatsu, 10 once awakened); count = the level needed. */
    LATENT,
    /** On this path: target = path number (SoulData.PATH_*). */
    PATH,
    /** Holding items (inventory, armour, off hand, cursor, charm slots). Target is an item spec, see {@link QuestChecks}. */
    HAVE_ITEM,
    /** Wearing charms in the charm slots. Target is an item spec; count = how many matching charms at once. */
    CHARM,
    /** Riding an entity: target = entity id path. */
    RIDE,
    /** The trade screen of a merchant is open: target = the merchant's entity id path. */
    TRADE,
    /** Standing inside a generated structure: target = structure id path. */
    VISIT
}
