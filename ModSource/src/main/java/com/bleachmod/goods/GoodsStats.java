package com.bleachmod.goods;

/**
 * Every tunable number of the goods (food, crops, utility, decoration: Design/Expansion.md sections 8, 11, 15, 23) in one place.
 * Times are in ticks unless the name says otherwise.
 */
public final class GoodsStats {
    // ------------------------------------------------------------------ food: hunger, saturation, Reiatsu
    public static final int COOKED_RICE_NUTRITION = 5;
    public static final float COOKED_RICE_SATURATION = 0.6f;
    public static final float COOKED_RICE_REIATSU = 3f;

    public static final int ONIGIRI_NUTRITION = 7;
    public static final float ONIGIRI_SATURATION = 0.7f;
    public static final float ONIGIRI_REIATSU = 5f;

    public static final int TAIYAKI_NUTRITION = 6;
    public static final float TAIYAKI_SATURATION = 0.6f;
    public static final float TAIYAKI_REIATSU = 10f;

    public static final int DANGO_NUTRITION = 4;
    public static final float DANGO_SATURATION = 0.4f;
    public static final float DANGO_REIATSU = 5f;
    public static final int DANGO_SPEED_TICKS = 20 * 20;

    public static final int OHAGI_NUTRITION = 4;
    public static final float OHAGI_SATURATION = 0.5f;
    public static final float OHAGI_REIATSU = 15f;

    public static final int AMANATTO_NUTRITION = 2;
    public static final float AMANATTO_SATURATION = 0.2f;
    /** Amanatto: extra Reiatsu per second, for this many seconds. */
    public static final float AMANATTO_REGEN_PER_SECOND = 1f;
    public static final int AMANATTO_REGEN_SECONDS = 30;

    // ------------------------------------------------------------------ multi-use drinks
    public static final int WATER_JUG_USES = 4;
    public static final int SAKE_GOURD_USES = 6;
    public static final int SAKE_STRENGTH_TICKS = 20 * 20;
    public static final int SAKE_NAUSEA_TICKS = 8 * 20;
    public static final int CANDY_JAR_USES = 8;
    public static final int CANDY_BUFF_TICKS = 30 * 20;
    public static final float DRINK_SECONDS = 1.6f;
    public static final float CANDY_SECONDS = 0.8f;

    // ------------------------------------------------------------------ rice
    /** Rice only grows on farmland that is wet (water within 4 blocks), as a paddy would. */
    public static final int RICE_MIN_MOISTURE = 1;
    /** Chance that short or tall grass broken in Soul Society drops one rice. */
    public static final float RICE_FROM_GRASS_CHANCE = 0.125f;

    // ------------------------------------------------------------------ utility
    /** Hollow Bait: delay before the Hollow comes, from placement (20 to 60 s). */
    public static final int BAIT_MIN_DELAY = 20 * 20;
    public static final int BAIT_MAX_DELAY = 60 * 20;
    /** Only one bait within this many blocks works at a time. */
    public static final int BAIT_EXCLUSION_RANGE = 32;
    /** A bait waiting on another one checks again after this long. */
    public static final int BAIT_RETRY_DELAY = 10 * 20;
    /** The Hollow appears this far from the bait (blocks). */
    public static final int BAIT_SPAWN_MIN = 6;
    public static final int BAIT_SPAWN_MAX = 12;

    public static final double WHETSTONE_DAMAGE = 2.0;
    public static final int WHETSTONE_TICKS = 5 * 60 * 20;

    public static final int REISHI_LAMP_LIGHT = 15;
    /** No Hollow spawns within this many blocks of a Reishi Lamp. */
    public static final int REISHI_LAMP_RANGE = 16;

    public static final double DENREISHINKI_RANGE = 96.0;
    public static final float DENREISHINKI_COOLDOWN_SECONDS = 5f;

    /** Soul Glove Konso: half the sword's Konso XP (entity/HollowKind.KONSO_XP = 10), no Imprint. */
    public static final int SOUL_GLOVE_KONSO_XP = 5;
    public static final int SOUL_GLOVE_DURABILITY = 64;

    public static final int MENOS_CLOAK_ARMOR = 4;
    public static final int MENOS_CLOAK_DURABILITY = 15;
    public static final int MENOS_CLOAK_ENCHANTABILITY = 12;

    // ------------------------------------------------------------------ decoration
    public static final int PAPER_LANTERN_LIGHT = 13;
    public static final int DIVISIONS = 13;

