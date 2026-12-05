package com.bleachmod.entity;

import java.util.EnumSet;
import java.util.Set;

/**
 * Every tunable number of the Hollows and the Plus soul, in one table. Must match the "Size and strength" table in
 * Design/HollowRoster.md (hitbox, health, attack, armour, speed); the remaining columns are this lane's tuning.
 *
 * <p>Columns: id, tier (0 = Plus soul), hitbox width x height, health, attack, armour, speed, body plan, ranged shot
 * (a Cero; its colour, size and muzzle are {@link #ceroColor}, {@link #ceroSize}, {@link #ceroMuzzle}), shot damage,
 * shot charge-up ticks, shot cooldown ticks, melee cooldown ticks, extra melee reach (blocks), Overworld spawn weight,
 * Hueco Mundo spawn weight, then the passive traits. The attacks each Hollow uses are {@link #signature},
 * {@link #signature2} and {@link #regular}; their numbers are the {@link Move} table (Design/MobAttacks.md).
 */
public enum HollowKind {
    //                 id                    tier  w     h      hp    atk  arm  speed  body             shot        shotDmg chg  shotCd melee reach ow  hm   traits
    FISHBONE_D        ("fishbone_d",          1, 2.0f, 2.6f ,   40,   6,   2, 0.26, Body.GROUND,   Shot.NONE,   0,   0,   0,   20, 0.0, 20, 20, Special.HEAVY_CLAW),
    HEXAPODUS         ("hexapodus",           1, 1.8f, 1.4f,   30,   5,   2, 0.34, Body.GROUND,   Shot.NONE,   0,   0,   0,   20, 0.0, 20, 20),
    ACIDWIRE          ("acidwire",            1, 1.2f, 2.6f,   45,   6,   4, 0.25, Body.GROUND,   Shot.NONE,   0,   0,   0,   20, 0.0, 16, 16),
    SHRIEKER          ("shrieker",            1, 1.4f, 1.6f,   30,   5,   0, 0.30, Body.FLIER,    Shot.NONE,   0,   0,   0,   20, 0.0, 12, 14),
    GRAND_FISHER      ("grand_fisher",        1, 2.8f, 2.8f ,   80,   9,   6, 0.24, Body.GROUND,   Shot.NONE,   0,   0,   0,   25, 0.5,  2,  4),
    GILLIAN           ("gillian",             2, 4.0f, 10.0f, 200,  14,   8, 0.18, Body.GROUND,   Shot.CERO,  18,  24, 140,   30, 0.0,  0, 10),
    FOREST_GILLIAN    ("forest_gillian",      2, 4.0f, 9.0f , 180,  13,   8, 0.20, Body.GROUND,   Shot.CERO,  16,  24, 150,   30, 0.0,  0,  8),
    EVOLVING_GILLIAN  ("evolving_gillian",    2, 4.0f, 10.5f, 260,  16,  10, 0.22, Body.GROUND,   Shot.CERO,  20,  24,  90,   25, 0.0,  0,  4, Special.FEED),
    HOOLEER           ("hooleer",             2, 8.0f, 9.0f,  500,  18,  10, 0.10, Body.COLOSSAL, Shot.NONE,   0,   0,   0,   40, 1.0,  0,  1, Special.SUMMON_GILLIANS),
    RUNUGANGA         ("runuganga",           2, 6.0f, 8.0f,  450,  20,  12, 0.12, Body.COLOSSAL, Shot.NONE,   0,   0,   0,   40, 1.0,  0,  1, Special.WEAK_TO_WATER),
    ADJUCHAS_GRIMMJOW ("adjuchas_grimmjow",   3, 1.4f, 1.4f,  320,  14,  12, 0.38, Body.GROUND,   Shot.NONE,   0,   0,   0,   16, 0.0,  0,  3),
    ADJUCHAS_SHAWLONG ("adjuchas_shawlong",   3, 0.9f, 2.7f ,  300,  15,  12, 0.30, Body.GROUND,   Shot.NONE,   0,   0,   0,   20, 2.0,  0,  3),
    ADJUCHAS_YYLFORDT ("adjuchas_yylfordt",   3, 1.8f, 2.0f,  340,  18,  14, 0.32, Body.GROUND,   Shot.NONE,   0,   0,   0,   30, 0.0,  0,  3),
    ADJUCHAS_APACCI   ("adjuchas_apacci",     3, 1.2f, 2.2f,  260,  13,  10, 0.36, Body.GROUND,   Shot.CERO,  20,  25, 120,   16, 0.0,  0,  3),
    ADJUCHAS_SUNG_SUN ("adjuchas_sung_sun",   3, 1.2f, 1.6f,  280,  14,  10, 0.30, Body.GROUND,   Shot.NONE,   0,   0,   0,   20, 0.0,  0,  3, Special.CONSTRICT),
    VASTO_HARRIBEL    ("vasto_harribel",      4, 0.8f, 2.0f ,  700,  20,  14, 0.34, Body.GROUND,   Shot.NONE,   0,   0,   0,   20, 0.0,  0,  1),
    VASTO_BARAGGAN    ("vasto_baraggan",      4, 1.3f, 2.3f ,  800,  20,  16, 0.26, Body.GROUND,   Shot.NONE,   0,   0,   0,   24, 0.0,  0,  1, Special.WITHER_AURA),
    VASTO_ULQUIORRA   ("vasto_ulquiorra",     4, 0.8f, 2.0f ,  900,  22,  14, 0.36, Body.FLIER,    Shot.CERO,  30,  24, 120,   20, 0.0,  0,  1),
    VASTO_WHITE       ("vasto_white",         4, 0.9f, 2.1f ,  850,  22,  16, 0.36, Body.GROUND,   Shot.CERO,  28,  24, 140,   20, 0.0,  0,  1),
    VASTO_HORNED      ("vasto_horned",        4, 0.9f, 2.1f , 1200,  24,  18, 0.38, Body.GROUND,   Shot.CERO,  34,  24, 120,   18, 0.0,  0,  1),
    PLUS              ("plus",                0, 0.6f, 1.8f,   20,   0,   0, 0.20, Body.PASSIVE,  Shot.NONE,   0,   0,   0,    0, 0.0,  6,  0);

