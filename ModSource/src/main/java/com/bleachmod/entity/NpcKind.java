package com.bleachmod.entity;

import java.util.List;

import com.bleachmod.BleachMod;

import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.BossEvent;
import net.minecraft.world.level.Level;

/**
 * Every tunable number of the Gotei 13, Las Noches and Dangai mobs, in one table. Must match the "Stats" table in
 * Design/Factions.md (hitbox, health, attack, armour, speed, pressure rating); the other columns are this lane's tuning.
 *
 * <p>Columns: id, role, hitbox width x height, health, attack, armour, speed, pressure rating, extra melee reach,
 * melee cooldown ticks, rank needed to challenge (captains), phase-two and phase-three health shares (0 = none),
 * Espada number, boss bar colour.
 */
public enum NpcKind {
    //               id                    role               w     h     hp    atk  arm  speed  pres reach melee rank  ph2   ph3   esp  bar
    SOUL_REAPER     ("soul_reaper",       Role.SOUL_REAPER, 0.6f, 1.9f,   60,  8,   6, 0.30, 15, 0.0, 20,   0, 0f,   0f,   0, null),
    JIDANBO         ("jidanbo",           Role.GATEKEEPER,  1.6f, 3.2f,  400, 18,  12, 0.22, 30, 1.5, 40,   0, 0f,   0f,   0, null),
    CAPTAIN_SOI_FON ("captain_soi_fon",   Role.CAPTAIN,     0.6f, 1.7f,  420, 10,   8, 0.42, 45, 0.0, 14,   2, 0f,   0f,   0, BossEvent.BossBarColor.YELLOW),
    CAPTAIN_BYAKUYA ("captain_byakuya",   Role.CAPTAIN,     0.6f, 1.9f,  650, 18,  14, 0.34, 50, 0.0, 22,   3, 0.5f, 0f,   0, BossEvent.BossBarColor.PINK),
    CAPTAIN_HITSUGAYA("captain_hitsugaya",Role.CAPTAIN,     0.5f, 1.4f,  600, 18,  14, 0.34, 50, 0.0, 22,   3, 0.5f, 0f,   0, BossEvent.BossBarColor.BLUE),
    CAPTAIN_KENPACHI("captain_kenpachi",  Role.CAPTAIN,     0.7f, 2.1f, 1800, 24,  12, 0.34, 58, 0.5, 20,   4, 0.5f, 0f,   0, BossEvent.BossBarColor.WHITE),
    CAPTAIN_YAMAMOTO("captain_yamamoto",  Role.CAPTAIN,     0.6f, 1.9f, 2800, 26,  18, 0.30, 65, 0.0, 22,   5, 0.4f, 0f,   0, BossEvent.BossBarColor.RED),
    ARRANCAR        ("arrancar",          Role.ARRANCAR,    0.6f, 1.9f,  240, 16,  12, 0.32, 44, 0.0, 20,   0, 0f,   0f,   0, null),
    ESPADA_GRIMMJOW ("espada_grimmjow",   Role.ESPADA,      0.6f, 1.9f, 2000, 24,  16, 0.40, 55, 0.0, 16,   0, 0.5f, 0f,   6, BossEvent.BossBarColor.BLUE),
    ESPADA_NNOITRA  ("espada_nnoitra",    Role.ESPADA,      0.7f, 2.35f,2200, 26,  20, 0.32, 56, 2.5, 24,   0, 0.5f, 0f,   5, BossEvent.BossBarColor.YELLOW),
    ESPADA_ULQUIORRA("espada_ulquiorra",  Role.ESPADA,      0.6f, 1.8f, 2600, 26,  18, 0.38, 60, 0.0, 20,   0, 0.5f, 0.2f, 4, BossEvent.BossBarColor.GREEN),
    ESPADA_STARRK   ("espada_starrk",     Role.ESPADA,      0.6f, 1.9f, 3000, 26,  18, 0.36, 62, 0.0, 30,   0, 0.5f, 0f,   1, BossEvent.BossBarColor.WHITE),
    // The Privaron Espada (Design/Expansion.md 21.2): fallen Espada in broken towers; one release at half health.
    PRIVARON_DORDONI("privaron_dordoni",  Role.ESPADA,      0.6f, 1.9f,  900, 16,  12, 0.38, 46, 0.5, 14,   0, 0.5f, 0f, 103, BossEvent.BossBarColor.GREEN),
    PRIVARON_CIRUCCI("privaron_cirucci",  Role.ESPADA,      0.6f, 1.8f,  800, 15,  10, 0.36, 46, 0.0, 20,   0, 0.5f, 0f, 105, BossEvent.BossBarColor.PURPLE),
    PRIVARON_GANTENBAINNE("privaron_gantenbainne", Role.ESPADA, 0.7f, 2.0f, 1000, 18, 14, 0.44, 48, 0.0, 10, 0, 0.5f, 0f, 107, BossEvent.BossBarColor.RED),
    KOTOTSU         ("kototsu",           Role.KOTOTSU,     6.0f, 6.0f,    1, 40,   0, 0.25,  0, 0.0, 20,   0, 0f,   0f,   0, null),
    // The Royal Guard, Squad Zero (Design/Dimensions.md "The Royal Palace"): hosts of the five palace stations. They
    // never fight and cannot be hurt (RoyalGuardEntity), so health and attack are placeholders. Pressure 0: their
    // spiritual pressure is veiled and never weighs on a visitor.
    ICHIBE_HYOSUBE  ("ichibe_hyosube",    Role.ROYAL_GUARD, 0.8f, 2.2f,  100,  0,   0, 0.25,  0, 0.0, 20,   0, 0f,   0f,   0, null),
    TENJIRO_KIRINJI ("tenjiro_kirinji",   Role.ROYAL_GUARD, 0.6f, 1.95f, 100,  0,   0, 0.25,  0, 0.0, 20,   0, 0f,   0f,   0, null),
    KIRIO_HIKIFUNE  ("kirio_hikifune",    Role.ROYAL_GUARD, 0.6f, 1.85f, 100,  0,   0, 0.25,  0, 0.0, 20,   0, 0f,   0f,   0, null),
    OETSU_NIMAIYA   ("oetsu_nimaiya",     Role.ROYAL_GUARD, 0.6f, 1.8f,  100,  0,   0, 0.25,  0, 0.0, 20,   0, 0f,   0f,   0, null),
    SENJUMARU_SHUTARA("senjumaru_shutara",Role.ROYAL_GUARD, 0.6f, 1.9f,  100,  0,   0, 0.25,  0, 0.0, 20,   0, 0f,   0f,   0, null),
    // The people of the sites (Design/Structures.md "People in the sites", FolkEntity): one per site that had nobody.
    // Shinji spars (yields instead of dying, never kills), puts his mask on at half health; Ginjo, the Quincy and the
    // pit master fight back when struck; Kukaku and the doctor never fight. Ratings sit with Factions.md / Balance.md:
    // Shinji between Byakuya (50) and the Vasto Lordes (52 is his), Ginjo with the Privaron, the pit master over the
    // Arrancar grunt (44), the Quincy a stage-2 player, Kukaku an ex-lieutenant, the doctor latent (sees ghosts).
    VISORED_SHINJI  ("visored_shinji",    Role.VISORED,     0.6f, 1.9f,  600, 16,  12, 0.36, 52, 0.0, 18,   0, 0.5f, 0f,   0, null),
    XCUTION_GINJO   ("xcution_ginjo",     Role.FULLBRINGER, 0.6f, 1.95f, 480, 16,  10, 0.36, 48, 0.5, 20,   0, 0f,   0f,   0, null),
    QUINCY_WANDERER ("quincy_wanderer",   Role.QUINCY,      0.6f, 1.9f,  160, 10,   6, 0.32, 30, 0.0, 20,   0, 0f,   0f,   0, null),
    PIT_MASTER      ("pit_master",        Role.PIT_MASTER,  0.8f, 2.3f,  400, 18,  14, 0.34, 46, 0.0, 20,   0, 0f,   0f,   0, null),
    KUKAKU_SHIBA    ("kukaku_shiba",      Role.TOWNSFOLK,   0.6f, 1.8f,  100,  4,   0, 0.30, 35, 0.0, 20,   0, 0f,   0f,   0, null),
    CLINIC_DOCTOR   ("clinic_doctor",     Role.TOWNSFOLK,   0.6f, 1.9f,   20,  1,   0, 0.28,  5, 0.0, 20,   0, 0f,   0f,   0, null);

