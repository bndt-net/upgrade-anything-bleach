package com.bleachmod.combat;

/**
 * Every tunable Combat number in one place. Values match Design/Progression.md; numbers the spec leaves open
 * (projectile damage, cooldowns, armour) are marked "not in spec".
 */
public final class CombatStats {
    // ------------------------------------------------------------------ Imprint

    /**
     * Imprint at which an Asauchi awakens: the default of the server option {@code asauchiImprintToAwaken}
     * ({@code core.Balance}). Rules and displays ask {@link #imprintMax()}, never this.
     */
    public static final int IMPRINT_MAX = 25;

    /** Imprint at which an Asauchi awakens on this server (the synced option, so clients show the server's number). */
    public static int imprintMax() {
        return com.bleachmod.core.Balance.imprintToAwaken();
    }
    public static final int IMPRINT_HIT = 1;
    public static final int IMPRINT_KILL = 3;
    /** Hollow kill by class: index 1 Hollow, 2 Gillian, 3 Adjuchas, 4 Vasto Lorde. */
    public static final int[] IMPRINT_HOLLOW_KILL = {0, 15, 60, 150, 400};
    /** Carrying the Asauchi on the hotbar (or in the off hand). */
    public static final int IMPRINT_CARRY = 1;
    public static final int CARRY_INTERVAL_TICKS = 20 * 60;
    public static final int IMPRINT_REISHI_CRYSTAL = 50;
    public static final int IMPRINT_TEMPERING_STONE = 400;
    /** Resonance multiplies every Imprint gain. */
    public static final int RESONANCE_MULTIPLIER = 2;
    public static final int RESONANCE_TICKS = 20 * 60 * 5;

    // ------------------------------------------------------------------ Jinzen

    public static final int JINZEN_IMPRINT_PER_SECOND = 1;
    public static final float JINZEN_REIATSU_PER_SECOND = 5f;
    /** Cumulative seconds of Jinzen with the sealed sword that earn the Jinzen flag. */
    public static final int JINZEN_SECONDS_FOR_FLAG = 60;
    /** How far (blocks) the player may drift during one second and still count as still. */
    public static final double JINZEN_STILL_DISTANCE = 0.15;

    // ------------------------------------------------------------------ Forms (attack damage / attack speed as shown)

    public static final float ASAUCHI_DAMAGE = 11.42f; // +2 weapon damage 2026-12-05, was 9.42f; +3 weapon damage 2026-12-05, was 6.42f; early-game pass 2026-12-05 (Balance.md 16), was 5.35: under an iron sword
    public static final float ASAUCHI_SPEED = 1.6f;
    public static final float SEALED_DAMAGE = 12.49f; // +2 weapon damage 2026-12-05, was 10.49f; +3 weapon damage 2026-12-05, was 7.49f
    public static final float SEALED_SPEED = 1.6f;
    public static final float SHIKAI_DAMAGE = 15.7f; // +2 weapon damage 2026-12-05, was 13.7f; +3 weapon damage 2026-12-05, was 10.7f
    public static final float SHIKAI_SPEED = 1.2f;
    public static final float BANKAI_DAMAGE = 18.91f; // +2 weapon damage 2026-12-05, was 16.91f; +3 weapon damage 2026-12-05, was 13.91f
    public static final float BANKAI_SPEED = 2.0f;
    /** Player base values the item modifiers are added to. */
    public static final float PLAYER_BASE_DAMAGE = 1f;
    public static final float PLAYER_BASE_SPEED = 4f;
    public static final int SWORD_ENCHANTABILITY = 15;

    /** Bankai: +30% movement speed. */
    public static final double BANKAI_MOVE_SPEED_BONUS = 0.30;
    /** Hollow Mask: +50% damage dealt. */
    public static final float MASK_DAMAGE_MULTIPLIER = 1.5f;

    /**
     * Technique power by spirit level (early-game pass 2026-12-05, Balance.md 16): every technique, Kido, Cero, arrow and
     * Fullbring blast of every path deals {@code 1 + TECHNIQUE_POWER_PER_LEVEL x min(level, TECHNIQUE_POWER_FULL_LEVEL)}
     * times its table number. Upgrade Arsenal's techniques grow 2.5% a level (Arts.java:185); ours grow at that rate up
     * to level 10 (x 1.25, Shikai), then stay: the late game was tuned by stage and is left where it was.
     */
    public static final float TECHNIQUE_POWER_PER_LEVEL = 0.025f;
    public static final int TECHNIQUE_POWER_FULL_LEVEL = 30; // power parity 2026-12-05 (Design/PowerParity.md), was 10

    /** The technique power multiplier for a spirit level (see {@link #TECHNIQUE_POWER_PER_LEVEL}). */
    public static float techniquePower(int level) {
        return 1f + TECHNIQUE_POWER_PER_LEVEL * Math.clamp(level, 0, TECHNIQUE_POWER_FULL_LEVEL);
    }

    // ------------------------------------------------------------------ Ability costs (Reiatsu)

    public static final float COST_SHIKAI = 10f;
    public static final float COST_BANKAI = 40f;
    public static final float COST_GETSUGA = 15f;
    public static final float COST_GETSUGA_BLACK = 25f;
    public static final float COST_CERO = 30f;
    public static final float COST_SHUNPO = 10f;
    /** Reiatsu needed to put the mask on (its 6/s drain is in Progression). Not in spec. */
    public static final float MASK_MIN_REIATSU = 1f;

    // ------------------------------------------------------------------ Cooldowns (ticks, not in spec)

    public static final int COOLDOWN_RELEASE = 20;
    public static final int COOLDOWN_GETSUGA = 30;
    public static final int COOLDOWN_CERO = 50;
    public static final int COOLDOWN_SHUNPO = 20;
    public static final int COOLDOWN_MASK = 40;

    // ------------------------------------------------------------------ Shunpo

    public static final double SHUNPO_DISTANCE = 8;
    public static final double SHUNPO_DISTANCE_BANKAI = 12;
    public static final double SHUNPO_STEP = 0.25;
    /** A dash shorter than this is treated as blocked and costs nothing. */
    public static final double SHUNPO_MIN_DISTANCE = 1;

    // ------------------------------------------------------------------ every flash step (FlashStep; owner request 2026-12-05)
    // Shunpo, Hirenkyaku, Bringer Light, Lunge, Sonido and the dashes and leaps built on them always go: they land on the
    // nearest safe standing spot near the look line, up or down a few blocks, short of a wall, never inside blocks, in
    // lava or fire, over the void or through a wall. Refused only when there is nowhere to stand within the range.

    /** How far above and below the look line (blocks) a standing spot is looked for. */
    public static final double FLASH_SEARCH_UP = 4;
    public static final double FLASH_SEARCH_DOWN = 6;
    /** The way there may go this many blocks above the higher of start and landing, to clear a low wall or a fence. */
    public static final int FLASH_HOP = 2;
    /** Spacing (blocks) of the spots tried along the look line, from the full range back toward the player. */
    public static final double FLASH_COLUMN_STEP = 0.5;
    /** At most this many standing heights are tried in one column (nearest the look line first). */
    public static final int FLASH_FLOORS_PER_COLUMN = 4;
    /** Most box tests one step may make (a guard for odd terrain); after that the step takes what it found or refuses. */
    public static final int FLASH_BOX_BUDGET = 6000;

    // ------------------------------------------------------------------ the shortest cooldown (owner request 2026-12-05)

    /**
     * No keyed ability fires again sooner than this (0.5 s), whatever skill nodes, forge fittings and relics take off:
     * the floor applied after every cooldown multiplier. Toggles, held and charged moves keep their own rules.
     */
    public static final int MIN_ABILITY_COOLDOWN = 10;

    /** A cooldown after its multipliers: 0 stays 0 (no cooldown), anything else is at least {@link #MIN_ABILITY_COOLDOWN}. */
    public static int cooldownFloor(int ticks) {
        return ticks <= 0 ? 0 : Math.max(MIN_ABILITY_COOLDOWN, ticks);
    }

    // ------------------------------------------------------------------ Player projectiles (not in spec)

    public static final float GETSUGA_DAMAGE = 22.98f; // +3 2026-12-05, was 19.98f; +5 base damage 2026-12-05, was 14.98f
    public static final float GETSUGA_BLACK_DAMAGE = 43.78f; // +3 / x1.3 2026-12-05, was 30.68f; +5 base damage 2026-12-05, was 25.68f
    public static final float PLAYER_CERO_DAMAGE = 38.22f; // +3 / x1.3 2026-12-05, was 26.4f; +5 base damage 2026-12-05, was 21.4f
    public static final float GETSUGA_SPEED = 1.6f;
    public static final float CERO_SPEED = 2.0f;

    // ------------------------------------------------------------------ Held Cero charge (Balance.md 10, "Held Cero charge")
    // The masked Soul Reaper's Cero, the Hollow's Cero and Gran Rey Cero gather while their key is held (Delayed.hold):
    // the shot leaves when the key is let go, or by itself at the cap. Damage, burst and crater are today's numbers times
    // CERO_HOLD_BASE + CERO_HOLD_GAIN * f, f = ticks held / CERO_HOLD_MAX_TICKS: 0.3 x at a tap, 0.9 x at 30 ticks
    // (about the old Gran Rey wind-up), 1.5 x at a full 3 s. Reiatsu is taken at the press, as before.
    /** Longest hold (3 s): at this many ticks the Cero fires by itself. */
    public static final int CERO_HOLD_MAX_TICKS = 60;
    /** Let go before this many ticks and the Cero fizzles: nothing fires, part of the Reiatsu comes back. */
    public static final int CERO_HOLD_MIN_TICKS = 5;
    /** The charge curve: multiplier = BASE + GAIN * f. */
    public static final float CERO_HOLD_BASE = 0.3f;
    public static final float CERO_HOLD_GAIN = 1.2f;
    /** Share of the Reiatsu paid at the press that a fizzled Cero gives back (the cooldown stays). */
    public static final float CERO_FIZZLE_REFUND = 0.5f;
    /** Gran Rey Cero: while it gathers the Hollow is slowed (Slowness IV) instead of rooted. */
    public static final int GRAN_REY_HOLD_SLOW_AMPLIFIER = 3;

    // ------------------------------------------------------------------ Wind-ups (Delayed.charge; not in spec)
    // The cost and cooldown are taken at the press; every cooldown here is longer than its wind-up. The scale is the
    // charge effect's size, so bigger moves read bigger.

    /** Bankai Getsuga Tensho (Tensa Zangetsu). */
    public static final int GETSUGA_BLACK_CHARGE_TICKS = 8;
    public static final float GETSUGA_BLACK_CHARGE_SCALE = 1.2f;
    /** Daiguren Hyorinmaru's Ryusenka. */
    public static final int RYUSENKA_CHARGE_TICKS = 12;
    public static final float RYUSENKA_CHARGE_SCALE = 1.4f;
    /** Jakuho Raikoben's missile. */
    public static final int RAIKOBEN_CHARGE_TICKS = 16;
    public static final float RAIKOBEN_CHARGE_SCALE = 1.6f;

    // ------------------------------------------------------------------ Soul Reaper arts off the sword (Arts; not in spec)
    // Kido on N (Hado) and Sneak + N (Bakudo), growing by stage; the sealed blade's Zanjutsu on V, Senka on Sneak + V;
    // the Counter Stance on Z when no release answers. Path techniques (PathTechnique), so cost, cooldown, Sekkiseki and
    // quest triggers follow PathTechniques.use; the Kido tab's Hado and Incantation nodes apply (TECHNIQUE_DAMAGE / _COST).