    // ------------------------------------------------------------------ the attacks (Design/MobAttacks.md sections 1, 3, 4)

    /** Timing classes: the hit tick and the animation length (Design/MobAttacks.md section 1). */
    public enum Timing {
        QUICK(8, 16), HEAVY(16, 28), CHANNEL(24, 40),
        /** The pose holds while the body moves; the move's own code decides when it hits. */
        MOTION(0, 20);

        public final int hit, anim;

        Timing(int hit, int anim) {
            this.hit = hit;
            this.anim = anim;
        }
    }

    /**
     * Every Hollow attack that is not a plain bite: timing class, damage as a share of the Hollow's attack (its
     * ATTACK_DAMAGE attribute, so first-encounter scaling applies), cooldown in ticks, and the distances to the target
     * it is used between (blocks; most are counted from the edge of the body, see the move).
     */
    public enum Move {
        // regular Hollows: one unique attack each
        SKULL_CLEAVER(Timing.HEAVY, 1.4f, 120, 0, 4),
        SKITTER_LEAP(Timing.MOTION, 1.3f, 100, 3, 12),
        ACID_SPRAY(Timing.QUICK, 1.0f, 100, 4, 16),
        /** Damage is per leech; a target caught by several takes the biggest (hurt cooldown). */
        DETONATING_SCREECH(Timing.HEAVY, 1.2f, 120, 4, 14),
        HAIR_LASH(Timing.HEAVY, 1.0f, 100, 4, 12),
        QUAKE_STOMP(Timing.HEAVY, 1.0f, 120, 0, 6),
        TONGUE_SPEAR(Timing.QUICK, 1.1f, 100, 0, 10),
        ABYSSAL_BREATH(Timing.CHANNEL, 1.0f, 140, 0, 14),
        SAND_GRAB(Timing.HEAVY, 1.0f, 120, 0, 16),
        /** Damage of the spring; then {@link #POUNCE_BITES} bites of {@link #POUNCE_BITE_SHARE} each. */
        PANTHER_POUNCE(Timing.MOTION, 0.8f, 100, 3, 12),
        REACHING_RAKE(Timing.HEAVY, 1.2f, 100, 0, 5),
        BULL_CHARGE(Timing.MOTION, 1.3f, 120, 5, 16),
        BUCK_KICK(Timing.QUICK, 1.2f, 100, 0, 3),
        /** Damage is per crush ({@link #CONSTRICT_CRUSHES} of them). */
        CONSTRICT(Timing.CHANNEL, 0.35f, 140, 0, 3),
        // Vasto Lordes: the regular attack (cooldown = the kind's melee cooldown, reach = melee reach)
        BLADE_CUT(Timing.QUICK, 1.0f, 0, 0, 0),
        AXE_SWING(Timing.HEAVY, 1.2f, 0, 0, 0),
        // Vasto Lordes: two signatures each
        OLA_AZUL(Timing.HEAVY, 1.2f, 100, 3, 18),
        CASCADA(Timing.CHANNEL, 1.4f, 140, 0, 20),
        RESPIRA(Timing.CHANNEL, 0.8f, 120, 0, 10),
        SENESCENCIA(Timing.CHANNEL, 0f, 160, 0, 8),
        WING_DIVE(Timing.MOTION, 1.3f, 120, 4, 20),
        LUZ_DE_LA_LUNA(Timing.HEAVY, 1.2f, 100, 4, 32),
        BLADE_RUSH(Timing.MOTION, 1.2f, 100, 5, 14),
        KILL_SWEEP(Timing.HEAVY, 1.3f, 120, 0, 4),
        SONIDO_STRIKE(Timing.QUICK, 1.2f, 100, 4, 24),
        /** Damage per pass: once on the way out, once on the way back (about 1.6x in all). Reach = BOSS_BLADE_THROW's 7. */
        THROWN_BLADE(Timing.HEAVY, 0.8f, 120, 3, 7),
        // every Cero (the hit tick is the kind's charge ticks, damage the kind's shot damage)
        CERO(Timing.CHANNEL, 0f, 0, SHOT_MIN_RANGE, SHOT_MAX_RANGE);

