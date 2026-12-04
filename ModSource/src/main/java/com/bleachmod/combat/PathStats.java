package com.bleachmod.combat;

/**
 * Every tunable number of the Quincy, Fullbringer and Hollow paths and the faction gear, in one place. Values match
 * Design/Paths.md and Design/Factions.md; numbers those specs leave open are marked "not in spec".
 */
public final class PathStats {
    // ================================================================== Quincy (Design/Paths.md)

    // ------------------------------------------------------------------ stage requirements
    public static final int QUINCY_STAGE2_ARROWS = 500;

    // ------------------------------------------------------------------ Heilig Pfeil
    public static final float COST_HEILIG_PFEIL = 2f;
    /** Damage at full draw by Quincy stage (index = stage; 0 unused). Stage 4 keeps stage 3's number. */
    public static final float[] HEILIG_DAMAGE = {0f, 7f, 11f, 16f, 16f};
    /** Speed at full draw (blocks per tick). Not in spec. */
    public static final float HEILIG_SPEED = 3.0f;
    /** Arrows fly straight (no gravity) this far, then the Reishi dissolves. */
    public static final double HEILIG_RANGE = 40;
    public static final int HEILIG_LIFETIME = (int) Math.ceil(HEILIG_RANGE / HEILIG_SPEED);
    /** Ticks of drawing for a full-power shot (same as a vanilla bow). */
    public static final int DRAW_FULL_TICKS = 20;
    /** A release below this power fires nothing (vanilla bow rule). */
    public static final float MIN_DRAW_POWER = 0.1f;
    /** Quincy Uniform, all three pieces: arrow damage multiplier. */
    public static final float UNIFORM_ARROW_BONUS = 1.10f;

    // ------------------------------------------------------------------ Licht Regen (stage 2)
    public static final float COST_LICHT_REGEN = 20f;
    public static final int LICHT_REGEN_ARROWS = 12;
    public static final int LICHT_REGEN_ARROWS_VOLLSTANDIG = 24;
    public static final float LICHT_REGEN_DAMAGE = 4f;
    /** Cone half-angle in degrees. Not in spec. */
    public static final double LICHT_REGEN_HALF_ANGLE = 14;
    public static final int COOLDOWN_LICHT_REGEN = 40;
    /** The bow drawn up and the Reishi gathered before the volley (Delayed.charge). */
    public static final int LICHT_REGEN_CHARGE_TICKS = 10;

    // ------------------------------------------------------------------ keyed bow arts (Arts; not in spec)
    /** Heilig Pfeil: Burst (V at stage 1): three full arrows in quick succession, along the look at each shot. */
    public static final float COST_PFEIL_BURST = 6f;
    public static final int COOLDOWN_PFEIL_BURST = 30;
    public static final int PFEIL_BURST_ARROWS = 3;
    public static final int PFEIL_BURST_INTERVAL = 3;
    /** Each arrow of the burst: this share of a full-draw Heilig Pfeil of the stage. */
    public static final float PFEIL_BURST_SHARE = 0.7f;
    /** Seele Schneider: Slash (Sneak + V, stages 1 to 4): the Reishi blade's buzz-saw edge; it drinks Reishi from each foe cut. */
    public static final float COST_SEELE_SLASH = 10f;
    public static final int COOLDOWN_SEELE_SLASH = 50;
    public static final double SEELE_SLASH_RANGE = 4;
    public static final double SEELE_SLASH_HALF_ANGLE = 45;
    public static final float SEELE_SLASH_DAMAGE = 11f;
    public static final float SEELE_SLASH_REIATSU_BACK = 3f;
    /** Heizen (Sneak + B from stage 2; N below Blut Vene's level): a flat blade of light along the look, pierces. */
    public static final float COST_HEIZEN_ART = 14f;
    public static final int COOLDOWN_HEIZEN_ART = 3 * 20;
    /** Gritz (Sneak + N): a five-point cage holds the first foe on the look line. */
    public static final float COST_GRITZ_ART = 15f;
    public static final int COOLDOWN_GRITZ_ART = 8 * 20;
    public static final double GRITZ_ART_RANGE = 16;
    public static final int GRITZ_ART_TICKS = 3 * 20;
    public static final float GRITZ_ART_DAMAGE = 4f;
    /** Kirchenlied: Sankt Zwinger (Sneak + B from stage 3): a pentacle field that cuts whoever stays inside. */
    public static final float COST_SANKT_ZWINGER = 30f;
    public static final int COOLDOWN_SANKT_ZWINGER = 15 * 20;
    public static final int SANKT_ZWINGER_CHARGE_TICKS = 10;
    public static final double SANKT_ZWINGER_RANGE = 16;
    public static final double SANKT_ZWINGER_RADIUS = 4.5;
    public static final float SANKT_ZWINGER_DAMAGE = 5f;
    public static final int SANKT_ZWINGER_PULSES = 10;
    public static final int SANKT_ZWINGER_INTERVAL = 10;
    public static final int SANKT_ZWINGER_SLOW_TICKS = 15;