    // ------------------------------------------------------------------ shared rules (Design/Factions.md)

    /** Kototsu: contact damage per second; it moves {@link #speed} blocks per tick along +X. */
    public static final float KOTOTSU_DAMAGE = 40f;
    public static final ResourceKey<Level> DANGAI = ResourceKey.create(Registries.DIMENSION, BleachMod.id("dangai"));

    /** Jidanbo lets players of this rank or higher through (Factions.md ranks table: Academy Student); watches this radius. */
    public static final int JIDANBO_PASS_RANK = 1;
    public static final double JIDANBO_GATE_RADIUS = 7, JIDANBO_LEASH = 12;

    /** Duels: ring radius around the captain's post; leaving it by more than FORFEIT_MARGIN forfeits. */
    public static final double RING_RADIUS = 8, FORFEIT_MARGIN = 16;
    /** A yielded captain kneels this long, then heals fully. A beaten player waits this long to challenge again. */
    public static final int YIELD_TICKS = 60 * 20, RETRY_TICKS = 5 * 60 * 20;
    /** A beaten player is left at this health with Weakness for this long. */
    public static final float LOSER_HEALTH = 2f;
    public static final int LOSER_WEAKNESS_TICKS = 60 * 20;
    /** Yamamoto also needs this spirit level to be challenged. */
    public static final int YAMAMOTO_LEVEL = 45;