    // ------------------------------------------------------------------ more crops (Design/Expansion.md section 11)
    /** Chance per random tick that a 4-stage crop (daikon, healing herb) tries to grow: they have half rice's stages. */
    public static final float FOUR_STAGE_GROW_CHANCE = 0.5f;
    /** Same for the 6-stage crops (azuki, soybean). */
    public static final float SIX_STAGE_GROW_CHANCE = 0.75f;
    /** Tea bush: one stage per random tick with this chance (light 9 or more), like sweet berries (1 in 5). */
    public static final int TEA_GROW_ONE_IN = 5;
    public static final int TEA_HARVEST_MIN = 2;
    public static final int TEA_HARVEST_MAX = 3;
    /** Persimmon leaves: one fruit stage per random tick with this chance (bare, blossom, green, ripe). */
    public static final int PERSIMMON_FRUIT_ONE_IN = 12;
    public static final int PERSIMMON_HARVEST_MIN = 1;
    public static final int PERSIMMON_HARVEST_MAX = 2;

    /** Soul Society drops: tea from grass, healing herb from grass, persimmon sapling from any leaves. */
    public static final float TEA_FROM_GRASS_CHANCE = 1f / 12f;
    public static final float HERB_FROM_GRASS_CHANCE = 1f / 16f;
    public static final float SAPLING_FROM_LEAVES_CHANCE = 1f / 20f;

    /** Drying rack: four items, dried after one Minecraft day under open sky (not in rain) or near a lit campfire. */
    public static final int RACK_SLOTS = 4;
    public static final int RACK_DRY_TICKS = 24000;
    public static final int RACK_CHECK_INTERVAL = 20;
    public static final int RACK_CAMPFIRE_RANGE = 3;

    // ------------------------------------------------------------------ new foods
    public static final int PERSIMMON_NUTRITION = 3;
    public static final float PERSIMMON_SATURATION = 0.3f;
    public static final int DRIED_PERSIMMON_NUTRITION = 6;
    public static final float DRIED_PERSIMMON_SATURATION = 0.7f;
    public static final int DRIED_PERSIMMON_SPEED_TICKS = 30 * 20;

    public static final int DAIKON_NUTRITION = 2;
    public static final float DAIKON_SATURATION = 0.3f;
    public static final int DRIED_DAIKON_NUTRITION = 3;
    public static final float DRIED_DAIKON_SATURATION = 0.4f;
    public static final int TAKUAN_NUTRITION = 4;
    public static final float TAKUAN_SATURATION = 0.5f;
    /** Takuan: for this long, a Hollow's roar slows you this much less ({@link GoodsHooks#roarSlowMultiplier}). */
    public static final int TAKUAN_SECONDS = 60;
    public static final float TAKUAN_ROAR_SLOW_MULTIPLIER = 0.5f;

    public static final float GREEN_TEA_REIATSU = 15f;
    public static final float GREEN_TEA_SECONDS = 5f;

    public static final int TOFU_NUTRITION = 4;
    public static final float TOFU_SATURATION = 0.5f;
    public static final int MISO_NUTRITION = 6;
    public static final float MISO_SATURATION = 0.7f;
    public static final int MISO_REGENERATION_TICKS = 8 * 20;
    /** Miso soup: Reiatsu regeneration at rest is raised by this fraction for this long. */
    public static final float MISO_REIATSU_REGEN_BONUS = 0.25f;
    public static final int MISO_SECONDS = 60;

    public static final int MOCHI_NUTRITION = 4;
    public static final float MOCHI_SATURATION = 0.5f;
    public static final int DAIFUKU_NUTRITION = 5;
    public static final float DAIFUKU_SATURATION = 0.6f;
    public static final int DAIFUKU_ABSORPTION_TICKS = 60 * 20;

    /** The big meal: full hunger. */
    public static final int BENTO_NUTRITION = 20;
    public static final float BENTO_SATURATION = 0.8f;
    public static final float BENTO_REIATSU = 25f;
    public static final int BENTO_STRENGTH_TICKS = 90 * 20;

    // ------------------------------------------------------------------ Squad 4 medicine (Design/Expansion.md section 15)
    public static final float BANDAGE_SECONDS = 1.5f;
    public static final float BANDAGE_HEAL = 4f;
    /** After bandaging someone else, the bandage is on cooldown this long. */
    public static final int BANDAGE_OTHER_COOLDOWN = 30;
    public static final float SALVE_SECONDS = 1.6f;
    public static final int SALVE_USES = 3;
    public static final int SALVE_REGENERATION_TICKS = 8 * 20;
    /** Regeneration II. */
    public static final int SALVE_REGENERATION_AMPLIFIER = 1;
    public static final float ANTIDOTE_SECONDS = 1.6f;
    public static final float FIELD_KIT_SECONDS = 2f;
    public static final int FIELD_KIT_USES = 8;
    public static final float FIELD_KIT_HEAL = 8f;
    public static final float FIELD_KIT_REIATSU = 10f;
    public static final double FIELD_KIT_RANGE = 5.0;
    public static final int FIELD_KIT_COOLDOWN = 20 * 20;
    /** Moon Salve (Expansion.md 21.1): Regeneration III for 6 s. No Hollow Mask instability exists to clear. */
    public static final float MOON_SALVE_SECONDS = 1.6f;
    public static final int MOON_SALVE_REGENERATION_TICKS = 6 * 20;
    public static final int MOON_SALVE_REGENERATION_AMPLIFIER = 2;
    /** Lunar Tea: 40 Reiatsu, a slow 5 s drink. */
    public static final float LUNAR_TEA_REIATSU = 40f;
    public static final float LUNAR_TEA_SECONDS = 5f;
    /** Squad Four Satchel (charm): medicine heals this much more and is used this much faster. */
    public static final float SATCHEL_STRENGTH = 1.3f;
    public static final float SATCHEL_SPEED = 0.7f;