    // ------------------------------------------------------------------ Hirenkyaku
    public static final float COST_HIRENKYAKU = 8f;
    public static final double HIRENKYAKU_DISTANCE = 10;

    // ------------------------------------------------------------------ Blut Vene (level 20)
    public static final int BLUT_VENE_LEVEL = 20;
    public static final float BLUT_VENE_DAMAGE_TAKEN = 0.5f;
    public static final float BLUT_VENE_DRAIN = 5f;
    /** Reiatsu needed to switch it on. Not in spec. */
    public static final float BLUT_VENE_MIN_REIATSU = 5f;
    public static final int COOLDOWN_TOGGLE = 20;

    // ------------------------------------------------------------------ Vollständig (stage 3)
    public static final float COST_VOLLSTANDIG = 40f;
    /**
     * Total Reiatsu per second in the form, no regeneration. {@link Paths#extraDrain} takes only the difference from
     * Progression's own upkeep, so this is never charged twice (Balance.md finding 12).
     */
    public static final float VOLLSTANDIG_DRAIN = 4f;
    /** Flight hops (mid-air jumps) before landing again. Not in spec. */
    public static final int VOLLSTANDIG_HOPS = 3;
    public static final double VOLLSTANDIG_HOP_SPEED = 0.75;
    public static final int VOLLSTANDIG_WING_REFRESH = 5;
    public static final int VOLLSTANDIG_WING_TICKS = 15;

    // ------------------------------------------------------------------ Letzt Stil: Sklaverei (stage 4)
    public static final float COST_SKLAVEREI = 30f;
    public static final int SKLAVEREI_TICKS = 10 * 20;
    public static final float SKLAVEREI_DAMAGE_BONUS = 1.5f;
    /** After Sklaverei: no Reiatsu regeneration for this long (Balance.md: Weakness did not touch the bow). */
    public static final int SKLAVEREI_EXHAUST_TICKS = 30 * 20;
    public static final int COOLDOWN_SKLAVEREI = 60 * 20;

    // ------------------------------------------------------------------ Seele Schneider
    public static final float SEELE_SCHNEIDER_DAMAGE = 7f;
    public static final float SEELE_SCHNEIDER_SPEED = 1.8f;
    public static final float SEELE_SCHNEIDER_STEAL = 3f;
    public static final float SEELE_SCHNEIDER_ARROW_DAMAGE = 16f;
    /**
     * Durability. Swings and Kojaku shots do not wear it (Weapon(0), the arrow drops back); only Sprenger does: each
     * batch of Sprenger Ginto takes {@link #SPRENGER_BLADE_WEAR} and the blade comes back in the grid, so one blade
     * makes five batches.
     */
    public static final int SEELE_SCHNEIDER_DURABILITY = 100;
    public static final int SPRENGER_BLADE_WEAR = 20;

