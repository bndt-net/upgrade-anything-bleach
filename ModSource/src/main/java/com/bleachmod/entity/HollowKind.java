package com.bleachmod.entity;

import java.util.EnumSet;
import java.util.Set;

/**
 * Every tunable number of the Hollows and the Plus soul, in one table. Must match the "Size and strength" table in
 * Design/HollowRoster.md (hitbox, health, attack, armour, speed); the remaining columns are this lane's tuning.
 *
 * <p>Columns: id, tier (0 = Plus soul), hitbox width x height, health, attack, armour, speed, body plan, ranged shot,
 * shot damage, shot charge-up ticks, shot cooldown ticks, melee cooldown ticks, extra melee reach (blocks),
 * Overworld spawn weight, Hueco Mundo spawn weight, then the signature moves.
 */
public enum HollowKind {
    //                 id                    tier  w     h      hp    atk  arm  speed  body             shot              shotDmg chg  shotCd melee reach ow  hm   moves
    FISHBONE_D        ("fishbone_d",          1, 2.0f, 2.6f ,   40,   6,   2, 0.26, Body.GROUND,   Shot.NONE,        0,   0,   0,   20, 0.0, 20, 20, Special.HEAVY_CLAW),
    HEXAPODUS         ("hexapodus",           1, 1.8f, 1.4f,   30,   5,   2, 0.34, Body.GROUND,   Shot.NONE,        0,   0,   0,   20, 0.0, 20, 20, Special.LEAP),
    ACIDWIRE          ("acidwire",            1, 1.2f, 2.6f,   45,   6,   4, 0.25, Body.GROUND,   Shot.ACID_SPIT,   4,  12,  60,   20, 0.0, 16, 16),
    SHRIEKER          ("shrieker",            1, 1.4f, 1.6f,   30,   5,   0, 0.30, Body.FLIER,    Shot.LEECH_BOMB,  5,  12,  70,   20, 0.0, 12, 14),
    GRAND_FISHER      ("grand_fisher",        1, 2.8f, 2.8f ,   80,   9,   6, 0.24, Body.GROUND,   Shot.NONE,        0,   0,   0,   25, 0.5,  2,  4, Special.PULL),
    GILLIAN           ("gillian",             2, 4.0f, 10.0f, 200,  14,   8, 0.18, Body.GROUND,   Shot.CERO,       18,  40, 140,   30, 0.0,  0, 10),
    FOREST_GILLIAN    ("forest_gillian",      2, 4.0f, 9.0f , 180,  13,   8, 0.20, Body.GROUND,   Shot.CERO,       16,  40, 150,   30, 0.0,  0,  8, Special.STOMP),
    EVOLVING_GILLIAN  ("evolving_gillian",    2, 4.0f, 10.5f, 260,  16,  10, 0.22, Body.GROUND,   Shot.CERO,       20,  20,  90,   25, 0.0,  0,  4, Special.FEED),
    HOOLEER           ("hooleer",             2, 8.0f, 9.0f,  500,  18,  10, 0.10, Body.COLOSSAL, Shot.NONE,        0,   0,   0,   40, 1.0,  0,  1, Special.BREATH, Special.SUMMON_GILLIANS),
    RUNUGANGA         ("runuganga",           2, 6.0f, 8.0f,  450,  20,  12, 0.12, Body.COLOSSAL, Shot.NONE,        0,   0,   0,   40, 1.0,  0,  1, Special.SAND_GRAB, Special.WEAK_TO_WATER),
    ADJUCHAS_GRIMMJOW ("adjuchas_grimmjow",   3, 1.4f, 1.4f,  320,  14,  12, 0.38, Body.GROUND,   Shot.NONE,        0,   0,   0,   16, 0.0,  0,  3, Special.POUNCE),
    ADJUCHAS_SHAWLONG ("adjuchas_shawlong",   3, 0.9f, 2.7f ,  300,  15,  12, 0.30, Body.GROUND,   Shot.NONE,        0,   0,   0,   20, 2.0,  0,  3),
    ADJUCHAS_YYLFORDT ("adjuchas_yylfordt",   3, 1.8f, 2.0f,  340,  18,  14, 0.32, Body.GROUND,   Shot.NONE,        0,   0,   0,   30, 0.0,  0,  3, Special.CHARGE),
    ADJUCHAS_APACCI   ("adjuchas_apacci",     3, 1.2f, 2.2f,  260,  13,  10, 0.36, Body.GROUND,   Shot.CERO,       20,  25, 120,   16, 0.0,  0,  3),
    ADJUCHAS_SUNG_SUN ("adjuchas_sung_sun",   3, 1.2f, 1.6f,  280,  14,  10, 0.30, Body.GROUND,   Shot.NONE,        0,   0,   0,   20, 0.0,  0,  3, Special.CONSTRICT),
    VASTO_HARRIBEL    ("vasto_harribel",      4, 0.8f, 2.0f ,  700,  20,  14, 0.34, Body.GROUND,   Shot.WATER_SLASH,24,  10,  70,   20, 0.0,  0,  1),
    VASTO_BARAGGAN    ("vasto_baraggan",      4, 1.3f, 2.3f ,  800,  20,  16, 0.26, Body.GROUND,   Shot.NONE,        0,   0,   0,   24, 0.0,  0,  1, Special.WITHER_AURA),
    VASTO_ULQUIORRA   ("vasto_ulquiorra",     4, 0.8f, 2.0f ,  900,  22,  14, 0.36, Body.FLIER,    Shot.CERO_GREEN, 30,  30, 120,   20, 0.0,  0,  1),
    VASTO_WHITE       ("vasto_white",         4, 0.9f, 2.1f ,  850,  22,  16, 0.36, Body.GROUND,   Shot.CERO,       28,  30, 140,   20, 0.0,  0,  1, Special.BLADE_RUSH),
    VASTO_HORNED      ("vasto_horned",        4, 0.9f, 2.1f , 1200,  24,  18, 0.38, Body.GROUND,   Shot.CERO_BLACK, 34,  30, 120,   18, 0.0,  0,  1, Special.TELEPORT_DASH),
    PLUS              ("plus",                0, 0.6f, 1.8f,   20,   0,   0, 0.20, Body.PASSIVE,  Shot.NONE,        0,   0,   0,    0, 0.0,  6,  0);