        public final Timing timing;
        public final float damage;
        public final int cooldown;
        public final double minRange, maxRange;

        Move(Timing timing, float damage, int cooldown, double minRange, double maxRange) {
            this.timing = timing;
            this.damage = damage;
            this.cooldown = cooldown;
            this.minRange = minRange;
            this.maxRange = maxRange;
        }
    }

    /** A regular Hollow's unique attack, or a Vasto Lorde's first signature (attack.special); null for none. */
    public Move signature() {
        return switch (this) {
            case FISHBONE_D -> Move.SKULL_CLEAVER;
            case HEXAPODUS -> Move.SKITTER_LEAP;
            case ACIDWIRE -> Move.ACID_SPRAY;
            case SHRIEKER -> Move.DETONATING_SCREECH;
            case GRAND_FISHER -> Move.HAIR_LASH;
            case FOREST_GILLIAN -> Move.QUAKE_STOMP;
            case EVOLVING_GILLIAN -> Move.TONGUE_SPEAR;
            case HOOLEER -> Move.ABYSSAL_BREATH;
            case RUNUGANGA -> Move.SAND_GRAB;
            case ADJUCHAS_GRIMMJOW -> Move.PANTHER_POUNCE;
            case ADJUCHAS_SHAWLONG -> Move.REACHING_RAKE;
            case ADJUCHAS_YYLFORDT -> Move.BULL_CHARGE;
            case ADJUCHAS_APACCI -> Move.BUCK_KICK;
            case ADJUCHAS_SUNG_SUN -> Move.CONSTRICT;
            case VASTO_HARRIBEL -> Move.OLA_AZUL;
            case VASTO_BARAGGAN -> Move.RESPIRA;
            case VASTO_ULQUIORRA -> Move.WING_DIVE;
            case VASTO_WHITE -> Move.BLADE_RUSH;
            case VASTO_HORNED -> Move.SONIDO_STRIKE;
            default -> null; // the Gillian's only move is its Cero; the Plus does not fight
        };
    }