    // ------------------------------------------------------------------ Ginto (Design/Expansion.md section 14)
    public static final float GINTO_THROW_SPEED = 0.8f;
    public static final int GINTO_LIFETIME = 100;
    public static final double GINTO_GRAVITY = 0.05;
    public static final int GINTO_COOLDOWN_SECONDS = 1;
    /** Filling an empty Ginto at a water source needs this much Reiatsu in hand (not spent). */
    public static final float GINTO_FILL_MIN_REIATSU = 10f;
    /** A non-Quincy gets this fraction of every Ginto effect (damage, hold time, cushion time). */
    public static final float GINTO_OUTSIDER_FRACTION = 0.5f;
    /** Heizen: a flat blade of light this long from the eyes; pierces; this much damage to each foe on it. */
    public static final double HEIZEN_LENGTH = 10;
    public static final double HEIZEN_WIDTH = 0.6;
    public static final float HEIZEN_DAMAGE = 10f;
    /** Gritz: the cage holds the first foe within this radius of the landing point; a boss for less. */
    public static final double GRITZ_RADIUS = 2.5;
    public static final int GRITZ_TICKS = 4 * 20;
    public static final int GRITZ_BOSS_TICKS = 30;
    /** Wolke: no fall damage inside the cushion; the cushion also eats one Cero that enters it. */
    public static final double WOLKE_RADIUS = 4;
    public static final int WOLKE_TICKS = 5 * 20;
    /** Sprenger: five tubes placed on the ground within this distance of the first, in this many seconds; blast this long after the fifth. */
    public static final int SPRENGER_POINTS = 5;
    public static final double SPRENGER_SPREAD = 8;
    public static final int SPRENGER_EXPIRE_TICKS = 60 * 20;
    public static final int SPRENGER_FUSE_TICKS = 3 * 20;
    /** Height above and below the pentagon's points that the blast reaches. */
    public static final double SPRENGER_HEIGHT = 3;
    public static final float SPRENGER_DAMAGE = 24f;

    // ------------------------------------------------------------------ Hollow rules
    /** Quincy destroy Hollows: +25% spirit XP on top of the normal Hollow reward. */
    public static final float QUINCY_HOLLOW_XP_BONUS = 0.25f;
    /** More Hollow kills than this in one in-game day raises Hollow spawns near the Quincy. */
    public static final int BALANCE_KILLS_PER_DAY = 30;
    public static final long DAY_TICKS = 24000;
    public static final float BALANCE_SPAWN_MULTIPLIER = 1.5f;
    /** Spawn pressure applies within this many blocks of an unbalancing Quincy. Not in spec. */
    public static final double BALANCE_RADIUS = 128;

    // ------------------------------------------------------------------ Quincy Uniform (like chain mail)
    public static final int UNIFORM_DURABILITY = 15;
    public static final int UNIFORM_HEAD = 2;
    public static final int UNIFORM_CHEST = 5;
    public static final int UNIFORM_LEGS = 4;
    public static final int UNIFORM_ENCHANTABILITY = 12;

    // ================================================================== Fullbringer

    // ------------------------------------------------------------------ awakening and stages
    public static final int MEMENTO_FRAGMENTS = 8;
    public static final int FULLBRINGER_STAGE2_FRAGMENTS = 50;

    // ------------------------------------------------------------------ stage 1 passives
    /** No fall damage below 10 blocks: safe fall distance is 3 by default, so +7. */
    public static final double FULLBRING_SAFE_FALL_BONUS = 7;
    public static final double FULLBRING_MINING_BONUS = 0.20;
    public static final int WATER_WALK_TICKS = 2 * 20;

    // ------------------------------------------------------------------ Bringer Light
    public static final float COST_BRINGER_LIGHT = 5f;
    public static final double BRINGER_LIGHT_DISTANCE = 6;
    /** Half Shunpo's cooldown. */
    public static final int COOLDOWN_BRINGER_LIGHT = CombatStats.COOLDOWN_SHUNPO / 2;
    public static final int BRINGER_LIGHT_AIR_CHAIN = 3;