    /** Royal Guard: how far from the post they may stand before walking back, how far they turn to look at a player. */
    public static final int GUARD_POST_RADIUS = 3;
    public static final float GUARD_LOOK_RANGE = 8f;
    /** Royal Guard: lines each one has (message.bleachmod.royal_guard.<id>.1 .. N), ticks between two lines. */
    public static final int GUARD_LINES = 4, GUARD_TALK_COOLDOWN = 20;

    /** Espada: hall radius (never leave it), reset when no player is this close for this long. */
    public static final int HALL_RADIUS = 20;
    public static final double RESET_RANGE = 48;
    public static final int RESET_TICKS = 30 * 20;
    /** Share of the damage a player must deal to an Espada to earn its Sigil. */
    public static final float SIGIL_SHARE = 0.2f;
    /** Espada: the full reward (Sigil, spirit XP) once per player per real day; a repeat inside the day pays this XP. */
    public static final long ESPADA_REWARD_PERIOD_MS = 24L * 60 * 60 * 1000;
    public static final int ESPADA_REPEAT_XP = 375;
    /** A slain Espada returns to its hall once nobody has been within RESET_RANGE of it for this long (20 minutes). */
    public static final int ESPADA_RETURN_TICKS = 20 * 60 * 20;
    /** Nnoitra's Hierro: melee blows below this damage do nothing (techniques and arrows always count). */
    public static final float HIERRO_MIN = 9f;

    // ------------------------------------------------------------------ attack timing (Design/MobAttacks.md section 1)
    /** Timing classes: the tick the hit lands, and how long the move (and its animation) holds the NPC. */
    public static final int QUICK_HIT = 8, QUICK_LENGTH = 16;
    public static final int HEAVY_HIT = 16, HEAVY_LENGTH = 28;
    public static final int CHANNEL_HIT = 24, CHANNEL_LENGTH = 40;
    /** Motion moves (leaps, dashes): the pose holds while the body moves, for at most this long. */
    public static final int MOTION_LENGTH = 20;
    /** A regular blow still lands on a target this much beyond the NPC's reach at the hit tick. */
    public static final double STRIKE_GRACE = 0.75;
    /** At least this many ticks between any two signatures of one boss; each signature cooldown gets 0..JITTER extra. */
    public static final int SIGNATURE_GAP = 40, SIGNATURE_JITTER = 20;
    /** Ticks before the first signature of a fight, and between a regular fighter's unique attacks if not listed below. */
    public static final int SPECIAL_COOLDOWN = 60;
    /** Ticks between Dordoni's released Cero shots (his only ranged attack outside the signatures). */
    public static final int SHOT_COOLDOWN = 80;
    /** Ranged moves are used between these distances. */
    public static final double SHOT_MIN = 4, SHOT_MAX = 28;
    /** Phase-change pause (misc.release) and roar length in ticks. */
    public static final int RELEASE_TICKS = 40, ROAR_TICKS = 30, CHALLENGE_TICKS = 30;

    // Damage of a signature = the boss's current attack x the _MULT below (Design/MobAttacks.md: about 1.0 to 1.8).