    /** A Vasto Lorde's second signature (attack.special2); null for everyone else. */
    public Move signature2() {
        return switch (this) {
            case VASTO_HARRIBEL -> Move.CASCADA;
            case VASTO_BARAGGAN -> Move.SENESCENCIA;
            case VASTO_ULQUIORRA -> Move.LUZ_DE_LA_LUNA;
            case VASTO_WHITE -> Move.KILL_SWEEP;
            case VASTO_HORNED -> Move.THROWN_BLADE;
            default -> null;
        };
    }

    /** A Vasto Lorde's regular attack (attack.strike with a wind-up); null: the plain instant bite of a regular Hollow. */
    public Move regular() {
        return switch (this) {
            case VASTO_BARAGGAN -> Move.AXE_SWING;
            case VASTO_HARRIBEL, VASTO_ULQUIORRA, VASTO_WHITE, VASTO_HORNED -> Move.BLADE_CUT;
            default -> null;
        };
    }

    /** The Hollow's own colour, for its tinted effects (the SLASH of its regular attack, its signature effects). */
    public int color() {
        return switch (this) {
            case FISHBONE_D -> 0x7E9A56;
            case HEXAPODUS -> 0x7A4A66;
            case ACIDWIRE -> 0x9BD13A;
            case SHRIEKER -> 0x9A9A40;
            case GRAND_FISHER -> 0x8A6A44;
            case GILLIAN -> 0xE0162B;
            case FOREST_GILLIAN -> 0x9A8E78;
            case EVOLVING_GILLIAN -> 0xB02030;
            case HOOLEER -> 0x1A1020;
            case RUNUGANGA -> 0xE8DCC0;
            case ADJUCHAS_GRIMMJOW -> 0x7FD0FF;
            case ADJUCHAS_SHAWLONG -> 0xE8E4D8;
            case ADJUCHAS_YYLFORDT -> 0xD8C8A8;
            case ADJUCHAS_APACCI -> 0xF2EEE2;
            case ADJUCHAS_SUNG_SUN -> 0xE88AB0;
            case VASTO_HARRIBEL -> 0xF4ECB0; // yellow-white
            case VASTO_BARAGGAN -> 0x4A1F5C; // purple-black
            case VASTO_ULQUIORRA -> 0x3CFF6A; // green
            case VASTO_WHITE -> 0xC0102A; // crimson
            case VASTO_HORNED -> 0x14080F; // black-red
            default -> 0xFFFFFF;
        };
    }

    /** Cero colour (Design/MobAttacks.md section 2). */
    public int ceroColor() {
        return switch (this) {
            case VASTO_ULQUIORRA -> CERO_GREEN;
            case VASTO_WHITE -> CERO_CRIMSON;
            case VASTO_HORNED -> CERO_BLACK_RED;
            default -> CERO_RED;
        };
    }

    /** Cero size (1 = the player's stage-1 Cero); 0 = by body ({@code HollowMoves.ceroScale}, the Gillians). */
    public float ceroSize() {
        return switch (this) {
            case ADJUCHAS_APACCI -> 0.8f;
            case VASTO_ULQUIORRA -> 1.2f;
            case VASTO_WHITE -> 1.4f;
            case VASTO_HORNED -> 2.0f;
            default -> 0f;
        };
    }

    /** Where the Cero gathers. */
    public enum Muzzle {
        MOUTH, ANTLERS, FINGERTIP, HORNS
    }

    public Muzzle ceroMuzzle() {
        return switch (this) {
            case ADJUCHAS_APACCI -> Muzzle.ANTLERS;
            case VASTO_ULQUIORRA -> Muzzle.FINGERTIP;
            case VASTO_WHITE, VASTO_HORNED -> Muzzle.HORNS;
            default -> Muzzle.MOUTH;
        };
    }

    // ------------------------------------------------------------------ tuning of the attacks