    /** Counter Stance: for this long the next melee blow taken is turned aside and answered. */
    public static final float COST_COUNTER = 8f;
    public static final int COOLDOWN_COUNTER = 3 * 20;
    public static final int COUNTER_WINDOW_TICKS = 20;
    public static final float COUNTER_DAMAGE = 22.98f; // +3 2026-12-05, was 19.98f; +5 base damage 2026-12-05, was 14.98f; early-game pass 2026-12-05 (Balance.md 16), was 12.84
    public static final double COUNTER_KNOCKBACK = 1.0;
    /** Zanjutsu Cut: one heavy, precise cut with the sealed blade (or bare hand). */
    public static final float COST_ZANJUTSU_CUT = 8f;
    public static final int COOLDOWN_ZANJUTSU_CUT = 2 * 20;
    public static final float ZANJUTSU_CUT_DAMAGE = 20.84f; // +3 2026-12-05, was 17.84f; +5 base damage 2026-12-05, was 12.84f; early-game pass 2026-12-05 (Balance.md 16), was 10.7
    public static final double ZANJUTSU_CUT_RANGE = 4.5;
    public static final double ZANJUTSU_CUT_HALF_ANGLE = 40;
    /** Senka (Hakuda): a flash step behind the foe and a blow to its back. */
    public static final float COST_SENKA = 8f; // early-game pass 2026-12-05 (Balance.md 16), was 10
    public static final int COOLDOWN_SENKA = 4 * 20;
    public static final double SENKA_RANGE = 10;
    public static final float SENKA_DAMAGE = 20.84f; // +3 2026-12-05, was 17.84f; +5 base damage 2026-12-05, was 12.84f; early-game pass 2026-12-05 (Balance.md 16), was 10.7
    public static final int SENKA_SLOW_TICKS = 2 * 20;
    /** Hado 4 Byakurai (stage 1): a piercing bolt of white lightning along the look line. */
    public static final float COST_BYAKURAI = 8f; // early-game pass 2026-12-05 (Balance.md 16), was 10
    public static final int COOLDOWN_BYAKURAI = 30;
    public static final double BYAKURAI_RANGE = 24;
    public static final float BYAKURAI_DAMAGE = 20.84f; // +3 2026-12-05, was 17.84f; +5 base damage 2026-12-05, was 12.84f; early-game pass 2026-12-05 (Balance.md 16), was 9.63
    /** Hado 31 Shakkaho (stage 2): a red ball that bursts. */
    public static final float COST_SHAKKAHO = 15f;
    public static final int COOLDOWN_SHAKKAHO = 40;
    public static final float SHAKKAHO_DAMAGE = 22.98f; // +3 2026-12-05, was 19.98f; +5 base damage 2026-12-05, was 14.98f
    public static final float SHAKKAHO_SPEED = 1.8f;
    public static final double SHAKKAHO_BLAST = 2.5;
    /** Hado 33 Sokatsui (stage 3): a wide wave of blue fire, gathered first. */
    public static final float COST_SOKATSUI = 22f;
    public static final int COOLDOWN_SOKATSUI = 3 * 20;
    public static final int SOKATSUI_CHARGE_TICKS = 8;
    public static final float SOKATSUI_DAMAGE = 35.44f; // x1.3 Bankai-stage Kido 2026-12-05, was 27.26f; +3 2026-12-05, was 24.26f; +5 base damage 2026-12-05, was 19.26f
    public static final double SOKATSUI_RANGE = 10;
    public static final double SOKATSUI_HALF_ANGLE = 35;
    public static final double SOKATSUI_KNOCKBACK = 0.9;
    /** Bakudo 1 Sai (stage 1): the first foe on the look line is held (the freeze rule: bosses slowed, players 40%). */
    public static final float COST_SAI = 8f;
    public static final int COOLDOWN_SAI = 4 * 20;
    public static final double SAI_RANGE = 10;
    public static final int SAI_TICKS = 30;
    /** Bakudo 4 Hainawa (stage 2): a rope of light pulls the foe in and holds it. */
    public static final float COST_HAINAWA = 12f;
    public static final int COOLDOWN_HAINAWA = 5 * 20;
    public static final double HAINAWA_RANGE = 16;
    public static final int HAINAWA_TICKS = 50;
    public static final float HAINAWA_DAMAGE = 12.28f; // +3 2026-12-05, was 9.28f; +5 base damage 2026-12-05, was 4.28f
    public static final double HAINAWA_PULL = 1.2;
    /** Bakudo 61 Rikujokoro (stage 3): six rods of light hold the foe longest. */
    public static final float COST_RIKUJOKORO = 20f;
    public static final int COOLDOWN_RIKUJOKORO = 8 * 20;
    public static final double RIKUJOKORO_RANGE = 20;
    public static final int RIKUJOKORO_TICKS = 80;
    public static final float RIKUJOKORO_DAMAGE = 18.75f; // x1.3 Bankai-stage Kido 2026-12-05, was 14.42f; +3 2026-12-05, was 11.42f; +5 base damage 2026-12-05, was 6.42f

    // ------------------------------------------------------------------ second sword techniques (Sneak + V; Arts)

    /** Zangetsu Shikai: Rushing Cut, a flash-step cut through everything on the line. */
    public static final float COST_RUSHING_CUT = 15f;
    public static final int COOLDOWN_RUSHING_CUT = 3 * 20;
    public static final double RUSHING_CUT_DISTANCE = 8;
    public static final float RUSHING_CUT_DAMAGE = 20.84f; // +3 2026-12-05, was 17.84f; +5 base damage 2026-12-05, was 12.84f
    /** Tensa Zangetsu: Getsuga Jujisho, a cross of two point-blank cuts. */
    public static final float COST_JUJISHO = 30f;
    public static final int COOLDOWN_JUJISHO = 4 * 20;
    public static final float JUJISHO_DAMAGE = 24.67f; // +3 / x1.3 2026-12-05 (+3 spread over 2 hits), was 17.48f; +5 base damage 2026-12-05 (spread over 2 hits), was 14.98f
    public static final double JUJISHO_RANGE = 6;
    public static final double JUJISHO_HALF_ANGLE = 30;
    public static final int JUJISHO_GAP_TICKS = 5;
    /** Hyorinmaru: Guncho Tsurara, three volleys of icicles that slow. */
    public static final float COST_TSURARA = 20f;
    public static final int COOLDOWN_TSURARA = 4 * 20;
    public static final float TSURARA_DAMAGE = 8.02f; // +3 2026-12-05 (+3 spread over 3 hits), was 7.02f; +5 base damage 2026-12-05 (spread over 3 hits), was 5.35f
    public static final int TSURARA_VOLLEYS = 3;
    public static final int TSURARA_INTERVAL = 4;
    public static final double TSURARA_RANGE = 10;
    public static final double TSURARA_HALF_ANGLE = 25;
    public static final int TSURARA_SLOW_TICKS = 2 * 20;
    /** Daiguren Hyorinmaru: Sennen Hyoro, a prison of ice pillars closing on a spot. */
    public static final float COST_SENNEN_HYORO = 35f;
    public static final int COOLDOWN_SENNEN_HYORO = 10 * 20;
    public static final int SENNEN_HYORO_CHARGE_TICKS = 12;
    public static final double SENNEN_HYORO_RANGE = 16;
    public static final double SENNEN_HYORO_RADIUS = 3.5;
    public static final float SENNEN_HYORO_DAMAGE = 38.22f; // +3 / x1.3 2026-12-05, was 26.4f; +5 base damage 2026-12-05, was 21.4f
    public static final int SENNEN_HYORO_FREEZE_TICKS = 3 * 20;
    /** Hakka no Togame: San no Mai, Shirafune, the blade re-grown in ice and thrust out. */
    public static final float COST_SHIRAFUNE = 25f;
    public static final int COOLDOWN_SHIRAFUNE = 5 * 20;
    public static final double SHIRAFUNE_RANGE = 14;
    public static final float SHIRAFUNE_DAMAGE = 32.66f; // +3 / x1.3 2026-12-05, was 22.12f; +5 base damage 2026-12-05, was 17.12f
    /** Senbonzakura Shikai: Gokei, the petals close on a spot from every side. */
    public static final float COST_GOKEI = 25f;
    public static final int COOLDOWN_GOKEI = 6 * 20;
    public static final double GOKEI_RANGE = 16;
    public static final double GOKEI_RADIUS = 3;
    public static final float GOKEI_DAMAGE = 9.09f; // +3 2026-12-05 (+3 spread over 3 hits), was 8.09f; +5 base damage 2026-12-05 (spread over 3 hits), was 6.42f
    public static final int GOKEI_HITS = 3;
    public static final int GOKEI_INTERVAL = 6;
    /** Zabimaru Shikai: Whip Sweep, the extended blade swung in a wide arc. */
    public static final float COST_WHIP_SWEEP = 18f;
    public static final int COOLDOWN_WHIP_SWEEP = 3 * 20;
    public static final double WHIP_SWEEP_RANGE = 7;
    public static final double WHIP_SWEEP_HALF_ANGLE = 80;
    public static final float WHIP_SWEEP_DAMAGE = 18.7f; // +3 2026-12-05, was 15.7f; +5 base damage 2026-12-05, was 10.7f
    public static final double WHIP_SWEEP_KNOCKBACK = 0.8;
    /** Hihio Zabimaru: Higa Zekko, the segments fly apart and strike a spot from all sides. */
    public static final float COST_HIGA_ZEKKO = 35f;
    public static final int COOLDOWN_HIGA_ZEKKO = 8 * 20;
    public static final double HIGA_ZEKKO_RANGE = 18;
    public static final double HIGA_ZEKKO_RADIUS = 4;
    public static final float HIGA_ZEKKO_DAMAGE = 15.99f; // +3 / x1.3 2026-12-05 (+3 spread over 3 hits), was 11.3f; +5 base damage 2026-12-05 (spread over 3 hits), was 9.63f
    public static final int HIGA_ZEKKO_HITS = 3;
    public static final int HIGA_ZEKKO_INTERVAL = 5;
    /** Ryujin Jakka Shikai: Jokaku Enjo, a ring of fire round the wielder that burns whoever stays in it. */
    public static final float COST_JOKAKU_ENJO = 30f;
    public static final int COOLDOWN_JOKAKU_ENJO = 10 * 20;
    public static final double JOKAKU_ENJO_RADIUS = 6;
    public static final float JOKAKU_ENJO_DAMAGE = 4.54f; // +3 2026-12-05 (+3 spread over 6 hits), was 4.04f; +5 base damage 2026-12-05 (spread over 6 hits), was 3.21f
    public static final int JOKAKU_ENJO_PULSES = 6;
    public static final int JOKAKU_ENJO_INTERVAL = 10;
    public static final int JOKAKU_ENJO_BURN_SECONDS = 3;
    /** Zanka no Tachi, North: Tenchi Kaijin, one cut that unmakes everything on its line, gathered first. */
    public static final float COST_TENCHI_KAIJIN = 50f;
    public static final int COOLDOWN_TENCHI_KAIJIN = 20 * 20;
    public static final int TENCHI_KAIJIN_CHARGE_TICKS = 12;
    public static final double TENCHI_KAIJIN_RANGE = 16;
    public static final double TENCHI_KAIJIN_WIDTH = 1.2;
    public static final float TENCHI_KAIJIN_DAMAGE = 57.69f; // +3 / x1.3 2026-12-05, was 41.38f; +5 base damage 2026-12-05, was 36.38f
    /** Shinso Shikai: Extending Sweep, the blade shot out and swung sideways. */
    public static final float COST_EXTENDING_SWEEP = 16f;
    public static final int COOLDOWN_EXTENDING_SWEEP = 3 * 20;
    public static final double EXTENDING_SWEEP_RANGE = 10;
    public static final double EXTENDING_SWEEP_HALF_ANGLE = 35;
    public static final float EXTENDING_SWEEP_DAMAGE = 17.63f; // +3 2026-12-05, was 14.63f; +5 base damage 2026-12-05, was 9.63f
    /** Suzumebachi Shikai: Nigeki Kessatsu, two stings on one spot; the second kills if the first landed. */
    public static final float COST_NIGEKI = 14f;
    public static final int COOLDOWN_NIGEKI = 4 * 20;
    public static final double NIGEKI_RANGE = 4;
    public static final float NIGEKI_FIRST_DAMAGE = 10.42f; // +3 2026-12-05 (+3 spread over 2 hits), was 8.92f; +5 base damage 2026-12-05 (spread over 2 hits), was 6.42f
    public static final float NIGEKI_SECOND_DAMAGE = 20.05f; // +3 2026-12-05 (+3 spread over 2 hits), was 18.55f; +5 base damage 2026-12-05 (spread over 2 hits), was 16.05f
    public static final int NIGEKI_GAP_TICKS = 6;
    /** Jakuho Raikoben: Shunko, Kido and Hakuda bursting from the back and shoulders. */
    public static final float COST_SHUNKO_STRIKE = 30f;
    public static final int COOLDOWN_SHUNKO_STRIKE = 8 * 20;
    public static final double SHUNKO_STRIKE_RADIUS = 4;
    public static final float SHUNKO_STRIKE_DAMAGE = 38.22f; // +3 / x1.3 2026-12-05, was 26.4f; +5 base damage 2026-12-05, was 21.4f
    public static final double SHUNKO_STRIKE_KNOCKBACK = 1.1;