    // ------------------------------------------------------------------ tea set (Design/Expansion.md 23.1)
    /** Iron kettle: servings it holds; a bucket fills it, a bottle adds one. */
    public static final int KETTLE_CAPACITY = 4;
    /** Water over heat boils after this long; off the heat a boiling kettle cools after this long. */
    public static final int KETTLE_BOIL_TICKS = 10 * 20;
    public static final int KETTLE_COOL_TICKS = 30 * 20;
    /** A kettle picked up while boiling stays hot in the hand this long. */
    public static final int KETTLE_HOT_IN_HAND_TICKS = 60 * 20;
    /** Teapot: hot water waits this long for leaves; leaves steep this long; ready tea stews after this long. */
    public static final int TEAPOT_WATER_COLD_TICKS = 2 * 60 * 20;
    public static final int TEAPOT_STEEP_TICKS = 30 * 20;
    public static final int TEAPOT_STEW_TICKS = 3 * 60 * 20;
    /** Every cup: sip time, hunger, saturation; hojicha is a little more filling. */
    public static final float TEA_SIP_SECONDS = 2.4f;
    public static final int TEA_NUTRITION = 1;
    public static final float TEA_SATURATION = 0.2f;
    public static final int HOJICHA_NUTRITION = 3;
    public static final float HOJICHA_SATURATION = 0.5f;
    public static final int TEA_CUP_STACK = 16;
    /** Stewed (over-steeped) tea: the blend's effect scaled by this. */
    public static final float BITTER_STRENGTH = 0.5f;
    /** Sencha: instant Reiatsu, then rest regeneration raised for a while. */
    public static final float SENCHA_REIATSU = 5f;
    public static final float SENCHA_REGEN_BONUS = 0.20f;
    public static final int SENCHA_SECONDS = 5 * 60;
    /** Hojicha: Warmth (no freezing) for this long. */
    public static final int HOJICHA_WARMTH_SECONDS = 8 * 60;
    /** Kakinoha: Health Boost I for this long (the stewed cup gives none). */
    public static final int KAKINOHA_HEALTH_BOOST_TICKS = 3 * 60 * 20;
    /** Moon lily tea from the pot. */
    public static final float LUNAR_POT_REIATSU = 20f;
    public static final float LUNAR_REGEN_BONUS = 0.40f;
    public static final int LUNAR_SECONDS = 3 * 60;
    public static final int LUNAR_NIGHT_VISION_TICKS = 3 * 60 * 20;
    /** Medicinal tea: Regeneration I. */
    public static final int MEDICINAL_REGENERATION_TICKS = 12 * 20;

    // ------------------------------------------------------------------ bait variants (Design/Expansion.md 23.3)
    public static final int GILLIAN_BAIT_MIN_DELAY = 15 * 20;
    public static final int GILLIAN_BAIT_MAX_DELAY = 30 * 20;
    public static final int GILLIAN_BAIT_SPAWN_MIN = 16;
    public static final int GILLIAN_BAIT_SPAWN_MAX = 24;
    public static final int GILLIAN_BAIT_COOLDOWN = 5 * 60 * 20;
    public static final int ADJUCHAS_BAIT_MIN_DELAY = 15 * 20;
    public static final int ADJUCHAS_BAIT_MAX_DELAY = 30 * 20;
    public static final int ADJUCHAS_BAIT_SPAWN_MIN = 14;
    public static final int ADJUCHAS_BAIT_SPAWN_MAX = 20;
    public static final int ADJUCHAS_BAIT_COOLDOWN = 10 * 60 * 20;
    public static final int KEYED_BAIT_MIN_DELAY = 10 * 20;
    public static final int KEYED_BAIT_MAX_DELAY = 20 * 20;
    public static final int KEYED_BAIT_SPAWN_MIN = 10;
    public static final int KEYED_BAIT_SPAWN_MAX = 16;
    public static final int KEYED_BAIT_COOLDOWN = 2 * 60 * 20;
    /** A baited Hollow goes for the player who set the bait if they are this close. */
    public static final double BAIT_TARGET_RANGE = 48.0;

    // ------------------------------------------------------------------ sewing kit (Design/Expansion.md 23.2)
    public static final int SEWING_KIT_USES = 32;
    public static final float SEWING_KIT_SECONDS = 2f;
    /** Share of the armour piece's maximum durability one use mends. */
    public static final float SEWING_KIT_REPAIR = 0.20f;

    private GoodsStats() {
    }
}