    /** Cero colours. */
    public static final int CERO_RED = 0xE0162B, CERO_GREEN = 0x3CFF6A, CERO_CRIMSON = 0xC0102A, CERO_BLACK_RED = 0x14080F;
    /** Burst radius of a Hollow's Cero whatever its drawn size (the red Cero's, ProjectileKind.CERO); its crater is
     *  WorldDamage.ceroRadius, which already grows with the body. Size only changes the look. */
    public static final double CERO_BLAST = 2.5;
    /** Ranged shots are used between these distances. */
    public static final double SHOT_MIN_RANGE = 4, SHOT_MAX_RANGE = 32;
    /** Kept for callers of the old names. */
    public static final double SHOT_MIN = SHOT_MIN_RANGE, SHOT_MAX = SHOT_MAX_RANGE;
    /** First use of a signature after spawning (ticks); a boss's second signature waits this much longer. */
    public static final int FIRST_SIGNATURE_DELAY = 60, FIRST_SIGNATURE2_DELAY = 100;
    /** Random ticks added to every signature cooldown so a pack does not move in step. */
    public static final int COOLDOWN_JITTER = 30;
    /** After a boss uses one signature, the other waits at least this long (no back-to-back signatures). */
    public static final int BOSS_SIGNATURE_GAP = 30;
    /** A move whose target strays this far from where it was aimed misses (blocks, around the aimed point). */
    public static final double AIM_TOLERANCE = 1.2;