    // ------------------------------------------------------------------ Tenshintai

    public static final int TENSHINTAI_LEVEL = 33;
    public static final int TENSHINTAI_DEBUFF_TICKS = 20 * 60 * 5;

    // ------------------------------------------------------------------ Shihakusho (not in spec; between leather and chain)

    public static final int SHIHAKUSHO_DURABILITY = 12;
    public static final int SHIHAKUSHO_CHEST = 4;
    public static final int SHIHAKUSHO_LEGS = 3;
    public static final int SHIHAKUSHO_FEET = 1;
    public static final int SHIHAKUSHO_ENCHANTABILITY = 15;

    // ------------------------------------------------------------------ Soul Affinity (Design/Zanpakuto.md)

    /** Tally per qualifying hit or kill with the Asauchi. */
    public static final int AFFINITY_HIT = 1;
    /** Zangetsu: +1 per this many seconds of Jinzen with the Asauchi. */
    public static final int AFFINITY_JINZEN_SECONDS = 5;
    /** Sode no Shirayuki: per soul sent on with Konso. */
    public static final int AFFINITY_KONSO = 25;
    /** Benihime: Imprint gained from items. */
    public static final int AFFINITY_REISHI_CRYSTAL = 10;
    public static final int AFFINITY_TEMPERING_STONE = 40;
    /** Suzumebachi: hits within this many ticks after a Shunpo. */
    public static final int AFFINITY_SHUNPO_WINDOW = 60;
    /** Share of {@link #imprintMax()} from which the Asauchi tooltip whispers the rolled spirit's name. */
    public static final float AFFINITY_HINT_SHARE = 0.5f;

    // ------------------------------------------------------------------ Zanpakuto roll (Design/Zanpakuto.md, "Which sword")

    /**
     * Rarity weights of the Zanpakuto roll ({@link SpiritRoll}), by spirit id; a spirit's share is its weight over the
     * sum (they add up to 100, so each is a percentage). Balance.md section 5 puts every sword within 88 to 115% of the
     * average, so rarity follows what the Bankai brings beyond damage: Ryujin Jakka (raw damage, fire, Zanjitsu Gokui,
     * the Captain-Commander's sword) rarest; Zangetsu (the only Bankai with two passives, speed and long Shunpo) and
     * Senbonzakura (two area Bankai techniques that pierce armour) rare; the two top single-target numbers next
     * (Suzumebachi's Shikai at 115%, Zabimaru's Bankai at 111%); the control, range and sustain swords common.
     */
    public static final java.util.Map<String, Integer> SPIRIT_ROLL_WEIGHTS = java.util.Map.of(
            "ryujin_jakka", 6,
            "zangetsu", 8,
            "senbonzakura", 8,
            "suzumebachi", 11,
            "zabimaru", 12,
            "hyorinmaru", 13,
            "shinso", 13,
            "benihime", 14,
            "sode_no_shirayuki", 15);
    /** Weight of a spirit missing from {@link #SPIRIT_ROLL_WEIGHTS} (a new one still rolls, about as often as most). */
    public static final int SPIRIT_ROLL_DEFAULT_WEIGHT = 12;
    /** How often (ticks) a Soul Reaper with no rolled spirit, or an unseen one, is looked at. */
    public static final int SPIRIT_ROLL_CHECK_TICKS = 10;
    /** Wait before a reveal starts (ticks): the client has settled after a login or a path change. */
    public static final int SPIRIT_ROLL_REVEAL_DELAY = 40;
    /** Wait after another reveal (the pack's role reel) ends, so its result stays readable first (ticks). */
    public static final int SPIRIT_ROLL_REVEAL_GAP = 70;
    /** Bleach's own reveal (no Upgrade Arsenal): names flicker this many times, slowing from MIN to MAX ticks apart. */
    public static final int SPIRIT_ROLL_FLICKERS = 16;
    public static final int SPIRIT_ROLL_FLICKER_MIN_TICKS = 2;
    public static final int SPIRIT_ROLL_FLICKER_MAX_TICKS = 8;
    /** How long the landed name stays on screen (ticks). */
    public static final int SPIRIT_ROLL_RESULT_TICKS = 70;
    /** The pack's reel lands after about 86 ticks; one that has not reported by this many is closed (chat tells the result). */
    public static final int SPIRIT_ROLL_PACK_TIMEOUT = 400;
    /** Ryujin Jakka: a biome at least this warm counts as hot (desert, savanna, badlands, Nether are 2.0). Not in spec. */
    public static final float HOT_BIOME_TEMPERATURE = 1.5f;

    // ------------------------------------------------------------------ Shared technique rules

    /** "Frozen": Slowness IV (amplifier 3) plus the Frozen effect that stops all movement. */
    public static final int FREEZE_SLOWNESS_AMPLIFIER = 3;

    // ------------------------------------------------------------------ Zangetsu (Getsuga numbers above)

    public static final int COOLDOWN_GETSUGA_BLACK = 30;

    // ------------------------------------------------------------------ Hyorinmaru

    public static final float COST_ICE_DRAGON = 18f;
    public static final float ICE_DRAGON_DAMAGE = 18.7f; // +3 2026-12-05, was 15.7f; +5 base damage 2026-12-05, was 10.7f
    public static final float ICE_DRAGON_SPEED = 1.4f;
    public static final int ICE_DRAGON_FREEZE_TICKS = 3 * 20;
    public static final float COST_RYUSENKA = 30f;
    public static final float RYUSENKA_DAMAGE = 35.44f; // +3 / x1.3 2026-12-05, was 24.26f; +5 base damage 2026-12-05, was 19.26f
    public static final float RYUSENKA_SPEED = 1.6f;
    public static final int RYUSENKA_FREEZE_TICKS = 5 * 20;
    /** Daiguren Hyorinmaru melee: Slowness II for 2 s. */
    public static final int CHILL_TICKS = 2 * 20;
    public static final int CHILL_AMPLIFIER = 1;

    // ------------------------------------------------------------------ Sode no Shirayuki

    public static final float COST_TSUKISHIRO = 16f;
    public static final double TSUKISHIRO_RANGE = 12;
    public static final double TSUKISHIRO_RADIUS = 2.5;
    public static final int TSUKISHIRO_DELAY = 10;
    public static final float TSUKISHIRO_DAMAGE = 18.7f; // +3 2026-12-05, was 15.7f; +5 base damage 2026-12-05, was 10.7f
    public static final double TSUKISHIRO_LAUNCH = 0.9;
    public static final int TSUKISHIRO_FREEZE_TICKS = 2 * 20;
    public static final float COST_HAKUREN = 20f;
    public static final double HAKUREN_RANGE = 10;
    /** Cone half-angle in degrees. Not in spec. */
    public static final double HAKUREN_HALF_ANGLE = 35;
    public static final float HAKUREN_DAMAGE = 14.42f; // +3 2026-12-05, was 11.42f; +5 base damage 2026-12-05, was 6.42f
    public static final int HAKUREN_SLOW_TICKS = 4 * 20;
    public static final int HAKUREN_SLOW_AMPLIFIER = 2;
    public static final float COST_HAKKA = 45f;
    public static final double HAKKA_RADIUS = 7;
    public static final float HAKKA_DAMAGE = 32.66f; // +3 / x1.3 2026-12-05, was 22.12f; +5 base damage 2026-12-05, was 17.12f
    public static final int HAKKA_FREEZE_TICKS = 5 * 20;
    public static final int HAKKA_SELF_SLOW_TICKS = 4 * 20;
    public static final int HAKKA_SELF_SLOW_AMPLIFIER = 1;

    // ------------------------------------------------------------------ Senbonzakura

    public static final float COST_SCATTER = 14f;
    public static final double SCATTER_RANGE = 9;
    public static final double SCATTER_HALF_ANGLE = 30;
    public static final int SCATTER_HITS = 5;
    public static final int SCATTER_INTERVAL = 4;
    public static final float SCATTER_DAMAGE = 4.81f; // +3 2026-12-05 (+3 spread over 5 hits), was 4.21f; +5 base damage 2026-12-05 (spread over 5 hits), was 3.21f
    /** Petals ignore this fraction of the target's armour. */
    public static final float PETAL_ARMOR_IGNORED = 0.5f;
    public static final float COST_KAGEYOSHI = 32f;
    public static final double KAGEYOSHI_RANGE = 20;
    public static final double KAGEYOSHI_RADIUS = 5;
    public static final float KAGEYOSHI_DAMAGE = 5.04f; // +3 / x1.3 2026-12-05 (+3 spread over 12 hits), was 3.63f; +5 base damage 2026-12-05 (spread over 12 hits), was 3.21f
    public static final int KAGEYOSHI_INTERVAL = 5;
    public static final int KAGEYOSHI_HITS = 3 * 20 / 5;
    public static final float COST_SENKEI = 40f;
    public static final int SENKEI_TICKS = 10 * 20;
    public static final double SENKEI_DAMAGE = 4.28;
    public static final double SENKEI_SPEED = 0.2;

    // ------------------------------------------------------------------ Zabimaru

    public static final float COST_HOWL = 12f;
    public static final double HOWL_RANGE = 8;
    public static final float HOWL_DAMAGE = 18.7f; // +3 2026-12-05, was 15.7f; +5 base damage 2026-12-05, was 10.7f
    /** Pull speed that moves a target about 3 blocks toward the wielder. */
    public static final double HOWL_PULL = 0.9;
    public static final double ZABIMARU_SHIKAI_REACH = 1;
    public static final double ZABIMARU_BANKAI_REACH = 2;
    public static final float COST_HIKOTSU = 30f;
    /** Hikotsu Taiho's wind-up (Delayed.charge): the longest of the Zanpakuto, as it always was. */
    public static final int HIKOTSU_CHARGE_TICKS = 20;
    public static final float HIKOTSU_DAMAGE = 46.57f; // +3 / x1.3 2026-12-05, was 32.82f; +5 base damage 2026-12-05, was 27.82f
    public static final float HIKOTSU_SPEED = 2.5f;
    public static final double HIKOTSU_BLAST = 4;

    // ------------------------------------------------------------------ Ryujin Jakka

