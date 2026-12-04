package com.bleachmod.combat;

/**
 * Every tunable number of the Quincy and Fullbringer paths and the faction gear, in one place. Values match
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

    // ------------------------------------------------------------------ Soul Pull (stage 2)
    public static final float COST_SOUL_PULL = 10f;
    public static final double SOUL_PULL_RANGE = 8;
    public static final float SOUL_PULL_DAMAGE = 10f;
    public static final float SOUL_PULL_SPEED = 1.4f;
    public static final int COOLDOWN_SOUL_PULL = 20;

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