    // ------------------------------------------------------------------ Bringer Blast and its stronger versions
    public static final float COST_BRINGER_BLAST = 12f;
    public static final float BRINGER_BLAST_DAMAGE = 8f;
    public static final float BRINGER_BLADE_DAMAGE = 12f;
    public static final float BRINGER_COMPLETED_DAMAGE = 18f;
    public static final float BRINGER_SPEED = 1.5f;
    public static final double BRINGER_KNOCKBACK = 1.0;
    public static final int COOLDOWN_BRINGER_BLAST = 30;
    /** Completed Fullbring's piercing blast gathers this long first (Delayed.charge); the stage 1 and 2 waves are instant. */
    public static final int BRINGER_COMPLETED_CHARGE_TICKS = 8;
    public static final float BRINGER_COMPLETED_CHARGE_SCALE = 1.2f;

    // ------------------------------------------------------------------ Clad and Completed Fullbring
    public static final float COST_CLAD = 10f;
    public static final float COST_COMPLETED = 40f;
    public static final double CLAD_ARMOR = 4;
    /** Clad: damage taken times this (Balance.md finding 13). */
    public static final float CLAD_DAMAGE_TAKEN = 0.90f;
    public static final double CLAD_SPEED = 0.10;
    /** Total Reiatsu per second in Clad, regeneration still running (Paths.md: 1.5 in all). */
    public static final float CLAD_DRAIN = 1.5f;
    public static final double COMPLETED_ARMOR = 6;
    /** Completed: damage taken times this. */
    public static final float COMPLETED_DAMAGE_TAKEN = 0.80f;
    public static final double COMPLETED_SPEED = 0.20;
    public static final double COMPLETED_DAMAGE = 4;
    /** Total Reiatsu per second in Completed Fullbring, no regeneration: the same as Bankai (Balance.md section 11). */
    public static final float COMPLETED_DRAIN = 4f;

    // ------------------------------------------------------------------ fists and boots (Arts; not in spec)
    /** Dirty Boots (Z at stage 1, Sneak + Z after): a stomp that throws up everything around (Jackie Tristan's Fullbring). */
    public static final float COST_DIRTY_BOOTS = 10f;
    public static final int COOLDOWN_DIRTY_BOOTS = 3 * 20;
    public static final double DIRTY_BOOTS_RADIUS = 4;
    public static final float DIRTY_BOOTS_DAMAGE = 8f;
    public static final double DIRTY_BOOTS_LIFT = 0.7;
    /** El Directo (N, stages 1 and 2; Sneak + N at stage 3): a gathered punch whose blast flies straight ahead (Chad). */
    public static final float COST_EL_DIRECTO = 14f;
    public static final int COOLDOWN_EL_DIRECTO = 3 * 20;
    public static final int EL_DIRECTO_CHARGE_TICKS = 10;
    public static final double EL_DIRECTO_RANGE = 12;
    public static final double EL_DIRECTO_WIDTH = 0.9;
    public static final float EL_DIRECTO_DAMAGE = 16f;
    public static final double EL_DIRECTO_KNOCKBACK = 1.6;
    /** La Muerte (N at stage 3 or in Completed Fullbring): a punch into the ground that leaves a crater (Chad's left arm). */
    public static final float COST_LA_MUERTE = 35f;
    public static final int COOLDOWN_LA_MUERTE = 15 * 20;
    public static final int LA_MUERTE_CHARGE_TICKS = 14;
    public static final double LA_MUERTE_RANGE = 6;
    public static final double LA_MUERTE_RADIUS = 3.5;
    public static final float LA_MUERTE_DAMAGE = 26f;
    /** Crater radius (the technique-mark rules: game rule zanpakuto_terrain, WorldDamage caps). */
    public static final float LA_MUERTE_CRATER = 2.5f;

    // ------------------------------------------------------------------ Soul Pull (stage 2)
    public static final float COST_SOUL_PULL = 10f;
    public static final double SOUL_PULL_RANGE = 8;
    public static final float SOUL_PULL_DAMAGE = 10f;
    public static final float SOUL_PULL_SPEED = 1.4f;
    public static final int COOLDOWN_SOUL_PULL = 20;

    // ================================================================== Hollow (Design/Paths.md, "Hollow (Arrancar)")