    // ------------------------------------------------------------------ tuning of the signature moves

    /** Ticks between uses of the active signature move (leap, pull, stomp, breath, grab, pounce, charge, dash, rush). */
    public static final int SPECIAL_COOLDOWN = 100;
    /** Horizontal and vertical launch speed of a leap (Hexapodus) and a pounce (Grimmjow). */
    public static final double LEAP_SPEED = 0.9, LEAP_LIFT = 0.42, POUNCE_SPEED = 1.3, POUNCE_LIFT = 0.5;
    /** Grand Fisher's tendrils and Runuganga's sand: range in blocks and pull strength. */
    public static final double PULL_RANGE = 12, PULL_STRENGTH = 1.1, SAND_GRAB_RANGE = 16;
    /** Forest Gillian's stomp: radius and damage as a share of attack. */
    public static final double STOMP_RADIUS = 6;
    public static final float STOMP_DAMAGE = 0.6f;
    /** Hooleer's breath: reach, half-angle in degrees, damage share; at most this many summoned Gillians near it. */
    public static final double BREATH_RANGE = 14, BREATH_HALF_ANGLE = 30;
    public static final float BREATH_DAMAGE = 0.8f;
    public static final int SUMMON_INTERVAL = 400, SUMMON_MAX = 2;
    /** Runuganga in water or rain takes this much more damage. */
    public static final float WATER_DAMAGE_FACTOR = 1.5f;
    /** Yylfordt's charge and White's blade rush: speed per tick, duration, damage share, knockback. */
    public static final double CHARGE_SPEED = 0.7, RUSH_SPEED = 1.1;
    public static final int CHARGE_TICKS = 20, RUSH_TICKS = 12;
    public static final float CHARGE_DAMAGE = 1.3f, RUSH_DAMAGE = 1.1f;
    public static final double CHARGE_KNOCKBACK = 1.8;
    /** Fishbone D's heavy claw: extra knockback on a hit. */
    public static final double HEAVY_CLAW_KNOCKBACK = 0.9;
    /** Sung-Sun's constriction: slowness and poison length in ticks. */
    public static final int CONSTRICT_SLOW_TICKS = 60, CONSTRICT_POISON_TICKS = 80;
    /** Speed of lobbed shots (acid spit, leech bomb) in blocks per tick. Poison and blast sizes are Combat's (ProjectileKind). */
    public static final float LOB_SPEED = 1.1f;
    /** Baraggan's Respira: radius, wither length in ticks, how often it pulses. */
    public static final double AURA_RADIUS = 8;
    public static final int AURA_WITHER_TICKS = 60, AURA_INTERVAL = 20;
    /** Horned Hollow's teleport dash: min and max distance to the target. */
    public static final double TELEPORT_MIN = 4, TELEPORT_MAX = 24;
    /** Evolving Gillian heals this share of its max health per Hollow it kills; it hunts Hollows below this health share. */
    public static final float FEED_HEAL = 0.25f, FEED_HUNGER = 0.75f;
    /** Ranged shots are used between these distances. */
    public static final double SHOT_MIN = 4, SHOT_MAX = 32;
    /** A Vasto Lorde does not spawn naturally within this many blocks of another, and only 1 in VASTO_RARITY tries pass. */
    public static final double VASTO_SPACING = 96;
    public static final int VASTO_RARITY = 8;
    /** Konso rewards and how long the soul takes to rise away. */
    /** Natural Plus spawns: only 1 try in PLUS_RARITY passes, and never within PLUS_SPACING blocks of another Plus. */
    public static final int PLUS_RARITY = 8;
    public static final double PLUS_SPACING = 48;
    /** Hueco Mundo: Adjuchas spawn at full weight in the Rocklands; elsewhere only 1 try in ADJUCHAS_OFF_ROCKLANDS passes. */
    public static final int ADJUCHAS_OFF_ROCKLANDS = 6;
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
        return !this.specials.isEmpty() || this.shot == Shot.WATER_SLASH;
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

    /** Ranged attacks. {@code projectileId} names the Combat lane's projectile kind; null means this lane draws it. */
    public enum Shot {
        NONE(null), CERO("cero"), CERO_GREEN("cero_green"), CERO_BLACK("cero_black"), ACID_SPIT("acid_spit"),
        LEECH_BOMB("leech_bomb"), WATER_SLASH(null);

        public final String projectileId;

        Shot(String projectileId) {
            this.projectileId = projectileId;
        }
    }

    public enum Special {
        HEAVY_CLAW, LEAP, PULL, STOMP, FEED, BREATH, SUMMON_GILLIANS, SAND_GRAB, WEAK_TO_WATER, POUNCE, CHARGE, CONSTRICT,
        WITHER_AURA, BLADE_RUSH, TELEPORT_DASH
    }
}