    public static final float COST_FLAME_WAVE = 20f;
    public static final float FLAME_WAVE_DAMAGE = 20.84f; // +3 2026-12-05, was 17.84f; +5 base damage 2026-12-05, was 12.84f
    public static final float FLAME_WAVE_SPEED = 1.5f;
    public static final float FLAME_WAVE_BURN_SECONDS = 5f;
    public static final float SHIKAI_BURN_SECONDS = 3f;
    public static final float COST_KYOKUJITSUJIN = 45f;
    public static final double KYOKUJITSUJIN_RANGE = 6;
    public static final double KYOKUJITSUJIN_HALF_ANGLE = 60;
    public static final float KYOKUJITSUJIN_DAMAGE = 43.78f; // +3 / x1.3 2026-12-05, was 30.68f; +5 base damage 2026-12-05, was 25.68f
    public static final float KYOKUJITSUJIN_BURN_SECONDS = 8f;
    public static final float ZANJITSU_BURN_SECONDS = 4f;
    /** Zanka no Tachi drains 6 per second instead of 4: this much on top of the Bankai upkeep. */
    public static final float ZANKA_EXTRA_DRAIN = 2f;

    // ------------------------------------------------------------------ Shinso

    public static final float COST_SHOOT_TO_KILL = 12f;
    public static final int COOLDOWN_SHOOT_TO_KILL = 2 * 20;
    public static final double SHOOT_TO_KILL_RANGE = 24;
    public static final float SHOOT_TO_KILL_DAMAGE = 17.63f; // +3 2026-12-05, was 14.63f; +5 base damage 2026-12-05, was 9.63f
    public static final double SHOOT_TO_KILL_KNOCKBACK = 1.5;
    public static final float COST_KAMISHINI = 22f;
    public static final double KAMISHINI_RANGE = 48;
    public static final float KAMISHINI_DAMAGE = 29.87f; // +3 / x1.3 2026-12-05, was 19.98f; +5 base damage 2026-12-05, was 14.98f
    public static final int KAMISHINI_WITHER_TICKS = 5 * 20;
    public static final int KAMISHINI_WITHER_AMPLIFIER = 1;
    public static final float COST_BUTO = 30f;
    public static final int BUTO_SHOTS = 3;
    public static final int BUTO_INTERVAL = 5;
    /** Buto keeps 12 a shot; Kamishini no Yari's single shot is 14 (Balance.md). */
    public static final float BUTO_DAMAGE = 20.16f; // +3 / x1.3 2026-12-05 (+3 spread over 3 hits), was 14.51f; +5 base damage 2026-12-05 (spread over 3 hits), was 12.84f

    // ------------------------------------------------------------------ Benihime

    public static final float COST_NAKE = 15f;
    public static final float NAKE_DAMAGE = 18.7f; // +3 2026-12-05, was 15.7f; +5 base damage 2026-12-05, was 10.7f
    public static final double NAKE_BLAST = 2;
    public static final float NAKE_BANKAI_DAMAGE = 32.66f; // +3 / x1.3 2026-12-05, was 22.12f; +5 base damage 2026-12-05, was 17.12f
    public static final double NAKE_BANKAI_BLAST = 3;
    public static final float NAKE_SPEED = 1.6f;
    public static final float COST_CHIKASUMI = 18f;
    /** Absorption amplifier 1 = 8 points (4 hearts). */
    public static final int CHIKASUMI_ABSORPTION_AMPLIFIER = 1;
    public static final int CHIKASUMI_TICKS = 6 * 20;
    public static final int CHIKASUMI_PROJECTILE_IMMUNITY_TICKS = 2 * 20;
    public static final float COST_RESTRUCTURE = 40f;
    public static final double RESTRUCTURE_RADIUS = 6;
    public static final float RESTRUCTURE_HEAL = 10f;

    // ------------------------------------------------------------------ Suzumebachi

    public static final int HOMONKA_TICKS = 10 * 20;
    public static final float HOMONKA_MULTIPLIER = 2.0f;
    public static final float COST_FLASH_STING = 12f;
    public static final double FLASH_STING_RANGE = 6;
    /** How far past the target the dash ends. Not in spec. */
    public static final double FLASH_STING_OVERSHOOT = 1.5;
    public static final float COST_RAIKOBEN = 50f;
    public static final int COOLDOWN_RAIKOBEN = 30 * 20;
    public static final float RAIKOBEN_DAMAGE = 52.13f; // +3 / x1.3 2026-12-05, was 37.1f; +5 base damage 2026-12-05, was 32.1f
    public static final float RAIKOBEN_SPEED = 1.2f;
    /** Backward speed that throws the wielder about 4 blocks. */
    public static final double RAIKOBEN_RECOIL = 1.1;

    // ------------------------------------------------------------------ Small items

    public static final float SOUL_CANDY_REIATSU = 30f;
    public static final float SOUL_CANDY_COOLDOWN_SECONDS = 20f;
    /** Substitute Badge use: Hollows within this many blocks glow (Design/Expansion.md section 3). */
    public static final double BADGE_RANGE = 48;
    /** Hollow sense: the nearest Hollow within this many blocks is shown on the HUD. */
    public static final double BADGE_SENSE_RANGE = 64;
    /** Distance bands of the sense marker: near below the first, mid below the second, far beyond. */
    public static final double BADGE_BAND_NEAR = 16;
    public static final double BADGE_BAND_MID = 40;
    public static final int BADGE_RATTLE_INTERVAL = 20 * 20;
    public static final int BADGE_CHECK_INTERVAL = 20;
    public static final int BADGE_GLOW_TICKS = 10 * 20;
    public static final float BADGE_COOLDOWN_SECONDS = 30f;
    public static final double KIKANSHINKI_RANGE = 8;
    public static final int KIKANSHINKI_FORGET_TICKS = 10 * 20;
    public static final int KIKANSHINKI_USES = 20;

    // ------------------------------------------------------------------ Balance.md section 10: technique cooldowns (ticks)

    public static final int COOLDOWN_FLASH_STING = 3 * 20;
    /** Every freeze cooldown is longer than its freeze (Balance.md finding 4). */
    public static final int COOLDOWN_ICE_DRAGON = 5 * 20;
    public static final int COOLDOWN_RYUSENKA = 8 * 20;
    public static final int COOLDOWN_TSUKISHIRO = 4 * 20;
    public static final int COOLDOWN_HAKUREN = 6 * 20;
    public static final int COOLDOWN_HAKKA = 20 * 20;
    public static final int COOLDOWN_SCATTER = 30;
    public static final int COOLDOWN_KAGEYOSHI = 4 * 20;
    /** Senkei lasts 10 s on a 20 s cooldown: up half the time. */
    public static final int COOLDOWN_SENKEI = 20 * 20;
    public static final int COOLDOWN_HOWL = 30;
    public static final int COOLDOWN_HIKOTSU = 2 * 20;
    public static final int COOLDOWN_FLAME_WAVE = 30;
    public static final int COOLDOWN_KYOKUJITSUJIN = 6 * 20;
    public static final int COOLDOWN_KAMISHINI = 2 * 20;
    public static final int COOLDOWN_BUTO = 6 * 20;
    public static final int COOLDOWN_NAKE = 30;
    public static final int COOLDOWN_CHIKASUMI = 8 * 20;
    public static final int COOLDOWN_RESTRUCTURE = 12 * 20;

    // ------------------------------------------------------------------ Balance.md section 10: shared rules

    /** Shunpo costs this many times as much when the player is not on the ground. */
    public static final float SHUNPO_AIR_COST_MULTIPLIER = 2f;
    /** Asauchi hit Imprint counts at most this many hits on one target (spam-click exploit). */
    public static final int IMPRINT_HITS_PER_TARGET = 6;
    /** Freeze on a boss: no Frozen, Slowness II for the same time. */
    public static final int BOSS_SLOW_AMPLIFIER = 1;
    /** Freeze on a player lasts this fraction of the time. */
    public static final float PLAYER_FREEZE_FRACTION = 0.4f;
    /** Tempering Stone used on a grown Zanpakuto: spirit XP. */
    public static final int TEMPERING_STONE_XP = 300;
    /** Jinzen in the Dangai: Imprint and Jinzen time times this, plus spirit XP each second. */
    public static final int DANGAI_JINZEN_MULTIPLIER = 3;
    public static final int DANGAI_JINZEN_XP_BASE = 5;
    /** ... plus the spirit level divided by this. */
    public static final int DANGAI_JINZEN_XP_LEVEL_DIVISOR = 2;

    // ------------------------------------------------------------------ Charms (Design/Expansion.md section 1)

    /** Lieutenant's Badge: armour and max Reiatsu. */
    public static final double LIEUTENANT_BADGE_ARMOR = 2;
    public static final float LIEUTENANT_BADGE_REIATSU = 20f;
    /** Kenpachi's Eyepatch: max Reiatsu multiplier and melee damage multiplier. */
    public static final float EYEPATCH_REIATSU_MULTIPLIER = 0.75f;
    public static final float EYEPATCH_MELEE_MULTIPLIER = 1.25f;
    /** Espada Sigil 6: move speed. */
    public static final double SIGIL_6_SPEED = 0.10;
    /** Espada Sigil 5: hits below this much damage do nothing. */
    public static final float SIGIL_5_MIN_DAMAGE = 3f;
    /** Espada Sigil 4: slow falling, refreshed like Hyorinmaru's wings. */
    public static final int SIGIL_4_REFRESH = 5;
    public static final int SIGIL_4_TICKS = 15;
    /** Espada Sigil 1: extra Reiatsu per second. */
    public static final float SIGIL_1_REGEN = 1f;

    // ------------------------------------------------------------------ Armour sets (Design/Expansion.md section 6)

    public static final int ACADEMY_DURABILITY = 8;
    public static final int ACADEMY_CHEST = 3;
    public static final int ACADEMY_LEGS = 2;
    public static final int ACADEMY_ENCHANTABILITY = 15;
    /** Academy Uniform set: spirit XP multiplier below this spirit level. */
    public static final float ACADEMY_XP_MULTIPLIER = 1.10f;
    public static final int ACADEMY_XP_MAX_LEVEL = 10;

    // Hollow Bone matches diamond armour (owner, 2026-12-05); was 20 / 3-7-5-2 / toughness 1.
    public static final int BONE_DURABILITY = 33;
    public static final int BONE_HEAD = 3;
    public static final int BONE_CHEST = 8;
    public static final int BONE_LEGS = 6;
    public static final int BONE_FEET = 3;
    public static final float BONE_TOUGHNESS = 2f;
    public static final int BONE_ENCHANTABILITY = 10;
    /** Hollow Bone set: damage taken from Hollows times this. */
    public static final float BONE_HOLLOW_DAMAGE_TAKEN = 0.85f;

    public static final int ONMITSU_DURABILITY = 18;
    public static final int ONMITSU_HEAD = 2;
    public static final int ONMITSU_CHEST = 5;
    public static final int ONMITSU_LEGS = 4;
    public static final int ONMITSU_FEET = 2;
    public static final int ONMITSU_ENCHANTABILITY = 18;
    /** Onmitsukido set: Shunpo cost times this; fall damage times the other. */
    public static final float ONMITSU_SHUNPO_COST = 0.75f;
    public static final float ONMITSU_FALL_DAMAGE = 0.5f;

    public static final int KIDO_DURABILITY = 15;
    public static final int KIDO_HEAD = 2;
    public static final int KIDO_CHEST = 5;
    public static final int KIDO_LEGS = 3;
    public static final int KIDO_ENCHANTABILITY = 20;
    /** Kido Corps set: Reiatsu regeneration times this. */
    public static final float KIDO_REGEN_MULTIPLIER = 1.20f;

    public static final int ADJUCHAS_DURABILITY = 30;
    public static final int ADJUCHAS_HEAD = 3;
    public static final int ADJUCHAS_CHEST = 8;
    public static final int ADJUCHAS_LEGS = 6;
    public static final int ADJUCHAS_FEET = 3;
    public static final float ADJUCHAS_TOUGHNESS = 2f;
    public static final int ADJUCHAS_ENCHANTABILITY = 12;
    /** Adjuchas Hide set: extra attack damage. */
    public static final double ADJUCHAS_ATTACK = 1;