    // ------------------------------------------------------------------ the Encroachment (Broken Chain)
    /** The trial: kill a Hollow within this long after using the Broken Chain. */
    public static final int ENCROACHMENT_TICKS = 60 * 20;
    /** Failure: this much damage (never the killing blow); the chain is kept and rests this long. */
    public static final float ENCROACHMENT_FAIL_DAMAGE = 6f;
    public static final int ENCROACHMENT_RETRY_TICKS = 5 * 60 * 20;
    /** The trial's effect is played this often while it runs. */
    public static final int ENCROACHMENT_PULSE_TICKS = 40;

    // ------------------------------------------------------------------ stage requirements
    /** Adjuchas (stage 2): Devoured points. Stage 3 and 4 use FLAG_VASTO_SLAIN and FLAG_INNER_HOLLOW. */
    public static final int HOLLOW_STAGE2_DEVOURED = 30;

    // ------------------------------------------------------------------ claws, Sealed Blade, Resurrección claws
    /** Claw damage by Hollow stage (index = stage; 0 unused), attack speed. Attribute modifiers while the hand is empty. */
    public static final float[] CLAW_DAMAGE = {0f, 6f, 8f, 8f, 8f};
    public static final float CLAW_SPEED = 1.6f;
    public static final float SEALED_BLADE_DAMAGE = 11f;
    public static final float SEALED_BLADE_SPEED = 1.6f;
    public static final float RESURRECCION_CLAW_DAMAGE = 15f;
    public static final float RESURRECCION_CLAW_SPEED = 1.8f;

    // ------------------------------------------------------------------ Lunge (V, stages 1 and 2)
    public static final float COST_LUNGE = 6f;
    public static final double LUNGE_DISTANCE = 6;
    public static final int COOLDOWN_LUNGE = 20;
    /** Lunge and Sonído cost this many times as much in the air. */
    public static final float HOLLOW_AIR_COST_MULTIPLIER = 2f;

    // ------------------------------------------------------------------ Rend (X at stage 1, Sneak + X at stage 2)
    public static final float COST_REND = 8f;
    public static final int COOLDOWN_REND = 3 * 20;
    public static final float REND_DAMAGE = 6f;
    public static final float REND_DAMAGE_ADJUCHAS = 8f;
    public static final double REND_RANGE = 3.5;
    /** Half of the 90 degree sweep. */
    public static final double REND_HALF_ANGLE = 45;

    // ------------------------------------------------------------------ Cero (X, stage 2 and up): grows with the stage
    /** The same price and rest at every stage (the HUD shows this one cost). */
    public static final float COST_HOLLOW_CERO = CombatStats.COST_CERO;
    public static final int COOLDOWN_HOLLOW_CERO = CombatStats.COOLDOWN_CERO;
    /**
     * The Cero ladder, index = Hollow stage (0 and 1 unused: no Cero before Adjuchas). Size scales the drawn shot, its
     * trail, the charge effect, the burst radius (Cero 2.5) and the crater (Cero 2), all before the crater config and the
     * WorldDamage caps. Stage 2 is the Visored's Cero. Gran Rey Cero stays above every step: 36 damage, blast 5, crater 4,
     * drawn at {@link #GRAN_REY_CERO_SIZE}.
     * <pre>
     * stage            size  damage  blast  crater  wind-up
     * 2 Adjuchas       1.2   20      3.0    2.4     10
     * 3 Arrancar       1.6   26      4.0    3.2     12
     * 4 (not released) 1.95  30      4.9    3.9     14
     * </pre>
     */
    public static final float[] HOLLOW_CERO_SIZE = {1f, 1f, 1.2f, 1.6f, 1.95f};
    public static final float[] HOLLOW_CERO_DAMAGE = {0f, 0f, CombatStats.PLAYER_CERO_DAMAGE, 26f, 30f};
    /** Ticks between the press and the shot (Delayed.charge); all shorter than the cooldown. */
    public static final int[] HOLLOW_CERO_CHARGE_TICKS = {0, 0, 10, 12, 14};

