package com.bleachmod.forge;

/** Every tunable number of the forging loop, matching Design/Expansion.md section 10. */
public final class ForgeStats {
    // ------------------------------------------------------------------ quality steps

    public static final int CRUDE = 0;
    public static final int SOUND = 1;
    public static final int FINE = 2;
    public static final int MASTERWORK = 3;
    public static final String[] QUALITY_KEYS = {"crude", "sound", "fine", "masterwork"};

    /** Strikes that landed (Perfect or Good) needed for each step: 0-1 Crude, 2-3 Sound, 4 Fine, 5 Fine/Masterwork. */
    public static final int HITS_FOR_SOUND = 2;
    public static final int HITS_FOR_FINE = 4;
    public static final int HITS_FOR_MASTERWORK = 5;
    /** Masterwork also needs this many Perfect strikes. */
    public static final int PERFECTS_FOR_MASTERWORK = 3;
    /** The Reforging Pool as quench water: one quality step up. */
    public static final int POOL_QUALITY_BONUS = 1;

    /** Fitting strength by quality (tsuba): Crude x0.5, Sound x1, Fine x1.5, Masterwork x2. */
    public static final float[] FITTING_MULTIPLIER = {0.5f, 1f, 1.5f, 2f};

    // ------------------------------------------------------------------ heat, hammer, quench

    /** Time a workpiece sits in a fuelled Soul Forge before it glows: 8 s. */
    public static final int HEAT_TICKS = 160;
    /** A glowing piece taken out of the forge cools after 20 s. */
    public static final int COOL_TICKS = 400;
    /** A struck piece must be quenched within 20 s. */
    public static final int QUENCH_TICKS = 400;
    /** Heats per Hollow Fragment burnt in the Soul Forge. */
    public static final int FUEL_PER_FRAGMENT = 4;
    /** Most heats a Soul Forge holds (the {@code fuel} blockstate runs 0..this). */
    public static final int MAX_FUEL = 8;

    public static final int STRIKES = 5;
    /** The ring is tight once a second. */
    public static final int PULSE_PERIOD = 20;
    /** Ticks from placing the piece to the first tight ring. */
    public static final int PULSE_LEAD = 20;
    public static final int PERFECT_WINDOW = 2;
    public static final int GOOD_WINDOW = 5;
    /** Clicks closer together than this are ignored, so a held button does not hammer every tick. */
    public static final int STRIKE_DEBOUNCE = 6;
    /** Hammer durability per strike, and per missed strike. */
    public static final int HAMMER_WEAR = 1;
    public static final int HAMMER_WEAR_MISS = 2;

    /** Spirit XP per finished forging by quality, and for a hilt wrap (no strikes). */
    public static final int[] XP_BY_QUALITY = {10, 20, 35, 60};
    public static final int WRAP_XP = 10;

    // ------------------------------------------------------------------ temper

    public static final int MAX_TEMPER = 5;
    public static final float TEMPER_DAMAGE = 0.5f;
    /** Technique damage per Temper level: +4%. */
    public static final float TEMPER_TECHNIQUE = 0.04f;
    /** Masterwork plate: +0.25 extra damage for that level. */
    public static final float MASTERWORK_TEMPER_BONUS = 0.25f;
    /** Chance a plate breaks instead of tempering, by quality. */
    public static final float[] TEMPER_FAIL_CHANCE = {0.5f, 0.15f, 0f, 0f};
    /** Billet tier material counts (I Hollow Fragment x4, II Menos Shard x2, III Adjuchas Fang x2, IV Tempering Stone, V Vasto Core). */
    public static final int TIERS = 5;

    // ------------------------------------------------------------------ fittings

