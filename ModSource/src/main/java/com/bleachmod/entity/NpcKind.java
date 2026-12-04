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
    KOTOTSU         ("kototsu",           Role.KOTOTSU,     6.0f, 6.0f,    1, 40,   0, 0.25,  0, 0.0, 20,   0, 0f,   0f,   0, null);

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

    /** Ticks between signature moves, between ranged shots. */
    public static final int SPECIAL_COOLDOWN = 100, SHOT_COOLDOWN = 80;
    /** Ranged attacks are used between these distances. */
    public static final double SHOT_MIN = 4, SHOT_MAX = 28;
    /** Phase-change pause (misc.release) and roar length in ticks. */
    public static final int RELEASE_TICKS = 40, ROAR_TICKS = 30, CHALLENGE_TICKS = 30;

    // Soi Fon
    public static final int STING_MARK_TICKS = 200;
    public static final float STING_MULTIPLIER = 3f;
    // Byakuya
    public static final double BYAKUYA_KEEP_AWAY = 7, PETAL_RANGE = 12, PETAL_HALF_ANGLE = 25;
    public static final float PETAL_DAMAGE = 0.8f, PETAL_STORM_DAMAGE = 5f;
    // Hitsugaya
    public static final float ICE_DRAGON_DAMAGE = 16f, RYUSENKA_DAMAGE = 22f;
    public static final int FROST_ZONE_TICKS = 160;
    public static final double HOVER_HEIGHT = 4;
    // Kenpachi
    public static final double EYEPATCH_BONUS = 0.5;
    // Yamamoto
    public static final float FLAME_WAVE_DAMAGE = 24f, FLAME_RING_DAMAGE = 4f, ZANKA_DAMAGE = 8f;
    // Arrancar Bala, Espada shots
    public static final float BALA_DAMAGE = 8f, CERO_DAMAGE = 26f, JAVELIN_DAMAGE = 22f, CERO_OSCURAS_DAMAGE = 40f, METRALLETA_DAMAGE = 7f;
    public static final float BALA_SPEED = 2.6f, JAVELIN_SPEED = 2.8f;
    // Grimmjow
    public static final float DESGARRON_DAMAGE = 20f, DART_DAMAGE = 9f;
    public static final double DESGARRON_LENGTH = 16;
    // Nnoitra
    public static final int SANTA_TERESA_HITS = 6;
    public static final float SANTA_TERESA_SHARE = 0.35f;
    // Ulquiorra
    public static final float LANZA_POWER = 6f;
    public static final int LANZA_CHARGE_TICKS = 30;
    // Starrk
    public static final int METRALLETA_SHOTS = 10, WOLVES = 3;
    public static final float WOLF_DAMAGE = 14f;

    // ------------------------------------------------------------------ Privaron Espada (Design/Expansion.md 21.2)
    /** A slain Privaron returns to its tower once nobody has been within RESET_RANGE of it for this long (30 minutes). */
    public static final int PRIVARON_RETURN_TICKS = 30 * 60 * 20;
    /** Spirit XP tier of a first daily Privaron kill (Espada pay tier 4). */
    public static final int PRIVARON_XP_TIER = 3;
    // Dordoni: kick combo (extra kicks per blow, share of attack, knockback), Remolino cyclones (lift and throw)
    public static final int KICKS_SEALED = 1, KICKS_RELEASED = 2;
    public static final float KICK_SHARE = 0.5f;
    public static final double KICK_KNOCKBACK = 0.7;
    public static final float CYCLONE_DAMAGE = 10f;
    public static final double CYCLONE_RADIUS = 1.6, CYCLONE_SPEED = 0.28, CYCLONE_LIFT = 1.15, CYCLONE_THROW = 0.9;
    public static final int CYCLONE_TICKS = 100;
    // Cirucci: returning disc blade (out ticks, speed, damage), wing-blade fan on release (blades, half angle, damage)
    public static final int DISC_OUT_TICKS = 14, DISC_HIT_INTERVAL = 6, FEATHERS = 9;
    public static final double DISC_SPEED = 0.9, DISC_RADIUS = 1.0, FEATHER_HALF_ANGLE = 40, FEATHER_LENGTH = 16;
    public static final float DISC_DAMAGE = 9f, FEATHER_DAMAGE = 8f;
    // Gantenbainne: dash, punch flurry (extra punches per blow, share), Dragon Fist beam on release
    public static final double DASH_SPEED = 1.6;
    public static final int PUNCHES_SEALED = 2, PUNCHES_RELEASED = 4, DRAGON_FIST_CHARGE = 30;
    public static final float PUNCH_SHARE = 0.3f, DRAGON_FIST_DAMAGE = 30f;
    public static final double DRAGON_FIST_LENGTH = 20, DRAGON_FIST_WIDTH = 1.6;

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

    public enum Role {
        SOUL_REAPER, GATEKEEPER, CAPTAIN, ARRANCAR, ESPADA, KOTOTSU
    }
}