    // Soi Fon: Nigeki Kessatsu (lunge sting, or Shunpo behind above half health), Jakuho Raikoben below half health
    public static final int STING_MARK_TICKS = 200;
    public static final float STING_MULT = 1.0f, STING_MULTIPLIER = 3f;
    public static final double STING_LUNGE = 10, STING_RADIUS = 1.6;
    public static final int STING_COOLDOWN = 90, SHUNPO_STING_COOLDOWN = 110;
    /** Shunpo sting: used between these distances; she appears this far behind where the target stood. */
    public static final double SHUNPO_STING_MIN = 3, SHUNPO_STING_MAX = 16, SHUNPO_STING_BEHIND = 1.3;
    public static final float RAIKOBEN_MULT = 3.0f, RAIKOBEN_BELOW = 0.5f, RAIKOBEN_SPEED = 1.2f;
    public static final double RAIKOBEN_RECOIL = 1.0, RAIKOBEN_MIN = 6;
    public static final int RAIKOBEN_COOLDOWN = 400;
    // Byakuya: petal cone (sealed) / Kageyoshi storm (released), Byakurai
    public static final double BYAKUYA_KEEP_AWAY = 7, PETAL_RANGE = 12, PETAL_HALF_ANGLE = 25;
    public static final float PETAL_MULT = 1.0f, PETAL_STORM_DAMAGE = 5f;
    public static final double PETAL_STORM_RADIUS = 2.5, PETAL_STORM_SPEED = 0.12;
    public static final int PETAL_COOLDOWN = 100, PETAL_STORM_COOLDOWN = 140, PETAL_STORM_TICKS = 120, PETAL_STORM_PULSE = 10;
    public static final float BYAKURAI_MULT = 1.2f;
    public static final double BYAKURAI_LENGTH = 20, BYAKURAI_WIDTH = 0.6;
    public static final int BYAKURAI_COOLDOWN = 90;
    // Hitsugaya: Hyorinmaru ice dragon (sealed) / Ryusenka (released), Sennen Hyoro
    public static final float ICE_DRAGON_MULT = 0.9f, RYUSENKA_MULT = 1.2f, ICE_DRAGON_SPEED = 1.6f;
    public static final int ICE_DRAGON_COOLDOWN = 90;
    public static final float SENNEN_HYORO_MULT = 1.4f;
    public static final double SENNEN_HYORO_RADIUS = 4, SENNEN_HYORO_RANGE = 20;
    public static final int SENNEN_HYORO_COOLDOWN = 140, SENNEN_HYORO_SLOW_TICKS = 60;
    public static final double HOVER_HEIGHT = 4;
    /** Hitsugaya's regular cut chills: Slowness of this level (0-based) for this long. */
    public static final int HITSUGAYA_CHILL_TICKS = 40, HITSUGAYA_CHILL_LEVEL = 1;
    // Kenpachi: two-handed strike, Reiatsu flare (also forced right after the eyepatch comes off)
    public static final double EYEPATCH_BONUS = 0.5;
    public static final float KENDO_CLEAVE_MULT = 1.3f;
    public static final double KENDO_CLEAVE_LENGTH = 10, KENDO_CLEAVE_WIDTH = 0.9;
    public static final int KENDO_CLEAVE_COOLDOWN = 100;
    public static final float FLARE_MULT = 1.0f;
    public static final double FLARE_RADIUS = 7, FLARE_KNOCKBACK = 1.4;
    public static final int FLARE_COOLDOWN = 160, FLARE_SLOW_TICKS = 60;
    // Yamamoto: Taimatsu (three fire waves), Ennetsu Jigoku (five pillars); flame ring and Zanka no Tachi are passive
    public static final float TAIMATSU_MULT = 1.0f, TAIMATSU_SPEED = 1.4f;
    public static final double TAIMATSU_SPREAD = 15;
    public static final int TAIMATSU_COOLDOWN = 100;
    public static final float ENNETSU_MULT = 1.4f;
    public static final double ENNETSU_RING = 3, ENNETSU_RADIUS = 1.5, ENNETSU_RANGE = 20;
    public static final int ENNETSU_CIRCLES = 5, ENNETSU_COOLDOWN = 160, ENNETSU_BURN_SECONDS = 5;
    public static final float FLAME_RING_DAMAGE = 4f, ZANKA_DAMAGE = 8f;
    /** Seconds alight after Yamamoto's regular cut, the ring of flame, Zanka no Tachi. */
    public static final int YAMAMOTO_CUT_BURN_SECONDS = 4, FLAME_RING_BURN_SECONDS = 3, ZANKA_BURN_SECONDS = 5;
    // Grimmjow: Gran Rey Cero; rush combo (sealed) / Desgarron (released)
    public static final float GRAN_REY_MULT = 1.5f, GRAN_REY_SIZE = 1.6f;
    public static final int GRAN_REY_COLOR = 0x3FA9FF, GRAN_REY_COOLDOWN = 140;
    public static final float RUSH_BLOW_MULT = 0.35f;
    public static final int RUSH_BLOWS = 4, RUSH_BLOW_EVERY = 2, RUSH_COOLDOWN = 100;
    public static final double RUSH_SPEED = 1.4, RUSH_MIN = 3, RUSH_MAX = 12;
    public static final float DESGARRON_MULT = 0.9f;
    public static final double DESGARRON_LENGTH = 16, DESGARRON_WIDTH = 1.0, DESGARRON_SPREAD = 8;
    public static final int DESGARRON_BLADES = 5, DESGARRON_COOLDOWN = 110;
    // Nnoitra: Santa Teresa's six sweeps (released regular), chain axe, tongue Cero
    public static final int SANTA_TERESA_HITS = 6;
    public static final float SANTA_TERESA_SHARE = 0.35f;
    public static final float CHAIN_AXE_MULT = 1.2f;
    public static final double CHAIN_AXE_MIN = 3, CHAIN_AXE_LENGTH = 10, CHAIN_AXE_WIDTH = 1.0, CHAIN_AXE_PULL = 0.8;
    public static final int CHAIN_AXE_COOLDOWN = 100;
    public static final float TONGUE_CERO_MULT = 1.2f, TONGUE_CERO_SIZE = 1.3f;
    public static final int TONGUE_CERO_COLOR = 0xE8C547, TONGUE_CERO_COOLDOWN = 130;
    // Ulquiorra: Cero / Cero Oscuras; Luz de la Luna (one sealed, three released) / Lanza del Relampago (Segunda Etapa)
    public static final float ULQ_CERO_MULT = 1.1f, ULQ_CERO_SIZE = 1.2f, OSCURAS_MULT = 1.55f, OSCURAS_SIZE = 1.8f;
    public static final int ULQ_CERO_COLOR = 0x3CFF6A, OSCURAS_COLOR = 0x0E3A1E, ULQ_CERO_COOLDOWN = 120;
    public static final float JAVELIN_MULT = 0.85f, JAVELIN_SPEED = 2.8f;
    public static final double JAVELIN_SPREAD = 6;
    public static final int JAVELINS_RELEASED = 3, JAVELIN_COOLDOWN = 90;
    /** Lanza: blast radius where the lance lands (gated, no block damage), flight speed in blocks per tick. */
    public static final double LANZA_RADIUS = 8, LANZA_SPEED = 1.5, LANZA_MIN = 6;
    /** Lanza tell: the glow in his hand and the larger glow where it will land (effect scales). */
    public static final float LANZA_HAND_GLOW = 1.2f, LANZA_SPOT_GLOW = 2.5f;
    public static final int LANZA_COOLDOWN = 200;
    // Starrk: Cero without a stance (sealed) / Cero Metralleta (released); counter step (sealed) / wolves (released)
    public static final float STARRK_CERO_MULT = 1.0f, STARRK_CERO_SIZE = 1.0f, METRALLETA_SIZE = 0.5f;
    public static final int STARRK_CERO_COLOR = 0x7FB8FF, STARRK_CERO_COOLDOWN = 120;
    public static final float METRALLETA_DAMAGE = 7f;
    public static final int METRALLETA_SHOTS = 10, METRALLETA_EVERY = 2, METRALLETA_COOLDOWN = 150;
    public static final double COUNTER_STEP = 4;
    public static final int COUNTER_COOLDOWN = 100;
    public static final int WOLVES = 3, WOLF_TICKS = 120, WOLF_COOLDOWN = 160, WOLF_FX_EVERY = 4;
    public static final float WOLF_DAMAGE = 14f;
    public static final double WOLF_BLAST_RADIUS = 3;
    /**
     * Gated blasts (Lanza, wolves): the vanilla explosion's falloff. Damage = ((i * i + i) / 2) * PER_RADIUS * radius + 1
     * with i = 1 - distance / radius; push = i * BLAST_PUSH; from BIG_RADIUS up the large blast particle.
     */
    public static final double BLAST_DAMAGE_PER_RADIUS = 7, BLAST_PUSH = 1.0, BLAST_BIG_RADIUS = 4;
    public static final double WOLF_SPEED = 0.35, WOLF_RADIUS = 1.2;