    /** Hierro (Expansion.md 21.1): the best non-faction armour, a little above diamond (diamond: 33, 3/8/6/3, toughness 2). */
    public static final int HIERRO_DURABILITY = 35;
    public static final int HIERRO_HEAD = 3;
    public static final int HIERRO_CHEST = 9;
    public static final int HIERRO_LEGS = 6;
    public static final int HIERRO_FEET = 3;
    public static final float HIERRO_TOUGHNESS = 2f;
    public static final int HIERRO_ENCHANTABILITY = 12;
    /** Hierro set: melee damage taken times this (15% ignored). */
    public static final float HIERRO_MELEE_DAMAGE_TAKEN = 0.85f;

    // ------------------------------------------------------------------ One sword and the Ritual of Surrender (Expansion.md section 8)

    /** Ticks of kneeling (or holding use at a Reforging Pool) to finish the Ritual of Surrender. */
    public static final int SURRENDER_TICKS = 10 * 20;
    public static final int SURRENDER_WEAKNESS_TICKS = 5 * 60 * 20;
    /** Ticks between "lay your sword on the altar" hints to one player. */
    public static final int SURRENDER_HINT_TICKS = 30 * 20;
    /** How far from a Surrender Altar a sneak-use with the sword earns that hint. */
    public static final int SURRENDER_HINT_RADIUS = 6;
    /** Ticks between checks of the Shrine of Surrender around its altar. */
    public static final int SHRINE_CHECK_TICKS = 20;
    /** How long the ghost outline of a shrine's missing blocks stays, and how often it is redrawn. */
    public static final int SHRINE_GHOST_TICKS = 10 * 20;
    public static final int SHRINE_GHOST_REDRAW_TICKS = 10;
    /** Light of a consecrated altar, and of a bare one. */
    public static final int SHRINE_LIGHT = 9;
    public static final int ALTAR_LIGHT = 3;
    /** Pickup delay of an extra sword dropped at the player's feet. */
    public static final int EXTRA_SWORD_PICKUP_DELAY = 60;
    /** "Your soul already answers to a blade" is shown at most this often (ticks). */
    public static final int ONE_SWORD_MESSAGE_INTERVAL = 60;

    // ------------------------------------------------------------------ Sekkiseki gear (Expansion.md section 9.1)

    /** Sekkiseki Bricks and Bars: hardness like the stone, blast resistance 1200. */
    public static final float SEKKISEKI_HARDNESS = 5f;
    public static final float SEKKISEKI_BLAST_RESISTANCE = 1200f;
    /** Cuffs: reach, wind-up, Bound time (bosses: Espada, captains, Vasto Lorde get the short one), uses, cooldown. */
    public static final double CUFFS_RANGE = 3.0;
    public static final int CUFFS_WINDUP_TICKS = 30;
    public static final int BOUND_TICKS = 20 * 20;
    public static final int BOUND_BOSS_TICKS = 6 * 20;
    public static final int CUFFS_USES = 8;
    public static final int CUFFS_COOLDOWN_TICKS = 45 * 20;
    /** Bound ends early once the target has taken this much damage since it was bound. */
    public static final float BOUND_BREAK_DAMAGE = 20f;
    /** Dagger: 4.28 damage / 2.4 speed, 250 durability; each hit burns Reiatsu from a player or adds Sealed time to a Hollow. */
    public static final float DAGGER_DAMAGE = 9.28f; // +2 weapon damage 2026-12-05, was 7.28f; +3 weapon damage 2026-12-05, was 4.28f
    public static final float DAGGER_SPEED = 2.4f;
    public static final int DAGGER_DURABILITY = 250;
    public static final float DAGGER_REIATSU_BURN = 8f;
    public static final int DAGGER_SEALED_TICKS = 3 * 20;
    /** Buckler: durability; melee damage let through while raised (ability projectiles and Cero: none). */
    public static final int BUCKLER_DURABILITY = 336;
    public static final float BUCKLER_MELEE_BLOCKED = 0.5f;
    /** Sekkiseki Pendant (charm): max Reiatsu times this; others' pressure is felt this many bands less. */
    public static final float PENDANT_REIATSU_MULTIPLIER = 0.9f;
    public static final int PENDANT_BAND_REDUCTION = 1;

    // ------------------------------------------------------------------ Summoning circle (section 9.2)

    /** A complete circle is re-checked this often (ticks) to light or put out the brazier. */
    public static final int BRAZIER_CHECK_TICKS = 40;
    public static final int BRAZIER_COOLDOWN_TICKS = 60 * 20;
    public static final int BRAZIER_LIGHT = 12;
    /** The rising column before the summon appears. */
    public static final int SUMMON_DELAY_TICKS = 3 * 20;
    /** Summons appear this far from the brazier, on safe ground. */
    public static final double SUMMON_DISTANCE = 4.0;
    /** Offerings: how many of the item are taken. */
    public static final int OFFER_HOLLOW_FRAGMENTS = 4;
    public static final int OFFER_MENOS_SHARDS = 4;
    public static final int OFFER_ADJUCHAS_FANGS = 2;
    public static final int OFFER_VASTO_CORES = 1;
    public static final int OFFER_REISHI_CRYSTALS = 8;
    public static final int OFFER_SOUL_CANDY = 1;
    public static final int OFFER_HOLLOW_BAIT = 1;
    /** What they call. */
    public static final int SUMMON_HOLLOWS = 3;
    public static final float SUMMON_FOREST_GILLIAN_CHANCE = 0.2f;
    public static final int SUMMON_PLUS_SOULS = 3;
    public static final int SUMMON_WAVE_HOLLOWS = 5;
    /** The wave's Hollows arrive over 10 s: one every this many ticks. */
    public static final int SUMMON_WAVE_INTERVAL = 50;

    // ------------------------------------------------------------------ Craftable artifacts (section 9.3)

    /** Tentoken: chest armour; hovering costs this much Reiatsu a second. */
    public static final int TENTOKEN_ARMOR = 3;
    public static final int TENTOKEN_DURABILITY = 25;
    public static final int TENTOKEN_ENCHANTABILITY = 15;
    public static final float TENTOKEN_COST_PER_SECOND = 3f;
    /** While hovering, a fall faster than this (blocks/tick) is levelled out every TENTOKEN_NUDGE_TICKS. */
    public static final double TENTOKEN_MAX_SINK = 0.15;
    public static final int TENTOKEN_NUDGE_TICKS = 10;
    /** Shunko Wraps: held damage and speed; the wind burst (special key). */
    public static final float SHUNKO_DAMAGE = 13.56f; // +2 weapon damage 2026-12-05, was 11.56f; +3 weapon damage 2026-12-05, was 8.56f
    public static final float SHUNKO_SPEED = 2.6f;
    public static final float SHUNKO_BURST_DAMAGE = 14.42f; // +3 2026-12-05, was 11.42f; +5 base damage 2026-12-05, was 6.42f
    public static final double SHUNKO_BURST_RANGE = 4.0;
    /** Cone half-angle as a cosine (0.5 = 60 degrees either side of the look direction). */
    public static final double SHUNKO_BURST_CONE_COS = 0.5;
    public static final double SHUNKO_BURST_KNOCKBACK = 1.4;
    public static final float SHUNKO_BURST_COST = 12f;
    public static final int SHUNKO_BURST_COOLDOWN = 3 * 20;
    /** Reiraku Compass: cooldown after a search; search radius in chunks (kept small so it cannot stall the server). */
    public static final int COMPASS_COOLDOWN_TICKS = 30 * 20;
    public static final int COMPASS_SEARCH_CHUNKS = 48;
    /** A compass upgraded with a Hooleer eye searches this many times as far (structures and geodes). */
    public static final int COMPASS_UPGRADE_MULTIPLIER = 2;
    /** Reishi geode target (Hueco Mundo only): loaded blocks within this radius are scanned. */
    public static final int COMPASS_GEODE_RADIUS = 48;
    /** Length (blocks) of the particle ribbon pointing the way. */
    public static final int COMPASS_RIBBON_LENGTH = 10;
    /** Recall Talisman: standing still this long; "still" means within this many blocks of where it began. */
    public static final int RECALL_TICKS = 4 * 20;
    public static final double RECALL_STILL_DISTANCE = 0.4;
    /** No recall within this many blocks of an Espada or captain that is fighting. */
    public static final double RECALL_FIGHT_RANGE = 16.0;
    /** Soul Forge Hammer: Imprint per use, uses, and the real-time wait per player. */
    public static final int HAMMER_IMPRINT = 60;
    /** A grown Zanpakuto has no Imprint to fill: the hammer gives this much spirit XP instead (like the Tempering Stone). */
    public static final int HAMMER_SWORD_XP = 60;
    public static final int HAMMER_USES = 16;
    public static final long HAMMER_WAIT_MILLIS = 60L * 60L * 1000L;
    /** Spirit Arrow Quiver in the inventory: Reishi bow shots cost this times as much. */
    public static final float QUIVER_COST_MULTIPLIER = 0.75f;

    // ------------------------------------------------------------------ More charms (section 9.4)

    /** Limiter Seal (Gentei Reiin): damage dealt times the first, spirit XP times the second. */
    public static final float LIMITER_DAMAGE_MULTIPLIER = 0.8f;
    public static final float LIMITER_XP_MULTIPLIER = 1.4f;
    /** Fang Necklace: extra damage against Hollows. */
    public static final float FANG_HOLLOW_DAMAGE = 2f;
    /**
     * Fang Necklace: every sword blow gets the bonus; a technique or a shot gets it on one target at most once in this
     * many ticks, so a volley or a pulsing area adds it once a cast and not once a hit (Balance.md, "Multi-hit rule").
     */
    public static final int FANG_TECHNIQUE_INTERVAL = 30;
    /** Chappy Keychain: regeneration times this when not hit for this long. */
    public static final float CHAPPY_REGEN_MULTIPLIER = 1.2f;
    public static final int CHAPPY_CALM_TICKS = 8 * 20;
    /**
     * Mask Fragment: the mask lasts 25% longer. Its upkeep is 6 Reiatsu a second (Progression); giving back 1.2 a
     * second makes it 4.8, which lasts 6 / 4.8 = 1.25 times as long.
     */
    public static final float MASK_FRAGMENT_REFUND_PER_SECOND = 1.2f;
    /** Omamori: chance a Hollow drops its loot twice. */
    public static final float OMAMORI_DOUBLE_DROP_CHANCE = 0.1f;
    /** Kenpachi's Bells: Hollows notice from this much farther; spirit XP from Hollow kills +15% (paid as an extra award). */
    public static final float BELLS_NOTICE_MULTIPLIER = 1.5f;
    public static final float BELLS_KILL_XP_BONUS = 0.15f;

    // ------------------------------------------------------------------ Bond: a sword that refuses to die (section 12.3)

    /** Bond per kill with an ordinary sword, per Hollow kill, and hits landed per point of Bond. */
    public static final int BOND_KILL = 1;
    public static final int BOND_HOLLOW_KILL = 3;
    public static final int BOND_HITS_PER_POINT = 20;
    /** Bokken hits on the Training Dummy or a player count this many times toward Bond and Imprint. */
    public static final int BOKKEN_TRAINING_MULTIPLIER = 2;
    /** Bond at which the tooltip gains its line. */
    public static final int BOND_TOOLTIP = 150;
    /** Awakening chance on break: Bond / this percent, capped at the max. */
    public static final int BOND_CHANCE_DIVISOR = 4;
    public static final int BOND_CHANCE_MAX_PERCENT = 90;
    /** The awakened Asauchi starts at min(cap, Bond / divisor) Imprint. */
    public static final int BOND_IMPRINT_DIVISOR = 2;
    public static final int BOND_IMPRINT_CAP = 300;