    /** Skull Cleaver: width of the shock lane (half, blocks) and the knock-up. */
    public static final double CLEAVER_HALF_WIDTH = 1.2, CLEAVER_LIFT = 0.65, CLEAVER_PUSH = 0.3;
    /** Skitter Leap: coil ticks before the jump, launch speeds, radius of the leg stab ring, longest flight. */
    public static final int LEAP_COIL_TICKS = 5, LEAP_MAX_TICKS = 30;
    public static final double LEAP_SPEED = 0.9, LEAP_LIFT = 0.5, LEAP_STAB_RADIUS = 2;
    /** Skitter Leap: blocks a leap covers per unit of launch speed (so a short leap lands on the spot), slowest launch. */
    public static final double LEAP_BLOCKS_PER_SPEED = 11, LEAP_MIN_SPEED = 0.35;
    /** Acid Spray: glob flight speed, pool radius, pool life, poison per touch (ticks, amplifier), how often it bites. */
    public static final float ACID_SPEED = 1.1f;
    public static final double ACID_POOL_RADIUS = 1.6;
    public static final int ACID_POOL_TICKS = 80, ACID_POISON_TICKS = 50, ACID_POISON_AMPLIFIER = 0, ACID_POOL_INTERVAL = 10;
    /** Detonating Screech: leeches lobbed, sideways spread at the target (blocks), flight ticks (longer than the hit tick, so
     *  they are still in the air when the screech sets them off), how far the screech reaches the leeches. */
    public static final int SCREECH_LEECHES = 3, SCREECH_FLIGHT_TICKS = 20;
    public static final double SCREECH_SPREAD = 2.5, SCREECH_REACH = 24;
    /** Hair Lash: hair thickness (blocks either side of the line), drag strength. */
    public static final double HAIR_HALF_WIDTH = 1.0, HAIR_PULL = 1.2, HAIR_LIFT = 0.35;
    /** Quake Stomp: knock-up and outward push. */
    public static final double STOMP_LIFT = 0.65, STOMP_PUSH = 0.8;
    /** Tongue Spear: tongue thickness, share of the damage dealt that heals the Gillian. */
    public static final double TONGUE_HALF_WIDTH = 0.9;
    public static final float TONGUE_HEAL = 0.5f;
    /** Abyssal Breath: half-angle of the cone (degrees), Wither length. */
    public static final double BREATH_HALF_ANGLE = 30;
    public static final int BREATH_WITHER_TICKS = 80;
    /** Sand Grab: hand radius, how long the hand holds (Slowness IV), drag strength. */
    public static final double SAND_RADIUS = 1.6, SAND_PULL = 1.1, SAND_LIFT = 0.3;
    public static final int SAND_HOLD_TICKS = 30;
    /** Panther Pounce: crouch ticks, spring speeds, knock-down (Slowness), the bites after it. */
    public static final int POUNCE_CROUCH_TICKS = 4, POUNCE_MAX_TICKS = 18, POUNCE_KNOCKDOWN_TICKS = 20, POUNCE_BITES = 3,
            POUNCE_BITE_INTERVAL = 5;
    public static final double POUNCE_SPEED = 1.3, POUNCE_LIFT = 0.25, POUNCE_SHOVE = 0.3, POUNCE_SHOVE_LIFT = 0.1;
    public static final float POUNCE_BITE_SHARE = 0.3f;
    /** Reaching Rake: half-angle of the sweep (degrees); the bleed: damage per beat, beat interval, beats. */
    public static final double RAKE_HALF_ANGLE = 60;
    public static final float BLEED_DAMAGE = 1f;
    public static final int BLEED_INTERVAL = 20, BLEED_BEATS = 5;
    /** Bull Charge: pawing ticks before the run, run speed and length, knockback. */
    public static final int CHARGE_PAW_TICKS = 10, CHARGE_RUN_TICKS = 20;
    public static final double CHARGE_SPEED = 0.7, CHARGE_KNOCKBACK = 1.8, CHARGE_LIFT = 0.5;
    /** Buck Kick: half-angle in front (degrees), knockback, stagger (Slowness III ticks). */
    public static final double KICK_HALF_ANGLE = 70, KICK_KNOCKBACK = 1.6, KICK_LIFT = 0.5;
    public static final int KICK_STAGGER_TICKS = 16;
    /** Constrict: hold ticks after the coil closes, crushes in it, poison, and the damage to Sung-Sun that breaks the hold
     *  (share of her max health). */
    public static final int CONSTRICT_HOLD_TICKS = 40, CONSTRICT_CRUSHES = 4, CONSTRICT_POISON_TICKS = 80;
    public static final float CONSTRICT_BREAK_SHARE = 0.12f;
    /** Constrict's pin: the target is put back when it drifts this far, the hold breaks past CONSTRICT_TEAR_DISTANCE, and a
     *  Slowness (amplifier, ticks) refreshed every CONSTRICT_PIN_REFRESH ticks keeps it from walking. The attack.special
     *  clip holds the coil to the end of the hold and relaxes over CONSTRICT_RELEASE_TICKS. */
    public static final double CONSTRICT_PIN_SLACK = 0.4, CONSTRICT_TEAR_DISTANCE = 4;
    public static final int CONSTRICT_PIN_SLOW_AMPLIFIER = 6, CONSTRICT_PIN_SLOW_TICKS = 10, CONSTRICT_PIN_REFRESH = 5,
            CONSTRICT_RELEASE_TICKS = 6;
    /** Blade cut and axe swing: half-angle in front (degrees), knockback. */
    public static final double CUT_HALF_ANGLE = 70, CUT_KNOCKBACK = 0.4, AXE_KNOCKBACK = 0.8, CUT_LIFT = 0.1;
    /** Ola Azul: crescent speed (blocks per tick), half width, height. */
    public static final double OLA_SPEED = 1.5, OLA_HALF_WIDTH = 1.5, OLA_HEIGHT = 2.5;
    /** Cascada: radius of the torrent, outward push. */
    public static final double CASCADA_RADIUS = 3, CASCADA_PUSH = 1.2, CASCADA_LIFT = 0.2;
    /** Respira: half-angle of the cone, Wither II length, durability each worn armour piece loses. */
    public static final double RESPIRA_HALF_ANGLE = 35;
    public static final int RESPIRA_WITHER_TICKS = 100, RESPIRA_ARMOR_WEAR = 12;
    /** Senescencia: Slowness III and Mining Fatigue II for this long. */
    public static final int SENESCENCIA_TICKS = 100, SENESCENCIA_SLOW_AMPLIFIER = 2, SENESCENCIA_FATIGUE_AMPLIFIER = 1;
    /** Black Wing Dive: rise ticks, rise speed, dive speed and longest dive, hit radius. */
    public static final int DIVE_RISE_TICKS = 8, DIVE_MAX_TICKS = 16;
    public static final double DIVE_RISE_SPEED = 0.6, DIVE_SPEED = 1.6, DIVE_HIT_RADIUS = 1.2, DIVE_PUSH = 0.6, DIVE_LIFT = 0.4;
    /** Luz de la Luna: javelin speed. */
    public static final float LUZ_SPEED = 2.8f;
    /** Blade Rush: crouch ticks, rush speed and length (about 12 blocks). */
    public static final int RUSH_CROUCH_TICKS = 6, RUSH_TICKS = 11;
    public static final double RUSH_SPEED = 1.1, RUSH_KNOCKBACK = 0.6, RUSH_LIFT = 0.2;
    /** Kill Sweep: outward push. */
    public static final double SWEEP_PUSH = 1.0, SWEEP_LIFT = 0.25;
    /** Sonido Strike: distance behind the target it reappears. */
    public static final double SONIDO_BEHIND = 1.5, SONIDO_PUSH = 0.4, SONIDO_LIFT = 0.15;
    /** Thrown Blade, matched to BOSS_BLADE_THROW: the blade goes out for BLADE_OUT_TICKS and comes back for as long
     *  (Move.THROWN_BLADE.maxRange blocks each way, 18 ticks from release); hit radius around the blade. */
    public static final int BLADE_OUT_TICKS = 9;
    public static final double BLADE_HIT_RADIUS = 1.2;