    // ------------------------------------------------------------------ Privaron Espada (Design/Expansion.md 21.2)
    /** A slain Privaron returns to its tower once nobody has been within RESET_RANGE of it for this long (30 minutes). */
    public static final int PRIVARON_RETURN_TICKS = 30 * 60 * 20;
    /** Spirit XP tier of a first daily Privaron kill (Espada pay tier 4). */
    public static final int PRIVARON_XP_TIER = 3;
    // Dordoni: kick combo (regular: extra kicks per blow, share of attack, knockback), Remolino, Unico Tiro, released Cero
    public static final int KICKS_SEALED = 1, KICKS_RELEASED = 2;
    public static final float KICK_SHARE = 0.5f;
    public static final double KICK_KNOCKBACK = 0.7;
    public static final float CYCLONE_MULT = 0.65f;
    public static final double CYCLONE_RADIUS = 1.6, CYCLONE_SPEED = 0.28, CYCLONE_LIFT = 1.15, CYCLONE_THROW = 0.9, CYCLONE_FAN = 25;
    public static final int CYCLONE_TICKS = 100, CYCLONE_FX_EVERY = 4, REMOLINO_COOLDOWN = 110;
    public static final float UNICO_TIRO_MULT = 1.5f;
    public static final double REMOLINO_MIN = 3, REMOLINO_MAX = 18;
    public static final double UNICO_TIRO_SPEED = 1.5, UNICO_TIRO_KNOCKBACK = 1.2, UNICO_TIRO_MIN = 3, UNICO_TIRO_MAX = 14;
    public static final int UNICO_TIRO_COOLDOWN = 100;
    public static final float DORDONI_CERO_MULT = 1.2f, DORDONI_CERO_SIZE = 1.0f;
    public static final int DORDONI_CERO_COLOR = 0x9FE09F;
    // Cirucci: disc whip (regular), Golondrina, disc guard (sealed) / Ala Cortadora (released)
    public static final int DISC_OUT_TICKS = 14, DISC_HIT_INTERVAL = 6, DISC_FX_EVERY = 2, GOLONDRINA_COOLDOWN = 90;
    public static final double DISC_SPEED = 0.9, DISC_RADIUS = 1.0, GOLONDRINA_MIN = 3, GOLONDRINA_MAX = 16;
    public static final float DISC_MULT = 0.6f;
    public static final double DISC_GUARD_RADIUS = 2.5, DISC_GUARD_SPIN = 0.35, DISC_GUARD_RANGE = 8;
    public static final int DISC_GUARD_TICKS = 60, DISC_GUARD_COOLDOWN = 140;
    public static final float DISC_GUARD_MULT = 0.5f;
    public static final int FEATHERS = 9, FEATHER_COOLDOWN = 110;
    public static final double FEATHER_HALF_ANGLE = 40, FEATHER_LENGTH = 16, FEATHER_WIDTH = 0.5;
    public static final float FEATHER_MULT = 1.1f;
    // Gantenbainne: punch flurry (regular), Uno Dos Cientos, Rugir del Dragon (half size while sealed)
    public static final int PUNCHES_SEALED = 2, PUNCHES_RELEASED = 4;
    public static final float PUNCH_SHARE = 0.3f;
    public static final double DASH_SPEED = 1.6, DASH_MIN = 3, DASH_MAX = 16;
    public static final int UNO_DOS_PUNCHES = 6, UNO_DOS_EVERY = 2, UNO_DOS_COOLDOWN = 100;
    public static final float UNO_DOS_PUNCH_MULT = 0.3f;
    public static final float DRAGON_FIST_MULT = 1.6f, DRAGON_FIST_SEALED_MULT = 1.1f;
    public static final double DRAGON_FIST_LENGTH = 20, DRAGON_FIST_WIDTH = 1.6;
    public static final int DRAGON_FIST_COOLDOWN = 130;