    // ------------------------------------------------------------------ beast arts (Arts; not in spec)
    /** Hollow's Roar (Z at stages 1 and 2, Sneak + Z at 3, Z in Resurrección): a cone that staggers and slows. */
    public static final float COST_HOLLOW_ROAR = 8f;
    public static final int COOLDOWN_HOLLOW_ROAR = 5 * 20;
    public static final double HOLLOW_ROAR_RANGE = 8;
    public static final double HOLLOW_ROAR_HALF_ANGLE = 40;
    public static final float HOLLOW_ROAR_DAMAGE = 4f;
    public static final int HOLLOW_ROAR_SLOW_TICKS = 3 * 20;
    /** In Resurrección the roar is a released Hollow's: this many times the reach and damage. */
    public static final float HOLLOW_ROAR_RELEASED = 1.6f;
    /** Acid Spit (N at stages 1 and 2): a lobbed glob that poisons. */
    public static final float COST_ACID_SPIT = 6f;
    public static final int COOLDOWN_ACID_SPIT = 30;
    public static final float ACID_SPIT_DAMAGE = 6f;
    public static final float ACID_SPIT_SPEED = 1.1f;
    /** Pounce (Sneak + N at stages 1 and 2): a leap onto the foe in sight and a claw on landing. */
    public static final float COST_POUNCE = 8f;
    public static final int COOLDOWN_POUNCE = 3 * 20;
    public static final double POUNCE_RANGE = 10;
    public static final float POUNCE_DAMAGE = 9f;
    /** Cero Doble (Sneak + N from stage 3): for a moment a shot that hits is swallowed and fired back as a Cero. */
    public static final float COST_CERO_DOBLE = 20f;
    public static final int COOLDOWN_CERO_DOBLE = 10 * 20;
    public static final int CERO_DOBLE_WINDOW_TICKS = 30;
    /** The returned Cero: the swallowed hit times this, at least the minimum, at most the cap. */
    public static final float CERO_DOBLE_MULTIPLIER = 1.2f;
    public static final float CERO_DOBLE_MIN_DAMAGE = 16f;
    public static final float CERO_DOBLE_MAX_DAMAGE = 40f;

    // ------------------------------------------------------------------ Bala (Sneak + X, stage 3 and up)
    public static final float COST_BALA = 4f;
    public static final int COOLDOWN_BALA = 10;
    public static final float BALA_DAMAGE = 8f;
    /** Speed (blocks a tick): the Arrancar mob's. Not in spec. */
    public static final float BALA_SPEED = 2.6f;
    public static final double BALA_RANGE = 24;
    public static final int BALA_LIFETIME = (int) Math.ceil(BALA_RANGE / BALA_SPEED);

    // ------------------------------------------------------------------ Sonído (V, stage 3 and up)
    public static final float COST_SONIDO = 9f;
    public static final int COOLDOWN_SONIDO = 15;
    public static final double SONIDO_DISTANCE = 9;

    // ------------------------------------------------------------------ Hierro (C, stage 3 and up)
    /** Reiatsu a second, regeneration still running. */
    public static final float HIERRO_DRAIN = 5f;
    /** Melee blows and projectiles: damage taken times this (40% less). */
    public static final float HIERRO_DAMAGE_TAKEN = 0.6f;
    /** At most one HIERRO_BLOCK effect and quest count per this many ticks (4 a second). */
    public static final int HIERRO_BLOCK_INTERVAL = 5;

    // ------------------------------------------------------------------ Descorrer (Sneak + V, stage 3 and up)
    public static final float COST_DESCORRER = 60f;
    public static final int COOLDOWN_DESCORRER = 3 * 60 * 20;

    // ------------------------------------------------------------------ Resurrección (Sneak + Z, stage 4)
    public static final float COST_RESURRECCION = 40f;
    /**
     * Total Reiatsu a second in the form, no regeneration. Progression already takes 4 at release 2;
     * {@link Paths#extraDrain} takes the other 2 (Design/Paths.md).
     */
    public static final float RESURRECCION_DRAIN = 6f;
    public static final double RESURRECCION_ARMOR = 4;
    public static final double RESURRECCION_SPEED = 0.20;