    // ------------------------------------------------------------------ other tuning

    /** Hooleer: at most this many summoned Gillians near it, one every SUMMON_INTERVAL ticks. */
    public static final int SUMMON_INTERVAL = 400, SUMMON_MAX = 2;
    /** Summoned Gillians counted within this radius; a new one stands this far out from Hooleer's body. */
    public static final double SUMMON_COUNT_RADIUS = 32, SUMMON_DISTANCE = 3;
    /** Runuganga in water or rain takes this much more damage. */
    public static final float WATER_DAMAGE_FACTOR = 1.5f;
    /** Fishbone D's heavy claw: extra knockback on a melee hit. */
    public static final double HEAVY_CLAW_KNOCKBACK = 0.9, HEAVY_CLAW_LIFT = 0.25;
    /** Baraggan's passive aging aura: radius, wither length in ticks, how often it pulses. */
    public static final double AURA_RADIUS = 8;
    public static final int AURA_WITHER_TICKS = 60, AURA_INTERVAL = 20;
    /** Evolving Gillian heals this share of its max health per Hollow it kills; it hunts Hollows below this health share. */
    public static final float FEED_HEAL = 0.25f, FEED_HUNGER = 0.75f;
    /** A Vasto Lorde does not spawn naturally within this many blocks of another, and only 1 in VASTO_RARITY tries pass. */
    public static final double VASTO_SPACING = 96;
    public static final int VASTO_RARITY = 8;
    /** Natural Plus spawns: only 1 try in PLUS_RARITY passes, and never within PLUS_SPACING blocks of another Plus. */
    public static final int PLUS_RARITY = 8;
    public static final double PLUS_SPACING = 48;
    /** Hueco Mundo: Adjuchas spawn at full weight in the Rocklands; elsewhere only 1 try in ADJUCHAS_OFF_ROCKLANDS passes. */
    public static final int ADJUCHAS_OFF_ROCKLANDS = 6;
    /** Konso rewards and how long the soul takes to rise away. */
    public static final int KONSO_IMPRINT = 25, KONSO_XP = 10, KONSO_TICKS = 30;
    /** Roar of a Gillian-class or stronger Hollow: Slowness (amplifier, ticks before Takuan) on players within this radius. */
    public static final double ROAR_SLOW_RADIUS = 10;
    public static final int ROAR_SLOW_TICKS = 40, ROAR_SLOW_AMPLIFIER = 0;

    // ------------------------------------------------------------------ columns

