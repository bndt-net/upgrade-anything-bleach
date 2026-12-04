package com.bleachmod.combat;

import org.jspecify.annotations.Nullable;

/**
 * Every Quincy and Fullbringer technique: quest/lang id, Reiatsu cost, cooldown (ticks), which shared quest counter
 * it also feeds, and what it does (in {@link Quincy} and {@link Fullbring}). Fired through {@link PathTechniques#use}.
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
    SOUL_PULL("soul_pull", PathStats.COST_SOUL_PULL, PathStats.COOLDOWN_SOUL_PULL, Tier.SHIKAI, false, Fullbring::soulPull, Fullbring::canSoulPull);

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

    PathTechnique(String id, float cost, int cooldown, Tier tier, boolean arrow, Technique.Act act, Technique.@Nullable Check check) {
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
}
