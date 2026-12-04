package com.bleachmod.combat;

import org.jspecify.annotations.Nullable;

import com.bleachmod.progression.SoulData;
import com.bleachmod.progression.Stage;

/**
 * Every Quincy, Fullbringer and Hollow technique: quest/lang id, Reiatsu cost, cooldown (ticks), which shared quest
 * counter it also feeds, and what it does (in {@link Quincy}, {@link Fullbring} and {@link Hollow}). Fired through
 * {@link PathTechniques#use}.
 * The quest trigger is {@code ABILITY <id>}; the name is lang key {@code technique.bleachmod.<id>}. Numbers live in
 * {@link PathStats}.
 */
public enum PathTechnique {
    // ------------------------------------------------------------------ Quincy
    HEILIG_PFEIL("heilig_pfeil", PathStats.COST_HEILIG_PFEIL, 0, Tier.NONE, true, Quincy::heiligPfeil, null),
    SEELE_SCHNEIDER_SHOT("seele_schneider", PathStats.COST_HEILIG_PFEIL, 0, Tier.NONE, true, Quincy::seeleShot, Quincy::hasSeeleAmmo),
    LICHT_REGEN("licht_regen", PathStats.COST_LICHT_REGEN, PathStats.COOLDOWN_LICHT_REGEN, Tier.SHIKAI, false, Quincy::lichtRegen, null),
    /** Licht Regen in Vollständig: same id, twice the arrows, counts as a stage-3 special. */
    LICHT_REGEN_VOLLSTANDIG("licht_regen", PathStats.COST_LICHT_REGEN, PathStats.COOLDOWN_LICHT_REGEN, Tier.BANKAI, false,
            Quincy::lichtRegen, null),
    HIRENKYAKU("hirenkyaku", PathStats.COST_HIRENKYAKU, CombatStats.COOLDOWN_SHUNPO, Tier.NONE, false, Quincy::hirenkyaku, Quincy::canHirenkyaku),
    BLUT_VENE("blut_vene", 0f, PathStats.COOLDOWN_TOGGLE, Tier.NONE, false, Quincy::bluteVeneOn, Quincy::canBlutVene),
    VOLLSTANDIG("vollstandig", PathStats.COST_VOLLSTANDIG, PathStats.COOLDOWN_TOGGLE, Tier.NONE, false, Quincy::vollstandigOn, null),
    SKLAVEREI("sklaverei", PathStats.COST_SKLAVEREI, PathStats.COOLDOWN_SKLAVEREI, Tier.BANKAI, false, Quincy::sklaverei, null),

    // ------------------------------------------------------------------ Fullbringer
    BRINGER_LIGHT("bringer_light", PathStats.COST_BRINGER_LIGHT, PathStats.COOLDOWN_BRINGER_LIGHT, Tier.NONE, false,
            Fullbring::bringerLight, Fullbring::canBringerLight),
    BRINGER_BLAST("bringer_blast", PathStats.COST_BRINGER_BLAST, PathStats.COOLDOWN_BRINGER_BLAST, Tier.NONE, false, Fullbring::bringerBlast, null),
    /** Clad Fullbring's blade wave: same id, counts as a stage-2 special. */
    BRINGER_BLADE("bringer_blast", PathStats.COST_BRINGER_BLAST, PathStats.COOLDOWN_BRINGER_BLAST, Tier.SHIKAI, false, Fullbring::bringerBlade, null),
    /** Completed Fullbring's piercing wave: same id, counts as a stage-3 special. */
    BRINGER_BLAST_COMPLETED("bringer_blast", PathStats.COST_BRINGER_BLAST, PathStats.COOLDOWN_BRINGER_BLAST, Tier.BANKAI, false,
            Fullbring::bringerCompleted, null),
    CLAD_FULLBRING("clad_fullbring", PathStats.COST_CLAD, PathStats.COOLDOWN_TOGGLE, Tier.NONE, false, Fullbring::cladOn, null),
    COMPLETED_FULLBRING("completed_fullbring", PathStats.COST_COMPLETED, PathStats.COOLDOWN_TOGGLE, Tier.NONE, false, Fullbring::completedOn, null),
    SOUL_PULL("soul_pull", PathStats.COST_SOUL_PULL, PathStats.COOLDOWN_SOUL_PULL, Tier.SHIKAI, false, Fullbring::soulPull, Fullbring::canSoulPull),

