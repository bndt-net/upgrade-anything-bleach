package com.bleachmod.entity;

import net.minecraft.world.BossEvent;

/**
 * Every tunable number of first encounters and boss drops (Design/Expansion.md sections 13 and 13.1), in one place.
 */
public final class EncounterStats {
    // ------------------------------------------------------------------ encounters (section 13)

    /** Gap = rating(Hollow) - rating(player). At or below this the Hollow is "Beneath you". */
    public static final int GAP_BENEATH_MAX = -15;
    /** Up to this gap the fight is "Worthy". */
    public static final int GAP_WORTHY_MAX = 9;
    /** Up to this gap the fight is "Dangerous"; above it "Overwhelming". */
    public static final int GAP_DANGEROUS_MAX = 29;
    /** Health share at which a Dangerous or Overwhelming Hollow enrages. */
    public static final float ENRAGE_AT = 0.30f;
    /** Enrage: movement (and flying) speed bonus, as a share of base. */
    public static final double ENRAGE_SPEED = 0.20;
    /** An encounter with no participant online, alive, in the same dimension and within this range ends after ENCOUNTER_IDLE_SECONDS. */
    public static final double ENCOUNTER_LEASH = 96;
    public static final int ENCOUNTER_IDLE_SECONDS = 15;
    /** Name card timing in ticks (fade in, stay, fade out). */
    public static final int CARD_FADE_IN = 10, CARD_STAY = 50, CARD_FADE_OUT = 15;
    /** Size of the pressure burst at the player's feet when an encounter starts. */
    public static final float BURST_SCALE = 1.5f;
    /** Spirit XP on a first kill, as a multiple of the normal kill XP (the killer already got 1x through the normal path). */
    public static final int FIRST_KILL_XP_MULTIPLIER = 3;

    /** The four scaling bands of the table. Health and damage are bonuses as a share of base. */
    public enum Gap {
        BENEATH_YOU("beneath_you", false, 0.0, 0.0, false, BossEvent.BossBarColor.WHITE),
        WORTHY("worthy", true, 0.25, 0.0, false, BossEvent.BossBarColor.BLUE),
        DANGEROUS("dangerous", true, 0.60, 0.25, true, BossEvent.BossBarColor.YELLOW),
        OVERWHELMING("overwhelming", true, 1.00, 0.40, true, BossEvent.BossBarColor.RED);

        public final String id;
        public final boolean bar;
        public final double health, damage;
        public final boolean enrage;
        public final BossEvent.BossBarColor colour;

        Gap(String id, boolean bar, double health, double damage, boolean enrage, BossEvent.BossBarColor colour) {
            this.id = id;
            this.bar = bar;
            this.health = health;
            this.damage = damage;
            this.enrage = enrage;
            this.colour = colour;
        }

        public static Gap of(int gap) {
            if (gap <= GAP_BENEATH_MAX) return BENEATH_YOU;
            if (gap <= GAP_WORTHY_MAX) return WORTHY;
            if (gap <= GAP_DANGEROUS_MAX) return DANGEROUS;
            return OVERWHELMING;
        }
    }

    // ------------------------------------------------------------------ boss drops (section 13.1)

    /** Shrieker leeches given on a first Shrieker kill (the relic is a stack of throwables). */
    public static final int FIRST_KILL_LEECHES = 4;
    /** Shrieker leech: stack size, fuse after sticking (ticks), burst damage, throw speed. */
    public static final int LEECH_STACK = 16, LEECH_FUSE_TICKS = 40;
    public static final float LEECH_BURST_DAMAGE = 6f, LEECH_THROW_SPEED = 1.3f;
    /** Acidwire gland: hits per coat, Poison amplifier (1 = Poison II) and length in ticks. */
    public static final int ACID_COAT_HITS = 20, ACID_POISON_AMPLIFIER = 1, ACID_POISON_TICKS = 60;
    /** Hooleer watcher: range in blocks and check interval in ticks. */
    public static final double WATCHER_RANGE = 16;
    public static final int WATCHER_INTERVAL = 20;
    /** Grand Fisher's lure: pull radius, pull speed, how often it pulls; Hollows notice the wearer from this much farther. */
    public static final double LURE_RADIUS = 12, LURE_SPEED = 1.0, LURE_STOP_DISTANCE = 3;
    public static final int LURE_INTERVAL = 20;
    public static final double LURE_NOTICE_MULTIPLIER = 1.25;
    /** Runuganga's heart: fall damage multiplier; the speed compensation is capped at this bonus. */
    public static final float HEART_FALL_MULTIPLIER = 0.5f;
    public static final double HEART_MAX_SPEED_BONUS = 2.0;
    /** Baraggan's crown shard: decay aura radius, damage per pulse, pulse interval in ticks. */
    public static final double DECAY_RADIUS = 3;
    public static final float DECAY_DAMAGE = 1f;
    public static final int DECAY_INTERVAL = 20;
    /** Harribel's tooth and Ulquiorra's wing bone: effect length refreshed while they apply (ticks); fall distance before slow falling. */
    public static final int RELIC_EFFECT_TICKS = 60;
    public static final double WING_FALL_TRIGGER = 2.5;
    /** Ulquiorra's wing bone: air Shunpo per airtime that cost the ground price instead of double (read by Combat via RelicEffects). */
    public static final int WING_EXTRA_AIR_SHUNPO = 1;
    /** The Horned Hollow's horn: damage multiplier while masked. */
    public static final float HORN_MASKED_DAMAGE = 1.10f;
    /** The White's pale mask: max Reiatsu multiplier (read by Systems/Combat through RelicHooks). */
    public static final float PALE_MASK_REIATSU = 1.15f;
    /** Crown of Hueco Mundo: armour, durability, and the Hollow class (tier) below which Hollows never attack the wearer. */
    public static final int CROWN_ARMOR = 3, CROWN_DURABILITY = 40, CROWN_ENCHANTABILITY = 15, CROWN_SPARES_BELOW_TIER = 3;

    private EncounterStats() {
    }
}