    public final String id;
    public final int tier;
    public final float width, height;
    public final double health, attack, armour, speed;
    public final Body body;
    public final Shot shot;
    public final float shotDamage;
    public final int chargeTicks, shotCooldown, meleeCooldown;
    public final double reach;
    public final int overworldWeight, huecoWeight;
    private final Set<Special> specials;

    HollowKind(String id, int tier, float width, float height, double health, double attack, double armour, double speed, Body body,
               Shot shot, float shotDamage, int chargeTicks, int shotCooldown, int meleeCooldown, double reach,
               int overworldWeight, int huecoWeight, Special... specials) {
        this.id = id;
        this.tier = tier;
        this.width = width;
        this.height = height;
        this.health = health;
        this.attack = attack;
        this.armour = armour;
        this.speed = speed;
        this.body = body;
        this.shot = shot;
        this.shotDamage = shotDamage;
        this.chargeTicks = chargeTicks;
        this.shotCooldown = shotCooldown;
        this.meleeCooldown = meleeCooldown;
        this.reach = reach;
        this.overworldWeight = overworldWeight;
        this.huecoWeight = huecoWeight;
        this.specials = specials.length == 0 ? EnumSet.noneOf(Special.class) : EnumSet.of(specials[0], specials);
    }

    public boolean has(Special special) {
        return this.specials.contains(special);
    }

    /** Has a signature move that plays attack.special (Design/HollowRoster.md). */
    public boolean hasSignature() {
        return signature() != null;
    }

    public boolean isHollow() {
        return this.tier > 0;
    }

    public boolean isBoss() {
        return this.tier == 4;
    }

    public boolean flies() {
        return this.body == Body.FLIER;
    }

    public boolean colossal() {
        return this.body == Body.COLOSSAL;
    }

    /** Spawn egg item id. Its texture, item/{@code <id>_spawn_egg}, is drawn by the Artist. */
    public String eggId() {
        return this.id + "_spawn_egg";
    }

    /** Step height: big bodies step over more. */
    public double stepHeight() {
        return Math.clamp(this.height * 0.2, 0.6, 2.5);
    }

    /** Knockback resistance by class; the colossal ones never budge. */
    public double knockbackResistance() {
        if (colossal()) return 1.0;
        return switch (this.tier) {
            case 2 -> 0.7;
            case 3 -> 0.5;
            case 4 -> 0.8;
            default -> 0.0;
        };
    }

    /** Spirit XP multiplier on {@code Progression.xpForTier(tier)}: long fights pay more (Design/Balance.md section 10). */
    public double xpScale() {
        return switch (this) {
            case GRAND_FISHER, HOOLEER, RUNUGANGA -> 3.0;
            case EVOLVING_GILLIAN -> 1.5;
            case VASTO_HORNED -> 2.0;
            default -> 1.0;
        };
    }

    /** Vanilla experience orbs dropped on death (spirit XP is separate, see Progression.xpForTier). */
    public int orbXp() {
        return switch (this.tier) {
            case 1 -> 5;
            case 2 -> 20;
            case 3 -> 40;
            case 4 -> 150;
            default -> 0;
        };
    }

    /** Ticks the body stays for the misc.die animation. */
    public int deathTicks() {
        return this.tier >= 2 ? 40 : 25;
    }

    public static HollowKind byId(String id) {
        for (HollowKind kind : values()) {
            if (kind.id.equals(id)) return kind;
        }
        return null;
    }

    public enum Body {
        GROUND, FLIER, COLOSSAL, PASSIVE
    }

    /** Ranged shot: a Cero (fired through {@code combat/Projectiles.shootCero}, Design/MobAttacks.md section 2) or none. */
    public enum Shot {
        NONE, CERO
    }

    /**
     * Passive traits. HEAVY_CLAW and CONSTRICT only choose the melee sound now ({@code CreatureSounds.melee}); Fishbone D's
     * heavy claw also adds knockback to its plain melee.
     */
    public enum Special {
        HEAVY_CLAW, FEED, SUMMON_GILLIANS, WEAK_TO_WATER, CONSTRICT, WITHER_AURA
    }
}
