package com.bleachmod.entity;

/**
 * Every tunable number of the wandering exiles' band, Bawabawa the mount (Design/Expansion.md 21.2), the mod soul
 * (section 18) and the Privaron charms, in one place.
 */
public final class CompanionStats {
    // ------------------------------------------------------------------ wandering exiles
    /** A new band may appear near a Hueco Mundo player when no exile is within this range (blocks). */
    public static final double BAND_SPACING = 400;
    /** How often (ticks) the band manager looks, and the chance per look (1 in N) that a band appears. */
    public static final int BAND_CHECK_TICKS = 400, BAND_CHANCE = 6;
    /** A band appears this far from the player (blocks). */
    public static final int BAND_MIN_DISTANCE = 32, BAND_MAX_DISTANCE = 56;
    /** An exile with no player within this range for this long leaves (5 minutes). */
    public static final double EXILE_DESPAWN_RANGE = 128;
    public static final int EXILE_DESPAWN_TICKS = 5 * 60 * 20;
    /** Followers keep within this distance of the leader; past BAND_TELEPORT they catch up at once. */
    public static final double BAND_SPREAD = 6, BAND_TELEPORT = 32;

    // ------------------------------------------------------------------ Bawabawa
    public static final float BAWABAWA_WIDTH = 1.8f, BAWABAWA_HEIGHT = 1.5f;
    public static final double BAWABAWA_HEALTH = 40, BAWABAWA_SPEED = 0.30, BAWABAWA_STEP = 1.5;
    /** Hollow Bait (by id) needed to tame; health healed per Hollow Fragment. */
    public static final int BAWABAWA_BAIT = 3;
    public static final float BAWABAWA_HEAL = 8f;
    /** Natural spawning: Hueco Mundo sand under open sky, 1 try in this many passes, never within SPACING of another. */
    public static final int BAWABAWA_RARITY = 12, BAWABAWA_WEIGHT = 2;
    public static final double BAWABAWA_SPACING = 64;
    /** A tamed Bawabawa follows its owner past this distance and catches up past the second. */
    public static final double BAWABAWA_FOLLOW = 10, BAWABAWA_TELEPORT = 32;

    // ------------------------------------------------------------------ mod soul
    /** How long the body split lasts, and the pill's cooldown after a normal return or after the mod soul dies (ms). */
    public static final int MOD_SOUL_TICKS = 60 * 20;
    public static final long MOD_SOUL_COOLDOWN_MS = 3 * 60 * 1000L, MOD_SOUL_DEATH_COOLDOWN_MS = 10 * 60 * 1000L;
    /** Kon (kon_plush in the off hand): health multiplier. Kicks for this damage; dodges this share of blows. */
    public static final float KON_HEALTH = 1.5f, MOD_SOUL_DAMAGE = 3f, MOD_SOUL_DODGE = 0.3f;
    public static final double MOD_SOUL_SPEED = 0.32;
    /** Follows the owner loosely: walks over past FOLLOW, catches up past TELEPORT. */
    public static final double MOD_SOUL_FOLLOW = 6, MOD_SOUL_TELEPORT = 24;
    /** Hollows within this range of a mod soul turn from its owner to it. */
    public static final double DECOY_RANGE = 16;
    /** Kon taunts about this often (ticks), heard within this range; number of taunt lines in the lang file. */
    public static final int TAUNT_TICKS = 160, TAUNT_LINES = 8;
    public static final double TAUNT_RANGE = 24;
    /** Unbound (while the mod soul stands): Reiatsu regeneration multiplier and Shunpo cooldown multiplier, for other lanes. */
    public static final float UNBOUND_REGEN = 2.0f, UNBOUND_SHUNPO_COOLDOWN = 0.7f;

    // ------------------------------------------------------------------ Privaron numbers as charms
    /** 103: movement speed bonus (share), knockback on a sprinting melee hit. 105: slow falling while sneaking in the air. */
    public static final double NUMBER_103_SPEED = 0.10, NUMBER_103_KNOCKBACK = 0.8;
    /** 107: attack speed bonus (share). */
    public static final double NUMBER_107_ATTACK_SPEED = 0.08;

    private CompanionStats() {
    }
}