    // ------------------------------------------------------------------ regular fighters' unique attacks
    /** Arrancar: Bala Volley, three Bala one after another. */
    public static final float BALA_DAMAGE = 5f, BALA_SPEED = 2.6f;
    public static final int BALA_SHOTS = 3, BALA_EVERY = 3, BALA_COOLDOWN = 70;
    /** Jidanbo: Banzai Jidanda Matsuri, both axes down in front of him. */
    public static final float JIDANBO_SLAM_MULT = 1.2f;
    public static final double JIDANBO_SLAM_RADIUS = 4.5, JIDANBO_SLAM_REACH = 5, JIDANBO_SLAM_PUSH = 0.9, JIDANBO_SLAM_LIFT = 0.5;
    public static final int JIDANBO_SLAM_COOLDOWN = 100;
    /** Unseated Soul Reaper: Hado 31 Shakkaho, when it fights at range. */
    public static final float SHAKKAHO_MULT = 1.25f, SHAKKAHO_SPEED = 1.5f;
    public static final double SHAKKAHO_MIN = 5, SHAKKAHO_MAX = 20, SHAKKAHO_BLAST = 2;
    public static final int SHAKKAHO_COOLDOWN = 80;

    // ------------------------------------------------------------------ the people of the sites (FolkEntity)
    /** Ticks between two lines of talk; lines each one has ({@code message.bleachmod.folk.<id>.1 .. N}). */
    public static final int FOLK_TALK_COOLDOWN = 20, FOLK_LINES = 4;
    /** How far from their spot they roam (the structure's guardHome radius; a spawn egg uses these too). */
    public static final int SHINJI_HOME = 14, GINJO_HOME = 8, QUINCY_HOME = 10, PIT_MASTER_HOME = 6, KUKAKU_HOME = 4, DOCTOR_HOME = 4;
    /** A fighter with nobody to fight for this long heals fully and (Shinji) takes the mask off. */
    public static final int FOLK_CALM_TICKS = 30 * 20;
    /** Shinji's spar: he rests this long after yielding; a beaten player is left at LOSER_HEALTH with Weakness. */
    public static final int SPAR_REST_TICKS = 30 * 20;
    /** Shinji's Hollow mask (phase 2): attack and speed this much over base. */
    public static final double MASK_BONUS = 0.25;
    /** Shinji masked: a red Cero from the hand. */
    public static final float MASK_CERO_MULT = 1.3f, MASK_CERO_SIZE = 1.1f;
    public static final int MASK_CERO_COLOR = 0xE8202A, MASK_CERO_COOLDOWN = 110;
    /** Ginjo: the Cross of Scaffold's blade wave (Design/Paths.md, Fullbringer), from SHOT_MIN up to this range. */
    public static final float GINJO_WAVE_MULT = 1.2f, GINJO_WAVE_SPEED = 1.8f;
    public static final double GINJO_WAVE_RANGE = 18;
    public static final int GINJO_WAVE_COOLDOWN = 70;
    /** The Quincy: a volley of Heilig Pfeil (one player full draw at stage 1 is 8.56; a wanderer's is a little less). */
    public static final float HEILIG_DAMAGE = 7f, HEILIG_SPEED = 2.8f;
    public static final int HEILIG_SHOTS = 3, HEILIG_EVERY = 5, HEILIG_COOLDOWN = 60;
    /** The pit master: a gold Cero (his unique), and a Bala volley as his odd shot (SHOT_COOLDOWN apart). */
    public static final float PIT_CERO_MULT = 1.2f, PIT_CERO_SIZE = 1.1f;
    public static final int PIT_CERO_COLOR = 0xE8B040, PIT_CERO_COOLDOWN = 120;
    /** Kukaku: struck by a player, she punches back (no harm to her): damage, push, and a cooldown between punches. */
    public static final float KUKAKU_PUNCH_DAMAGE = 3f;
    public static final double KUKAKU_PUNCH_PUSH = 1.2, KUKAKU_PUNCH_LIFT = 0.35;
    public static final int KUKAKU_PUNCH_COOLDOWN = 20;
    /** The doctor: Regeneration (level 0-based) for a hurt player, once per player per DOCTOR_COOLDOWN ticks. */
    public static final int DOCTOR_REGEN_TICKS = 10 * 20, DOCTOR_REGEN_LEVEL = 1, DOCTOR_COOLDOWN = 5 * 60 * 20;
    public static final double DOCTOR_PANIC_SPEED = 1.4;