    // ------------------------------------------------------------------ Urahara's outfit and fan (loot only; not in Design/ yet)

    /** Hat, haori over the green samue, trousers, geta: cloth, level with the Shihakusho plus a hat. */
    public static final int URAHARA_DURABILITY = 15;
    public static final int URAHARA_HEAD = 1;
    public static final int URAHARA_CHEST = 4;
    public static final int URAHARA_LEGS = 3;
    public static final int URAHARA_FEET = 1;
    public static final int URAHARA_ENCHANTABILITY = 15;
    /** All four pieces worn: Hollows notice the wearer from this share of the usual distance (Bone Charm: 0.5). */
    public static final float URAHARA_NOTICE_MULTIPLIER = 0.75f;
    /** Folding fan: reach of the gust, its push (knockback power; a sprinting hit is 1.0), how wide (cosine of the half angle), wait and uses. */
    public static final double FAN_RANGE = 5.0;
    public static final double FAN_PUSH = 0.9;
    public static final double FAN_CONE_DOT = 0.5;
    public static final float FAN_COOLDOWN_SECONDS = 2f;
    public static final int FAN_USES = 128;

    // ------------------------------------------------------------------ Training gear (section 16)

    /** Bokken: 3 damage (wooden tool material, baseline 2 + the player's 1), vanilla sword speed. Never kills. */
    public static final float BOKKEN_DAMAGE_BASELINE = 7f; // +2 weapon damage 2026-12-05, was 5f; +3 weapon damage 2026-12-05, was 2f
    public static final float BOKKEN_SPEED_BASELINE = -2.4f;
    /** Training Dummy: the readout window and how long the name stays after the last hit. */
    public static final int DUMMY_DPS_WINDOW_TICKS = 5 * 20;
    /** Dummy Imprint: one per this many hits, at most the cap a day (per player). */
    public static final int DUMMY_HITS_PER_IMPRINT = 5;
    public static final int DUMMY_IMPRINT_DAILY_CAP = 50;
    public static final long TICKS_PER_DAY = 24000L;
    /** Reiatsu Weights (leg slot or charm): damage and speed multipliers (as modifier amounts), XP and Imprint multipliers. */
    public static final double WEIGHTS_DAMAGE = -0.15;
    public static final double WEIGHTS_SPEED = -0.10;
    public static final float WEIGHTS_XP_MULTIPLIER = 1.3f;
    public static final float WEIGHTS_IMPRINT_MULTIPLIER = 1.3f;
    /** Meditation Mat: every this-many-th Jinzen second counts twice (25% faster); crouching on it doubles Reiatsu regeneration. */
    public static final int MAT_JINZEN_BONUS_EVERY = 4;
    public static final float MAT_REGEN_MULTIPLIER = 2f;

    // ------------------------------------------------------------------ Bone craft (section 17)

    /** Bone tools: iron mining level, fast, 180 durability. */
    public static final int BONE_TOOL_DURABILITY = 180;
    public static final float BONE_TOOL_SPEED = 7f;
    public static final float BONE_TOOL_DAMAGE_BONUS = 2f;
    public static final int BONE_TOOL_ENCHANTABILITY = 14;
    /** Bone tools mine this much faster in Hueco Mundo. */
    public static final float BONE_HUECO_MINING_MULTIPLIER = 1.25f;
    /** Bone Knife: 4 damage, fast; +20% Hollow Fragment drops from Hollows it kills. */
    public static final float BONE_KNIFE_DAMAGE = 9.28f; // +2 weapon damage 2026-12-05, was 7.28f; +3 weapon damage 2026-12-05, was 4.28f
    public static final float BONE_KNIFE_SPEED = 2.4f;
    public static final float BONE_KNIFE_FRAGMENT_BONUS = 0.2f;
    /** Bone Spear: 5 in melee, 7 thrown; must be drawn this long before it flies. */
    public static final float BONE_SPEAR_MELEE_DAMAGE = 10.35f; // +2 weapon damage 2026-12-05, was 8.35f; +3 weapon damage 2026-12-05, was 5.35f
    public static final float BONE_SPEAR_SPEED = 1.1f;
    public static final float BONE_SPEAR_THROWN_DAMAGE = 12.49f; // +2 weapon damage 2026-12-05, was 10.49f; +3 weapon damage 2026-12-05, was 7.49f
    public static final float BONE_SPEAR_THROW_SPEED = 2.0f;
    public static final int BONE_SPEAR_DRAW_TICKS = 10;
    public static final double BONE_SPEAR_GRAVITY = 0.05;
    public static final int BONE_SPEAR_LIFETIME = 200;
    /** Menos Hide Bundle: stacks of Hollow materials it holds. */
    public static final int HIDE_BUNDLE_STACKS = 8;

    // ------------------------------------------------------------------ Mask mastery (Design/Expansion.md section 21.2)

    /** Hollow kills made masked in Hueco Mundo for each extra second of mask. */
    public static final int MASK_MASTERY_KILLS_PER_SECOND = 10;
    /** Most extra mask seconds mastery can give. */
    public static final int MASK_MASTERY_MAX_SECONDS = 60;
    /**
     * While mastery seconds last, the mask's upkeep (6 Reiatsu a second, in Progression) is given back each second, so
     * the mask holds that many seconds longer. A Mask Fragment's own refund is subtracted so the two never add up to a gain.
     */
    public static final float MASK_MASTERY_REFUND_PER_SECOND = 6f;
    /** Mastery seconds spent while masked come back at this many per second with the mask off. */
    public static final int MASK_MASTERY_RECOVER_PER_SECOND = 1;

    // ------------------------------------------------------------------ Caja Negacion (Design/Expansion.md 23.2)
    /** How long a mob stays in the box; reach of the throw; cooldown after a use. */
    public static final int NEGACION_TICKS = 30 * 20;
    public static final double NEGACION_RANGE = 4.0;
    public static final int NEGACION_COOLDOWN_TICKS = 10 * 20;
    /** Mobs this close that were hunting the boxed mob forget it. */
    public static final double NEGACION_FORGET_RANGE = 32.0;
    public static final int NEGACION_COLOR = 0xFFD84A;

    // ------------------------------------------------------------------ World damage: Cero craters (Balance.md 10, "Cero craters")
    // Radii are in blocks, before the config factor craterSize; smaller than the damage blast (2.5 red and green, 3.5 black).
    /** Red Cero: the player's masked Cero and the red Hollows and Espada. */
    public static final float CERO_CRATER_RED = 2f;
    /** Green Cero (Ulquiorra). */
    public static final float CERO_CRATER_GREEN = 3f;
    /** Black Cero (Cero Oscuras, the Horned Hollow); also the size for a Gran Rey Cero. */
    public static final float CERO_CRATER_BLACK = 4f;
    /** One shot of Starrk's Cero Metralleta (ten in a burst): a pock-mark. */
    public static final float CERO_CRATER_METRALLETA = 1f;
    /** Towering shooters: + this much radius per block of body height above CERO_CRATER_BODY_FROM, up to the giant max. */
    public static final float CERO_CRATER_PER_BODY_BLOCK = 0.4f;
    public static final float CERO_CRATER_BODY_FROM = 2f;
    /** A Gillian's Cero (10 blocks tall: 2 + 8 x 0.4, capped). */
    public static final float CERO_CRATER_GIANT_MAX = 5f;
    /** Below this (after craterSize) no crater; above the max it is clamped. */
    public static final float CRATER_MIN_RADIUS = 0.75f;
    public static final float CRATER_MAX_RADIUS = 12f;
    /** Vertical radius as a share of the horizontal: a slightly flattened bowl. */
    public static final double CRATER_FLATTEN = 0.75;
    /** Rim raggedness: a block at the edge survives with up to this share of the radius squared. */
    public static final double CRATER_RAGGED = 0.2;
    /** Blocks harder than this survive (stone 1.5, deepslate 3, iron block 5; ancient debris 30 and obsidian 50 survive). */
    public static final float CRATER_MAX_HARDNESS = 20f;
    /** Item drops only from craters this small or smaller (a player's Cero); bigger ones leave nothing behind. */
    public static final float CRATER_DROP_MAX_RADIUS = 2f;
    /** Most blocks one crater may remove, and most removed per server tick across all craters. */
    public static final int CRATER_MAX_BLOCKS = 1500;
    public static final int CRATER_BLOCKS_PER_TICK = 200;
    /** Blocks around each piece of this mod's generated structures that a crater also leaves alone. */
    public static final int CRATER_STRUCTURE_MARGIN = 1;
    /** A crater queue not pumped for this many ticks belongs to a stopped world and is dropped. */
    public static final int CRATER_STALE_TICKS = 40;

    // ------------------------------------------------------------------ World damage: technique marks (Balance.md 10, "Technique marks")
    // Shapes in TerrainMarks, rules and the queue in WorldDamage. Lengths, widths and depths are in blocks. Shikai marks
    // are small; Bankai marks are the ones a player remembers. None of them drops items.
    /** No block survives with an explosion resistance at or above this (obsidian 1200), whatever its hardness. */
    public static final float MARK_MAX_BLAST_RESISTANCE = 600f;
    /** Changes waiting in the queue across all marks and craters; a new mark beyond this is skipped, not queued. */
    public static final int MARK_QUEUE_MAX = 6000;
    /** Most changes one mark (one impact, one tick of a trail, one area) may plan. */
    public static final int MARK_MAX_BLOCKS = 1200;
    /** A flying technique leaves no trail in its first this many blocks, so the caster's own footing stays. */
    public static final double TRAIL_START = 2.5;

    /** Getsuga Tensho (Shikai): a 1-wide, 1-deep gouge where the crescent meets ground, for at most 24 blocks. */
    public static final double GETSUGA_GOUGE_HALF_WIDTH = 0.5;
    /** How far below / above the crescent's centre it cuts (fired from the eyes: 2.2 reaches one block under the feet). */
    public static final double GETSUGA_GOUGE_BELOW = 2.2;
    public static final double GETSUGA_GOUGE_ABOVE = 0.8;
    public static final double GETSUGA_GOUGE_LENGTH = 24;
    public static final int GETSUGA_GOUGE_MAX_BLOCKS = 80;
    /** Where a Shikai Getsuga strikes a wall: a slot this deep, the crescent's width, 3 tall. */
    public static final double GETSUGA_IMPACT_DEPTH = 2;
    public static final double GETSUGA_IMPACT_HALF_HEIGHT = 1.5;
    /** Tensa Zangetsu's black Getsuga: 3 wide, 2 deep, 40 long; a 4-deep, 5-tall slot in a wall. */
    public static final double GETSUGA_BLACK_GOUGE_HALF_WIDTH = 1.3;
    public static final double GETSUGA_BLACK_GOUGE_BELOW = 3.2;
    public static final double GETSUGA_BLACK_GOUGE_ABOVE = 1.2;
    public static final double GETSUGA_BLACK_GOUGE_LENGTH = 40;
    public static final int GETSUGA_BLACK_GOUGE_MAX_BLOCKS = 400;
    public static final double GETSUGA_BLACK_IMPACT_DEPTH = 4;
    public static final double GETSUGA_BLACK_IMPACT_HALF_HEIGHT = 2.5;

    /** Hikotsu Taiho (Hihio Zabimaru): a crater, the size of a black Cero's. */
    public static final float HIKOTSU_CRATER = 4f;
    /** Jakuho Raikoben (Suzumebachi): the largest crater in the mod. */
    public static final float RAIKOBEN_CRATER = 7f;