    public static final int TSUBA_ROUND = 0;
    public static final int TSUBA_CROSS = 1;
    public static final int TSUBA_FLAME = 2;
    public static final int TSUBA_PETAL = 3;
    public static final String[] TSUBA_KEYS = {"round", "cross", "flame", "petal"};
    /** Round: +1 armour (times the quality multiplier). */
    public static final float TSUBA_ROUND_ARMOR = 1f;
    /** Cross: +5% technique damage. */
    public static final float TSUBA_CROSS_TECHNIQUE = 0.05f;
    /** Flame: +4 max Reiatsu. */
    public static final float TSUBA_FLAME_REIATSU = 4f;
    /** Petal: +3% attack speed. */
    public static final float TSUBA_PETAL_SPEED = 0.03f;

    /** Hilt wrap: Reiatsu regeneration x1.03. */
    public static final float WRAP_REGEN_MULTIPLIER = 1.03f;
    /** Menuki: Shunpo cooldown multiplier by quality (Crude and Sound -5%, Fine -8%, Masterwork -10%). */
    public static final float[] MENUKI_COOLDOWN_MULTIPLIER = {0.95f, 0.95f, 0.92f, 0.90f};

    // ------------------------------------------------------------------ spirit steel tools

    /** Diamond-level mining, iron enchantability. */
    public static final int TOOL_DURABILITY = 1200;
    public static final float TOOL_SPEED = 7.5f;
    public static final float TOOL_DAMAGE_BONUS = 2.5f;
    public static final int TOOL_ENCHANTABILITY = 14;
    /** Masterwork tools: +15% durability and mining speed. */
    public static final float MASTERWORK_TOOL_BONUS = 1.15f;

    // ------------------------------------------------------------------ Great Forge, tongs, bellows (12.1)

    /** The Heart re-checks its structure this often. */
    public static final int STRUCTURE_CHECK_TICKS = 20;
    /** The ghost outline of missing blocks shows for 10 s, redrawn every half second. */
    public static final int GHOST_TICKS = 200;
    public static final int GHOST_REDRAW_TICKS = 10;
    /** At most this many wrong blocks are outlined at once. */
    public static final int GHOST_MAX_BLOCKS = 48;
    /** A station counts as part of a kindled Great Forge if a kindled Heart is this close (blocks, each axis). */
    public static final int GREAT_FORGE_REACH = 4;
    /** Bare hands on a glowing piece: fire damage, and the piece drops. */
    public static final float BARE_HAND_BURN = 2f;
    /** Bellows: white heat for 15 s on a Soul Forge within this many blocks. */
    public static final int WHITE_HEAT_TICKS = 300;
    public static final int BELLOWS_REACH = 2;
    /** Menos Ember (Expansion.md 21.1): heats per ember, and the white heat it gives at once (30 s, no bellows). */
    public static final int FUEL_PER_EMBER = 8;
    public static final int EMBER_WHITE_HEAT_TICKS = 600;
    /** Temper billets of this tier and up need white heat. */
    public static final int WHITE_HEAT_MIN_TIER = 4;

    // ------------------------------------------------------------------ Asauchi (12.2)

    public static final int ASAUCHI_STRIKES = 9;
    /** Struck Asauchi: 30 s to reach the Reforging Pool. */
    public static final int ASAUCHI_QUENCH_TICKS = 600;
    /** 7+ landed strikes with 4+ Perfect: Masterwork Asauchi; 6+ landed: sound Asauchi; else the billet shatters. */
    public static final int ASAUCHI_MASTER_HITS = 7;
    public static final int ASAUCHI_MASTER_PERFECTS = 4;
    public static final int ASAUCHI_SOUND_HITS = 6;
    public static final int ASAUCHI_MASTER_IMPRINT = 250;
    public static final int ASAUCHI_SOUND_IMPRINT = 100;
    /** A shattered billet gives back this many spirit steel ingots. */
    public static final int ASAUCHI_SHATTER_INGOTS = 4;
    /** Spirit XP for a forged Asauchi. */
    public static final int ASAUCHI_XP = 150;

    private ForgeStats() {
    }
}