    /**
     * Duel rewards: item id, count, and an optional Zanpakuto spirit stored on the stack (name slips). Given once per
     * player, on the first win against that captain; ids that are not registered yet are skipped.
     */
    public record Reward(String item, int count, String spirit) {
        static Reward of(String item) {
            return new Reward(item, 1, null);
        }

        static Reward slip(String spirit) {
            return new Reward("bleachmod:name_slip", 1, spirit);
        }
    }

    // ------------------------------------------------------------------ columns

    public final String id;
    public final Role role;
    public final float width, height;
    public final double health, attack, armour, speed;
    public final int pressure;
    public final double reach;
    public final int meleeCooldown;
    public final int challengeRank;
    public final float phase2At, phase3At;
    public final int espadaNumber;
    public final BossEvent.BossBarColor bar;

    NpcKind(String id, Role role, float width, float height, double health, double attack, double armour, double speed, int pressure,
            double reach, int meleeCooldown, int challengeRank, float phase2At, float phase3At, int espadaNumber, BossEvent.BossBarColor bar) {
        this.id = id;
        this.role = role;
        this.width = width;
        this.height = height;
        this.health = health;
        this.attack = attack;
        this.armour = armour;
        this.speed = speed;
        this.pressure = pressure;
        this.reach = reach;
        this.meleeCooldown = meleeCooldown;
        this.challengeRank = challengeRank;
        this.phase2At = phase2At;
        this.phase3At = phase3At;
        this.espadaNumber = espadaNumber;
        this.bar = bar;
    }

