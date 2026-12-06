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
    public static final float[] HEILIG_DAMAGE = {0f, 16.56f, 22.98f, 33.68f, 33.68f}; // +3 2026-12-05, was {0f, 13.56f, 19.98f, 30.68f, 30.68f}; +5 base damage 2026-12-05, was {0f, 8.56f, 14.98f, 25.68f, 25.68f}; power parity 2026-12-05 (Design/PowerParity.md), was {0, 8.56, 11.77, 19.26, 19.26}; early-game pass 2026-12-05 (Balance.md 16), was {0, 7.49, 11.77, 17.12, 17.12}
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
    public static final float LICHT_REGEN_DAMAGE = 3.88f; // +3 2026-12-05 (+3 spread over 12 hits), was 3.63f; +5 base damage 2026-12-05 (spread over 12 hits), was 3.21f; power parity 2026-12-05, was 2.68; early-game pass 2026-12-05 (Balance.md 16), was 2.14: the volley lost most to armour
    /** Cone half-angle in degrees. Not in spec. */
    public static final double LICHT_REGEN_HALF_ANGLE = 14;
    public static final int COOLDOWN_LICHT_REGEN = 40;
    /** The bow drawn up and the Reishi gathered before the volley (Delayed.charge). */
    public static final int LICHT_REGEN_CHARGE_TICKS = 10;

    // ------------------------------------------------------------------ keyed bow arts (Arts; not in spec)
    /** Heilig Pfeil: Burst (V at stage 1): three full arrows in quick succession, along the look at each shot. */
    public static final float COST_PFEIL_BURST = 8f;
    public static final int COOLDOWN_PFEIL_BURST = 30;
    public static final int PFEIL_BURST_ARROWS = 3;
    public static final int PFEIL_BURST_INTERVAL = 3;
    /** Each arrow of the burst: this share of a full-draw Heilig Pfeil of the stage. */
    public static final float PFEIL_BURST_SHARE = 0.5f;
    /** Seele Schneider: Slash (Sneak + V, stages 1 to 4): the Reishi blade's buzz-saw edge; it drinks Reishi from each foe cut. */
    public static final float COST_SEELE_SLASH = 8f; // early-game pass 2026-12-05 (Balance.md 16), was 10
    public static final int COOLDOWN_SEELE_SLASH = 50;
    public static final double SEELE_SLASH_RANGE = 4;
    public static final double SEELE_SLASH_HALF_ANGLE = 45;
    public static final float SEELE_SLASH_DAMAGE = 20.84f; // +3 2026-12-05, was 17.84f; +5 base damage 2026-12-05, was 12.84f; early-game pass 2026-12-05 (Balance.md 16), was 11.77
    public static final float SEELE_SLASH_REIATSU_BACK = 3f;
    /** Heizen (Sneak + B from stage 2; N below Blut Vene's level): a flat blade of light along the look, pierces. */
    public static final float COST_HEIZEN_ART = 14f;
    public static final int COOLDOWN_HEIZEN_ART = 3 * 20;
    /** Gritz (Sneak + N): a five-point cage holds the first foe on the look line. */
    public static final float COST_GRITZ_ART = 15f;
    public static final int COOLDOWN_GRITZ_ART = 8 * 20;
    public static final double GRITZ_ART_RANGE = 16;
    public static final int GRITZ_ART_TICKS = 3 * 20;
    public static final float GRITZ_ART_DAMAGE = 12.28f; // +3 2026-12-05, was 9.28f; +5 base damage 2026-12-05, was 4.28f
    /** Kirchenlied: Sankt Zwinger (Sneak + B from stage 3): a pentacle field that cuts whoever stays inside. */
    public static final float COST_SANKT_ZWINGER = 30f;
    public static final int COOLDOWN_SANKT_ZWINGER = 15 * 20;
    public static final int SANKT_ZWINGER_CHARGE_TICKS = 10;
    public static final double SANKT_ZWINGER_RANGE = 16;
    public static final double SANKT_ZWINGER_RADIUS = 4.5;
    public static final float SANKT_ZWINGER_DAMAGE = 6.15f; // +3 2026-12-05 (+3 spread over 10 hits), was 5.85f; +5 base damage 2026-12-05 (spread over 10 hits), was 5.35f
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
    public static final float SEELE_SCHNEIDER_DAMAGE = 12.49f; // +2 weapon damage 2026-12-05, was 10.49f; +3 weapon damage 2026-12-05, was 7.49f
    public static final float SEELE_SCHNEIDER_SPEED = 1.8f;
    public static final float SEELE_SCHNEIDER_STEAL = 3f;
    public static final float SEELE_SCHNEIDER_ARROW_DAMAGE = 25.12f; // +3 2026-12-05, was 22.12f; +5 base damage 2026-12-05, was 17.12f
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
    public static final float HEIZEN_DAMAGE = 18.7f; // +3 2026-12-05, was 15.7f; +5 base damage 2026-12-05, was 10.7f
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
    public static final float SPRENGER_DAMAGE = 33.68f; // +3 2026-12-05, was 30.68f; +5 base damage 2026-12-05, was 25.68f

    // ------------------------------------------------------------------ Hollow rules
    /** Quincy destroy Hollows: +25% spirit XP on top of the normal Hollow reward. */
    public static final float QUINCY_HOLLOW_XP_BONUS = 0.25f;
    /** Soul Reapers: the same extra share of a Hollow's spirit XP (owner, 2026-12-05). */
    public static final float SOUL_REAPER_HOLLOW_XP_BONUS = 0.25f;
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
    /** The ground's soul pushes back: added jump strength (vanilla 0.42; about two blocks high with this). */
    public static final double FULLBRING_JUMP_BONUS = 0.14;

    // The Fullbringer was reworked on 2026-12-05 (Design/Paths.md, "Fullbringer"). Out of the forms every Fullbringer has
    // the same basics (Dirty Boots at stage 1, Bringer Blast, Soul Pull, Bringer Light). In a form the kit is the
    // player's own Fullbring (FullbringKind): Cross of Scaffold, Brazo Derecha de Gigante or Dirty Boots. Arrays indexed
    // "by form" are {Clad, Completed, True Fullbring}; True Fullbring is the Completed form at stage 4.

    // ------------------------------------------------------------------ Bringer Light (B): fast, cheap, chained
    public static final float COST_BRINGER_LIGHT = 4f;
    /** Blocks a step: out of the forms, then by form. */
    public static final double BRINGER_LIGHT_DISTANCE = 8;
    public static final double[] BRINGER_LIGHT_FORM_DISTANCE = {9, 10, 12};
    /** 0.5 s, the shortest cooldown of any keyed move (CombatStats.MIN_ABILITY_COOLDOWN; was 8): a step can follow a step. */
    public static final int COOLDOWN_BRINGER_LIGHT = 10;
    /** Steps in the air before the ground is needed again: out of the forms, then by form. */
    public static final int BRINGER_LIGHT_AIR_CHAIN = 3;
    public static final int[] BRINGER_LIGHT_FORM_AIR_CHAIN = {4, 5, 5};

    // ------------------------------------------------------------------ the basics, out of the forms
    /** Bringer Blast (V): a green wave, first foe, knockback. */
    public static final float COST_BRINGER_BLAST = 10f; // early-game pass 2026-12-05 (Balance.md 16), was 12
    public static final float BRINGER_BLAST_DAMAGE = 17.84f; // -3 owner 2026-12-05, was 20.84f; +3 2026-12-05, was 17.84f; +5 base damage 2026-12-05, was 12.84f
    public static final float BRINGER_SPEED = 1.5f;
    public static final double BRINGER_KNOCKBACK = 1.0;
    public static final int COOLDOWN_BRINGER_BLAST = 30;
    /** Dirty Boots (Z at stage 1, before the forms): a stomp through the ground's soul that throws up everything around. */
    public static final float COST_DIRTY_BOOTS = 10f;
    public static final int COOLDOWN_DIRTY_BOOTS = 3 * 20;
    public static final double DIRTY_BOOTS_RADIUS = 4;
    public static final float DIRTY_BOOTS_DAMAGE = 20.84f; // +3 2026-12-05, was 17.84f; +5 base damage 2026-12-05, was 12.84f; early-game pass 2026-12-05 (Balance.md 16), was 10.7
    public static final double DIRTY_BOOTS_LIFT = 0.7;
    /** The dirtier the boots, the harder the kick: damage times this when a stomp lands on dirt, mud, sand or gravel. */
    public static final float DIRTY_BOOTS_DIRT_BONUS = 1.25f;
    /** Soul Pull (N): the block looked at is thrown at what stands between. */
    public static final float COST_SOUL_PULL = 8f; // early-game pass 2026-12-05 (Balance.md 16), was 10
    public static final double SOUL_PULL_RANGE = 10;
    public static final float SOUL_PULL_DAMAGE = 19.77f; // +3 2026-12-05, was 16.77f; +5 base damage 2026-12-05, was 11.77f; early-game pass 2026-12-05 (Balance.md 16), was 10.7
    public static final float SOUL_PULL_SPEED = 1.4f;
    public static final int COOLDOWN_SOUL_PULL = 30;

    // ------------------------------------------------------------------ the forms: Clad, Completed, True (stage 4)
    public static final float COST_CLAD = 10f;
    public static final float COST_COMPLETED = 40f;
    /** By form: armour, damage taken times this (Balance.md finding 13), move speed, melee damage with any weapon. */
    public static final double[] FORM_ARMOR = {4, 6, 8};
    public static final float[] FORM_DAMAGE_TAKEN = {0.90f, 0.80f, 0.75f};
    public static final double[] FORM_SPEED = {0.10, 0.20, 0.25};
    public static final double[] FORM_DAMAGE = {7.14, 9.28, 11.42}; // +2 weapon damage 2026-12-05, was {5.14, 7.28, 9.42}; +3 weapon damage 2026-12-05, was {2.14, 4.28, 6.42}
    /** Total Reiatsu per second in Clad, regeneration still running (Paths.md: 1.5 in all). */
    public static final float CLAD_DRAIN = 1.5f;
    /** Total Reiatsu per second in Completed and True Fullbring, no regeneration: the same as Bankai (Balance.md section 11). */
    public static final float COMPLETED_DRAIN = 4f;

    // ------------------------------------------------------------------ Cross of Scaffold: the blade (Ginjo, Ichigo)
    /** V, by form: the blade's crescent. First foe in Clad; gathered and piercing from Completed. Cooldown COOLDOWN_BRINGER_BLAST. */
    public static final float COST_BRINGER_BLADE = 15f;
    public static final float COST_BRINGER_COMPLETED = 25f;
    public static final float[] BRINGER_BLADE_DAMAGE = {24.05f, 33.68f, 40.1f}; // +3 2026-12-05, was {21.05f, 30.68f, 37.1f}; +5 base damage 2026-12-05, was {16.05f, 25.68f, 32.1f}
    public static final int BRINGER_COMPLETED_CHARGE_TICKS = 8;
    public static final float BRINGER_COMPLETED_CHARGE_SCALE = 1.2f;
    /** N, by form: Scaffold Rush, a Bringer Light step with the blade out that cuts everything on its path. */
    public static final float[] SCAFFOLD_RUSH_COST = {15f, 22f, 22f};
    public static final float[] SCAFFOLD_RUSH_DAMAGE = {22.98f, 29.4f, 35.82f}; // +3 2026-12-05, was {19.98f, 26.4f, 32.82f}; +5 base damage 2026-12-05, was {14.98f, 21.4f, 27.82f}
    public static final double SCAFFOLD_RUSH_DISTANCE = 8;
    public static final double SCAFFOLD_RUSH_WIDTH = 1.2;
    public static final int COOLDOWN_SCAFFOLD_RUSH = 3 * 20;
    /**
     * The blade takes what it cuts, by form: Reiatsu back for each foe one of the form's techniques hurts, and for
     * each melee blow (the blows at most once per {@link #SCAFFOLD_STEAL_MELEE_TICKS}).
     */
    public static final float[] SCAFFOLD_STEAL_TECHNIQUE = {0f, 2f, 4f};
    public static final float[] SCAFFOLD_STEAL_MELEE = {0f, 1f, 2f};
    public static final int SCAFFOLD_STEAL_MELEE_TICKS = 10;
    /** The other two Fullbrings are not blades: this share of FORM_DAMAGE in melee. */
    public static final double UNBLADED_MELEE_SHARE = 0.5;

    // ------------------------------------------------------------------ Brazo Derecha de Gigante: the arm (Chad)
    /** V, by form: El Directo, a gathered punch whose blast flies straight ahead and hits everything on the line. */
    public static final float[] EL_DIRECTO_COST = {14f, 20f, 20f};
    public static final float[] EL_DIRECTO_DAMAGE = {25.12f, 31.54f, 37.96f}; // +3 2026-12-05, was {22.12f, 28.54f, 34.96f}; +5 base damage 2026-12-05, was {17.12f, 23.54f, 29.96f}
    public static final int COOLDOWN_EL_DIRECTO = 3 * 20;
    public static final int EL_DIRECTO_CHARGE_TICKS = 10;
    public static final double EL_DIRECTO_RANGE = 12;
    public static final double EL_DIRECTO_WIDTH = 0.9;
    public static final double EL_DIRECTO_KNOCKBACK = 1.6;
    /** N, by form: La Muerte, a punch into the ground that blows the spot apart and leaves a crater. */
    public static final float[] LA_MUERTE_COST = {25f, 35f, 35f};
    public static final float[] LA_MUERTE_DAMAGE = {29.4f, 40.1f, 46.52f}; // +3 2026-12-05, was {26.4f, 37.1f, 43.52f}; +5 base damage 2026-12-05, was {21.4f, 32.1f, 38.52f}
    public static final int COOLDOWN_LA_MUERTE = 12 * 20;
    public static final int LA_MUERTE_CHARGE_TICKS = 14;
    public static final double LA_MUERTE_RANGE = 6;
    public static final double LA_MUERTE_RADIUS = 3.5;
    /** Crater radius by form (the technique-mark rules: game rule zanpakuto_terrain, WorldDamage caps). */
    public static final float[] LA_MUERTE_CRATER = {1.5f, 2.5f, 2.5f};
    /** The arm is a shield: more armour, less damage taken (times the form's), and it is hard to move, in any form. */
    public static final double GIANT_ARMOR = 2;
    public static final float GIANT_DAMAGE_TAKEN = 0.95f;
    public static final double GIANT_KNOCKBACK_RESISTANCE = 0.3;

    // ------------------------------------------------------------------ Dirty Boots: the boots (Jackie Tristan)
    /** V, by form: Dirty Kick, a leap onto the foe in sight and a kick that sends it flying. */
    public static final float[] DIRTY_KICK_COST = {14f, 20f, 20f};
    public static final float[] DIRTY_KICK_DAMAGE = {24.05f, 31.54f, 37.96f}; // +3 2026-12-05, was {21.05f, 28.54f, 34.96f}; +5 base damage 2026-12-05, was {16.05f, 23.54f, 29.96f}
    public static final double DIRTY_KICK_RANGE = 10;
    public static final double DIRTY_KICK_KNOCKBACK = 1.2;
    public static final int COOLDOWN_DIRTY_KICK = 50;
    /** N, by form: the Dirty Boots stomp grown up (cost, damage, radius). The dirt bonus applies. */
    public static final float[] STOMP_COST = {12f, 20f, 20f};
    public static final float[] STOMP_DAMAGE = {22.98f, 29.4f, 35.82f}; // +3 2026-12-05, was {19.98f, 26.4f, 32.82f}; +5 base damage 2026-12-05, was {14.98f, 21.4f, 27.82f}
    public static final double[] STOMP_RADIUS = {4, 5, 5};
    /** The boots make the step: Bringer Light costs this, goes this much further and chains once more, in or out of a form. */
    public static final float BOOTS_LIGHT_COST = 3f;
    public static final double BOOTS_LIGHT_DISTANCE_BONUS = 2;
    public static final int BOOTS_LIGHT_CHAIN_BONUS = 1;
    /** Added move speed in any form, on top of FORM_SPEED. */
    public static final double BOOTS_SPEED = 0.10;

    // ------------------------------------------------------------------ changing the Fullbring
    /** Sneak-using the Focus out of a form takes the next Fullbring; from stage 2 it empties the Reiatsu bar. */
    public static final int FULLBRING_RETUNE_FREE_BELOW_STAGE = 2;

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
    public static final float[] CLAW_DAMAGE = {0f, 14.42f, 16.56f, 16.56f, 16.56f}; // +3 2026-12-05, was {0f, 11.42f, 13.56f, 13.56f, 13.56f}; +5 base damage 2026-12-05, was {0f, 6.42f, 8.56f, 8.56f, 8.56f}
    public static final float CLAW_SPEED = 1.6f;
    public static final float SEALED_BLADE_DAMAGE = 17.84f; // +2 weapon damage 2026-12-05, was 15.84f; +3 weapon damage 2026-12-05, was 12.84f; early-game pass 2026-12-05 (Balance.md 16), was 11.77
    public static final float SEALED_BLADE_SPEED = 1.6f;
    public static final float RESURRECCION_CLAW_DAMAGE = 24.05f; // +3 2026-12-05, was 21.05f; +5 base damage 2026-12-05, was 16.05f
    public static final float RESURRECCION_CLAW_SPEED = 1.8f;

    // ------------------------------------------------------------------ Lunge (V, stages 1 and 2)
    public static final float COST_LUNGE = 6f;
    public static final double LUNGE_DISTANCE = 6;
    public static final int COOLDOWN_LUNGE = 20;
    /** Lunge and Sonído cost this many times as much in the air. */
    public static final float HOLLOW_AIR_COST_MULTIPLIER = 2f;

    // ------------------------------------------------------------------ Rend (X at stage 1, Sneak + X at stage 2)
    public static final float COST_REND = 6f; // early-game pass 2026-12-05 (Balance.md 16), was 8
    public static final int COOLDOWN_REND = 3 * 20;
    public static final float REND_DAMAGE = 18.7f; // +3 2026-12-05, was 15.7f; +5 base damage 2026-12-05, was 10.7f; early-game pass 2026-12-05 (Balance.md 16), was 6.42
    public static final float REND_DAMAGE_ADJUCHAS = 20.84f; // +3 2026-12-05, was 17.84f; +5 base damage 2026-12-05, was 12.84f; early-game pass 2026-12-05 (Balance.md 16), was 8.56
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
     * stage            size  damage  blast  crater
     * 2 Adjuchas       1.2   20      3.0    2.4
     * 3 Arrancar       1.6   26      4.0    3.2
     * 4 (not released) 1.95  30      4.9    3.9
     * </pre>
     * Damage, blast and crater are then scaled by how long the key was held (CombatStats "Held Cero charge"):
     * 0.3 x at a tap to 1.5 x at a full 3 s.
     */
    public static final float[] HOLLOW_CERO_SIZE = {1f, 1f, 1.2f, 1.6f, 1.95f};
    public static final float[] HOLLOW_CERO_DAMAGE = {0f, 0f, CombatStats.PLAYER_CERO_DAMAGE, 46.57f, 52.13f}; // +3 / x1.3 2026-12-05 (stage 2 is PLAYER_CERO_DAMAGE, raised there), was {0f, 0f, CombatStats.PLAYER_CERO_DAMAGE, 32.82f, 37.1f}; +5 base damage 2026-12-05 (stage 2 is PLAYER_CERO_DAMAGE, raised there), was {0f, 0f, CombatStats.PLAYER_CERO_DAMAGE, 27.82f, 32.1f}

    // ------------------------------------------------------------------ beast arts (Arts; not in spec)
    /** Hollow's Roar (Z at stages 1 and 2, Sneak + Z at 3, Z in Resurrección): a cone that staggers and slows. */
    public static final float COST_HOLLOW_ROAR = 8f;
    public static final int COOLDOWN_HOLLOW_ROAR = 5 * 20;
    public static final double HOLLOW_ROAR_RANGE = 8;
    public static final double HOLLOW_ROAR_HALF_ANGLE = 40;
    public static final float HOLLOW_ROAR_DAMAGE = 13.35f; // +3 2026-12-05, was 10.35f; +5 base damage 2026-12-05, was 5.35f; early-game pass 2026-12-05 (Balance.md 16), was 4.28
    public static final int HOLLOW_ROAR_SLOW_TICKS = 3 * 20;
    /** In Resurrección the roar is a released Hollow's: this many times the reach and damage. */
    public static final float HOLLOW_ROAR_RELEASED = 1.6f;
    /** Acid Spit (N at stages 1 and 2): a lobbed glob that poisons. */
    public static final float COST_ACID_SPIT = 6f;
    public static final int COOLDOWN_ACID_SPIT = 30;
    public static final float ACID_SPIT_DAMAGE = 16.56f; // +3 2026-12-05, was 13.56f; +5 base damage 2026-12-05, was 8.56f; early-game pass 2026-12-05 (Balance.md 16), was 6.42
    public static final float ACID_SPIT_SPEED = 1.1f;
    /** Pounce (Sneak + N at stages 1 and 2): a leap onto the foe in sight and a claw on landing. */
    public static final float COST_POUNCE = 8f;
    public static final int COOLDOWN_POUNCE = 3 * 20;
    public static final double POUNCE_RANGE = 10;
    public static final float POUNCE_DAMAGE = 20.84f; // +3 2026-12-05, was 17.84f; +5 base damage 2026-12-05, was 12.84f; early-game pass 2026-12-05 (Balance.md 16), was 9.63
    /** Cero Doble (Sneak + N from stage 3): for a moment a shot that hits is swallowed and fired back as a Cero. */
    public static final float COST_CERO_DOBLE = 20f;
    public static final int COOLDOWN_CERO_DOBLE = 10 * 20;
    public static final int CERO_DOBLE_WINDOW_TICKS = 30;
    /** The returned Cero: the swallowed hit times this, at least the minimum, at most the cap. */
    public static final float CERO_DOBLE_MULTIPLIER = 1.2f;
    public static final float CERO_DOBLE_MIN_DAMAGE = 32.66f; // +3 / x1.3 2026-12-05, was 22.12f; +5 base damage 2026-12-05, was 17.12f
    public static final float CERO_DOBLE_MAX_DAMAGE = 66.04f; // +3 / x1.3 2026-12-05, was 47.8f; +5 base damage 2026-12-05, was 42.8f
    /** Cero Doble with nothing swallowed: when the window closes, a weaker Cero leaves along the look (Cero at stage 3 is 27.82 for 30). */
    public static final float CERO_DOBLE_EMPTY_DAMAGE = 27.09f; // +3 / x1.3 2026-12-05, was 17.84f; +5 base damage 2026-12-05, was 12.84f

    // ------------------------------------------------------------------ Bala (Sneak + X, stage 3 and up)
    public static final float COST_BALA = 6f;
    public static final int COOLDOWN_BALA = 10;
    public static final float BALA_DAMAGE = 16.56f; // +3 2026-12-05, was 13.56f; +5 base damage 2026-12-05, was 8.56f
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
    public static final float GRAN_REY_CERO_DAMAGE = 60.48f; // +3 / x1.3 2026-12-05, was 43.52f; +5 base damage 2026-12-05, was 38.52f
    public static final double GRAN_REY_CERO_BLAST = 5;
    public static final float GRAN_REY_CERO_CRATER = 4f;
    public static final double GRAN_REY_CERO_RANGE = 48;
    public static final float GRAN_REY_CERO_SPEED = CombatStats.CERO_SPEED;
    public static final int GRAN_REY_CERO_LIFETIME = (int) Math.ceil(GRAN_REY_CERO_RANGE / GRAN_REY_CERO_SPEED);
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