    // ------------------------------------------------------------------ Gran Rey Cero (X in Resurrección)
    public static final float COST_GRAN_REY_CERO = 60f;
    /** Health paid when the charge starts; refused at this much health or less. */
    public static final float GRAN_REY_CERO_BLOOD = 4f;
    public static final int COOLDOWN_GRAN_REY_CERO = 20 * 20;
    public static final float GRAN_REY_CERO_DAMAGE = 36f;
    public static final double GRAN_REY_CERO_BLAST = 5;
    public static final float GRAN_REY_CERO_CRATER = 4f;
    public static final double GRAN_REY_CERO_RANGE = 48;
    public static final float GRAN_REY_CERO_SPEED = CombatStats.CERO_SPEED;
    public static final int GRAN_REY_CERO_LIFETIME = (int) Math.ceil(GRAN_REY_CERO_RANGE / GRAN_REY_CERO_SPEED);
    /** The charge, rooted (1.5 s). */
    public static final int GRAN_REY_CERO_CHARGE_TICKS = 30;
    /** Drawn size of the shot and its trail: above the largest ordinary Cero (HOLLOW_CERO_SIZE). Blast and crater stay the ones above. */
    public static final float GRAN_REY_CERO_SIZE = 2.4f;

    // ------------------------------------------------------------------ devouring (index = Hollow tier 1..4; 0 unused)
    public static final float[] DEVOUR_REIATSU = {0f, 6f, 20f, 40f, 100f};
    public static final float[] DEVOUR_HEALTH = {0f, 2f, 4f, 6f, 10f};
    public static final int[] DEVOUR_POINTS = {0, 1, 4, 10, 40};
    /** A Plus soul, eaten with an empty hand (not in Soul Society). */
    public static final float PLUS_DEVOUR_REIATSU = 10f;
    public static final int PLUS_DEVOUR_POINTS = 1;
    public static final int PLUS_DEVOUR_XP = 10;

    // ================================================================== Faction gear (Design/Factions.md, Dimensions.md)

    /** Captain's Haori: armour 8, toughness 2, +15% Reiatsu regeneration; +25% with the First Division mark. */
    public static final int HAORI_ARMOR = 8;
    public static final float HAORI_TOUGHNESS = 2f;
    public static final int HAORI_DURABILITY = 37;
    public static final float HAORI_REGEN = 1.15f;
    public static final float HAORI_REGEN_FIRST_DIVISION = 1.25f;
    /** Lieutenant's Badge: +2 armour in the off hand or the chest slot. */
    public static final double BADGE_ARMOR = 2;
    /** Hogyoku in the inventory: +50% max Reiatsu. */
    public static final float HOGYOKU_REIATSU_MULTIPLIER = 1.5f;
    /** Royal Feast: +50 max Reiatsu for 30 minutes. */
    public static final float ROYAL_FEAST_REIATSU = 50f;
    public static final int ROYAL_FEAST_TICKS = 30 * 60 * 20;
    public static final int ROYAL_FEAST_NUTRITION = 10;
    public static final float ROYAL_FEAST_SATURATION = 1.2f;
    /** Royal Guard Robes: the best armour of the mod (just above netherite). Not in spec. */
    public static final int ROYAL_DURABILITY = 42;
    public static final int ROYAL_CHEST = 9;
    public static final int ROYAL_LEGS = 7;
    public static final int ROYAL_FEET = 4;
    public static final float ROYAL_TOUGHNESS = 3.5f;
    public static final float ROYAL_KNOCKBACK_RESISTANCE = 0.15f;
    public static final int ROYAL_ENCHANTABILITY = 20;
    /** Arrancar uniform: Las Noches loot, about iron. Not in spec. */
    public static final int ARRANCAR_DURABILITY = 20;
    public static final int ARRANCAR_CHEST = 6;
    public static final int ARRANCAR_LEGS = 5;
    public static final float ARRANCAR_TOUGHNESS = 1f;
    public static final int ARRANCAR_ENCHANTABILITY = 10;

    /** Reforging Pool: spirit levels and Vasto Cores a reforge costs (Balance.md section 9). */
    public static final int REFORGE_LEVEL_COST = 3;
    public static final int REFORGE_VASTO_CORES = 1;

    private PathStats() {
    }
}