    /** Ryujin Jakka's flame wave: scorches a band under its path and a ball where it lands. */
    public static final double FLAME_TRAIL_HALF_WIDTH = 1.5;
    public static final double FLAME_TRAIL_BELOW = 3.0;
    public static final double FLAME_TRAIL_LENGTH = 20;
    public static final int FLAME_TRAIL_MAX_BLOCKS = 160;
    public static final double FLAME_IMPACT_RADIUS = 3.5;
    /** Inside this share of a scorch's size: sand turns to glass, grass to coarse dirt (outside: plain dirt), fire may start. */
    public static final double SCORCH_CORE = 0.5;
    /** Chance that an open spot in a scorch's core catches fire (only where fire can stand). */
    public static final float SCORCH_FIRE_CHANCE = 0.15f;
    /** Zanka no Tachi, East (Kyokujitsujin): a clean slit 1 wide, 3 deep, 2 up, 8 long, edges scorched, no flames. */
    public static final double KYOKUJITSUJIN_CUT_HALF_WIDTH = 0.5;
    public static final double KYOKUJITSUJIN_CUT_BELOW = 3.0;
    public static final double KYOKUJITSUJIN_CUT_ABOVE = 2.0;
    public static final double KYOKUJITSUJIN_CUT_LENGTH = 8;
    /** The cut starts this far in front of the wielder's feet. */
    public static final double KYOKUJITSUJIN_CUT_START = 1.5;

    /** Freezing: water sources turn to ice, fire goes out, snow settles; ice crystals (packed ice, 1 to 3 tall) at this chance. */
    public static final float FREEZE_SNOW_CHANCE = 0.85f;
    public static final int FREEZE_CRYSTAL_MAX_HEIGHT = 3;
    /** Hyorinmaru's ice dragon: a frozen band under its path, a frozen ball where it lands. */
    public static final double ICE_DRAGON_TRAIL_HALF_WIDTH = 1.0;
    public static final double ICE_DRAGON_TRAIL_BELOW = 3.0;
    public static final double ICE_DRAGON_TRAIL_LENGTH = 20;
    public static final int ICE_DRAGON_TRAIL_MAX_BLOCKS = 120;
    public static final double ICE_DRAGON_FREEZE_RADIUS = 4;
    public static final float ICE_DRAGON_CRYSTAL_CHANCE = 0.02f;
    /** Daiguren Hyorinmaru's Ryusenka. */
    public static final double RYUSENKA_TRAIL_HALF_WIDTH = 2.0;
    public static final double RYUSENKA_TRAIL_LENGTH = 36;
    public static final int RYUSENKA_TRAIL_MAX_BLOCKS = 400;
    public static final float RYUSENKA_CRYSTAL_CHANCE = 0.08f;
    /** Sode no Shirayuki: Tsukishiro freezes its circle; Hakuren its cone; Hakka no Togame a wide disc round the wielder. */
    public static final double TSUKISHIRO_FREEZE_RADIUS = 3;
    public static final float TSUKISHIRO_CRYSTAL_CHANCE = 0.06f;
    public static final float HAKUREN_CRYSTAL_CHANCE = 0.03f;
    public static final double HAKKA_FREEZE_RADIUS = 10;
    /** Hakka no Togame's disc reaches this far below and above the wielder's feet. */
    public static final double HAKKA_FREEZE_BELOW = 4;
    public static final double HAKKA_FREEZE_ABOVE = 4;
    public static final float HAKKA_CRYSTAL_CHANCE = 0.1f;

    /** Every freeze puts out fire, ices still water and settles snow; Hakka no Togame whitens all open ground. */
    public static final float HAKKA_SNOW_CHANCE = 1f;

    // Raised ice (spirit ice: shatters by itself, drops nothing). Lifetimes count from the tick each block rises.
    /** Ticks between the layers of a rising spike or pillar (1 = one layer a tick). */
    public static final int SPIKE_RISE_TICKS = 1;
    /** Up to this many extra ticks on each block's lifetime, so a cluster crumbles rather than vanishing at once. */
    public static final int SPIRIT_ICE_JITTER_TICKS = 30;
    /** Fallback for spirit ice with no scheduled tick: shatters on 1 random tick in this many. */
    public static final int SPIRIT_ICE_RANDOM_SHATTER = 4;
    /** Most ICE_SHATTER effects played in one tick (the rest of the ice breaks the vanilla way). */
    public static final int ICE_SHATTER_PER_TICK = 3;
    /** No ICE_SHATTER effect closer than this many blocks to one already played this tick: about one per spike or pillar. */
    public static final double ICE_SHATTER_SPACING = 4;
    /** How far each block of a spike leans outward per block of height. */
    public static final double SPIKE_LEAN = 0.35;
    /** Ice dragon (Shikai): a cluster of spikes where it lands, the ground frozen over round it; 30 s. */
    public static final int ICE_DRAGON_SPIKES = 5;
    public static final int ICE_DRAGON_SPIKE_HEIGHT = 5;
    public static final double ICE_DRAGON_SPIKE_SPREAD = 2.5;
    public static final double ICE_DRAGON_SPIKE_BASE = 1.0;
    public static final int ICE_DRAGON_ICE_TICKS = 30 * 20;
    /** Ryusenka (Bankai): a wide field of ice, big spikes, and a tall pillar round the struck spot that shatters first. */
    public static final double RYUSENKA_FIELD_RADIUS = 8;
    public static final int RYUSENKA_SPIKES = 9;
    public static final int RYUSENKA_SPIKE_HEIGHT = 10;
    public static final double RYUSENKA_SPIKE_SPREAD = 5.5;
    public static final double RYUSENKA_SPIKE_BASE = 1.6;
    public static final int RYUSENKA_ICE_TICKS = 60 * 20;
    public static final double RYUSENKA_PILLAR_RADIUS = 1.6;
    public static final int RYUSENKA_PILLAR_HEIGHT = 7;
    public static final int RYUSENKA_PILLAR_TICKS = 6 * 20;
    /** Tsukishiro: a round column of ice rising from the circle (the "white moon"), shattering after 3 s. */
    public static final int TSUKISHIRO_PILLAR_HEIGHT = 9;
    public static final int TSUKISHIRO_PILLAR_TICKS = 3 * 20;
    /** Hakuren: ice ridges along the wave every this many blocks, up to this tall, 25 s. */
    public static final double HAKUREN_RIDGE_STEP = 2;
    public static final int HAKUREN_RIDGE_HEIGHT = 3;
    public static final int HAKUREN_ICE_TICKS = 25 * 20;
    /** Crystals scattered by Sode no Shirayuki's freezes last as long as Hakuren's ridges. */
    public static final int SHIRAYUKI_CRYSTAL_TICKS = 25 * 20;
    /** Hyorinmaru released: the ground freezes round the wielder as he walks (frosted ice on water, a melting film on land). */
    public static final int FROST_STEP_INTERVAL = 4;
    public static final double FROST_STEP_RADIUS_SHIKAI = 2;
    public static final double FROST_STEP_RADIUS_BANKAI = 3.5;
    public static final float FROST_FILM_CHANCE = 0.35f;
    public static final int FROST_FILM_TICKS = 8 * 20;
    /** Kyokujitsujin: share of the stone in the cut's walls and floor left glowing (magma). */
    public static final float KYOKUJITSUJIN_MAGMA_CHANCE = 0.4f;
    /** Senbonzakura: pink petals left on open ground where the blades passed, this share of the spots, this many ticks after. */
    public static final float PETAL_CHANCE = 0.12f;
    public static final int PETAL_DELAY_TICKS = 6;

    /** Senbonzakura: petals shred only soft blocks (#bleachmod:petal_shreddable): leaves, plants, flowers, wool, glass. */
    public static final double SCATTER_SHRED_RANGE = 9;
    public static final double KAGEYOSHI_SHRED_RADIUS = 7;
    public static final double SENKEI_SHRED_RADIUS = 8;

    /** Zabimaru's whip: a line of this many blocks chipped from the face it lands on. Hihio Zabimaru does not whip. */
    public static final int HOWL_CHIP_LENGTH = 3;
    /** Shinso: bores a 1-block hole through a wall no thicker than this (Shikai / Bankai); a thicker wall keeps its face. */
    public static final int SHOOT_TO_KILL_BORE_THICKNESS = 2;
    public static final int KAMISHINI_BORE_THICKNESS = 5;

    // Marks added 2026-12-04 ("world damage on the attacks that need it"; Balance.md 10, "Marks of the other attacks").
    // Crater radii go through WorldDamage.blast (the Cero bowl, the technique switch, no drops). A "ground cut" is a
    // trench under the feet along the ground (depth in blocks below the feet); a "ring" is a trench round a centre.
    /** Hado 31 Shakkaho (players and the unseated Soul Reaper): a small crater where the ball bursts. */
    public static final float SHAKKAHO_CRATER = 1.5f;
    /** Hado 33 Sokatsui: the blue fire scorches the ground in its cone (no flames), this far out. */
    public static final double SOKATSUI_SCORCH_RANGE = 8;
    /** Hado 4 Byakurai (the player's and Byakuya's): a scorch where the bolt meets a block. */
    public static final double BYAKURAI_SCORCH_RADIUS = 1.5;
    /** Benihime's Nake: a small crater (Shikai), a larger one for the Bankai's blast. */
    public static final float NAKE_CRATER = 1.5f;
    public static final float NAKE_BANKAI_CRATER = 2.5f;
    /** Getsuga Jujisho: each cut leaves one arm of an X in the ground, this far ahead, this long, wide and deep. */
    public static final double JUJISHO_CUT_CENTRE = 3.5;
    public static final double JUJISHO_CUT_LENGTH = 7;
    public static final double JUJISHO_CUT_HALF_WIDTH = 0.6;
    public static final double JUJISHO_CUT_DEPTH = 2;
    /** Sennen Hyoro: this many pillars of spirit ice rise round the spot, leaning in to close on it; 8 s. */
    public static final int SENNEN_HYORO_PILLARS = 6;
    public static final int SENNEN_HYORO_PILLAR_HEIGHT = 6;
    public static final double SENNEN_HYORO_PILLAR_BASE = 1.0;
    /** How far each block of a Sennen Hyoro pillar leans in toward the centre, per block of height. */
    public static final double SENNEN_HYORO_LEAN = 0.35;
    public static final int SENNEN_HYORO_ICE_TICKS = 8 * 20;
    /** Higa Zekko: each strike of the segments leaves a pit this big, up to this far from the spot. */
    public static final float HIGA_ZEKKO_PIT = 1.5f;
    public static final double HIGA_ZEKKO_PIT_SPREAD = 2.5;
    /** Jokaku Enjo: the ring of fire scorches a band this wide (each side of the ring line) and may catch fire. */
    public static final double JOKAKU_ENJO_RING_HALF_WIDTH = 1.0;
    /** Tenchi Kaijin: a slit along the whole line, starting this far out; its walls scorched and glowing like Kyokujitsujin's. */
    public static final double TENCHI_KAIJIN_CUT_START = 1.5;
    public static final double TENCHI_KAIJIN_CUT_HALF_WIDTH = 0.6;
    public static final double TENCHI_KAIJIN_CUT_HALF_HEIGHT = 1.5;
    /** Shunko: the burst scorches the ground round the wielder (no flames). */
    public static final double SHUNKO_SCORCH_RADIUS = 3.5;
    /** Senbonzakura's Gokei: the closing sphere shreds soft blocks like Kageyoshi's storm. */
    public static final double GOKEI_SHRED_RADIUS = 3;
    /** Fullbring Bringer Blade (stages 2 and 3): a slot where the blade wave strikes, Shikai Getsuga's but shallower. */
    public static final double BRINGER_BLADE_IMPACT_DEPTH = 1.5;
    public static final double BRINGER_BLADE_IMPACT_HALF_WIDTH = 0.5;
    public static final double BRINGER_BLADE_IMPACT_HALF_HEIGHT = 1.0;
    /** El Directo: a small crater where the punch meets a block. */
    public static final float EL_DIRECTO_CRATER = 1.5f;
    /** Dirty Boots: a ring of cracked ground round the Fullbringer, this far out, 1 wide, 1 deep. */
    public static final double DIRTY_BOOTS_RING_RADIUS = 3;
    public static final double DIRTY_BOOTS_RING_HALF_WIDTH = 0.5;
    public static final double DIRTY_BOOTS_RING_DEPTH = 1;
    /** Ginto Sprenger: the pentagon's blast leaves a crater at its middle. */
    public static final float SPRENGER_CRATER = 3f;
    /** Luz de la Luna (Ulquiorra): the javelin punches a 1 x 1 hole this deep into what it strikes. */
    public static final double LUZ_IMPACT_DEPTH = 2.5;
    public static final double LUZ_IMPACT_HALF_WIDTH = 0.5;