    /** First-win rewards of a captain. */
    public List<Reward> duelRewards() {
        return switch (this) {
            case CAPTAIN_SOI_FON -> List.of(Reward.slip("suzumebachi"));
            case CAPTAIN_BYAKUYA -> List.of(Reward.slip("senbonzakura"));
            case CAPTAIN_HITSUGAYA -> List.of(Reward.slip("hyorinmaru"));
            case CAPTAIN_KENPACHI -> List.of(Reward.of("bleachmod:tempering_stone"), Reward.of("bleachmod:kenpachi_eyepatch"));
            case CAPTAIN_YAMAMOTO -> List.of(Reward.slip("ryujin_jakka"));
            default -> List.of();
        };
    }

    /** Spirit XP for the first win against a captain (later wins pay none). */
    public int duelXp() {
        return switch (this) {
            case CAPTAIN_SOI_FON -> 1000;
            case CAPTAIN_BYAKUYA, CAPTAIN_HITSUGAYA -> 1500;
            case CAPTAIN_KENPACHI -> 2500;
            case CAPTAIN_YAMAMOTO -> 4000;
            default -> 0;
        };
    }

    /** The Espada Sigil item id (Privaron: their {@code privaron_number_<n>}), or null. */
    public String sigilId() {
        if (isPrivaron()) return "bleachmod:privaron_number_" + this.espadaNumber;
        return this.espadaNumber > 0 ? "bleachmod:espada_sigil_" + this.espadaNumber : null;
    }

    /** One of the three Privaron Espada (numbers above 100). */
    public boolean isPrivaron() {
        return this.espadaNumber > 100;
    }

    /** Ticks a slain boss of this kind waits (hall empty) before it returns. */
    public int returnTicks() {
        return isPrivaron() ? PRIVARON_RETURN_TICKS : ESPADA_RETURN_TICKS;
    }

    /** How many phases (1 sealed only; 2 with a release; 3 with Ulquiorra's Segunda Etapa). */
    public int phases() {
        return this.phase3At > 0 ? 3 : this.phase2At > 0 ? 2 : 1;
    }

    public boolean flies(int phase) {
        return (this == CAPTAIN_HITSUGAYA || this == ESPADA_ULQUIORRA) && phase >= 2 || this == PRIVARON_CIRUCCI;
    }

    public boolean isBoss() {
        return this.role == Role.CAPTAIN || this.role == Role.ESPADA;
    }

    public boolean hostile() {
        return this.role == Role.ARRANCAR || this.role == Role.ESPADA;
    }

    /** Spawn egg item id; its texture, item/{@code <id>_spawn_egg}, is drawn by the Artist. */
    public String eggId() {
        return this.id + "_spawn_egg";
    }

    public static NpcKind byId(String id) {
        for (NpcKind kind : values()) {
            if (kind.id.equals(id)) return kind;
        }
        return null;
    }

    /** One of the people of the sites ({@link FolkEntity}). */
    public boolean isFolk() {
        return switch (this.role) {
            case VISORED, FULLBRINGER, QUINCY, PIT_MASTER, TOWNSFOLK -> true;
            default -> false;
        };
    }

    /** Folk who never fight (Kukaku, the doctor). */
    public boolean peaceful() {
        return this.role == Role.TOWNSFOLK;
    }

    /** Folk who spar: never kill a player and yield instead of dying (Shinji). */
    public boolean spars() {
        return this.role == Role.VISORED;
    }

    public enum Role {
        SOUL_REAPER, GATEKEEPER, CAPTAIN, ARRANCAR, ESPADA, KOTOTSU, ROYAL_GUARD,
        /** The people of the sites (FolkEntity): a sparring Visored, a Fullbringer, a Quincy, the Proving Pit's host, townsfolk. */
        VISORED, FULLBRINGER, QUINCY, PIT_MASTER, TOWNSFOLK
    }
}