    // ------------------------------------------------------------------ Hollow (Design/Paths.md, "Hollow (Arrancar)")
    /** V at stages 1 and 2: the beast's leap. Double cost in the air. */
    HOLLOW_LUNGE("hollow_lunge", PathStats.COST_LUNGE, PathStats.COOLDOWN_LUNGE, Tier.NONE, false, Hollow::lunge, Hollow::canLunge, true),
    REND("rend", PathStats.COST_REND, PathStats.COOLDOWN_REND, Tier.NONE, false, Hollow::rend, Hollow::canClaw),
    /** The red Cero: a stage-2 special (20 damage, 26 from stage 3). */
    HOLLOW_CERO("cero", PathStats.COST_HOLLOW_CERO, PathStats.COOLDOWN_HOLLOW_CERO, Tier.SHIKAI, false, Hollow::cero, Hollow::canCero),
    BALA("bala", PathStats.COST_BALA, PathStats.COOLDOWN_BALA, Tier.BANKAI, false, Hollow::bala, Hollow::canClaw),
    /** V from stage 3. Double cost in the air; not while Hierro is on. */
    SONIDO("sonido", PathStats.COST_SONIDO, PathStats.COOLDOWN_SONIDO, Tier.NONE, false, Hollow::sonido, Hollow::canSonido, true),
    HIERRO("hierro", 0f, PathStats.COOLDOWN_TOGGLE, Tier.NONE, false, Hollow::hierroOn, Hollow::canHierro),
    DESCORRER("descorrer", PathStats.COST_DESCORRER, PathStats.COOLDOWN_DESCORRER, Tier.NONE, false, Hollow::descorrer, Hollow::canDescorrer),
    RESURRECCION("resurreccion", PathStats.COST_RESURRECCION, PathStats.COOLDOWN_TOGGLE, Tier.NONE, false, Hollow::resurreccionOn,
            Hollow::canResurreccion),
    GRAN_REY_CERO("gran_rey_cero", PathStats.COST_GRAN_REY_CERO, PathStats.COOLDOWN_GRAN_REY_CERO, Tier.BANKAI, false, Hollow::granReyCero,
            Hollow::canGranReyCero);

    /** Which shared quest counter a technique also fires: none, {@code shikai_special} or {@code bankai_special}. */
    public enum Tier {
        NONE(null), SHIKAI("shikai_special"), BANKAI("bankai_special");

        final @Nullable String questId;

        Tier(@Nullable String questId) {
            this.questId = questId;
        }
    }

    private final String id;
    private final float cost;
    private final int cooldown;
    final Tier tier;
    /** An arrow shot: free while Sklaverei lasts, refused during Blut Vene. */
    final boolean arrow;
    final Technique.Act act;
    final Technique.@Nullable Check check;
    /** Costs {@link PathStats#HOLLOW_AIR_COST_MULTIPLIER} times as much when used in the air (Lunge, Sonído). */
    final boolean airCost;

    PathTechnique(String id, float cost, int cooldown, Tier tier, boolean arrow, Technique.Act act, Technique.@Nullable Check check) {
        this(id, cost, cooldown, tier, arrow, act, check, false);
    }

    PathTechnique(String id, float cost, int cooldown, Tier tier, boolean arrow, Technique.Act act, Technique.@Nullable Check check,
                  boolean airCost) {
        this.airCost = airCost;
        this.id = id;
        this.cost = cost;
        this.cooldown = cooldown;
        this.tier = tier;
        this.arrow = arrow;
        this.act = act;
        this.check = check;
    }

    public String id() {
        return id;
    }

    public float cost() {
        return cost;
    }

    public int cooldown() {
        return cooldown;
    }

    public String nameKey() {
        return "technique.bleachmod." + id;
    }

    /** The path whose technique this is ({@code SoulData.PATH_QUINCY}, {@code PATH_FULLBRINGER} or {@code PATH_HOLLOW}). */
    public int path() {
        return ordinal() <= SKLAVEREI.ordinal() ? SoulData.PATH_QUINCY
                : ordinal() <= SOUL_PULL.ordinal() ? SoulData.PATH_FULLBRINGER : SoulData.PATH_HOLLOW;
    }

    /** The lowest stage at which the path's keys offer it outside Creative (Quincy.key, Fullbring.key, Hollow.key). */
    public int stage() {
        return switch (this) {
            case LICHT_REGEN, BRINGER_BLADE, CLAD_FULLBRING, SOUL_PULL, HOLLOW_CERO -> Stage.SHIKAI;
            case LICHT_REGEN_VOLLSTANDIG, VOLLSTANDIG, BRINGER_BLAST_COMPLETED, COMPLETED_FULLBRING, BALA, SONIDO, HIERRO, DESCORRER -> Stage.BANKAI;
            case SKLAVEREI, RESURRECCION, GRAN_REY_CERO -> Stage.VISORED;
            default -> Stage.SOUL_REAPER;
        };
    }

    /** The spirit level it needs outside Creative (Blut Vene), else 0. */
    public int minLevel() {
        return this == BLUT_VENE ? PathStats.BLUT_VENE_LEVEL : 0;
    }
}