    // Mob and boss attacks: gated by mob griefing as well (WorldDamage.allowed). Sizes here, shapes in TerrainMarks.
    /** Fishbone D's Skull Cleaver: the shock cracks a line of ground along its lane. */
    public static final double CLEAVER_CRACK_HALF_WIDTH = 0.5;
    public static final double CLEAVER_CRACK_DEPTH = 1;
    /** Menos Forest Gillian's Quake Stomp: a ring of cracks at the edge of its reach. */
    public static final double QUAKE_CRACK_HALF_WIDTH = 0.7;
    public static final double QUAKE_CRACK_DEPTH = 1;
    /** Harribel's Ola Azul: a gouge along the ground where the crescent of water runs. */
    public static final double OLA_GOUGE_HALF_WIDTH = 0.8;
    public static final double OLA_GOUGE_DEPTH = 1.2;
    /** Harribel's Cascada: the torrent leaves a crater where it falls. */
    public static final float CASCADA_CRATER = 2.5f;
    /** Ulquiorra's Black Wing Dive: a crater where the dive meets the ground. */
    public static final float WING_DIVE_CRATER = 2f;
    /** Kenpachi's two-handed strike: the ground splits along the line, this wide and deep. */
    public static final double KENDO_SPLIT_HALF_WIDTH = 0.6;
    public static final double KENDO_SPLIT_DEPTH = 2;
    /** Yamamoto's Ennetsu Jigoku: each pillar of fire scorches its circle, with flames. */
    public static final double ENNETSU_SCORCH_RADIUS = 2;
    /** Ulquiorra's Lanza del Relampago: the second largest crater in the mod (Raikoben's is the largest). */
    public static final float LANZA_CRATER = 5f;
    /** Starrk's Los Lobos: each wolf's burst leaves a pit. */
    public static final float WOLF_CRATER = 1.5f;
    /** Grimmjow's Desgarron: each claw blade leaves a claw mark in the ground. */
    public static final double DESGARRON_GOUGE_HALF_WIDTH = 0.4;
    public static final double DESGARRON_GOUGE_DEPTH = 1;
    /** Gantenbainne's Rugir del Dragon: a hole where the beam meets a block (released; half while sealed). */
    public static final double DRAGON_FIST_HOLE_DEPTH = 3;
    public static final double DRAGON_FIST_HOLE_HALF_WIDTH = 1.0;
    public static final double DRAGON_FIST_SEALED_SHARE = 0.5;
    /** Jidanbo's Banzai Jidanda Matsuri: both axes leave a crater in front of him. */
    public static final float JIDANBO_SLAM_CRATER = 2f;

    // ------------------------------------------------------------------ the pack's shared power keys (Stances)
    // Mirrors Upgrade Arsenal's Punch / Reinforce / Sight so every power in the pack plays by the same numbers.

    /** STRIKE, GUARD and SENSE: key cooldown of each toggle. */
    public static final int COOLDOWN_STANCE = 10;

    /** Empowered strikes: Reiatsu per hit, a share of the max Reiatsu, and never less than the floor. */
    public static final float STRIKE_COST_SHARE = 0.01f; // power parity 2026-12-05 (Design/PowerParity.md), was 0.02
    public static final float STRIKE_COST_MIN = 3f;
    /** Empowered strikes: damage bonus at spirit level 0 and at {@link #STANCE_FULL_LEVEL} (linear between). */
    public static final float STRIKE_BONUS_MIN = 0.30f;
    public static final float STRIKE_BONUS_MAX = 1.20f;
    /**
     * Spirit level at which the strike bonus and the guard reach their top values. Was the level cap (50); 30 since the
     * early-game pass of 2026-12-05 (Balance.md 16): the same curve by level as Upgrade Arsenal's own (Punch.java:43,
     * +30% at level 0 to +120% at its cap, 30), so the stance grows as fast as the pack's.
     */
    public static final int STANCE_FULL_LEVEL = 30;
    /** A swing and its damage must land within this many ticks to count as one melee hit. */
    public static final int STRIKE_SWING_WINDOW = 1;
    /**
     * Size of the impact effect: base plus this much per point of bonus (1.0 = +100%). Both were raised by 15% on
     * 2026-12-04 at the owner's request (from 0.45 and 0.35).
     */
    public static final float STRIKE_VFX_BASE = 0.5175f;
    public static final float STRIKE_VFX_PER_BONUS = 0.4025f;
    /** Soul Reaper colours: plain Reiatsu, and the black-red of the mask. Bringer Light green for the Fullbringer. */
    public static final int STANCE_REIATSU_COLOR = 0x9FE6FF;
    public static final int STANCE_MASK_COLOR = 0xFF2A2A;
    public static final int STANCE_QUINCY_COLOR = 0xBFE8FF;
    public static final int STANCE_BRINGER_COLOR = 0x4CFF7A;
    /** The Hollow path's stance colour: Cero red (Design/Paths.md, "Path rules"; VFX palette CERO_RED). */
    public static final int STANCE_HOLLOW_COLOR = 0xE0162B;

    /** Guard: share of incoming damage taken away at spirit level 0 and at {@link #STANCE_FULL_LEVEL} (linear between). */
    public static final float GUARD_MIN = 0.35f;
    public static final float GUARD_MAX = 0.60f;
    /** Guard: knockback resistance added while up (transient attribute modifier). */
    public static final double GUARD_KNOCKBACK_RESISTANCE = 0.6;
    /** Guard drain, percent of max Reiatsu per second: the base, plus this much for every second it has been up. */
    public static final float GUARD_DRAIN_PERCENT = 1.5f;
    public static final float GUARD_DRAIN_RAMP_PERCENT = 0.1f;
    /** Never less than this much Reiatsu per second while up. */
    public static final float GUARD_DRAIN_MIN = 0.1f;
    /** Guard: Reiatsu per blocked hit, percent of max Reiatsu, never less than the floor. */
    public static final float GUARD_HIT_PERCENT = 0.5f;
    public static final float GUARD_HIT_MIN = 1f;
    /** Raising the guard needs this many seconds of its base drain in hand. */
    public static final int GUARD_RAISE_SECONDS = 3;
    /** Guard aura: strength on raise, strength of the shimmer while held, and how often (ticks) the shimmer plays. */
    public static final float GUARD_AURA_RAISE = 0.7f;
    public static final float GUARD_AURA_HELD = 0.35f;
    public static final int GUARD_AURA_INTERVAL = 40;

    /** Reikaku (spirit sense): reach in blocks and how often (ticks) the auras are re-sent to the viewer. */
    public static final double SENSE_RANGE = 28;
    public static final int SENSE_INTERVAL = 20;
    /** Reikaku: aura size for the faintest and for the heaviest spirit, and the rating that reads as the heaviest. */
    public static final float SENSE_SCALE_MIN = 0.3f;
    public static final float SENSE_SCALE_MAX = 3.5f;
    public static final float SENSE_RATING_FULL = 120f;
    /** Reikaku aura colours: Hollows, Plus souls, this mod's other spirits, and anything else with pressure. */
    public static final int SENSE_HOLLOW_COLOR = 0xE03030;
    public static final int SENSE_PLUS_COLOR = 0xFFE7A0;
    public static final int SENSE_SPIRIT_COLOR = 0x9FE6FF;
    public static final int SENSE_OTHER_COLOR = 0x9A7FC0;

    // ------------------------------------------------------------------ Reiatsu Goggles (Design/MobAttacks.md section 6)

    /**
     * Goggles: the aura of a presence that is being hidden (sneaking, Sekkiseki, a Gigai charm, cuffs) is drawn in this
     * pale grey-white instead of its own colour, so the wearer can tell it is masked. Reach and pace are Reikaku's.
     */
    public static final int GOGGLES_HIDDEN_COLOR = 0xD8E4E8;
    /** Goggles readout: how far the wearer's look reaches, and how often (ticks) the looked-at being is read. */
    public static final double GOGGLES_READ_RANGE = 32;
    public static final int GOGGLES_READ_INTERVAL = 5;
    /**
     * Goggles readout: the rating from which each word applies (Faint below {@link #GOGGLES_PRESENT}). Chosen from the
     * real spread: ordinary monsters 3 and plain Hollows 8 read Faint; Soul Reapers 15 and Gillian 22 Present; Adjuchas
     * 36, Arrancar 38 and vanilla bosses 30 Heavy; Vasto Lordes 52 and captains 45 to 50 Crushing; Espada 55 to 62,
     * Kenpachi 58 and Yamamoto 65 Overwhelming. 0 reads "no pressure".
     */
    public static final int GOGGLES_PRESENT = 10;
    public static final int GOGGLES_HEAVY = 25;
    public static final int GOGGLES_CRUSHING = 40;
    public static final int GOGGLES_OVERWHELMING = 55;

    // ------------------------------------------------------------------ Spring Water potions (CombatPotions)
    // Bottled White Bone Hell water from the Kirinden. The spring itself (world/KakakuCannon, WorldRules) heals 2 per
    // second, clears harmful effects and triples Reiatsu regeneration; every bottle is kept below that.

    /** White Bone Hell effect colour: milky white, like the spring. Also the potions' tint. */
    public static final int WHITE_BONE_HELL_COLOR = 0xF2EEE4;
    /** Health healed per pulse; pulses every {@code INTERVAL >> amplifier} ticks: 0.5/s at I, 1/s at II (spring: 2/s). */
    public static final float SPRING_WATER_HEAL = 1f;
    public static final int SPRING_WATER_HEAL_INTERVAL = 40;
    /** Reiatsu regeneration multiplier by amplifier I, II (spring: x3). Higher amplifiers use the last value. */
    public static final float[] SPRING_WATER_REGEN_MULTIPLIER = {1.75f, 2.5f};
    /** Spring Water: 60 s of I. Long (redstone): 3 min of I. Strong (glowstone): 30 s of II. */
    public static final int SPRING_WATER_TICKS = 1200;
    public static final int LONG_SPRING_WATER_TICKS = 3600;
    public static final int STRONG_SPRING_WATER_TICKS = 600;

    /** Reishi Infusion colour: pale reishi blue. */
    public static final int REISHI_INFUSION_COLOR = 0xA8E4FF;
    /** Reishi Infusion (instant): share of the drinker's max Reiatsu restored per level, I 20%, II 40%. */
    public static final float REISHI_INFUSION_SHARE = 0.2f;

    /** Hollow Ward colour: bone white with a grey cast. */
    public static final int HOLLOW_WARD_COLOR = 0xD9D6CC;
    /** Hollow Ward: damage taken from Hollows (attacker or the owner of the shot) is multiplied by this. */
    public static final float HOLLOW_WARD_DAMAGE_MULTIPLIER = 0.8f;
    /** Hollow Ward: 3 min. Long (redstone): 8 min. */
    public static final int HOLLOW_WARD_TICKS = 3600;
    public static final int LONG_HOLLOW_WARD_TICKS = 9600;

    private CombatStats() {
    }
}
